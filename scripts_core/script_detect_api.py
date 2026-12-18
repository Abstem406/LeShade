"""Static detection of the graphics API used by a game executable.

The detection is deliberately conservative: it never launches the game. It
combines, from most to least reliable:

1. Unity/Unreal logs left in the game directory (they name the API actually
   used on the last run).
2. PE import and delay-import tables of the executable.
3. IMAGE imports of DLLs shipped next to the executable (UnityPlayer.dll,
   engine modules, ...).
4. Other executables in the same directory (launchers usually live next to
   the real game executable).
5. Runtime markers in the game directory (D3D12Core.dll, vulkan-1.dll...).
6. Unity's default API as a last resort.
"""

from __future__ import annotations

import mmap
import struct
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

# Labels are the exact texts used by the radio buttons on the install page.
D3D8 = "D3D 8"
D3D9 = "D3D 9"
D3D10 = "D3D 10"
D3D11 = "D3D 11"
D3D12 = "D3D 12"
OPENGL = "OpenGL"
VULKAN = "Vulkan"

DXGI = "DXGI"

DLL_TO_API: dict[str, str] = {
    "d3d8.dll": D3D8,
    "d3d9.dll": D3D9,
    "d3d10.dll": D3D10,
    "d3d10_1.dll": D3D10,
    "d3d11.dll": D3D11,
    "d3d12.dll": D3D12,
    "dxgi.dll": DXGI,
    "vulkan-1.dll": VULKAN,
    "opengl32.dll": OPENGL,
}

# Used to break score ties: when a game imports more than one API, prefer the
# one that is more likely to be the default rendering path.
PRIORITY: dict[str, int] = {
    D3D12: 0,
    D3D11: 1,
    D3D10: 2,
    D3D9: 3,
    D3D8: 4,
    VULKAN: 5,
    OPENGL: 6,
}

API_TOKENS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (D3D12, ("direct3d 12", "d3d12", "dx12")),
    (D3D11, ("direct3d 11", "d3d11", "dx11")),
    (D3D10, ("direct3d 10", "d3d10", "dx10")),
    (D3D9, ("direct3d 9", "d3d9", "dx9")),
    (VULKAN, ("vulkan",)),
    (OPENGL, ("opengl", "glcore")),
)

# Executables and DLLs that never contain the rendering backend of the game.
IGNORED_EXE_PREFIXES: tuple[str, ...] = (
    "unitycrashhandler",
    "crashreport",
    "crashpad",
    "unins",
    "uninst",
    "setup",
    "vcredist",
    "dxsetup",
    "dxwebsetup",
    "dotnet",
    "oalinst",
)

# Modules that are not the game's rendering backend: injectors/proxies,
# overlays, vendor upscalers and redistributables. They are ignored when
# looking for graphics imports in the game folder.
IGNORED_DLL_PREFIXES: tuple[str, ...] = (
    "nvngx",
    "amd_",
    "ffx_",
    "dlss",
    "xess",
    "fidelityfx",
    "streamline",
    "sl.",
    "obs",
    "discord",
    "galaxy",
    "eossdk",
    "steam_api",
    "steamworks",
    "steamoverlay",
    "easyanticheat",
    "battleye",
    "xinput",
    "dinput",
    "onlinefix",
    "d3dcompiler_",
    "d3dx",
)

MAX_DLL_BYTES: int = 256 * 1024 * 1024
MAX_LOG_BYTES: int = 512 * 1024
MAX_STRING_SCAN_BYTES: int = 64 * 1024 * 1024

# Weak evidence for games that load their backend with LoadLibrary and only
# import DXGI statically. D3D 11 is preferred when several names appear, as it
# is the most common default.
STRING_DLL_MARKERS: tuple[tuple[str, str, int], ...] = (
    ("d3d11.dll", D3D11, 52),
    ("d3d10.dll", D3D10, 50),
    ("d3d12.dll", D3D12, 48),
    ("vulkan-1.dll", VULKAN, 48),
    ("d3d9.dll", D3D9, 45),
    ("d3d8.dll", D3D8, 45),
    ("opengl32.dll", OPENGL, 40),
)


@dataclass(frozen=True)
class ApiDetection:
    """Result of an automatic graphics API detection."""

    api: str | None = None
    confidence: str = "none"  # high | medium | low | none
    source: str = ""
    alternatives: tuple[str, ...] = ()

    @property
    def detected(self) -> bool:
        return self.api is not None


def _u16(data: mmap.mmap, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data: mmap.mmap, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def _u64(data: mmap.mmap, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def _read_c_string(data: mmap.mmap, offset: int) -> str:
    if offset < 0 or offset >= len(data):
        return ""

    end = data.find(b"\x00", offset, min(offset + 512, len(data)))

    if end == -1:
        return ""

    return data[offset:end].decode("ascii", "replace").lower()


def _section_table(data: mmap.mmap, offset: int, count: int) -> list[tuple[int, int, int, int]]:
    sections: list[tuple[int, int, int, int]] = []

    for index in range(min(count, 96)):
        header = offset + index * 40

        if header + 40 > len(data):
            break

        virtual_size, virtual_address, raw_size, raw_pointer = struct.unpack_from(
            "<IIII", data, header + 8
        )
        sections.append((virtual_address, virtual_size, raw_size, raw_pointer))

    return sections


def _rva_to_offset(
    sections: list[tuple[int, int, int, int]], rva: int
) -> int | None:
    for virtual_address, virtual_size, raw_size, raw_pointer in sections:
        if virtual_address <= rva < virtual_address + max(virtual_size, raw_size):
            return raw_pointer + (rva - virtual_address)

    return None


def _descriptor_names(
    data: mmap.mmap,
    sections: list[tuple[int, int, int, int]],
    directory_offset: int,
    descriptor_size: int,
    name_field: int,
    image_base: int,
    va_names: bool,
) -> set[str]:
    names: set[str] = set()
    directory_rva = _u32(data, directory_offset)

    if not directory_rva:
        return names

    offset = _rva_to_offset(sections, directory_rva)

    if offset is None:
        return names

    for index in range(4096):
        descriptor = offset + index * descriptor_size

        if descriptor + descriptor_size > len(data):
            break

        name_rva = _u32(data, descriptor + name_field)

        if not name_rva:
            break

        name_offset = _rva_to_offset(sections, name_rva)

        if name_offset is None and va_names and name_rva > image_base:
            name_offset = _rva_to_offset(sections, name_rva - image_base)

        if name_offset is None:
            continue

        name = _read_c_string(data, name_offset)

        if name:
            names.add(name)

    return names


def read_pe_imports(path: str | Path) -> tuple[set[str], set[str]]:
    """Return (imports, delay_imports) DLL names from a PE file.

    Any malformed or non-PE file results in two empty sets.
    """

    file_path = Path(path)

    try:
        if not file_path.is_file() or file_path.stat().st_size < 0x40:
            return set(), set()

        with file_path.open("rb") as file, mmap.mmap(
            file.fileno(), 0, access=mmap.ACCESS_READ
        ) as data:
            if data[:2] != b"MZ":
                return set(), set()

            pe_offset = _u32(data, 0x3C)

            if pe_offset + 24 > len(data) or data[pe_offset : pe_offset + 4] != b"PE\x00\x00":
                return set(), set()

            coff_offset = pe_offset + 4
            section_count = _u16(data, coff_offset + 2)
            optional_size = _u16(data, coff_offset + 16)
            optional_offset = coff_offset + 20

            if optional_offset + 2 > len(data):
                return set(), set()

            magic = _u16(data, optional_offset)

            if magic == 0x10B:
                directories_offset = optional_offset + 96
                image_base = _u32(data, optional_offset + 28)
                delay_name_field = 4
            elif magic == 0x20B:
                directories_offset = optional_offset + 112
                image_base = _u64(data, optional_offset + 24)
                delay_name_field = 4
            else:
                return set(), set()

            directories_end = min(optional_offset + optional_size, len(data))

            if directories_offset + 14 * 8 > directories_end:
                # Not even the import directory is present.
                return set(), set()

            sections = _section_table(
                data, optional_offset + optional_size, section_count
            )

            imports = _descriptor_names(
                data,
                sections,
                directories_offset + 1 * 8,
                20,
                12,
                image_base,
                False,
            )

            delay_rva = _u32(data, directories_offset + 13 * 8)
            delay_imports: set[str] = set()

            if delay_rva:
                delay_offset = _rva_to_offset(sections, delay_rva)

                if delay_offset is not None:
                    for index in range(1024):
                        descriptor = delay_offset + index * 32

                        if descriptor + 32 > len(data):
                            break

                        attributes, name_rva = struct.unpack_from(
                            "<II", data, descriptor
                        )

                        if not name_rva:
                            break

                        name_offset = _rva_to_offset(sections, name_rva)

                        if name_offset is None and not attributes & 1 and name_rva > image_base:
                            name_offset = _rva_to_offset(
                                sections, name_rva - image_base
                            )

                        if name_offset is None:
                            continue

                        name = _read_c_string(data, name_offset)

                        if name:
                            delay_imports.add(name)

            return imports, delay_imports
    except (OSError, ValueError, struct.error):
        return set(), set()


def _apis_from_dll_names(names: set[str]) -> set[str]:
    apis: set[str] = set()

    for name in names:
        api = DLL_TO_API.get(name)

        if api:
            apis.add(api)

    return apis


def _looks_like_pe(path: Path) -> bool:
    try:
        with path.open("rb") as file:
            header = file.read(0x40)

            if len(header) < 0x40 or header[:2] != b"MZ":
                return False

            pe_offset = struct.unpack_from("<I", header, 0x3C)[0]
            file.seek(pe_offset)

            return file.read(4) == b"PE\x00\x00"
    except (OSError, struct.error):
        return False


def _string_api_references(executable: Path) -> list[tuple[str, int, str]]:
    if not _looks_like_pe(executable):
        return []

    try:
        with executable.open("rb") as file:
            content = file.read(MAX_STRING_SCAN_BYTES)
    except OSError:
        return []

    evidence: list[tuple[str, int, str]] = []

    for dll, api, weight in STRING_DLL_MARKERS:
        ascii_name = dll.encode("ascii")
        wide_name = dll.encode("utf-16-le")

        if ascii_name in content or wide_name in content:
            evidence.append(
                (api, weight, f"{dll} referenced by {executable.name}")
            )

    return evidence


def _detect_engine(directory: Path) -> str | None:
    try:
        entries = list(directory.iterdir())
    except OSError:
        return None

    names = {entry.name.lower() for entry in entries if entry.is_file()}

    if "unityplayer.dll" in names:
        return "unity"

    if any(
        entry.is_dir() and entry.name.lower().endswith("_data") for entry in entries
    ):
        return "unity"

    if (
        directory.name.lower() in {"win64", "win32"}
        and directory.parent.name.lower() == "binaries"
    ):
        root = directory.parent.parent

        if (root / "Content").is_dir() or (root / "Saved").is_dir():
            return "unreal"

    return None


def _sibling_dlls(directory: Path) -> list[Path]:
    try:
        files = [
            entry
            for entry in directory.iterdir()
            if entry.is_file() and entry.suffix.lower() == ".dll"
        ]
    except OSError:
        return []

    result: list[Path] = []

    for file in files:
        name = file.name.lower()

        # Graphics-named DLLs in the game folder are proxies (ReShade, DXVK,
        # d3d8to9...), not the game's backend. UnityPlayer links every backend
        # it supports, so its imports say nothing about the one in use.
        if name in DLL_TO_API or name == "unityplayer.dll":
            continue

        if name.startswith(IGNORED_DLL_PREFIXES):
            continue

        try:
            if file.stat().st_size <= MAX_DLL_BYTES:
                result.append(file)
        except OSError:
            continue

    result.sort(key=lambda item: item.name.lower())

    return result[:40]


def _api_from_logs(executable: Path) -> tuple[str | None, str]:
    logs = _log_files(executable)

    for log in logs[:4]:
        api = _parse_log(log)

        if api:
            return api, log.name

    return None, ""


def _log_files(executable: Path) -> list[Path]:
    files: list[Path] = []

    directories = [executable.parent]
    directories.extend(executable.parent.glob("*_Data"))

    # Unreal Engine writes logs under <game root>/Saved/Logs. Walk a few parents.
    for parent in [executable.parent, *executable.parents[:5]]:
        saved_logs = parent / "Saved" / "Logs"

        if saved_logs.is_dir():
            directories.append(saved_logs)

    seen: set[Path] = set()

    for directory in directories:
        for name in ("output_log.txt", "Player.log"):
            candidate = directory / name

            if candidate.is_file() and candidate not in seen:
                seen.add(candidate)
                files.append(candidate)

        if directory.name.lower() == "logs":
            try:
                for candidate in sorted(
                    directory.glob("*.log"),
                    key=lambda item: item.stat().st_mtime,
                    reverse=True,
                )[:2]:
                    if candidate not in seen:
                        seen.add(candidate)
                        files.append(candidate)
            except OSError:
                continue

    return files


def _match_api(text: str) -> str | None:
    for api, tokens in API_TOKENS:
        if any(token in text for token in tokens):
            return api

    return None


def _parse_log(path: Path) -> str | None:
    try:
        with path.open("rb") as file:
            content = file.read(MAX_LOG_BYTES).decode("utf-8", "replace")
    except OSError:
        return None

    lines = content.splitlines()
    lowered = [line.lower() for line in lines]

    for index, line in enumerate(lowered):
        if "gfxdevice" in line:
            for follow in lowered[index : index + 9]:
                api = _match_api(follow)

                if api:
                    return api

        if "rhi" in line and any(
            marker in line for marker in ("using", "current", "initialized", "default")
        ):
            api = _match_api(line)

            if api:
                return api

    return None


def _directory_markers(directory: Path, engine: str | None) -> list[tuple[str, int, str]]:
    markers: list[tuple[str, int, str]] = []

    try:
        entries = list(directory.iterdir())
    except OSError:
        return markers

    files = {entry.name.lower(): entry for entry in entries if entry.is_file()}
    reshade_installed = "reshade.ini" in files or any(
        entry.name.lower() == "reshade-shaders" for entry in entries
    )

    if not reshade_installed and engine != "unity":
        if "d3d12.dll" in files:
            markers.append((D3D12, 60, "d3d12.dll found in the game folder"))

        # Only a hint: many games ship these loaders for optional support.
        if "vulkan-1.dll" in files:
            markers.append((VULKAN, 45, "vulkan-1.dll found in the game folder"))

        for dll, api, weight in (
            ("d3d11.dll", D3D11, 30),
            ("d3d10.dll", D3D10, 25),
            ("d3d9.dll", D3D9, 25),
            ("d3d8.dll", D3D8, 25),
        ):
            if dll in files:
                markers.append((api, weight, f"{dll} found in the game folder"))

    # Agility SDK / DX12 runtime shipped with the game.
    if engine != "unity":
        for base in [directory, *list(directory.parents)[:2]]:
            for candidate in (
                base / "D3D12Core.dll",
                base / "d3d12core.dll",
                base / "D3D12" / "D3D12Core.dll",
                base / "D3D12Core" / "D3D12Core.dll",
            ):
                if candidate.is_file():
                    markers.append(
                        (D3D12, 55, f"{candidate.name} found in the game folder")
                    )
                    return markers

    return markers


def _sibling_executables(directory: Path, executable: Path) -> list[Path]:
    try:
        candidates = [
            entry
            for entry in directory.iterdir()
            if entry.is_file()
            and entry.suffix.lower() == ".exe"
            and entry.name.lower() != executable.name.lower()
            and not entry.name.lower().startswith(IGNORED_EXE_PREFIXES)
        ]
    except OSError:
        return []

    return candidates[:12]


def detect_game_api(executable_path: str | Path) -> ApiDetection:
    """Detect the graphics API of a Windows game executable."""

    executable = Path(executable_path)

    if not executable.is_file():
        return ApiDetection(source="executable not found")

    engine = _detect_engine(executable.parent)
    scores: dict[str, int] = defaultdict(int)
    sources: dict[str, list[tuple[int, str]]] = defaultdict(list)

    def add(api: str, weight: int, source: str) -> None:
        scores[api] += weight
        sources[api].append((weight, source))

    log_api, log_name = _api_from_logs(executable)

    if log_api:
        add(log_api, 200, f"last run log ({log_name})")

    imports, delay_imports = read_pe_imports(executable)
    apis = _apis_from_dll_names(imports | delay_imports)

    if engine == "unity":
        # Unity always links opengl32.dll even when it renders with D3D.
        apis.discard(OPENGL)

    for api in apis - {DXGI}:
        add(api, 100, f"imports of {executable.name}")

    if DXGI in apis and not (apis - {DXGI}):
        add(D3D11, 45, f"only DXGI is imported by {executable.name}")

    # Games that load the backend with LoadLibrary import nothing but DXGI.
    # Their executable usually still contains the DLL name as a string.
    if not log_api and not (apis - {DXGI}) and engine != "unity":
        for api, weight, source in _string_api_references(executable):
            add(api, weight, source)

    # DLLs next to the executable often hold the actual graphics backend
    # (UnityPlayer.dll, Unreal modules, ...).
    for dll in _sibling_dlls(executable.parent):
        if dll.name.lower() == executable.name.lower():
            continue

        dll_imports, dll_delays = read_pe_imports(dll)
        dll_apis = _apis_from_dll_names(dll_imports | dll_delays)

        if engine == "unity" or dll.name.lower() == "unityplayer.dll":
            dll_apis.discard(OPENGL)

        for api in dll_apis - {DXGI}:
            add(api, 75, f"imports of {dll.name}")

        if DXGI in dll_apis and not (dll_apis - {DXGI}):
            add(D3D11, 35, f"only DXGI is imported by {dll.name}")

    # A launcher next to the real game executable: the latter imports the API.
    for sibling in _sibling_executables(executable.parent, executable):
        sibling_imports, sibling_delays = read_pe_imports(sibling)
        sibling_apis = _apis_from_dll_names(sibling_imports | sibling_delays)

        if engine == "unity":
            sibling_apis.discard(OPENGL)

        for api in sibling_apis - {DXGI}:
            add(api, 55, f"imports of {sibling.name}")

    for api, weight, source in _directory_markers(executable.parent, engine):
        add(api, weight, source)

    if engine == "unity" and not any(
        api in scores for api in (D3D12, D3D11, D3D10, D3D9, VULKAN)
    ):
        add(D3D11, 40, "Unity engine default")

    if not scores:
        return ApiDetection(
            source="no graphics imports, logs or runtime files were found"
        )

    chosen = max(scores, key=lambda api: (scores[api], -PRIORITY.get(api, 99)))
    best_weight = max(weight for weight, _ in sources[chosen])
    best_source = max(sources[chosen], key=lambda item: item[0])[1]

    if best_weight >= 150:
        confidence = "high"
    elif best_weight >= 75:
        confidence = "medium"
    else:
        confidence = "low"

    alternatives = tuple(
        sorted(
            (api for api in scores if api != chosen and scores[api] >= 45),
            key=lambda api: (-scores[api], PRIORITY.get(api, 99)),
        )
    )

    return ApiDetection(
        api=chosen,
        confidence=confidence,
        source=best_source,
        alternatives=alternatives,
    )


def executable_has_graphics_imports(executable_path: str | Path) -> bool:
    """Cheap check used to rank Steam game executables."""

    imports, delay_imports = read_pe_imports(executable_path)

    return bool(_apis_from_dll_names(imports | delay_imports) - {DXGI})

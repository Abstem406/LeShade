"""Discovery of Steam libraries and their installed games.

Only the local Steam metadata is read (libraryfolders.vdf and the
appmanifest_*.acf files); nothing is launched and no network is used.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

from scripts_core.script_detect_api import (
    IGNORED_EXE_PREFIXES,
    executable_has_graphics_imports,
)

# Steam runtimes, compatibility tools and shared redistributables are not
# games: hide them from the list.
TOOL_PREFIXES: tuple[str, ...] = (
    "proton",
    "steam linux runtime",
    "steamlinuxruntime",
    "steamworks",
    "steamvr",
    "steam deck",
)

# A few non-game applications distributed through Steam. Their app manifests
# do not carry a type, so a small explicit list avoids showing them.
TOOL_APP_IDS: frozenset[str] = frozenset(
    {
        "228980",  # Steamworks Common Redistributables
        "250820",  # SteamVR
        "365670",  # Blender
        "431960",  # Wallpaper Engine
        "993090",  # Lossless Scaling
    }
)

TOOL_NAMES: frozenset[str] = frozenset(
    {
        "blender",
        "lossless scaling",
        "steamvr",
        "wallpaper engine",
    }
)

SKIP_DIRECTORIES: frozenset[str] = frozenset(
    {
        "__installer",
        "_commonredist",
        "_redist",
        "_redistributables",
        "battleye",
        "crashpad",
        "crashreportclient",
        "directx",
        "dotnet",
        "easyanticheat",
        "engine",
        "installer",
        "installers",
        "managed",
        "monobleedingedge",
        "mono",
        "redist",
        "redistributable",
        "redistributables",
        "resources",
        "saved",
        "steamworks shared",
        "streamingassets",
        "support",
        "tools",
        "vcredist",
    }
)

MAX_DEPTH: int = 6
MAX_EXECUTABLES: int = 250
MAX_RANKED_EXECUTABLES: int = 15

MANIFEST_KEYS: re.Pattern[str] = re.compile(
    r'^\s*"(appid|name|StateFlags|installdir)"\s+"([^"]*)"', re.MULTILINE
)
VDF_PATH: re.Pattern[str] = re.compile(r'"path"\s+"((?:[^"\\]|\\.)*)"')


@dataclass
class SteamGame:
    appid: str
    name: str
    installdir: str
    library: str
    path: str
    executable: str = ""
    executable_checked: bool = field(default=False, repr=False)

    @property
    def directory(self) -> Path:
        return Path(self.path)


def steam_roots() -> list[Path]:
    """Return every plausible Steam installation root on this machine."""

    home = Path.home()
    candidates = [
        home / ".steam" / "steam",
        home / ".steam" / "root",
        home / ".local" / "share" / "Steam",
        # Flatpak
        home / ".var" / "app" / "com.valvesoftware.Steam" / "data" / "Steam",
        home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam",
        # Snap
        home / "snap" / "steam" / "common" / ".local" / "share" / "Steam",
    ]

    env_root = os.environ.get("STEAM_ROOT") or os.environ.get("STEAM_DIR")

    if env_root:
        candidates.append(Path(env_root))

    roots: list[Path] = []
    seen: set[Path] = set()

    for candidate in candidates:
        try:
            if not candidate.exists():
                continue

            resolved = candidate.resolve()
        except OSError:
            continue

        if resolved not in seen:
            seen.add(resolved)
            roots.append(resolved)

    return roots


def library_folders(root: Path) -> list[Path]:
    """Return the root plus every library listed in libraryfolders.vdf."""

    libraries: list[Path] = []
    seen: set[Path] = set()

    def add(path: Path) -> None:
        try:
            resolved = path.resolve()
        except OSError:
            return

        if resolved in seen or not (resolved / "steamapps").is_dir():
            return

        seen.add(resolved)
        libraries.append(resolved)

    add(root)

    vdf = root / "steamapps" / "libraryfolders.vdf"

    if vdf.is_file():
        try:
            content = vdf.read_text(encoding="utf-8", errors="replace")
        except OSError:
            content = ""

        for match in VDF_PATH.finditer(content):
            raw = match.group(1).replace("\\\\", "\\")
            add(Path(raw))

    return libraries


def steam_libraries() -> list[Path]:
    libraries: list[Path] = []
    seen: set[Path] = set()

    for root in steam_roots():
        for library in library_folders(root):
            if library not in seen:
                seen.add(library)
                libraries.append(library)

    return libraries


def _read_manifest(manifest: Path) -> dict[str, str]:
    try:
        content = manifest.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return {}

    return {key: value for key, value in MANIFEST_KEYS.findall(content)}


def _is_tool(appid: str, name: str, installdir: str) -> bool:
    if appid in TOOL_APP_IDS or name.casefold() in TOOL_NAMES:
        return True

    for value in (name, installdir):
        lowered = value.casefold()

        if lowered.startswith(TOOL_PREFIXES):
            return True

    return False


def installed_games() -> list[SteamGame]:
    """List installed Steam games that live in a local library."""

    games: dict[tuple[str, str], SteamGame] = {}

    for library in steam_libraries():
        steamapps = library / "steamapps"

        try:
            manifests = sorted(steamapps.glob("appmanifest_*.acf"))
        except OSError:
            continue

        for manifest in manifests:
            metadata = _read_manifest(manifest)

            if not metadata:
                continue

            appid = metadata.get("appid") or manifest.stem.split("_")[-1]
            name = metadata.get("name", "").strip()
            installdir = metadata.get("installdir", "").strip()

            try:
                state_flags = int(metadata.get("StateFlags", "0") or 0)
            except ValueError:
                state_flags = 0

            # StateFlags bit 4 means "fully installed".
            if not state_flags & 4:
                continue

            if not name or not installdir or _is_tool(appid, name, installdir):
                continue

            game_path = steamapps / "common" / installdir

            if not game_path.is_dir():
                continue

            key = (appid, str(game_path))
            games[key] = SteamGame(
                appid=appid,
                name=name,
                installdir=installdir,
                library=str(library),
                path=str(game_path),
            )

    return sorted(games.values(), key=lambda game: game.name.casefold())


def _normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.casefold())


def _skip_directory(name: str) -> bool:
    lowered = name.casefold()

    return (
        lowered in SKIP_DIRECTORIES
        or lowered.endswith("_data")
        or lowered.startswith("$")
    )


def _find_executables(root: Path) -> list[Path]:
    """Breadth-first, depth-limited search for .exe files below root."""

    executables: list[Path] = []
    queue: list[tuple[Path, int]] = [(root, 0)]

    while queue and len(executables) < MAX_EXECUTABLES:
        directory, depth = queue.pop(0)

        try:
            entries = os.scandir(directory)
        except OSError:
            continue

        with entries:
            for entry in entries:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        if depth < MAX_DEPTH and not _skip_directory(entry.name):
                            queue.append((Path(entry.path), depth + 1))
                    elif entry.name.casefold().endswith(".exe"):
                        if not entry.name.casefold().startswith(IGNORED_EXE_PREFIXES):
                            executables.append(Path(entry.path))
                except OSError:
                    continue

    return executables


def _score_executable(executable: Path, game: SteamGame) -> int:
    root = game.directory
    stem = executable.stem
    normalized = _normalize(stem)
    targets = {
        target for target in (_normalize(game.name), _normalize(game.installdir)) if target
    }

    score = 0

    if normalized in targets:
        score += 140
    elif targets:
        ratio = max(
            SequenceMatcher(None, normalized, target).ratio() for target in targets
        )

        if ratio >= 0.6:
            score += int(100 * ratio)

    if "launcher" in normalized:
        score -= 50

    if "crash" in normalized:
        score -= 200

    try:
        relative_depth = len(executable.relative_to(root).parts) - 1
    except ValueError:
        relative_depth = 0

    score -= min(relative_depth * 5, 30)

    if executable.parent.name.casefold() in {
        "bin",
        "binaries",
        "game",
        "retail",
        "win32",
        "win64",
        "x64",
        "x86",
    }:
        score += 10

    try:
        size = executable.stat().st_size
    except OSError:
        size = 0

    if size > 1_000_000:
        score += 5

    score += min(size // (20 * 1024 * 1024), 5)

    return score


def find_game_executable(game: SteamGame) -> Path | None:
    """Pick the most likely main executable of a Steam game."""

    if game.executable_checked:
        return Path(game.executable) if game.executable else None

    game.executable_checked = True
    root = game.directory
    executables = _find_executables(root)

    if not executables:
        return None

    scores = {
        executable: _score_executable(executable, game)
        for executable in executables
    }
    ranked = sorted(
        executables, key=lambda executable: scores[executable], reverse=True
    )[:MAX_RANKED_EXECUTABLES]

    best: Path | None = None
    best_score = float("-inf")

    for executable in ranked:
        score = scores[executable]

        # The real game executable imports the graphics backend; launchers,
        # crash handlers and helpers do not.
        if executable_has_graphics_imports(executable):
            score += 150

        if score > best_score:
            best = executable
            best_score = score

    if best is not None:
        game.executable = str(best)

    return best


def clear_executable_cache(games: list[SteamGame]) -> None:
    for game in games:
        game.executable = ""
        game.executable_checked = False

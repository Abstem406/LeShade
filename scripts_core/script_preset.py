"""ReShade preset support.

A ReShade preset is an INI file that lists the enabled techniques as
``TechniqueName@EffectFile.fx`` and stores each effect's values under a
``[EffectFile.fx]`` section. This module extracts those effect files, maps
them to the shader repositories LeShade can download, and installs the preset
next to the game so ReShade loads it automatically.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from scripts_core.shader_repositories import REPOSITORIES

EFFECT_TO_REPOSITORIES: dict[str, tuple[str, ...]] = {}

# Same order as the repository list in the UI.
REPOSITORY_ORDER: tuple[str, ...] = tuple(
    repository.key for repository in REPOSITORIES
)

for _repository in REPOSITORIES:
    for _effect in _repository.effects:
        _key = _effect.casefold()
        EFFECT_TO_REPOSITORIES[_key] = (
            *EFFECT_TO_REPOSITORIES.get(_key, ()),
            _repository.key,
        )


@dataclass(frozen=True)
class PresetInfo:
    path: str
    name: str
    effects: tuple[str, ...]
    techniques: tuple[str, ...]
    repositories: tuple[str, ...]
    unknown_effects: tuple[str, ...]

    @property
    def is_empty(self) -> bool:
        return not self.effects and not self.techniques


def _basename(value: str) -> str:
    return value.replace("\\", "/").rsplit("/", 1)[-1].strip().strip('"')


def repositories_for_effect(effect_name: str) -> tuple[str, ...]:
    """Return the repositories that ship a given effect file."""

    name = _basename(effect_name).casefold()

    if not name:
        return ()

    if name.endswith(" mlut.fx") or name == "mlut.fx":
        return ("MLUT",)

    if name.startswith("quint_"):
        return ("qUINT",)

    if name.startswith(("martysmods_", "mmx_")):
        return ("iMMERSE",)

    if name.startswith("pd80_"):
        return ("Prod80",)

    if name.startswith("lilium__"):
        return ("ReShade HDR Shaders",)

    if name == "crt-royale.fx":
        return ("CRT Royale",)

    return EFFECT_TO_REPOSITORIES.get(name, ())


def parse_preset(preset_path: str | Path) -> PresetInfo:
    """Extract effects, techniques and repositories from a ReShade preset."""

    path = Path(preset_path)

    if not path.is_file():
        raise FileNotFoundError(f"Preset not found: {path}")

    try:
        raw_content = path.read_bytes()
    except OSError as e:
        raise OSError(f"Could not read preset: {e}") from e

    if raw_content.startswith((b"\xff\xfe", b"\xfe\xff")) or b"\x00" in raw_content[:200]:
        content = raw_content.decode("utf-16", errors="replace")
    else:
        content = raw_content.decode("utf-8-sig", errors="replace")

    effects: set[str] = set()
    enabled_effects: set[str] = set()
    techniques: set[str] = set()

    for raw_line in content.splitlines():
        line = raw_line.strip()

        if not line or line.startswith((";", "#")):
            continue

        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip().strip('"')
            section_name = _basename(section)

            if section_name.casefold().endswith((".fx", ".addonfx")):
                effects.add(section_name)

            continue

        key, separator, value = line.partition("=")

        if not separator:
            continue

        key = key.strip().casefold()

        if key != "techniques":
            continue

        for entry in value.split(","):
            entry = entry.strip().strip('"')

            if not entry:
                continue

            if "@" in entry:
                technique, effect = entry.rsplit("@", 1)
                technique = technique.strip()
                effect = _basename(effect)

                if technique:
                    techniques.add(technique)

                if effect.casefold().endswith((".fx", ".addonfx")):
                    effects.add(effect)
                    enabled_effects.add(effect)
            else:
                techniques.add(entry)

    # Prefer the effects of the enabled techniques. Section headers are only a
    # fallback for old presets that do not use the "Technique@Effect.fx" form.
    selected_effects = enabled_effects if enabled_effects else effects

    repositories: set[str] = set()
    unknown_effects: set[str] = set()

    for effect in selected_effects:
        effect_repositories = repositories_for_effect(effect)

        if effect_repositories:
            repositories.update(effect_repositories)
        else:
            unknown_effects.add(effect)

    # Make the order stable and follow the repository list used by the UI.
    ordered_repositories = tuple(
        repository
        for repository in REPOSITORY_ORDER
        if repository in repositories
    )

    return PresetInfo(
        path=str(path),
        name=path.name,
        effects=tuple(sorted(selected_effects, key=str.casefold)),
        techniques=tuple(sorted(techniques, key=str.casefold)),
        repositories=ordered_repositories,
        unknown_effects=tuple(sorted(unknown_effects, key=str.casefold)),
    )


def installed_effect_names(game_dir: str | Path) -> set[str]:
    """Return the effect filenames already present in the game's shader folder."""

    if not game_dir:
        return set()

    shader_root = Path(game_dir) / "reshade-shaders" / "Shaders"

    if not shader_root.is_dir():
        return set()

    names: set[str] = set()

    try:
        for entry in shader_root.rglob("*"):
            if entry.is_file() and entry.suffix.casefold() in {".fx", ".addonfx"}:
                names.add(entry.name.casefold())
    except OSError:
        pass

    return names


def missing_preset_effects(
    info: PresetInfo, game_dir: str | Path
) -> tuple[str, ...]:
    """Unknown effects that are not already installed in the game folder."""

    if not info.unknown_effects:
        return ()

    installed = installed_effect_names(game_dir)

    return tuple(
        effect
        for effect in info.unknown_effects
        if effect.casefold() not in installed
    )


def _unique_preset_path(directory: Path, stem: str, suffix: str) -> Path:
    candidate = directory / f"{stem} (LeShade){suffix}"

    if not candidate.exists():
        return candidate

    for index in range(2, 100):
        candidate = directory / f"{stem} (LeShade {index}){suffix}"

        if not candidate.exists():
            return candidate

    raise FileExistsError(f"Could not find a free preset name in {directory}")


def set_active_preset(reshade_ini: str | Path, preset_filename: str) -> bool:
    """Point ReShade.ini to a preset so it loads on the next game start."""

    ini_path = Path(reshade_ini)

    if not ini_path.is_file():
        return False

    try:
        lines = ini_path.read_text(
            encoding="utf-8", errors="replace"
        ).splitlines(keepends=True)
    except OSError:
        return False

    newline = "\r\n" if any(line.endswith("\r\n") for line in lines) else "\n"
    value = f".\\{preset_filename}"

    general_start: int | None = None
    preset_index: int | None = None
    startup_index: int | None = None
    section = ""

    for index, line in enumerate(lines):
        stripped = line.strip()

        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped[1:-1].strip().casefold()

            if section == "general" and general_start is None:
                general_start = index

            continue

        if section != "general" or "=" not in stripped:
            continue

        key = stripped.split("=", 1)[0].strip().casefold()

        if key == "presetpath":
            preset_index = index
        elif key == "startuppresetpath":
            startup_index = index

    if general_start is None:
        if lines and not lines[-1].endswith(("\n", "\r")):
            lines[-1] += newline

        lines.append(f"[GENERAL]{newline}")
        lines.append(f"PresetPath={value}{newline}")
        lines.append(f"StartupPresetPath={value}{newline}")
    else:
        if preset_index is not None:
            lines[preset_index] = f"PresetPath={value}{newline}"
        if startup_index is not None:
            lines[startup_index] = f"StartupPresetPath={value}{newline}"

        if preset_index is None:
            lines.insert(general_start + 1, f"PresetPath={value}{newline}")
        if startup_index is None:
            offset = 2 if preset_index is None else 1
            lines.insert(general_start + offset, f"StartupPresetPath={value}{newline}")

    try:
        ini_path.write_text("".join(lines), encoding="utf-8")
    except OSError:
        return False

    return True


def install_preset(preset_path: str | Path, game_dir: str | Path) -> str:
    """Copy a preset into the game folder and make it ReShade's active preset."""

    source = Path(preset_path)

    if not source.is_file():
        raise FileNotFoundError(f"Preset not found: {source}")

    if source.suffix.casefold() not in {".ini", ".txt"}:
        raise ValueError(f"Not a ReShade preset: {source.name}")

    if source.name.casefold() == "reshade.ini":
        raise ValueError("ReShade.ini is the configuration file, not a preset")

    destination_dir = Path(game_dir)

    if not destination_dir.is_dir():
        raise FileNotFoundError(f"Game directory not found: {destination_dir}")

    try:
        same_path = source.resolve() == (
            destination_dir / source.name
        ).resolve()
    except OSError:
        same_path = False

    destination = destination_dir / source.name

    if not same_path:
        if destination.exists():
            try:
                identical = destination.read_bytes() == source.read_bytes()
            except OSError:
                identical = False

            if not identical:
                destination = _unique_preset_path(
                    destination_dir, source.stem, source.suffix
                )

        shutil.copyfile(source, destination)

    set_active_preset(destination_dir / "ReShade.ini", destination.name)

    return str(destination)

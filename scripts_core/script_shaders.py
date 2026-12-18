import asyncio
import os
import shutil
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from scripts_core.script_preset import install_preset
from scripts_core.shader_repositories import (
    REPOSITORIES,
    resolve_repository_keys,
)
from utils.utils import generic_download, unzip_file

REPO_SHADERS: dict[str, dict[str, str]] = {
    repository.key: {
        "url": repository.url,
        "branch": repository.branch,
    }
    for repository in REPOSITORIES
}

SKIP_SUFFIXES: set[str] = {
    ".json",
    ".md",
    ".yml",
    ".yaml",
}

SKIP_DIRECTORIES: set[str] = {
    ".git",
    ".github",
    ".vscode",
    "docs",
    "download",
}


class ShadersWorker(QObject):
    clone_finished: Signal = Signal(bool)
    preset_installed: Signal = Signal(str)
    preset_error: Signal = Signal(str)

    def __init__(
        self,
        selections: list[str],
        renodx_asset,
        game_dir,
        preset_path: str = "",
        selected_effects: dict[str, set[str] | tuple[str, ...] | None] | None = None,
    ):
        super().__init__()

        self.selected_renodx_asset: str = renodx_asset or "None"
        self.game_path: str = game_dir
        self.selected_repos: list[str] = resolve_repository_keys(selections)
        self.preset_path: str = preset_path
        self.selected_effects = selected_effects or {}
        self.total_repos: int = 0

        self.shader_temp_directory: str = os.path.join(
            self.game_path, ".shaders_temp"
        )
        self.shader_dir: str = os.path.join(
            self.game_path, "reshade-shaders/Shaders"
        )
        self.texture_dir: str = os.path.join(
            self.game_path, "reshade-shaders/Textures"
        )

        # Normalise effect filters to lower-case basenames. A missing key or a
        # None value means "install every effect from that repository".
        self.effect_filters: dict[str, set[str] | None] = {}

        for key, value in self.selected_effects.items():
            if value is None:
                self.effect_filters[key] = None
            else:
                self.effect_filters[key] = {
                    Path(effect).name.casefold() for effect in value
                }

    def run(self) -> None:
        try:
            self.clean_temp()
            asyncio.run(self.install_shaders())
            self.organize_files()
            self.copy_preset()
            self.clone_finished.emit(True)
        except Exception as e:
            print(f"Error installing shaders: {e}")
            self.clone_finished.emit(False)
        finally:
            self.clean_temp()

    def copy_preset(self) -> None:
        if not self.preset_path:
            return

        try:
            destination: str = install_preset(self.preset_path, self.game_path)
            self.preset_installed.emit(destination)
        except Exception as e:
            self.preset_error.emit(str(e))

    def clean_temp(self) -> None:
        if Path(self.shader_temp_directory).exists():
            shutil.rmtree(self.shader_temp_directory, ignore_errors=True)

    async def unzip_shader(
        self, shader_temp_dir: str, repo_name: str, zipped_dir: str
    ) -> None:
        extracted_shader_dir: str = os.path.join(shader_temp_dir, repo_name)
        os.makedirs(extracted_shader_dir, exist_ok=True)
        unzip_file(zipped_dir, extracted_shader_dir)

    async def download_shaders(self, shader_url: str, zipped_shader_dir: str) -> None:
        try:
            generic_download(shader_url, zipped_shader_dir)
        except Exception as e:
            raise IOError(f"Cloning ReShade failed: {e}") from e

    async def download_renodx_asset(self, asset_url: str, game_dir: str) -> None:
        if self.selected_renodx_asset == "None":
            return

        try:
            generic_download(asset_url, game_dir)
        except Exception as e:
            raise IOError(f"Downloading renodx asset failed: {e}") from e

    async def install_shaders(self) -> None:
        if not self.game_path:
            raise ValueError("Path error")

        os.makedirs(self.shader_temp_directory, exist_ok=True)

        try:
            self.total_repos = len(self.selected_repos)
            current_repo: int = 0

            # Download RenoDX addon asset if selected (must run even when no
            # shader repos are selected).
            renodx_url: str = (
                "https://github.com/clshortfuse/renodx/releases/download/"
                f"snapshot/{self.selected_renodx_asset}"
            )
            renodx_asset_dir: str = os.path.join(
                self.game_path, renodx_url.split("/")[-1].strip()
            )
            await self.download_renodx_asset(renodx_url, renodx_asset_dir)

            for repo_key in self.selected_repos:
                repo_data: dict[str, str] | None = REPO_SHADERS.get(repo_key)

                if not repo_data:
                    continue

                repo_name: str = repo_key
                repo_branch: str = repo_data["branch"]
                repo_url: str = repo_data["url"]

                shader_url: str = (
                    f"{repo_url}/archive/refs/heads/{repo_branch}.zip"
                )
                zipped_shader_dir: str = os.path.join(
                    self.shader_temp_directory, f"{repo_name}.zip"
                )

                await self.download_shaders(shader_url, zipped_shader_dir)
                await self.unzip_shader(
                    self.shader_temp_directory, repo_name, zipped_shader_dir
                )

                current_repo += 1
        except Exception as e:
            raise IOError(f"Downloading shaders failed: {e}") from e

    def _find_content_dir(self, root: Path, wanted: str) -> Path | None:
        """Find a Shaders/Textures directory ignoring case."""

        try:
            for entry in root.iterdir():
                if entry.is_dir() and entry.name.casefold() == wanted.casefold():
                    return entry
        except OSError:
            return None

        root_depth = len(root.parts)

        for dirpath, dirnames, _ in os.walk(root):
            current = Path(dirpath)

            if len(current.parts) - root_depth >= 4:
                dirnames[:] = []
                continue

            dirnames[:] = [
                name
                for name in dirnames
                if name.casefold() not in SKIP_DIRECTORIES
            ]

            for name in dirnames:
                if name.casefold() == wanted.casefold():
                    return current / name

        return None

    def _effect_is_selected(self, repo_key: str, filename: str) -> bool:
        if repo_key not in self.effect_filters:
            return True

        selected = self.effect_filters[repo_key]

        if selected is None:
            return True

        return Path(filename).name.casefold() in selected

    def _copy_shader_tree(self, source: Path, repo_key: str) -> None:
        for dirpath, dirnames, filenames in os.walk(source):
            dirnames[:] = [
                name
                for name in dirnames
                if name.casefold() not in SKIP_DIRECTORIES
            ]

            relative = Path(dirpath).relative_to(source)
            destination = Path(self.shader_dir) / relative
            destination.mkdir(parents=True, exist_ok=True)

            for filename in filenames:
                path = Path(dirpath) / filename
                suffix = path.suffix.casefold()

                if suffix in SKIP_SUFFIXES:
                    continue

                if suffix in {".fx", ".addonfx"} and not self._effect_is_selected(
                    repo_key, filename
                ):
                    continue

                try:
                    shutil.copy2(path, destination / filename)
                except OSError as e:
                    raise IOError(f"Failed to copy {path}: {e}") from e

    def _copy_root_shaders(self, source: Path, repo_key: str) -> None:
        """Copy effects kept outside a Shaders directory (some repos do this)."""

        for dirpath, dirnames, filenames in os.walk(source):
            dirnames[:] = [
                name
                for name in dirnames
                if name.casefold() not in SKIP_DIRECTORIES
                and name.casefold() not in {"shaders", "textures"}
            ]

            relative = Path(dirpath).relative_to(source)
            destination = Path(self.shader_dir) / relative

            for filename in filenames:
                path = Path(dirpath) / filename
                suffix = path.suffix.casefold()

                if suffix in {".fx", ".addonfx"}:
                    if not self._effect_is_selected(repo_key, filename):
                        continue
                elif suffix != ".fxh":
                    continue

                destination.mkdir(parents=True, exist_ok=True)

                try:
                    shutil.copy2(path, destination / filename)
                except OSError as e:
                    raise IOError(f"Failed to copy {path}: {e}") from e

    def _find_texture_dir(
        self, repo_dir: Path, shader_source: Path | None
    ) -> Path | None:
        candidates = []

        if shader_source is not None:
            candidates.append(shader_source.parent / "Textures")

        candidates.append(repo_dir / "Textures")

        for candidate in candidates:
            if candidate.is_dir():
                return candidate

        return self._find_content_dir(repo_dir, "Textures")

    def organize_files(self) -> None:
        for repo_key in self.selected_repos:
            repo_dir = Path(self.shader_temp_directory) / repo_key

            if not repo_dir.is_dir():
                continue

            shader_source = self._find_content_dir(repo_dir, "Shaders")

            if shader_source is not None:
                self._copy_shader_tree(shader_source, repo_key)

            self._copy_root_shaders(repo_dir, repo_key)

            texture_source = self._find_texture_dir(repo_dir, shader_source)

            if texture_source is not None:
                try:
                    shutil.copytree(
                        texture_source,
                        self.texture_dir,
                        dirs_exist_ok=True,
                    )
                except OSError as e:
                    raise IOError(f"Failed to copy textures: {e}") from e

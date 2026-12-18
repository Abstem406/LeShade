from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from scripts_core.script_preset import (
    PresetInfo,
    missing_preset_effects,
    parse_preset,
    repositories_for_effect,
)
from scripts_core.script_shaders import ShadersWorker
from scripts_core.shader_repositories import (
    REPOSITORIES_BY_KEY,
    resolve_repository_keys,
)
from utils.utils import get_renodx_assets
from widgets.dialog_shaders import ShaderSelectionDialog


class PageClone(QWidget):
    clone_finished: Signal = Signal(bool)

    def __init__(self, is_addon_param: bool):
        super().__init__()

        self.is_addon: bool = is_addon_param
        self.game_name: str = ""
        self.game_directory: str = ""
        self.shader_selection: dict[str, set[str] | None] = {
            "Crosire slim": None
        }

        self.preset_info: PresetInfo | None = None
        self.preset_path: str = ""
        self.preset_missing_effects: tuple[str, ...] = ()

        # create layout
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # create widgets
        label_description = QLabel(
            "Choose the shader repositories and the individual effects you "
            "want to install."
        )
        label_description.setStyleSheet("font-size: 12pt; font-weight: 100")
        label_description.setWordWrap(True)

        layout_preset = QHBoxLayout()
        self.btn_preset = QPushButton("Load preset (.ini)")
        self.btn_preset.setToolTip(
            "Read a shared ReShade preset and select the effects it uses"
        )
        self.btn_clear_preset = QPushButton("Clear")
        self.btn_clear_preset.setEnabled(False)
        self.label_preset = QLabel("No preset selected")
        self.label_preset.setWordWrap(True)
        self.label_preset.setStyleSheet("font-size: 9pt; color: gray;")

        self.btn_shaders = QPushButton("Select shader repositories and effects...")
        self.btn_shaders.setToolTip(
            "Open the repository tree and choose exactly which effects to install"
        )
        self.label_shaders = QLabel("")
        self.label_shaders.setWordWrap(True)
        self.label_shaders.setStyleSheet("font-size: 9pt; color: gray;")

        # RenoDX
        self.renodx_assets: list[str] | None = None
        self.lbl_renodx = QLabel("RenoDX - Select game addon")
        self.renodx_addon = QComboBox()
        self.renodx_addon.addItem("None")
        self.renodx_addon.setEnabled(self.is_addon)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        self.btn_install = QPushButton("Install")

        # add widgets
        layout.addWidget(label_description)

        layout_preset.addWidget(self.btn_preset, 1)
        layout_preset.addWidget(self.btn_clear_preset, 0)
        layout.addLayout(layout_preset)
        layout.addWidget(self.label_preset)

        layout.addSpacing(8)
        layout.addWidget(self.btn_shaders)
        layout.addWidget(self.label_shaders)
        layout.addSpacing(12)

        layout.addWidget(self.lbl_renodx)
        layout.addWidget(self.renodx_addon)
        layout.addSpacing(12)

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.btn_install)
        self.setLayout(layout)

        self.btn_preset.clicked.connect(self.on_load_preset_clicked)
        self.btn_clear_preset.clicked.connect(self.on_clear_preset_clicked)
        self.btn_shaders.clicked.connect(self.on_select_shaders_clicked)

        self.update_shader_summary()

    def selected_repositories(self) -> list[str]:
        keys = list(self.shader_selection.keys())

        # ReShade.fxh is provided by Crosire slim and almost every effect
        # includes it, so keep it whenever shaders are installed.
        if keys and "Crosire slim" not in keys:
            keys.insert(0, "Crosire slim")

        return resolve_repository_keys(keys)

    def effect_filters(self) -> dict[str, tuple[str, ...] | None]:
        filters: dict[str, tuple[str, ...] | None] = {}

        for key in self.selected_repositories():
            value = self.shader_selection.get(key)
            filters[key] = None if value is None else tuple(sorted(value))

        return filters

    @Slot()
    def on_select_shaders_clicked(self) -> None:
        dialog = ShaderSelectionDialog(self.shader_selection, self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.shader_selection = dialog.selection()
            self.update_shader_summary()

    def update_shader_summary(self) -> None:
        repositories = self.selected_repositories()

        if not repositories:
            self.label_shaders.setText("No shaders selected")
            self.label_shaders.setToolTip("")
            return

        effects = 0
        full_repositories = 0
        tooltip_lines = ["Selected repositories:"]

        for key in repositories:
            repository = REPOSITORIES_BY_KEY.get(key)
            value = self.shader_selection.get(key)

            if value is None:
                full_repositories += 1

                if repository is not None:
                    effects += len(repository.effects)

                tooltip_lines.append(f"- {key}: all effects")
            else:
                effects += len(value)
                tooltip_lines.append(f"- {key}: {len(value)} effect(s)")

        repository_word = "repository" if len(repositories) == 1 else "repositories"
        effect_word = "effect" if effects == 1 else "effects"
        text = (
            f"{len(repositories)} {repository_word}, "
            f"{effects} {effect_word}"
        )

        if full_repositories:
            text += f" ({full_repositories} complete)"

        if "MLUT" in repositories:
            text += " - MLUT is over 2 GB"

        self.label_shaders.setText(text)
        self.label_shaders.setToolTip("\n".join(tooltip_lines))

    def _preset_selection(
        self, info: PresetInfo
    ) -> dict[str, set[str] | None]:
        selection: dict[str, set[str] | None] = {}

        for effect in info.effects:
            for key in repositories_for_effect(effect):
                repository = REPOSITORIES_BY_KEY.get(key)

                if repository is None:
                    continue

                if repository.all_effects:
                    selection[key] = None
                else:
                    selection.setdefault(key, set()).add(Path(effect).name)

        for key in info.repositories:
            repository = REPOSITORIES_BY_KEY.get(key)

            if repository is None:
                continue

            if key not in selection:
                selection[key] = None

        # ReShade.fxh and other base headers live in Crosire slim.
        selection.setdefault("Crosire slim", None)

        for key in resolve_repository_keys(selection.keys()):
            selection.setdefault(key, None)

        return selection

    @Slot()
    def on_load_preset_clicked(self) -> None:
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Select a ReShade preset",
            str(Path.home()),
            "ReShade presets (*.ini *.txt)",
        )

        if not file_name:
            return

        try:
            info: PresetInfo = parse_preset(file_name)
        except Exception as e:
            QMessageBox.warning(
                self,
                "Could not read the preset",
                f"LeShade could not read this file:\n\n{e}",
            )
            return

        if info.is_empty:
            QMessageBox.warning(
                self,
                "Not a ReShade preset",
                "No ReShade techniques or effects were found in this file. "
                "Select a preset .ini (the one ReShade saves for a game), "
                "not ReShade.ini.",
            )
            return

        self.apply_preset_info(info)

        if self.preset_missing_effects:
            shown = "\n".join(
                f"- {effect}" for effect in self.preset_missing_effects[:12]
            )

            if len(self.preset_missing_effects) > 12:
                shown += f"\n... and {len(self.preset_missing_effects) - 12} more"

            QMessageBox.warning(
                self,
                "Effects not found in the known repositories",
                "The preset also uses these effects, which are not part of the "
                "repositories LeShade can download and are not installed in the "
                "game folder:\n\n"
                f"{shown}\n\n"
                "Install those shaders manually in "
                "reshade-shaders/Shaders, otherwise ReShade will skip them.",
            )

    def apply_preset_info(self, info: PresetInfo) -> None:
        self.preset_info = info
        self.preset_path = info.path
        self.preset_missing_effects = missing_preset_effects(
            info, self.game_directory
        )
        self.shader_selection = self._preset_selection(info)
        self.btn_clear_preset.setEnabled(True)

        repositories = (
            ", ".join(info.repositories)
            if info.repositories
            else "no matching repository"
        )
        text = f"Preset: {info.name} - {repositories}"

        if self.preset_missing_effects:
            text += f" ({len(self.preset_missing_effects)} missing effect(s))"
        elif info.unknown_effects:
            text += " (custom effects already installed)"

        self.label_preset.setText(text)

        tooltip_lines = [f"Effects: {len(info.effects)}"]

        if info.effects:
            tooltip_lines.append(", ".join(info.effects))

        if self.preset_missing_effects:
            tooltip_lines.append(
                "Missing effects: " + ", ".join(self.preset_missing_effects)
            )
        elif info.unknown_effects:
            tooltip_lines.append(
                "Already installed custom effects: "
                + ", ".join(info.unknown_effects)
            )

        self.label_preset.setToolTip("\n".join(tooltip_lines))
        self.update_shader_summary()

    @Slot()
    def on_clear_preset_clicked(self) -> None:
        self.preset_info = None
        self.preset_path = ""
        self.preset_missing_effects = ()
        self.label_preset.setText("No preset selected")
        self.label_preset.setToolTip("")
        self.btn_clear_preset.setEnabled(False)

    @Slot(str)
    def on_preset_installed(self, destination: str) -> None:
        self.preset_path = ""
        self.label_preset.setText(
            f"Preset installed: {Path(destination).name}"
        )

    @Slot(str)
    def on_preset_error(self, message: str) -> None:
        self.label_preset.setText("The preset could not be installed.")
        QMessageBox.warning(
            self,
            "Preset not installed",
            "The shaders were installed, but the preset could not be copied:\n\n"
            f"{message}",
        )

    def set_game_name(self, value: str) -> None:
        self.game_name = value
        self.update_renodx()

        if value and self.preset_path:
            self.on_clear_preset_clicked()

    def set_game_directory(self, value: str) -> None:
        self.game_directory = value

    def set_is_addon(self, value: bool) -> None:
        self.is_addon = value
        self.update_renodx()
        self.update_renodx_selector()

    def update_renodx(self) -> None:
        if not self.is_addon:
            if self.renodx_addon.findText("None") < 0:
                self.renodx_addon.addItem("None")

            self.renodx_addon.setCurrentText("None")
            self.renodx_addon.setEnabled(False)
            return

        self.renodx_addon.setEnabled(True)

        if self.renodx_assets is None:
            self.renodx_assets = get_renodx_assets()
            self.renodx_addon.clear()

            if self.renodx_assets:
                self.renodx_addon.addItems(self.renodx_assets)

    def update_renodx_selector(self) -> None:
        # is_addon = True or False
        self.renodx_addon.setEnabled(self.is_addon)
        self.renodx_addon.updatesEnabled()

    def on_install(self, game_dir: str) -> None:
        repositories = self.selected_repositories()

        if (
            not repositories
            and self.renodx_addon.currentText() in ("", "None")
            and not self.preset_path
        ):
            return

        self.start_animation()
        self.start_clone(game_dir)
        self.btn_install.setEnabled(False)

    def start_clone(self, game_dir: str) -> None:
        self.clone_thread: QThread = QThread()
        self.clone_worker: ShadersWorker = ShadersWorker(
            self.selected_repositories(),
            self.renodx_addon.currentText(),
            game_dir,
            self.preset_path,
            selected_effects=self.effect_filters(),
        )

        self.clone_worker.moveToThread(self.clone_thread)

        # start and at the end, finished, are built-in threads signals
        self.clone_thread.started.connect(self.clone_worker.run)

        # clone_finished
        self.clone_worker.clone_finished.connect(self.on_success)
        self.clone_worker.clone_finished.connect(self.on_error)
        self.clone_worker.preset_installed.connect(self.on_preset_installed)
        self.clone_worker.preset_error.connect(self.on_preset_error)

        self.clone_worker.clone_finished.connect(self.clone_thread.quit)
        self.clone_worker.clone_finished.connect(self.clone_worker.deleteLater)
        self.clone_thread.finished.connect(self.clone_thread.deleteLater)

        self.clone_thread.start()

    def start_animation(self) -> None:
        self.progress_bar.setRange(0, 0)

    @Slot(bool)
    def on_success(self, value: bool) -> None:
        self.btn_install.setEnabled(True)
        if value:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(100)
            self.progress_bar.setFormat("Installation finished!")
            self.clone_finished.emit(value)

            self.shader_selection = {"Crosire slim": None}
            self.update_shader_summary()

    @Slot(bool)
    def on_error(self, value: bool) -> None:
        self.btn_install.setEnabled(True)
        if not value:
            self.progress_bar.setRange(0, 100)
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("Failed shader process")
            self.clone_finished.emit(value)

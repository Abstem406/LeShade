from PySide6.QtCore import QThread, Qt, Signal, Slot, QStandardPaths
from scripts_core.script_detect_api import ApiDetection, detect_game_api
from scripts_core.script_installation import InstallationWorker
from utils.utils import dialog_box
from widgets.dialog_steam import SteamGamesDialog
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QGridLayout,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QRadioButton,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QCheckBox
)
import subprocess
import shutil
import os
from pathlib import Path


HOME = QStandardPaths.writableLocation(
    QStandardPaths.StandardLocation.HomeLocation)


class PageInstallation(QWidget):
    install_finished: Signal = Signal(bool)
    current_game_directory: Signal = Signal(str)
    current_executable_path: Signal = Signal(str)
    is_dx8: Signal = Signal(bool)
    is_vulkan: Signal = Signal(bool)
    already_have_hlsl_compiler: Signal = Signal(bool)
    dll_api: Signal = Signal(str)

    forward_vulkan_paths: Signal = Signal(str, str, str)

    def __init__(self):
        super().__init__()

        self.game_path: str = ""
        self.game_api: str = ""
        self.is_steam: bool = True
        self.selected_from_steam: bool = False
        self.api_detection: ApiDetection | None = None

        # create layout
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_browse = QHBoxLayout()
        layout_api = QGridLayout()
        layout_api.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_api.setSpacing(20)

        # create widgets
        label_exe = QLabel("Select game executable")
        label_exe.setStyleSheet("font-size: 12pt; font-weight: 100")
        label_exe.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.browse_input = QLineEdit()
        self.browse_button = QPushButton("browse")
        self.btn_steam = QPushButton("Steam")
        self.btn_steam.setToolTip(
            "List games installed in your Steam libraries and detect their executable"
        )
        self.use_native_dialog = QCheckBox("Use native file dialog")

        label_api = QLabel("Select game API")
        label_api.setAlignment(Qt.AlignmentFlag.AlignLeft)
        label_api.setStyleSheet("font-size: 12pt; font-weight: 100")

        self.radio_opengl = QRadioButton("OpenGL")
        self.radio_d3d8 = QRadioButton("D3D 8")
        self.radio_d3d9 = QRadioButton("D3D 9")
        self.radio_d3d10 = QRadioButton("D3D 10")
        self.radio_d3d11 = QRadioButton("D3D 11")
        self.radio_d3d12 = QRadioButton("D3D 12")
        self.radio_vulkan = QRadioButton("Vulkan")
        self.radio_d3d12.setChecked(True)

        self.api_radios: dict[str, QRadioButton] = {
            self.radio_opengl.text(): self.radio_opengl,
            self.radio_d3d8.text(): self.radio_d3d8,
            self.radio_d3d9.text(): self.radio_d3d9,
            self.radio_d3d10.text(): self.radio_d3d10,
            self.radio_d3d11.text(): self.radio_d3d11,
            self.radio_d3d12.text(): self.radio_d3d12,
            self.radio_vulkan.text(): self.radio_vulkan,
        }

        self.label_detected = QLabel("")
        self.label_detected.setWordWrap(True)
        self.label_detected.setStyleSheet("font-size: 9pt; color: gray;")

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        self.btn_install = QPushButton("Install")

        # add widgets
        layout.addWidget(label_exe)

        layout_browse.addWidget(self.browse_input)
        layout_browse.addWidget(self.browse_button)
        layout_browse.addWidget(self.btn_steam)
        layout.addLayout(layout_browse)
        layout.addWidget(self.use_native_dialog)
        layout.addSpacing(10)

        layout.addWidget(label_api)
        layout_api.addWidget(self.radio_opengl, 0, 0)
        layout_api.addWidget(self.radio_d3d8, 0, 1)
        layout_api.addWidget(self.radio_d3d9, 0, 2)
        layout_api.addWidget(self.radio_d3d10, 1, 0)
        layout_api.addWidget(self.radio_d3d11, 1, 1)
        layout_api.addWidget(self.radio_d3d12, 1, 2)
        layout_api.addWidget(self.radio_vulkan, 2, 1)
        layout.addLayout(layout_api)
        layout.addWidget(self.label_detected)
        layout.addSpacing(10)

        layout.addWidget(self.progress_bar)
        layout.addWidget(self.btn_install)

        # Connect functions and signals (if there's)
        self.browse_button.clicked.connect(self.on_browse_clicked)
        self.browse_input.editingFinished.connect(self.on_path_edited)
        self.btn_steam.clicked.connect(self.on_steam_clicked)
        self.btn_install.clicked.connect(self.on_install_clicked)

        self.setLayout(layout)

    def on_browse_clicked(self) -> None:
        options = (
            QFileDialog.Option(0)
            if self.use_native_dialog.checkState() == Qt.CheckState.Checked
            else QFileDialog.Option.DontUseNativeDialog
        )

        file_name: tuple[str, str] = QFileDialog.getOpenFileName(
            self, "Select game executable", HOME, "Executables (*.exe)", options=options)

        if file_name and file_name[0]:
            self.set_game_path(file_name[0])
        else:
            self.update_install_button()
            self.progress_bar.reset()

    def on_path_edited(self) -> None:
        path: str = self.browse_input.text().strip()

        if path and path != self.game_path and Path(path).is_file():
            self.set_game_path(path)
        elif path != self.game_path:
            self.game_path = path
            self.selected_from_steam = False
            self.update_install_button()

            if path:
                self.apply_detection(
                    ApiDetection(source="executable not found"))
            else:
                self.label_detected.clear()
                self.label_detected.setToolTip("")

    def on_steam_clicked(self) -> None:
        dialog: SteamGamesDialog = SteamGamesDialog(self)

        if (
            dialog.exec() == QDialog.DialogCode.Accepted
            and dialog.selected_executable
        ):
            self.set_game_path(dialog.selected_executable, from_steam=True)

    def set_game_path(self, path: str, from_steam: bool = False) -> None:
        self.game_path = path
        self.browse_input.setText(path)
        self.current_executable_path.emit(path)
        self.selected_from_steam = from_steam
        self.progress_bar.reset()
        self.update_install_button()
        self.auto_detect_api()

    def auto_detect_api(self) -> None:
        if not self.game_path or not Path(self.game_path).is_file():
            self.apply_detection(
                ApiDetection(source="executable not found"))
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

        try:
            detection: ApiDetection = detect_game_api(self.game_path)
        finally:
            QApplication.restoreOverrideCursor()

        self.apply_detection(detection)

    def apply_detection(self, detection: ApiDetection) -> None:
        self.api_detection = detection

        if detection.api and detection.api in self.api_radios:
            self.api_radios[detection.api].setChecked(True)
            self.game_api = detection.api

        if not detection.api:
            self.label_detected.setText(
                "API not detected - please select it manually.")
            self.label_detected.setToolTip("")
            return

        text: str = f"Auto-detected: {detection.api}"

        if detection.confidence == "low":
            text += " (low confidence)"

        text += f" - {detection.source}"
        self.label_detected.setText(text)

        if detection.alternatives:
            self.label_detected.setToolTip(
                "Other APIs found in the game files: "
                + ", ".join(detection.alternatives)
            )
        else:
            self.label_detected.setToolTip("")

    def start_installation(self) -> None:
        if self.game_api == "Vulkan":
            is_steam_path: bool = "steamapps" in Path(self.game_path).parts

            if self.selected_from_steam or is_steam_path:
                self.is_steam = True
            else:
                self.is_steam = dialog_box(
                    parent=self,
                    title="Vulkan Installation",
                    icon=QMessageBox.Icon.Question,
                    text="Is your game on Steam?",
                    info_text="Steam uses a different path prefix.",
                    buttons=True,
                )

        self.install_thread: QThread = QThread()
        self.install_worker: InstallationWorker = InstallationWorker(
            self.game_path, self.game_api, self.is_steam)

        self.install_worker.moveToThread(self.install_thread)

        # start and ath the end, finished, are built-in thread signals
        self.install_thread.started.connect(
            self.install_worker.run)

        self.install_worker.install_progress.connect(self.update_progress)
        self.install_worker.install_finished.connect(self.on_sucess)
        self.install_worker.install_finished.connect(self.on_error)
        self.install_worker.current_game_path.connect(self.get_game_dir)
        self.install_worker.have_hlsl_compiler.connect(self.get_hlsl_compiler)
        self.install_worker.api_dll.connect(self.get_api_dll)
        self.install_worker.vulkan_paths.connect(
            self.forward_vulkan_paths.emit)

        self.install_worker.install_finished.connect(self.install_thread.quit)
        self.install_worker.install_finished.connect(
            self.install_worker.deleteLater)
        self.install_thread.finished.connect(self.install_thread.deleteLater)

        self.install_thread.start()

    def is_api_dx8(self) -> None:
        if self.game_api == self.radio_d3d8.text():
            self.is_dx8.emit(True)
        else:
            self.is_dx8.emit(False)

    def is_api_vulkan(self) -> None:
        if self.game_api == self.radio_vulkan.text():
            self.is_vulkan.emit(True)
        else:
            self.is_vulkan.emit(False)

    def get_api_dll(self, value: str) -> None:
        if value:
            self.dll_api.emit(value)

    def get_game_dir(self, value: str) -> None:
        self.current_game_directory.emit(value)

    def get_hlsl_compiler(self, value: bool) -> None:
        self.already_have_hlsl_compiler.emit(value)

    def on_install_clicked(self) -> None:
        self.installation()
        self.update_install_button()

        self.btn_install.setEnabled(False)

    def update_install_button(self) -> None:
        self.btn_install.setEnabled(
            True) if self.game_path else self.btn_install.setEnabled(False)

    def api_selection(self) -> None:
        for label, radio in self.api_radios.items():
            if radio.isChecked():
                self.game_api = label
                break

        if not self.game_api:
            self.game_api = self.radio_d3d12.text()

    def verify_wine(self) -> None:
        if self.game_api == "Vulkan":
            has_wine: bool = False

            if os.path.exists("/.flatpak-info"):
                wine_native = subprocess.run(
                    ["flatpak-spawn", "--host", "wine", "--version"],
                    capture_output=True
                )

                wine_flatpak = subprocess.run(
                    ["flatpak-spawn", "--host", "flatpak",
                        "info", "org.winehq.Wine"],
                    capture_output=True
                )

                has_wine = (wine_native.returncode == 0) or (
                    wine_flatpak.returncode == 0)
            else:
                has_wine = shutil.which("wine") is not None

                if not has_wine and shutil.which("flatpak") is not None:
                    wine_flatpak = subprocess.run(
                        ["flatpak", "info", "org.winehq.Wine"],
                        capture_output=True
                    )

                    has_wine = (wine_flatpak.returncode == 0)

            if not has_wine:
                self.progress_bar.setFormat("Error: missing wine - dependency")
                dialog_box(
                    parent=self,
                    title="Missing Dependency",
                    icon=QMessageBox.Icon.Critical,
                    text="Wine is not installed on your system!",
                    info_text="LeShade requires 'wine' to manage Vulkan registry keys. Please install it!",
                    buttons=False
                )
                return

    def installation(self) -> None:
        self.api_selection()

        if not self.game_path or not os.path.exists(self.game_path):
            self.progress_bar.setFormat("Error: no game directory")
            return

        if not self.game_api:
            self.progress_bar.setFormat("Error: no API selected")
            return

        # Need to check protontricks here, before start installation.
        self.verify_wine()

        self.is_api_dx8()
        self.is_api_vulkan()
        self.start_installation()

    @Slot(int)
    def update_progress(self, value: int) -> None:
        self.progress_bar.setValue(value)

    @Slot(bool)
    def on_sucess(self, value: bool) -> None:
        self.btn_install.setEnabled(value)
        if value:
            self.progress_bar.setFormat("Installation finished!")
            self.install_finished.emit(value)

    @Slot(bool)
    def on_error(self, value: bool) -> None:
        self.btn_install.setEnabled(True)
        if not value:
            self.progress_bar.setFormat("Error while installing")
            self.install_finished.emit(value)

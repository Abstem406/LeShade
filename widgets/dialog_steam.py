from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from scripts_core.script_steam import (
    SteamGame,
    clear_executable_cache,
    find_game_executable,
    installed_games,
)


class SteamGamesDialog(QDialog):
    """Pick one of the games installed in the local Steam libraries."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Steam library")
        self.setMinimumSize(640, 460)
        self.resize(680, 480)

        self.games: list[SteamGame] = []
        self.selected_game: SteamGame | None = None
        self.selected_executable: str = ""

        layout = QVBoxLayout(self)

        label_description = QLabel(
            "Games installed in your Steam libraries. Only Windows builds can be "
            "used with ReShade."
        )
        label_description.setWordWrap(True)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search installed games...")
        self.search_input.setClearButtonEnabled(True)

        self.game_list = QListWidget()
        self.game_list.setAlternatingRowColors(True)

        self.label_detail = QLabel("")
        self.label_detail.setWordWrap(True)
        self.label_detail.setMinimumHeight(42)
        self.label_detail.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.label_detail.setStyleSheet("font-size: 9pt; color: gray;")

        self.label_status = QLabel("")
        self.label_status.setStyleSheet("font-size: 9pt; color: gray;")

        layout_buttons = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        self.btn_cancel = QPushButton("Cancel")
        self.btn_select = QPushButton("Select")
        self.btn_select.setEnabled(False)

        layout_buttons.addWidget(self.btn_refresh)
        layout_buttons.addWidget(self.label_status, 1)
        layout_buttons.addWidget(self.btn_cancel)
        layout_buttons.addWidget(self.btn_select)

        layout.addWidget(label_description)
        layout.addWidget(self.search_input)
        layout.addWidget(self.game_list, 1)
        layout.addWidget(self.label_detail)
        layout.addLayout(layout_buttons)

        self.search_input.textChanged.connect(self.filter_games)
        self.game_list.currentItemChanged.connect(self.on_selection_changed)
        self.game_list.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.btn_refresh.clicked.connect(self.reload_games)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_select.clicked.connect(self.accept_selection)

        self.load_games()

    def load_games(self) -> None:
        self.game_list.clear()
        self.label_status.setText("Scanning Steam libraries...")
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        QApplication.processEvents()

        scan_error: str = ""

        try:
            self.games = installed_games()
        except Exception as error:
            self.games = []
            scan_error = str(error)
        finally:
            QApplication.restoreOverrideCursor()

        for index, game in enumerate(self.games):
            item = QListWidgetItem(game.name)
            item.setData(Qt.ItemDataRole.UserRole, index)
            item.setToolTip(f"AppID {game.appid}\n{game.path}")
            self.game_list.addItem(item)

        self.label_status.setText(f"{len(self.games)} installed game(s)")
        self.filter_games(self.search_input.text())

        if scan_error:
            self.label_detail.setText(
                f"Could not read the Steam libraries: {scan_error}"
            )
        elif not self.games:
            self.label_detail.setText(
                "No Steam games found. Check that Steam has at least one "
                "installed library."
            )

    @Slot()
    def reload_games(self) -> None:
        clear_executable_cache(self.games)
        self.load_games()

    @Slot(str)
    def filter_games(self, text: str) -> None:
        query = text.strip().casefold()
        first_visible: QListWidgetItem | None = None

        for index in range(self.game_list.count()):
            item = self.game_list.item(index)
            game = self.games[item.data(Qt.ItemDataRole.UserRole)]
            visible = (
                not query
                or query in game.name.casefold()
                or query in game.path.casefold()
            )
            item.setHidden(not visible)

            if visible and first_visible is None:
                first_visible = item

        current = self.game_list.currentItem()

        if first_visible is None:
            self.game_list.setCurrentItem(None)
            self.label_detail.setText(
                "No installed game matches the search."
                if query
                else "No Steam games found. Check that Steam has at least one "
                "installed library."
            )
        elif current is None or current.isHidden():
            self.game_list.setCurrentItem(first_visible)

    def current_game(self) -> SteamGame | None:
        item = self.game_list.currentItem()

        if item is None:
            return None

        index = item.data(Qt.ItemDataRole.UserRole)

        if index is None or not 0 <= index < len(self.games):
            return None

        return self.games[index]

    def on_selection_changed(self, current, previous=None) -> None:
        self.selected_executable = ""
        self.btn_select.setEnabled(False)

        game = self.current_game()

        if game is None:
            self.label_detail.setText("")
            return

        self.label_detail.setText(
            f"{game.path}\nLooking for the game executable..."
        )
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

        try:
            executable = find_game_executable(game)
        finally:
            QApplication.restoreOverrideCursor()

        if executable is None:
            self.label_detail.setText(
                f"{game.path}\nNo Windows .exe found. This is probably a native "
                "Linux build, so ReShade does not apply."
            )
            return

        self.selected_executable = str(executable)
        self.btn_select.setEnabled(True)
        self.label_detail.setText(f"Executable: {executable}")

    @Slot(QListWidgetItem)
    def on_item_double_clicked(self, item: QListWidgetItem) -> None:
        if self.btn_select.isEnabled():
            self.accept_selection()

    @Slot()
    def accept_selection(self) -> None:
        game = self.current_game()

        if game is None or not self.selected_executable:
            QMessageBox.warning(
                self,
                "No executable",
                "No Windows executable was found for this game, so ReShade "
                "cannot be installed on it.",
            )
            return

        self.selected_game = game
        self.accept()

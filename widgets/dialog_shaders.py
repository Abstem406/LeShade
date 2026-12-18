from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
)

from scripts_core.shader_repositories import (
    REPOSITORIES,
    REPOSITORIES_BY_KEY,
    resolve_repository_keys,
)

REPOSITORY_ROLE = Qt.ItemDataRole.UserRole
EFFECT_ROLE = Qt.ItemDataRole.UserRole + 1


class ShaderSelectionDialog(QDialog):
    """Choose shader repositories and individual effects from them."""

    def __init__(
        self,
        selection: dict[str, set[str] | None] | None = None,
        parent=None,
    ):
        super().__init__(parent)

        self.setWindowTitle("Select shaders and effects")
        self.setMinimumSize(760, 560)
        self.resize(800, 600)

        self._repo_items: dict[str, QTreeWidgetItem] = {}
        self._updating = False
        self._result: dict[str, set[str] | None] = {}

        layout = QVBoxLayout(self)

        label = QLabel(
            "Check the repositories and effects you want to install. "
            "Selecting one effect still downloads its whole repository, but only "
            "the checked effects are copied. Headers, shared files and textures "
            "are always included so every selected effect compiles. Crosire slim "
            "is always included for ReShade.fxh, and required packs are added "
            "automatically."
        )
        label.setWordWrap(True)

        filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search repositories or effects...")
        self.search_input.setClearButtonEnabled(True)
        self.btn_select_all = QPushButton("Select all")
        self.btn_clear_all = QPushButton("Clear")
        filter_layout.addWidget(self.search_input, 1)
        filter_layout.addWidget(self.btn_select_all)
        filter_layout.addWidget(self.btn_clear_all)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setUniformRowHeights(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        self.label_summary = QLabel("")
        self.label_summary.setStyleSheet("font-size: 9pt; color: gray;")

        button_layout = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancel")
        self.btn_ok = QPushButton("OK")
        button_layout.addWidget(self.label_summary, 1)
        button_layout.addWidget(self.btn_cancel)
        button_layout.addWidget(self.btn_ok)

        layout.addWidget(label)
        layout.addLayout(filter_layout)
        layout.addWidget(self.tree, 1)
        layout.addLayout(button_layout)

        self.search_input.textChanged.connect(self.filter_tree)
        self.tree.itemChanged.connect(self.on_item_changed)
        self.btn_select_all.clicked.connect(self.select_all)
        self.btn_clear_all.clicked.connect(self.clear_all)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_ok.clicked.connect(self.accept_selection)

        self.build_tree(selection or {})
        self.update_summary()

    def build_tree(self, selection: dict[str, set[str] | None]) -> None:
        self._updating = True
        self.tree.clear()
        self._repo_items.clear()

        for repository in REPOSITORIES:
            item = QTreeWidgetItem(self.tree)
            item.setText(0, self.repository_label(repository))
            item.setData(0, REPOSITORY_ROLE, repository.key)
            item.setFlags(
                Qt.ItemFlag.ItemIsEnabled
                | Qt.ItemFlag.ItemIsSelectable
                | Qt.ItemFlag.ItemIsUserCheckable
            )
            item.setCheckState(0, Qt.CheckState.Unchecked)
            item.setToolTip(0, self.repository_tooltip(repository))
            self._repo_items[repository.key] = item

            effects = repository.effects

            if repository.all_effects or not effects:
                child = QTreeWidgetItem(item)
                child.setText(0, "(whole repository)")
                child.setData(0, REPOSITORY_ROLE, repository.key)
                child.setData(0, EFFECT_ROLE, "")
                child.setFlags(
                    Qt.ItemFlag.ItemIsEnabled
                    | Qt.ItemFlag.ItemIsSelectable
                    | Qt.ItemFlag.ItemIsUserCheckable
                )
                child.setCheckState(0, Qt.CheckState.Unchecked)
                child.setToolTip(
                    0,
                    "This repository is installed as a whole.",
                )
                continue

            for effect in effects:
                child = QTreeWidgetItem(item)
                child.setText(0, effect)
                child.setData(0, REPOSITORY_ROLE, repository.key)
                child.setData(0, EFFECT_ROLE, effect)
                child.setFlags(
                    Qt.ItemFlag.ItemIsEnabled
                    | Qt.ItemFlag.ItemIsSelectable
                    | Qt.ItemFlag.ItemIsUserCheckable
                )
                child.setCheckState(0, Qt.CheckState.Unchecked)
                child.setToolTip(0, f"{repository.key}: {effect}")

            item.setExpanded(False)

        for key, value in selection.items():
            item = self._repo_items.get(key)

            if item is None:
                continue

            if value is None:
                for index in range(item.childCount()):
                    item.child(index).setCheckState(0, Qt.CheckState.Checked)

                item.setCheckState(0, Qt.CheckState.Checked)
            else:
                wanted = {effect.casefold() for effect in value}
                selected_children = 0

                for index in range(item.childCount()):
                    child = item.child(index)
                    effect = child.data(0, EFFECT_ROLE)

                    if effect and effect.casefold() in wanted:
                        child.setCheckState(0, Qt.CheckState.Checked)
                        selected_children += 1

                if selected_children:
                    item.setExpanded(True)

        self.sync_parent_states()
        self._updating = False

        for item in self._repo_items.values():
            if (
                item.checkState(0) != Qt.CheckState.Unchecked
                and item is not self.tree.topLevelItem(0)
            ):
                self.tree.scrollToItem(item)
                break

    @staticmethod
    def repository_label(repository) -> str:
        if repository.all_effects or not repository.effects:
            return f"{repository.key}  (all effects)"

        return f"{repository.key}  ({len(repository.effects)} effects)"

    @staticmethod
    def repository_tooltip(repository) -> str:
        lines = [repository.description, repository.url]

        if repository.requires:
            lines.append("Requires: " + ", ".join(repository.requires))

        return "\n".join(lines)

    def sync_parent_states(self) -> None:
        for key, item in self._repo_items.items():
            total = item.childCount()
            checked = sum(
                1
                for index in range(total)
                if item.child(index).checkState(0) == Qt.CheckState.Checked
            )

            if checked == 0:
                state = Qt.CheckState.Unchecked
            elif checked == total:
                state = Qt.CheckState.Checked
            else:
                state = Qt.CheckState.PartiallyChecked

            item.setCheckState(0, state)

    def on_item_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if self._updating or column != 0:
            return

        self._updating = True
        state = item.checkState(0)
        effect = item.data(0, EFFECT_ROLE)

        if effect is None:
            # Repository row: propagate its state to every effect.
            for index in range(item.childCount()):
                item.child(index).setCheckState(0, state)
        else:
            parent = item.parent()

            if parent is not None:
                total = parent.childCount()
                checked = sum(
                    1
                    for index in range(total)
                    if parent.child(index).checkState(0)
                    == Qt.CheckState.Checked
                )

                if checked == 0:
                    parent_state = Qt.CheckState.Unchecked
                elif checked == total:
                    parent_state = Qt.CheckState.Checked
                else:
                    parent_state = Qt.CheckState.PartiallyChecked

                parent.setCheckState(0, parent_state)

        self._updating = False
        self.update_summary()

    @Slot()
    def select_all(self) -> None:
        self._updating = True

        for item in self._repo_items.values():
            for index in range(item.childCount()):
                item.child(index).setCheckState(0, Qt.CheckState.Checked)

            item.setCheckState(0, Qt.CheckState.Checked)

        self._updating = False
        self.update_summary()

    @Slot()
    def clear_all(self) -> None:
        self._updating = True

        for item in self._repo_items.values():
            for index in range(item.childCount()):
                item.child(index).setCheckState(0, Qt.CheckState.Unchecked)

            item.setCheckState(0, Qt.CheckState.Unchecked)

        self._updating = False
        self.update_summary()

    @Slot(str)
    def filter_tree(self, text: str) -> None:
        query = text.strip().casefold()

        if not query:
            for key, item in self._repo_items.items():
                item.setHidden(False)

                for index in range(item.childCount()):
                    item.child(index).setHidden(False)

            return

        for key, item in self._repo_items.items():
            repository = REPOSITORIES_BY_KEY[key]
            repository_matches = (
                query in repository.key.casefold()
                or query in repository.description.casefold()
            )
            visible_children = 0

            for index in range(item.childCount()):
                child = item.child(index)
                child_matches = query in child.text(0).casefold()
                hide = not repository_matches and not child_matches
                child.setHidden(hide)

                if not hide:
                    visible_children += 1

            item.setHidden(visible_children == 0)

            if visible_children and repository_matches:
                item.setExpanded(True)

    def count_selection(self) -> tuple[int, int, bool]:
        repositories = 0
        effects = 0
        has_all = False

        for key, item in self._repo_items.items():
            checked_children = [
                item.child(index)
                for index in range(item.childCount())
                if item.child(index).checkState(0) == Qt.CheckState.Checked
            ]

            if not checked_children:
                continue

            repositories += 1
            repository = REPOSITORIES_BY_KEY[key]

            if repository.all_effects or len(checked_children) == item.childCount():
                effects += len(repository.effects)
                has_all = has_all or repository.all_effects
            else:
                effects += len(checked_children)

        return repositories, effects, has_all

    def update_summary(self) -> None:
        repositories, effects, has_all = self.count_selection()
        repository_word = "repository" if repositories == 1 else "repositories"
        effect_word = "effect" if effects == 1 else "effects"
        text = (
            f"{repositories} {repository_word}, "
            f"{effects} {effect_word}"
        )

        if has_all:
            text += " + full repository"

        self.label_summary.setText(text)

    def selection(self) -> dict[str, set[str] | None]:
        result: dict[str, set[str] | None] = {}

        for key, item in self._repo_items.items():
            checked_children = [
                item.child(index)
                for index in range(item.childCount())
                if item.child(index).checkState(0) == Qt.CheckState.Checked
            ]

            if not checked_children:
                continue

            repository = REPOSITORIES_BY_KEY[key]

            if repository.all_effects or len(checked_children) == item.childCount():
                result[key] = None
                continue

            result[key] = {
                child.data(0, EFFECT_ROLE)
                for child in checked_children
                if child.data(0, EFFECT_ROLE)
            }

        # Repositories can depend on another pack (for example Ann-ReShade
        # needs CShade). Include those dependencies with all their effects.
        for key in resolve_repository_keys(result.keys()):
            result.setdefault(key, None)

        if result:
            result.setdefault("Crosire slim", None)

        return result

    @Slot()
    def accept_selection(self) -> None:
        self._result = self.selection()
        self.accept()

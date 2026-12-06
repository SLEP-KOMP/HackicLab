"""Редактор boot-args: пресеты, чипы аргументов и ручное добавление.

Обычная строка ввода плохо подходит для boot-args: в ней легко потерять
аргумент, а лишний флаг ищут глазами по всей строке. Здесь аргументы — это
отдельные чипы с удалением, пресеты включаются кнопками-переключателями, а
нижняя строка остаётся для нестандартных значений.
"""

from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ._common import FlowRow

#: (ключ подписи, аргументы, подсказка) — порядок как в интерфейсе.
PRESETS: tuple[tuple[str, tuple[str, ...], str], ...] = (
    ("bootargs.verbose", ("-v", "debug=0x100", "keepsyms=1"), "bootargs.verbose_hint"),
    ("bootargs.safe", ("-x",), "bootargs.safe_hint"),
    ("bootargs.no_egpu", ("-wegnoegpu",), "bootargs.no_egpu_hint"),
    ("bootargs.no_sleep", ("darkwake=0",), "bootargs.no_sleep_hint"),
    ("bootargs.ota", ("revpatch=sbvmm",), "bootargs.ota_hint"),
    ("bootargs.lilu_beta", ("-lilubetaall",), "bootargs.lilu_beta_hint"),
)


def split_args(text: str) -> list[str]:
    """Строка boot-args → список аргументов без повторов."""
    out: list[str] = []
    for token in (text or "").split():
        if token and token not in out:
            out.append(token)
    return out


def join_args(args: list[str]) -> str:
    return " ".join(args)


class BootArgsEditor(QWidget):
    """Редактор boot-args: пресеты, чипы и поля для своего флага."""

    changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._args: list[str] = []
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        self.preset_row = FlowRow(self, spacing=6)
        self._presets: dict[str, QPushButton] = {}
        for key, flags, hint_key in PRESETS:
            btn = QPushButton(tr.t(key))
            btn.setObjectName("chip")
            btn.setCheckable(True)
            btn.setToolTip(tr.t(hint_key))
            btn.clicked.connect(lambda _=False, f=flags: self._toggle_preset(f))
            self._presets[key] = btn
            self.preset_row.add(btn)
        root.addWidget(self.preset_row)

        self.chip_row = FlowRow(self, spacing=6)
        self.placeholder = QPushButton(tr.t("bootargs.empty"))
        self.placeholder.setObjectName("chip")
        self.placeholder.setEnabled(False)
        root.addWidget(self.chip_row)

        add_row = QHBoxLayout()
        add_row.setSpacing(6)
        self.flag_edit = QLineEdit()
        self.flag_edit.setPlaceholderText(tr.t("bootargs.flag_placeholder"))
        self.value_edit = QLineEdit()
        self.value_edit.setPlaceholderText(tr.t("bootargs.value_placeholder"))
        self.add_btn = QPushButton(tr.t("bootargs.add"))
        self.add_btn.setObjectName("ghost")
        self.add_btn.clicked.connect(self._on_add)
        self.flag_edit.returnPressed.connect(self._on_add)
        self.value_edit.returnPressed.connect(self._on_add)
        add_row.addWidget(self.flag_edit, 1)
        add_row.addWidget(self.value_edit, 1)
        add_row.addWidget(self.add_btn)
        root.addLayout(add_row)

    # --- данные -----------------------------------------------------
    def set_text(self, text: str) -> None:
        self._args = split_args(text)
        self._sync()
        self.changed.emit(self.text())

    def setText(self, text: str) -> None:
        """Псевдоним ``set_text``: старый код звал QLineEdit-метод."""
        self.set_text(text)

    def text(self) -> str:
        return join_args(self._args)

    def args(self) -> tuple[str, ...]:
        return tuple(self._args)

    def add(self, *tokens: str) -> None:
        changed = False
        for token in tokens:
            token = (token or "").strip()
            if token and token not in self._args:
                self._args.append(token)
                changed = True
        if changed:
            self._sync()
            self.changed.emit(self.text())

    def remove(self, token: str) -> None:
        if token in self._args:
            self._args.remove(token)
            self._sync()
            self.changed.emit(self.text())

    # --- внутреннее -------------------------------------------------
    def _toggle_preset(self, flags: tuple[str, ...]) -> None:
        if all(flag in self._args for flag in flags):
            for flag in flags:
                if flag in self._args:
                    self._args.remove(flag)
        else:
            self.add(*flags)
        self._sync()
        self.changed.emit(self.text())

    def _on_add(self) -> None:
        raw = " ".join(
            part for part in (self.flag_edit.text(), self.value_edit.text()) if part.strip()
        )
        if not raw.strip():
            return
        self.add(*raw.split())
        self.flag_edit.clear()
        self.value_edit.clear()

    def _sync(self) -> None:
        self.chip_row.clear()
        if not self._args:
            self.chip_row.add(self.placeholder)
        for token in self._args:
            chip = QPushButton(f"{token}  ✕")
            chip.setObjectName("chip")
            chip.setToolTip(tr.t("bootargs.remove_hint"))
            chip.clicked.connect(lambda _=False, t=token: self.remove(t))
            self.chip_row.add(chip)
        for key, flags, _hint in PRESETS:
            button = self._presets.get(key)
            if button is None:
                continue
            active = all(flag in self._args for flag in flags)
            button.blockSignals(True)
            button.setChecked(active)
            button.blockSignals(False)

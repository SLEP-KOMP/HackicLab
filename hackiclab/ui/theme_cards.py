"""Карточки тем OpenCanopy: превью из реальных иконок варианта.

Пользователь выбирает один вариант (он станет PickerVariant) или несколько —
тогда в EFI попадут все отмеченные, и их можно переключать в самом меню.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ..knowledge import themes
from ..themes import palette

_PREVIEW_W = 168
_PREVIEW_H = 96
_ICON = 40


def _preview_theme_colors(theme: str = "dark") -> tuple[str, str]:
    """Цвета превью OpenCanopy: адаптируются к светлой/тёмной теме."""
    is_light = QColor(palette(theme).text).lightness() < 128
    if is_light:
        return "#f2f4f8", "#c0c4cc"  # светлая тема
    return "#14161c", "#3a3f4b"  # тёмная тема


class _Card(QWidget):
    """Карточка варианта: чекбокс, превью и подпись."""

    def __init__(self, variant: str, label: str = "", parent=None):
        super().__init__(parent)
        self.variant = variant
        self._theme = "dark"
        self._pngs: list[bytes] = []
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(4)
        self.preview = QLabel()
        self.preview.setFixedSize(_PREVIEW_W, _PREVIEW_H)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_theme_style()
        v.addWidget(self.preview)
        # В чекбоксе — короткое имя варианта: полный путь с папкой
        # растягивал карточку и не давал сетке ужаться на узких экранах.
        short = themes.picker_variant(variant).split("\\")[-1]
        self.check = QCheckBox(short)
        self.check.setToolTip(label or themes.variant_label(variant, tr.current))
        v.addWidget(self.check)
        self.setMaximumWidth(_PREVIEW_W + 24)
        self.set_preview([])

    def _apply_theme_style(self) -> None:
        bg, border = _preview_theme_colors(self._theme)
        self.preview.setStyleSheet(
            f"border:1px solid {border};border-radius:8px;background:{bg};")

    def set_theme(self, theme: str) -> None:
        """Меняет фон превью под светлую/тёмную тему окна."""
        theme = theme or "dark"
        if theme == self._theme:
            return
        self._theme = theme
        self._apply_theme_style()
        self.set_preview(self._pngs)

    def set_preview(self, pngs: list[bytes]):
        """Собирает превью из PNG-иконок темы; без иконок — заглушка."""
        self._pngs = list(pngs or [])
        canvas = QPixmap(_PREVIEW_W, _PREVIEW_H)
        bg, _ = _preview_theme_colors(self._theme)
        canvas.fill(QColor(bg))
        from PySide6.QtGui import QPainter

        painter = QPainter(canvas)
        if self._pngs:
            step = _PREVIEW_W // (len(self._pngs[:4]) + 1)
            for i, data in enumerate(self._pngs[:4], start=1):
                pix = QPixmap()
                if not pix.loadFromData(data):
                    continue
                scaled = pix.scaled(_ICON, _ICON, Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                painter.drawPixmap(
                    step * i - scaled.width() // 2,
                    (_PREVIEW_H - scaled.height()) // 2, scaled)
        painter.end()
        self.preview.setPixmap(canvas)


class ThemeCards(QWidget):
    """Сетка карточек тем с выбором одной, нескольких или всех."""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cards: dict[str, _Card] = {}
        self.custom_dirs: dict[str, Path] = {}
        self._grid = QGridLayout(); self._grid.setSpacing(8)
        self._next_index = 0
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(6)
        head = QHBoxLayout()
        head.addWidget(QLabel(tr.t("themes.title")))
        head.addStretch()
        v.addLayout(head)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        self.previews_btn = QPushButton(tr.t("themes.previews"))
        self.previews_btn.setObjectName("ghost")
        self.previews_btn.setToolTip(tr.t("themes.previews_hint"))
        self.previews_btn.clicked.connect(self.load_previews)
        btn_row.addWidget(self.previews_btn)
        self.import_btn = QPushButton(tr.t("themes.import"))
        self.import_btn.setObjectName("ghost")
        self.import_btn.setToolTip(tr.t("themes.import_hint"))
        self.import_btn.clicked.connect(self.import_theme)
        btn_row.addWidget(self.import_btn)
        self.all_btn = QPushButton(tr.t("themes.select_all"))
        self.all_btn.setObjectName("ghost")
        self.all_btn.clicked.connect(self.select_all)
        btn_row.addWidget(self.all_btn)
        btn_row.addStretch()
        v.addLayout(btn_row)

        font_row = QHBoxLayout()
        font_row.addWidget(QLabel(tr.t("themes.font")))
        self.font_combo = QComboBox()
        self.font_combo.addItem(tr.t("themes.font_default"), "")
        for name in ("Terminus", "TerminusCore"):
            self.font_combo.addItem(name, name)
        self.font_combo.currentIndexChanged.connect(lambda _i: self.changed.emit())
        font_row.addWidget(self.font_combo, 1)
        v.addLayout(font_row)

        for variant, _ru, _en in themes.catalog():
            self._add_card(variant, themes.variant_label(variant, tr.current),
                           themes.variant_dir(self._resources_root(), variant))
        v.addLayout(self._grid)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        v.addWidget(self.status)
        self._restore_cached_resources()

    def _add_card(self, variant: str, label: str, folder: Optional[Path]) -> _Card:
        card = _Card(variant, label, self)
        card.check.toggled.connect(lambda _on: self.changed.emit())
        self._cards[variant] = card
        self._grid.addWidget(card, self._next_index // 3, self._next_index % 3)
        self._next_index += 1
        if folder and Path(folder).is_dir():
            card.set_preview(themes.preview_pngs_from_dir(Path(folder)))
            if themes.is_custom(variant):
                self.custom_dirs[variant] = Path(folder)
        self._flow_cards(force=True)
        return card
    def _flow_cards(self, force: bool = False) -> None:
        """Перестраивает сетку карточек под ширину окна: 4, 3, 2 или 1 в ряд.

        Считаем по окну, а не по своей ширине: сетка сама задаёт минимальную
        ширину страницы, поэтому её собственный размер уменьшиться не может.
        """
        from ._common import sidebar_width

        win = self.window().width() or 1280
        card_w = _PREVIEW_W + 24 + self._grid.spacing()
        avail = max(card_w, win - sidebar_width(win) - 100)
        cols = max(1, min(4, avail // max(1, card_w)))
        if not force and cols == getattr(self, "_cols", 0):
            return
        self._cols = cols
        while self._grid.count():
            self._grid.takeAt(0)
        for i, card in enumerate(self._cards.values()):
            self._grid.addWidget(card, i // cols, i % cols)
    def adapt_layout(self) -> None:
        """Хук для окна: перестроить карточки под новую ширину."""
        self._flow_cards()
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._flow_cards()

    def import_theme(self) -> None:
        """Сторонняя тема из папки: добавляется карточкой и копируется в EFI."""
        from PySide6.QtWidgets import QFileDialog

        folder = QFileDialog.getExistingDirectory(self, tr.t("themes.import"))
        if not folder:
            return
        path = Path(folder)
        if not themes.looks_like_theme(path):
            self.status.setText(tr.t("themes.import_hint"))
            return
        variant = themes.custom_id(path)
        if variant in self._cards:
            self._cards[variant].check.setChecked(True)
            self.changed.emit()
            return
        card = self._add_card(variant, path.name, path)
        card.check.setChecked(True)
        self.changed.emit()

    # --- превью и импорт ---

    @staticmethod
    def _resources_root() -> Path:
        from ..builder.cache_manager import cache_dir

        # Тот же путь, куда ensure_resources складывает OcBinaryData: иначе
        # уже скачанные иконки не находились и карточки оставались пустыми.
        return cache_dir() / "canopy" / "Resources"

    def _restore_cached_resources(self) -> None:
        """Если иконки уже скачаны ранее — сразу показываем превью."""
        root = self._resources_root() / "Image"
        if root.is_dir() and any(root.iterdir()):
            self.set_resources(self._resources_root())

    def load_previews(self) -> None:
        """Скачивает официальные иконки OcBinaryData и современные темы."""
        from PySide6.QtWidgets import QApplication

        from ..builder.canopy import ensure_resources, ensure_theme

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            written = ensure_resources(self._resources_root())
            for info in themes.REMOTE_VARIANTS:
                ensure_theme(info.variant, self._resources_root())
        finally:
            QApplication.restoreOverrideCursor()
        self.set_resources(self._resources_root())
        if written:
            self.status.setText(tr.t("themes.previews").format(count=written)
                                if "{count}" in tr.t("themes.previews") else "")
        else:
            self.status.setText("")
        self.changed.emit()

    def menu_font(self) -> str:
        """Выбранный шрифт меню (пусто — как в OpenCore по умолчанию)."""
        return str(self.font_combo.currentData() or "")

    # --- данные ---

    def selection(self) -> set[str]:
        return {variant for variant, card in self._cards.items()
                if card.check.isChecked()}

    def set_selection(self, variants) -> None:
        chosen = set(variants or ())
        for variant, card in self._cards.items():
            card.check.blockSignals(True)
            card.check.setChecked(variant in chosen)
            card.check.blockSignals(False)
        self.changed.emit()

    def select_all(self) -> None:
        self.set_selection(self._cards.keys())

    def set_theme(self, theme: str) -> None:
        """Подстраивает фон карточек под светлую/тёмную тему окна."""
        for card in self._cards.values():
            card.set_theme(theme)

    def set_resources(self, resources: Optional[Path]) -> None:
        """Подтягивает превью из реальных иконок скачанных Resources."""
        for variant, card in self._cards.items():
            pngs = themes.preview_pngs(resources, variant) if resources else []
            card.set_preview(pngs)

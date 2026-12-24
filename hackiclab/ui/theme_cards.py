"""Карточки тем OpenCanopy: превью из реальных иконок варианта.

Пользователь выбирает один вариант (он станет PickerVariant) или несколько —
тогда в EFI попадут все отмеченные, и их можно переключать в самом меню.
Карточки всегда стоят в один ряд: на узком окне ряд прокручивается по
горизонтали, чтобы не разваливаться на второй ряд с пустой половиной.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ..knowledge import themes
from ..themes import palette

_PREVIEW_W = 132
_PREVIEW_H = 74
_ICON = 32
_CARD_W = 140
_CARD_H = _PREVIEW_H + 28


def _preview_theme_colors(theme: str = "dark") -> tuple[str, str]:
    """Цвета превью OpenCanopy: адаптируются к светлой/тёмной теме окна."""
    is_light = QColor(palette(theme).text).lightness() < 128
    if is_light:
        return "#f2f4f8", "#c0c4cc"  # светлая тема
    return "#14161c", "#3a3f4b"  # тёмная тема


def _theme_preview_colors(variant: str) -> tuple[str, str]:
    """Фон и контур превью по самой теме (светлая она или тёмная)."""
    if themes.is_light(variant):
        return "#f2f4f8", "#c0c4cc"
    return "#14161c", "#3a3f4b"


class _Card(QWidget):
    """Карточка варианта: превью и подпись."""

    def __init__(self, variant: str, label: str = "", parent=None):
        super().__init__(parent)
        self.variant = variant
        self._theme = "dark"
        self._pngs: list[bytes] = []
        self._background: Optional[bytes] = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(4)
        self.preview = QLabel()
        self.preview.setFixedSize(_PREVIEW_W, _PREVIEW_H)
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_theme_style()
        v.addWidget(self.preview, alignment=Qt.AlignmentFlag.AlignHCenter)
        # В чекбоксе — короткое имя варианта: полный путь с папкой
        # растягивал карточку и не давал ряду ужаться на узких экранах.
        self.check = QCheckBox(themes.short_label(variant))
        self.check.setToolTip(label or themes.variant_label(variant, tr.current))
        v.addWidget(self.check)
        self.setFixedSize(_CARD_W, _CARD_H)
        self.set_preview([])

    def _apply_theme_style(self) -> None:
        _bg, border = _preview_theme_colors(self._theme)
        source_bg, _source_border = _theme_preview_colors(self.variant)
        self.preview.setStyleSheet(
            f"border:1px solid {border};border-radius:8px;background:{source_bg};")

    def set_theme(self, theme: str) -> None:
        """Меняет оформление карточки под светлую/тёмную тему окна."""
        theme = theme or "dark"
        if theme == self._theme:
            return
        self._theme = theme
        self._apply_theme_style()
        self._paint()

    def set_preview(self, pngs: list[bytes], background: Optional[bytes] = None):
        """Собирает превью из PNG-иконок и фона темы; без них — заглушка."""
        self._pngs = list(pngs or [])
        self._background = background
        self._paint()

    def _paint(self) -> None:
        canvas = QPixmap(_PREVIEW_W, _PREVIEW_H)
        bg, _border = _theme_preview_colors(self.variant)
        canvas.fill(QColor(bg))
        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        # Собственный фон темы (Background.icns) — растягиваем с обрезкой.
        if self._background:
            pix = QPixmap()
            if pix.loadFromData(self._background) and not pix.isNull():
                scaled = pix.scaled(
                    _PREVIEW_W, _PREVIEW_H,
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation)
                x = max(0, (scaled.width() - _PREVIEW_W) // 2)
                y = max(0, (scaled.height() - _PREVIEW_H) // 2)
                painter.drawPixmap(0, 0, scaled, x, y, _PREVIEW_W, _PREVIEW_H)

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
        else:
            # Пустая чёрная карточка выглядит как поломка: показываем имя темы.
            text_color = QColor("#1c1f26") if themes.is_light(self.variant) else QColor("#f2f4f8")
            painter.setPen(text_color)
            font = painter.font()
            font.setPointSize(9)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(canvas.rect(), Qt.AlignmentFlag.AlignCenter,
                             themes.short_label(self.variant))
        painter.end()
        self.preview.setPixmap(canvas)


class ThemeCards(QWidget):
    """Ряд карточек тем с выбором одной, нескольких или всех."""

    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cards: dict[str, _Card] = {}
        self.custom_dirs: dict[str, Path] = {}
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)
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

        # Один ряд карточек внутри горизонтальной прокрутки: на широком окне
        # видны все темы, на узком ряд скроллится, а не переносится.
        self._row = QWidget()
        self._row_layout = QHBoxLayout(self._row)
        self._row_layout.setContentsMargins(0, 0, 0, 0)
        self._row_layout.setSpacing(8)
        self._row_layout.addStretch(1)
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(False)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }")
        self._scroll.viewport().setAutoFillBackground(False)
        self._scroll.setWidget(self._row)
        self._scroll.setSizePolicy(QSizePolicy.Policy.Ignored,
                                   QSizePolicy.Policy.Fixed)
        self._scroll.setFixedHeight(_CARD_H)
        v.addWidget(self._scroll)

        for variant, _ru, _en in themes.catalog():
            self._add_card(variant, themes.variant_label(variant, tr.current),
                           themes.variant_dir(self._resources_root(), variant))
        self.status = QLabel("")
        self.status.setWordWrap(True)
        v.addWidget(self.status)
        self._restore_cached_resources()

    def _add_card(self, variant: str, label: str, folder: Optional[Path]) -> _Card:
        card = _Card(variant, label, self)
        card.check.toggled.connect(lambda _on: self.changed.emit())
        self._cards[variant] = card
        self._row_layout.insertWidget(self._row_layout.count() - 1, card)
        if folder and Path(folder).is_dir():
            source = Path(folder)
            card.set_preview(themes.preview_pngs_from_dir(source),
                             themes.background_png_from_dir(source))
            if themes.is_custom(variant):
                self.custom_dirs[variant] = source
        self._sync_row()
        return card

    def _sync_row(self) -> None:
        """Подгоняет ширину ряда и высоту прокрутки под карточки и окно."""
        cards = list(self._cards.values())
        if not cards:
            return
        spacing = self._row_layout.spacing()
        need = sum(card.width() for card in cards) + spacing * (len(cards) - 1)
        available = max(1, self._scroll.viewport().width())
        width = max(need, available)
        if self._row.width() != width or self._row.height() != _CARD_H:
            self._row.setFixedSize(width, _CARD_H)
        bar = 0
        if need > available:
            bar = self._scroll.horizontalScrollBar().sizeHint().height()
        height = _CARD_H + bar + 2
        if self._scroll.height() != height:
            self._scroll.setFixedHeight(height)

    def adapt_layout(self) -> None:
        """Хук для окна: перестроить ряд под новую ширину."""
        self._sync_row()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._sync_row()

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
        """Подстраивает оформление карточек под светлую/тёмную тему окна."""
        for card in self._cards.values():
            card.set_theme(theme)

    def set_resources(self, resources: Optional[Path]) -> None:
        """Подтягивает превью из реальных иконок и фонов скачанных Resources."""
        for variant, card in self._cards.items():
            pngs = themes.preview_pngs(resources, variant) if resources else []
            background = themes.background_png(resources, variant) if resources else None
            card.set_preview(pngs, background)

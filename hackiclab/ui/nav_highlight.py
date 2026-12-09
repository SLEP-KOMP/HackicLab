"""Анимированная подсветка пунктов бокового меню.

Windows 11 Settings подсвечивает пункт бокового меню плавно: плашка
«перебегает» на тот пункт, где сейчас указатель, а выбранный остаётся
подсвеченным. QSS так не умеет (там нет переходов), поэтому подсветку
рисует делегат: он кладёт полупрозрачную плашку на пункт и анимирует её
прозрачность. Цвета берутся из палитры выбранной темы, включая системную
высокую контрастность.
"""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QListWidget, QStyledItemDelegate

from ..themes import effective_accent, palette, with_accent


class _HoverDelegate(QStyledItemDelegate):
    """Рисует плашку под указателем и плавно её проявляет."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._theme = "dark"
        self._hover_row = -1
        self._alpha = 0.0
        self._peak = 0.20
        self._color = QColor("#8b5cf6")
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(140)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._on_anim)

    def set_theme_name(self, theme: str, accent: str = "") -> None:
        p = palette(theme)
        # «Системная» при пустом акценте берёт цвет Windows — подсветка меню
        # должна совпадать с кнопками и выделением.
        effective = effective_accent(theme, accent)
        if p.name != "hc" and effective:
            p = with_accent(theme, effective)
        # Подсветка под указателем — системный hot-tracking: в высокой
        # контрастности Windows красит им наведённый пункт, а выделенный
        # остаётся в цвете Highlight (его рисует QSS).
        self._color = QColor(p.accent_hover if p.name == "hc" else p.accent)
        self._peak = 0.34 if p.name == "hc" else 0.20
        self._view().update()

    def set_hover_row(self, row: int) -> None:
        if row == self._hover_row:
            return
        self._hover_row = row
        self._anim.stop()
        self._anim.setStartValue(float(self._alpha))
        self._anim.setEndValue(1.0 if row >= 0 else 0.0)
        self._anim.start()

    def _on_anim(self, value) -> None:
        self._alpha = float(value)
        self._view().update()

    def _view(self):
        parent = self.parent()
        return parent if parent is not None else self

    def paint(self, painter, option, index) -> None:
        # Сначала фон и текст пункта по QSS (выделение текущей страницы).
        super().paint(painter, option, index)
        if (self._hover_row < 0 or index.row() != self._hover_row
                or self._alpha <= 0.01):
            return
        color = QColor(self._color)
        color.setAlphaF(min(1.0, self._peak * self._alpha))
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawRoundedRect(QRectF(option.rect.adjusted(8, 1, -8, -1)), 9, 9)
        painter.restore()


class NavList(QListWidget):
    """Список пунктов меню с плавной подсветкой под указателем."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self._hover_delegate = _HoverDelegate(self)
        self.setItemDelegate(self._hover_delegate)

    def set_theme(self, theme: str, accent: str = "") -> None:
        self._hover_delegate.set_theme_name(theme, accent)

    def mouseMoveEvent(self, event):
        row = self.indexAt(event.position().toPoint()).row()
        self._hover_delegate.set_hover_row(row)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self._hover_delegate.set_hover_row(-1)
        super().leaveEvent(event)

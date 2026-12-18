"""Плитки выбора темы в виде экранов монитора.

Виджет рисуется вручную: рамка монитора, градиентный «экран», подставка и
подпись. Так переключатель темы выглядит наглядно и не требует картинок,
которые пришлось бы лицензировать отдельно.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QAbstractButton

from ..themes import accent_text_on, palette, preview


class MonitorButton(QAbstractButton):
    """Кнопка-монитор: клик выбирает тему, галочка показывает текущую."""

    WIDTH = 116
    HEIGHT = 116

    def __init__(self, key: str, label: str, parent=None):
        super().__init__(parent)
        self.key = key
        self.setText(label)
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(label)
        self.setAccessibleName(label)
        self._accent = ""
        self._theme = "dark"

    def set_theme(self, theme: str) -> None:
        """Тема окна: от неё зависят цвета рамки, подставки и подписи."""
        theme = theme or "dark"
        if theme != self._theme:
            self._theme = theme
            self.update()

    def set_accent(self, color: str) -> None:
        """Акцент, которым рисуются рамка и галочка выбранной темы."""
        color = color or ""
        if color != self._accent:
            self._accent = color
            self.update()

    def sizeHint(self) -> QSize:
        return QSize(self.WIDTH, self.HEIGHT)

    def minimumSizeHint(self) -> QSize:
        return QSize(self.WIDTH - 12, self.HEIGHT - 10)

    def _colors(self) -> tuple[QColor, QColor, QColor, QColor,
                               QColor, QColor, QColor, QColor]:
        """Цвета экрана-превью, рамки, подставки и текста.

        Возвращает: (top, bottom, accent, bezel, screen_bg, highlight, stand,
        text). Цвета берём из палитры HackicLab для выбранной темы, а не из
        QPalette: QSS не меняет палитру Qt, и она всегда оставалась светлой.
        """
        top, bottom = preview(self.key)
        p = palette(self._theme)
        accent = QColor(self._accent) if self._accent else QColor(p.accent)
        wtc = QColor(p.text)
        # Светлая тема — тёмный текст; тёмная — светлый.
        is_light = wtc.lightness() < 128
        # Рамка монитора: нейтральный серый, но с учётом светлоты темы.
        bezel = QColor(180, 184, 196) if is_light else QColor(120, 124, 140)
        # Подставка: чуть темнее рамки.
        stand = QColor(160, 164, 176) if is_light else QColor(100, 104, 116)
        # Фон экрана: полупрозрачный, тёмный для тёмных тем, светлый для светлых.
        screen_bg = (QColor(240, 242, 248, 210) if is_light
                     else QColor(28, 29, 36, 210))
        return (
            QColor(top),
            QColor(bottom),
            accent,
            bezel,
            screen_bg,
            QColor(255, 255, 255, 26),
            stand,
            wtc,
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        bezel_w = min(width - 8, self.WIDTH - 10)
        x = (width - bezel_w) / 2
        bezel_h = 76.0
        top_c, bottom_c, accent, bezel_c, screen_bg, highlight_c, stand_c, text_c = self._colors()

        # рамка монитора
        pen = QPen(accent if self.isChecked() else bezel_c)
        pen.setWidth(2 if self.isChecked() else 1)
        painter.setPen(pen)
        painter.setBrush(screen_bg)
        painter.drawRoundedRect(int(x), 4, int(bezel_w), int(bezel_h), 9, 9)

        # экран темы
        screen_x = x + 6
        screen_w = bezel_w - 12
        screen_h = bezel_h - 12
        painter.setPen(Qt.PenStyle.NoPen)
        gradient = QLinearGradient(screen_x, 10, screen_x, 10 + screen_h)
        gradient.setColorAt(0.0, top_c)
        gradient.setColorAt(1.0, bottom_c)
        painter.setBrush(gradient)
        painter.drawRoundedRect(int(screen_x), 10, int(screen_w), int(screen_h), 5, 5)

        # блик на экране
        painter.setBrush(highlight_c)
        painter.drawRoundedRect(int(screen_x), 10, int(screen_w), int(screen_h / 3), 5, 5)

        # подставка
        painter.setBrush(stand_c)
        stand_w = 22
        painter.drawRect(int(width / 2 - stand_w / 2), int(bezel_h + 4),
                         stand_w, 8)
        painter.drawRoundedRect(int(width / 2 - 26), int(bezel_h + 12), 52, 5, 2, 2)

        # подпись
        painter.setPen(QPen(text_c))
        font = painter.font()
        font.setPointSizeF(9.0)
        font.setBold(self.isChecked())
        painter.setFont(font)
        label_rect = self.rect().adjusted(0, int(bezel_h + 18), 0, 0)
        painter.drawText(label_rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, self.text())

        # отметка выбора
        if self.isChecked():
            # Галочка рисуется линиями и контрастна акценту: на светлом
            # акценте белый символ «✓» пропадал, а мелкий глиф выглядел
            # перечёркнутым кружком.
            mark = QColor(accent_text_on(accent.name()))
            cx = x + bezel_w - 13
            cy = 21.0
            painter.setPen(QPen(text_c, 1))
            painter.setBrush(accent)
            painter.drawEllipse(int(cx - 7), int(cy - 7), 14, 14)
            tick = QPen(mark, 1.8)
            tick.setCapStyle(Qt.PenCapStyle.RoundCap)
            tick.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(tick)
            path = QPainterPath()
            path.moveTo(cx - 3.2, cy + 0.2)
            path.lineTo(cx - 0.9, cy + 2.6)
            path.lineTo(cx + 3.4, cy - 2.8)
            painter.drawPath(path)

        painter.end()

"""Переиспользуемые компоненты интерфейса на дизайн-токенах.

Карточки, заголовки секций, баннеры состояний, пустые состояния, тосты и
микроанимации. Компоненты не знают о конкретных страницах: их собирают
миксины ``hackiclab/ui/*``. Цвета берутся из QSS по objectName и тону.
"""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsOpacityEffect,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..design_tokens import (
    CARD_MARGINS,
    CARD_SPACING,
    DURATION,
    RADIUS_PILL,
    SPACE_L,
    SPACE_M,
    SPACE_XS,
    animations_enabled,
)


def card(parent: QWidget | None = None) -> QFrame:
    """Поверхность карточки: рамка, радиус и фон задаёт QSS ``#card``."""
    frame = QFrame(parent)
    frame.setObjectName("card")
    return frame


def card_layout(frame: QFrame) -> QVBoxLayout:
    """Стандартная внутренняя сетка карточки."""
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(*CARD_MARGINS)
    layout.setSpacing(CARD_SPACING)
    return layout


def section_header(parent: QWidget | None, title: str, subtitle: str = "") -> QWidget:
    """Заголовок секции: крупный h2 и необязательное пояснение под ним."""
    holder = QWidget(parent)
    layout = QVBoxLayout(holder)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(SPACE_XS if subtitle else 0)
    head = QLabel(title, holder)
    head.setObjectName("h2")
    head.setWordWrap(True)
    layout.addWidget(head)
    if subtitle:
        note = QLabel(subtitle, holder)
        note.setObjectName("muted")
        note.setWordWrap(True)
        note.setMinimumWidth(1)
        layout.addWidget(note)
    return holder


def banner(parent: QWidget | None, text: str, tone: str = "info") -> QLabel:
    """Строка состояния: info / ok / warn / err. Цвет — из палитры темы."""
    label = QLabel(text, parent)
    label.setObjectName("banner")
    label.setProperty("tone", tone)
    label.setWordWrap(True)
    label.setMinimumWidth(1)
    label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return label


def empty_state(parent: QWidget | None, title: str, text: str = "") -> QWidget:
    """Пустое состояние: что произошло и что сделать дальше."""
    holder = QFrame(parent)
    holder.setObjectName("emptyState")
    layout = QVBoxLayout(holder)
    layout.setContentsMargins(SPACE_L, SPACE_L, SPACE_L, SPACE_L)
    layout.setSpacing(SPACE_XS)
    head = QLabel(title, holder)
    head.setObjectName("emptyTitle")
    head.setWordWrap(True)
    layout.addWidget(head)
    if text:
        note = QLabel(text, holder)
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
    return holder


def pill(parent: QWidget | None, text: str, checkable: bool = False) -> QPushButton:
    """Компактная «таблетка»: фильтр, сумма, быстрый выбор."""
    button = QPushButton(text, parent)
    button.setObjectName("chip")
    button.setCheckable(checkable)
    button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    button.setMinimumHeight(30)
    button.setStyleSheet(f"border-radius: {RADIUS_PILL}px;")
    return button


def tone_row(parent: QWidget | None, text: str, tone: str = "ok") -> QLabel:
    """Строка результата с цветом тона: ok / warn / err."""
    label = QLabel(text, parent)
    label.setObjectName(tone if tone in ("ok", "warn", "err") else "muted")
    label.setWordWrap(True)
    label.setMinimumWidth(1)
    return label


class Toast(QLabel):
    """Всплывающее сообщение внизу окна: подтверждения и короткие ошибки."""

    def __init__(self, window: QWidget, text: str, msec: int = 2600):
        super().__init__(text, window)
        self.setObjectName("toast")
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.adjustSize()
        self._place(window)
        self._effect = QGraphicsOpacityEffect(self)
        self._effect.setOpacity(0.0)
        self.setGraphicsEffect(self._effect)
        self._fade = QPropertyAnimation(self._effect, b"opacity", self)
        self._fade.setDuration(DURATION)
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._fade_out)
        self.show()
        if animations_enabled():
            self._fade.start()
        else:
            self._effect.setOpacity(1.0)
        self._hide_timer.start(max(600, int(msec)))

    def _place(self, window: QWidget) -> None:
        width = min(max(self.sizeHint().width() + 32, 220), max(280, window.width() - 80))
        height = self.sizeHint().height() + 16
        self.setFixedSize(width, height)
        self.move((window.width() - width) // 2, window.height() - height - SPACE_M * 2)
        self.raise_()

    def _fade_out(self) -> None:
        if not animations_enabled():
            self.deleteLater()
            return
        self._fade.setStartValue(self._effect.opacity())
        self._fade.setEndValue(0.0)
        self._fade.finished.connect(self.deleteLater)
        self._fade.start()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        window = self.parentWidget()
        if window is not None:
            self._place(window)


def show_toast(window: QWidget, text: str, msec: int = 2600) -> Toast:
    """Показывает тост поверх окна и возвращает его (для тестов)."""
    toast = Toast(window, text, msec)
    window._last_toast = toast  # ссылка, чтобы объект не удалил GC
    return toast


def fade_in(widget: QWidget, msec: int = DURATION) -> None:
    """Мягкое появление страницы: только если окно видно и анимации разрешены."""
    if not animations_enabled() or not widget.isVisible():
        return
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    animation = QPropertyAnimation(effect, b"opacity", widget)
    animation.setDuration(msec)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    animation.finished.connect(lambda: widget.setGraphicsEffect(None))
    animation.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
    widget._fade_animation = animation


def divider(parent: QWidget | None = None) -> QFrame:
    """Тонкая линия-разделитель между группами внутри карточки."""
    line = QFrame(parent)
    line.setObjectName("divider")
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFixedHeight(1)
    return line

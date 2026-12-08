"""Общие константы и модульные хелперы интерфейса.

Выделено из ``main_window.py``: виджеты-фабрики подписей, утилиты для
релиз-заметок и диагностики i18n, константы раскладки и одноэкземплярности.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QTranslator
from PySide6.QtGui import QAccessible, QAccessibleAnnouncementEvent
from PySide6.QtWidgets import QApplication, QGridLayout, QLabel, QSizePolicy, QWidget

from ..i18n import tr


def announce(text: str, target: QObject | None = None, assertive: bool = False) -> None:
    """Озвучивает сообщение скринридеру, не забирая фокус у элемента.

    Смену страницы, шага мастера или итог проверки диктор не замечает сам:
    без объявления он продолжает читать кнопку, на которой остался фокус.
    """
    text = (text or "").strip()
    if not text or target is None:
        return
    try:
        event = QAccessibleAnnouncementEvent(target, text)
        politeness = QAccessible.AnnouncementPoliteness
        event.setPoliteness(politeness.Assertive if assertive else politeness.Polite)
        QAccessible.updateAccessibility(event)
    except (AttributeError, RuntimeError, TypeError):
        # Старый Qt без объявлений — молча работаем как раньше.
        pass

#: Имя локального сервера для проверки «программа уже запущена».
SINGLE_INSTANCE = "hackiclab-single-instance"

#: Ширина центральной колонки контента — как у «Параметров» Windows.
COLUMN_MAX_WIDTH = 1280

#: Желаемый и минимальный размеры окна; подгоняются под экран.
WINDOW_DESIRED = (1180, 760)
WINDOW_FLOOR = (700, 480)
WINDOW_MARGIN = 48


def fit_window_size(avail_w: int, avail_h: int) -> tuple[int, int]:
    """Стартовый размер окна под доступную область экрана.

    Окно не бывает больше экрана (иначе на 1366×768 при масштабе 125 %
    кнопки уезжают за границу) и не опускается ниже разумного минимума:
    иначе интерфейс станет нечитаемым, лучше дать горизонтальную прокрутку.
    """
    avail_w = max(320, int(avail_w))
    avail_h = max(240, int(avail_h))
    w = min(WINDOW_DESIRED[0], max(WINDOW_FLOOR[0], avail_w - WINDOW_MARGIN))
    h = min(WINDOW_DESIRED[1], max(WINDOW_FLOOR[1], avail_h - WINDOW_MARGIN))
    return min(w, avail_w), min(h, avail_h)


def min_window_size(avail_w: int, avail_h: int) -> tuple[int, int]:
    """Минимальный размер окна: не больше экрана, но не меньше 640×420."""
    avail_w = max(320, int(avail_w))
    avail_h = max(240, int(avail_h))
    w = min(880, max(640, avail_w - 80))
    h = min(560, max(420, avail_h - 96))
    return min(w, avail_w), min(h, avail_h)


class FlowRow(QWidget):
    """Ряд виджетов с переносом на новую строку.

    Строка из семи шагов мастера не влезала на узком окне: часть плашек
    обрезалась, потому что QHBoxLayout не умеет переносить элементы.
    FlowRow раскладывает их по строкам заново при каждом изменении ширины.
    """

    def __init__(self, parent=None, spacing: int = 6):
        super().__init__(parent)
        self._spacing = spacing
        self._items: list[QWidget] = []
        self._signature: tuple[int, ...] | None = None
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(spacing)
        self.setSizePolicy(QSizePolicy.Policy.Preferred,
                           QSizePolicy.Policy.Minimum)

    def add(self, widget: QWidget) -> None:
        self._items.append(widget)
        self._relayout(force=True)

    def addWidget(self, widget: QWidget) -> None:
        self.add(widget)

    def addStretch(self, *_args) -> None:
        """Совместимость с QHBoxLayout: растяжки здесь не нужны."""

    def count(self) -> int:
        return len(self._items)

    def clear(self) -> None:
        """Убирает все элементы: набор подсказок пересобирается заново."""
        while self._grid.count():
            item = self._grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()
        self._items = []
        self._signature = None

    def _relayout(self, force: bool = False) -> None:
        if not self._items:
            return
        width = self.width()
        if width <= 0:
            parent = self.parentWidget()
            width = parent.width() if parent is not None else 600
        rows: list[list[QWidget]] = []
        current: list[QWidget] = []
        used = 0
        for item in self._items:
            need = item.sizeHint().width() + (self._spacing if current else 0)
            if current and used + need > width:
                rows.append(current)
                current = [item]
                used = item.sizeHint().width()
            else:
                current.append(item)
                used += need
        rows.append(current)
        signature = tuple(len(row) for row in rows)
        if not force and signature == self._signature:
            return
        self._signature = signature
        while self._grid.count():
            self._grid.takeAt(0)
        for r, row in enumerate(rows):
            for c, item in enumerate(row):
                self._grid.addWidget(item, r, c)

    def adapt_layout(self) -> None:
        self._relayout(force=True)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._relayout()


def sidebar_width(window_width: int) -> int:
    """Ширина бокового меню под ширину окна.

    На широком экране — 240 px как раньше, на узком меню ужимается, чтобы
    центральной колонке осталось место для карточек и кнопок.
    """
    if window_width >= 1180:
        return 240
    if window_width >= 980:
        return 208
    if window_width >= 820:
        return 188
    return 168

#: Перевод стандартных кнопок Qt (Yes/No, OK) — живёт весь запуск.
_QT_TRANSLATOR = None


def netboot_options():
    """Параметры сетевой загрузки из вкладки «Админ» для сборки.

    Возвращает ``None``, когда функция выключена: тогда сборка не тянет
    ни одного сетевого драйвера, а авто- и ручная сборка ведут себя
    одинаково — состояние читается из ``uistate``, а не из формы.
    """
    from .. import uistate
    from ..knowledge import netboot

    st = uistate.load()
    cfg = netboot.NetbootConfig(
        enabled=bool(st.get("netboot_enabled")),
        protocol=str(st.get("netboot_protocol") or "both"),
        https_only=bool(st.get("netboot_https_only")),
        ipv6=bool(st.get("netboot_ipv6", True)),
        uri=str(st.get("netboot_uri") or ""),
        mac=str(st.get("netboot_mac") or ""),
        ip=str(st.get("netboot_ip") or ""),
        mask=str(st.get("netboot_mask") or "255.255.255.0"),
        gateway=str(st.get("netboot_gateway") or ""),
        dns=str(st.get("netboot_dns") or ""),
        cert_pem=str(st.get("netboot_cert") or ""),
        aux=bool(st.get("netboot_aux")),
    )
    return cfg if cfg.enabled else None


def install_qt_translator(lang: str) -> None:
    """Подключает qtbase_<lang>.qm, чтобы кнопки диалогов были на языке UI.

    Файлы переводов лежат в PySide6/translations; в собранном EXE путь
    подсказывает ``sys._MEIPASS``. Если файла нет, диалоги останутся на
    английском, поэтому приложение дополнительно задаёт подписи само.
    """
    global _QT_TRANSLATOR
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return
    if _QT_TRANSLATOR is not None:
        app.removeTranslator(_QT_TRANSLATOR)
        _QT_TRANSLATOR = None
    from PySide6.QtCore import QLibraryInfo

    folders = [Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath))]
    bundled = getattr(sys, "_MEIPASS", None)
    if bundled:
        folders.append(Path(bundled) / "PySide6" / "translations")
    for folder in folders:
        qm = folder / f"qtbase_{lang}.qm"
        if not qm.exists():
            continue
        translator = QTranslator()
        if translator.load(str(qm)):
            app.installTranslator(translator)
            _QT_TRANSLATOR = translator
            return


#: Ссылка на сервер живёт весь запуск — иначе Qt соберёт его как мусор.
_SINGLE_SERVER = None


def _h1(parent, text):
    l = QLabel(text, parent); l.setObjectName("h1"); return l
def _h2(parent, text):
    l = QLabel(text, parent); l.setObjectName("h2"); return l
def _muted(parent, text):
    l = QLabel(text, parent); l.setObjectName("muted"); l.setWordWrap(True)
    l.setMinimumWidth(1)
    return l
def _kv(parent, text):
    l = QLabel(text, parent); l.setObjectName("kv"); l.setWordWrap(True)
    l.setMinimumWidth(1)
    return l
def _val(parent, text):
    l = QLabel(text, parent); l.setObjectName("val"); l.setWordWrap(True)
    l.setMinimumWidth(1)
    return l


def _release_notes_text(text: str, limit: int = 4000) -> str:
    """Превращает markdown релиза в читаемый текст для панели «Обновления».

    В релизе описание хранится разметкой, и в QPlainTextEdit она выглядела
    как мусор: «### Установка», «> ⚠️», обратные кавычки и звёздочки.
    """
    result: list[str] = []
    for raw in (text or "").splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            result.append("")
            continue
        stripped = re.sub(r"^#{1,6}\s*", "", stripped)
        stripped = re.sub(r"^[-*+]\s+", "• ", stripped)
        stripped = re.sub(r"^\d+[.)]\s+", lambda m: f"{m.group(0).strip()} ", stripped)
        stripped = re.sub(r"^>\s*", "", stripped)
        stripped = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", stripped)
        stripped = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", stripped)
        stripped = re.sub(r"\*\*(.+?)\*\*", r"\1", stripped)
        stripped = re.sub(r"__(.+?)__", r"\1", stripped)
        stripped = re.sub(r"`([^`]+)`", r"\1", stripped)
        stripped = re.sub(r"^\s*[—–-]{3,}\s*$", "", stripped)
        result.append(stripped.strip())
    cleaned = "\n".join(result)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned[:limit]


def _has_cyrillic(text: str) -> bool:
    return any("\u0400" <= ch <= "\u04FF" for ch in (text or ""))


def _issue_title(issue) -> str:
    """EN-заголовок проблемы с сохранением имени файла/кекста после двоеточия."""
    title = tr.issue(issue.code, "title", issue.title)
    if title != issue.title and ":" in issue.title:
        tail = issue.title.split(":", 1)[1].strip()
        if tail and not _has_cyrillic(tail):
            title = f"{title}: {tail}"
    return title


def _efi_root_for(folder) -> Path:
    """Корень сборки: выбранная папка, а если выбрана сама папка EFI — её родитель."""
    root = Path(str(folder))
    if root.name.upper() == "EFI":
        root = root.parent
    return root


def _macos_newer(a: str, b: str) -> bool:
    """Версия a новее b? (по имени macOS). Для подсказки о несовместимости."""
    order = ["High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
             "Ventura", "Sonoma", "Sequoia", "Tahoe", "Golden Gate"]

    def idx(x):
        for i, n in enumerate(order):
            if n.lower() in (x or "").lower():
                return i
        return -1
    ia, ib = idx(a), idx(b)
    if ia == -1 or ib == -1:
        return False
    return ia > ib

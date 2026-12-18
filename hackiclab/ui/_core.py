"""Миксин CoreMixin: методы главного окна (core).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .. import uistate
from ..design_tokens import SPACE_L, SPACE_M, SPACE_XS
from ..i18n import tr
from ._common import (
    COLUMN_MAX_WIDTH,
    WINDOW_DESIRED,
    _h1,
    _muted,
    fit_window_size,
    install_qt_translator,
    sidebar_width,
)
from .components import card as _card_frame
from .components import fade_in, show_toast
from .nav_highlight import NavList


class CoreMixin:
    def _detach_running_workers(self) -> None:
        from PySide6.QtCore import QThread

        from ._workers import detach_worker

        for value in list(self.__dict__.values()):
            if isinstance(value, QThread) and value.isRunning():
                detach_worker(value)

    def closeEvent(self, event):
        self._detach_running_workers()
        super().closeEvent(event)

    def _fit_to_screen(self):
        """Подгоняет стартовое окно под экран: важно для ноутбуков и масштаба Windows."""
        screen = QApplication.primaryScreen()
        if screen is None:
            self.resize(*WINDOW_DESIRED)
            return
        avail = screen.availableGeometry()
        w, h = fit_window_size(avail.width(), avail.height())
        self.resize(w, h)
        self.move(avail.x() + max(0, (avail.width() - w) // 2),
                  avail.y() + max(0, (avail.height() - h) // 2))
    def _apply_combo_policy(self):
        """Не даёт длинным пунктам списков растягивать страницу.

        Часть списков (процессор, GPU) создаётся позже, поэтому политику
        нужно применять повторно — при изменении размера окна.
        """
        for combo in self.findChildren(QComboBox):
            if combo.property("shrinkable"):
                continue
            combo.setProperty("shrinkable", True)
            combo.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            combo.setMinimumContentsLength(12)
    def resizeEvent(self, event):
        """Подстраивает ширину меню и поля страниц под ширину окна."""
        super().resizeEvent(event)
        self._adapt_sidebar()
        self._adapt_page_margins()
        self._apply_combo_policy()
    def _adapt_sidebar(self):
        side = getattr(self, "sidebar_frame", None)
        if side is None:
            return
        width = sidebar_width(self.width())
        if side.width() != width:
            side.setFixedWidth(width)
    def _adapt_page_margins(self):
        """Ужимает поля страниц на узких экранах — контенту больше места."""
        width = self.width()
        side = 28 if width >= 1180 else (20 if width >= 980 else 14)
        top = 24 if width >= 1180 else (18 if width >= 980 else 12)
        for page in getattr(self, "_pages", ()):
            layout = page.layout()
            if layout is not None:
                layout.setContentsMargins(side, top, side, top)
        # Внутренние блоки (карточки тем, две колонки) тоже перестраиваются:
        # их собственная ширина зажата минимумом и сама не уменьшится.
        for widget in self.findChildren(QWidget):
            adapt = getattr(widget, "adapt_layout", None)
            if callable(adapt):
                adapt()
    def _build(self):
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setCentralWidget(central)

        # Sidebar
        side = QWidget()
        side.setObjectName("sidebar")
        self.sidebar_frame = side
        side.setFixedWidth(sidebar_width(self.width() or 1180))
        side_layout = QVBoxLayout(side)
        side_layout.setContentsMargins(0, 0, 0, 0)
        logo = QLabel("HackicLab"); logo.setObjectName("logo")
        sub = QLabel(tr.t("app.tagline")); sub.setObjectName("sub"); sub.setWordWrap(True)
        self._tagline_label = sub
        side_layout.addWidget(logo)
        side_layout.addWidget(sub)

        self.nav = NavList()
        self.nav.setObjectName("navList")
        self.nav.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav.currentRowChanged.connect(self._on_nav)
        # Клик по уже текущему пункту не меняет строку и не даёт
        # currentRowChanged — а перейти на его страницу всё равно нужно.
        self.nav.itemClicked.connect(self._on_nav_item_clicked)
        self._nav_rows: list[int] = []
        self._page_rows: dict[int, int] = {}
        self._nav_keys: list[str] = []
        self._nav_icons: list[str] = []
        self._rebuild_nav()
        side_layout.addWidget(self.nav, 1)
        side_layout.addStretch()

        # Нижний угол: быстрые кнопки «Настройки» и «О программе».
        # Язык переключается на странице настроек, поэтому отдельный
        # список языков здесь больше не нужен.
        corner = QHBoxLayout()
        corner.setContentsMargins(10, 0, 10, 0)
        corner.setSpacing(4)
        self.btn_settings = QPushButton(tr.t("nav.settings"))
        self.btn_about = QPushButton(tr.t("nav.about"))
        for btn in (self.btn_settings, self.btn_about):
            btn.setObjectName("cornerBtn")
            btn.setCheckable(True)
            btn.setAutoExclusive(False)
        self.btn_settings.setToolTip(tr.t("nav.settings"))
        self.btn_about.setToolTip(tr.t("nav.about"))
        self.btn_settings.clicked.connect(lambda: self._go_page(self.page_settings))
        self.btn_about.clicked.connect(lambda: self._go_page(self.page_about))
        corner.addWidget(self.btn_settings, 1)
        corner.addWidget(self.btn_about, 1)
        side_layout.addLayout(corner)
        side_layout.addSpacing(12)

        root.addWidget(side)

        # Stack
        self.stack = QStackedWidget()
        self._create_pages()
        root.addWidget(self.stack, 1)
    def _create_pages(self):
        """Создаёт страницы заново — используется при старте и смене языка."""
        self.page_auto = self._build_wizard()
        self.page_build = self._build_build()
        self.page_validate = self._build_validate()
        self.page_ports = self._build_ports()
        self.page_usb = self._build_usb()
        self.page_installers = self._build_installers()
        self.page_sources = self._build_sources()
        self.page_donate = self._build_donate()
        self.page_admin = self._build_admin()
        self.page_settings = self._build_settings()
        self.page_about = self._build_about()
        for page in (self.page_auto, self.page_build,
                     self.page_validate, self.page_ports, self.page_usb,
                     self.page_installers, self.page_sources, self.page_donate,
                     self.page_admin, self.page_settings, self.page_about):
            page.setObjectName("pageRoot")
            self.stack.addWidget(self._scroll_page(page))
        self._pages = (self.page_auto, self.page_build, self.page_validate,
                       self.page_ports, self.page_usb, self.page_installers,
                       self.page_sources, self.page_donate, self.page_admin,
                       self.page_settings, self.page_about)
        # Длинные значения в списках не должны задавать минимальную ширину:
        # иначе на 1366×768 появляется горизонтальная прокрутка.
        self._apply_combo_policy()
        self._adapt_page_margins()
        self._go_page(0)
    def _card(self, parent):
        """Карточка из общего набора компонентов (см. ``ui/components.py``)."""
        return _card_frame(parent)

    def _toast(self, text: str, msec: int = 2600):
        """Короткое подтверждение поверх окна вместо строки статуса."""
        return show_toast(self, text, msec)
    def _page_header(self, page, layout, title_key: str, subtitle_key: str | None = None):
        """Заголовок страницы: крупный заголовок и, если нужен, короткое пояснение."""
        head = QVBoxLayout()
        head.setSpacing(SPACE_XS)
        head.addWidget(_h1(page, tr.t(title_key)))
        if subtitle_key:
            sub = _muted(page, tr.t(subtitle_key))
            sub.setWordWrap(True)
            head.addWidget(sub)
        layout.addLayout(head)
    def _stat_tiles(self, page, layout, items):
        """Ряд плиток-метрик: крупное значение и короткая подпись."""
        row = QHBoxLayout()
        row.setSpacing(SPACE_M)
        for value, caption in items:
            tile = self._card(page)
            tv = QVBoxLayout(tile)
            tv.setContentsMargins(SPACE_L, SPACE_M, SPACE_L, SPACE_M)
            tv.setSpacing(SPACE_XS)
            big = QLabel(str(value), tile)
            big.setObjectName("tileValue")
            cap = QLabel(caption, tile)
            cap.setObjectName("muted")
            cap.setWordWrap(True)
            tv.addWidget(big)
            tv.addWidget(cap)
            row.addWidget(tile, 1)
        layout.addLayout(row)
    def _metric_tile(self, page, row, caption: str) -> QLabel:
        """Плитка с крупным значением, которое можно обновлять после проверки."""
        tile = self._card(page)
        tv = QVBoxLayout(tile)
        tv.setContentsMargins(16, 14, 16, 14)
        tv.setSpacing(2)
        value = QLabel("—", tile)
        value.setObjectName("tileValue")
        cap = QLabel(caption, tile)
        cap.setObjectName("muted")
        cap.setWordWrap(True)
        tv.addWidget(value)
        tv.addWidget(cap)
        row.addWidget(tile, 1)
        return value
    def _scroll_page(self, page: QWidget) -> QScrollArea:
        """Прокрутка и центральная колонка: поля слева и справа одинаковые.

        Как в «Параметрах» Windows: на широком мониторе контент не растягивается
        на всю ширину, а стоит колонкой ``COLUMN_MAX_WIDTH`` по центру.
        """
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        area.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        area.viewport().setAutoFillBackground(False)
        page.setMaximumWidth(COLUMN_MAX_WIDTH)
        # Нижний предел, ниже которого страница не сжимается. Без него
        # минимальная ширина самой широкой строки (например, списков ручной
        # сборки) задавала минимум всей странице и включала горизонтальную
        # прокрутку уже на 1366×768.
        page.setMinimumWidth(560)
        # Высота страницы — по содержимому: иначе последний блок (например,
        # «Анализ ваших файлов EFI») уезжает за пределы области прокрутки.
        page.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        shell = QWidget()
        shell.setObjectName("pageShell")
        shell.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        row = QHBoxLayout(shell)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addStretch(1)
        row.addWidget(page, 1000)
        row.addStretch(1)
        area.setWidget(shell)
        return area
    def _sync_custom_colors(self):
        """Перекрашивает виджеты, которые рисуют цвета сами, а не через QSS."""
        from PySide6.QtGui import QColor, QPalette

        from ..themes import effective_accent, palette, with_accent
        from .apple_progress import AppleProgressBar

        theme = getattr(self, "_theme", "system")
        p = palette(theme)
        eff = effective_accent(theme, getattr(self, "_accent", ""))
        if p.name != "hc" and eff:
            p = with_accent(theme, eff)
        for bar in self.findChildren(AppleProgressBar):
            bar.apply_theme(theme, getattr(self, "_accent", ""))
        from .theme_cards import ThemeCards
        from .usb_picker import UsbPortPicker

        for cards in self.findChildren(ThemeCards):
            cards.set_theme(theme)
        for picker in self.findChildren(UsbPortPicker):
            picker.set_theme(theme)
        link = QColor(p.accent)
        for label in self.findChildren(QLabel):
            if not label.openExternalLinks():
                continue
            pal = label.palette()
            pal.setColor(QPalette.ColorRole.Link, link)
            label.setPalette(pal)
        history = getattr(self, "history_list", None)
        if history is not None:
            refresh = getattr(self, "_history_refresh", None)
            if callable(refresh):
                try:
                    refresh()
                except Exception:
                    pass

    def _rebuild_nav(self, current: int | None = None):
        """Меню с группами и подписью у каждого пункта.

        Порядок пунктов совпадает с порядком страниц в стеке, но в списке
        между группами стоят разделители, поэтому номер строки и номер
        страницы различаются — пересчёт идёт через ``_page_rows``.
        """
        if current is None:
            current = self.stack.currentIndex() if hasattr(self, "stack") else 0
        self.nav.blockSignals(True)
        self.nav.clear()
        self._nav_rows = []
        self._page_rows = {}
        self._nav_keys = []
        self._nav_icons = []
        page = 0
        first_group = True
        for _group_key, items in self.NAV_GROUPS:
            if not first_group:
                # разделитель между группами: без текста, чтобы скринридер
                # не читал служебные слова вроде «Начало» и «Сборка»
                spacer = QListWidgetItem()
                spacer.setFlags(Qt.ItemFlag.NoItemFlags)
                spacer.setSizeHint(QSize(0, 12))
                self.nav.addItem(spacer)
                self._nav_rows.append(-1)
            first_group = False
            for title_key, icon, _sub_key in items:
                label = tr.t(title_key)
                item = QListWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, title_key)
                item.setData(Qt.ItemDataRole.AccessibleTextRole, label)
                item.setSizeHint(QSize(0, 40))
                self.nav.addItem(item)
                widget = QWidget()
                widget.setAttribute(
                    Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
                widget.setAccessibleName(label)
                lay = QHBoxLayout(widget)
                lay.setContentsMargins(12, 0, 10, 0)
                lay.setSpacing(10)
                title = QLabel(f"{icon}  {label}", widget)
                title.setObjectName("navTitle")
                title.setAccessibleName(label)
                lay.addWidget(title)
                lay.addStretch(1)
                self.nav.setItemWidget(item, widget)
                self._nav_keys.append(title_key)
                self._nav_icons.append(icon)
                self._nav_rows.append(page)
                self._page_rows[page] = self.nav.count() - 1
                page += 1
        self.nav.blockSignals(False)
        self._select_nav(current)
    def _select_nav(self, page: int) -> None:
        """Выделяет пункт меню, соответствующий странице, без перехода по сигналу."""
        row = self._page_rows.get(page)
        self.nav.blockSignals(True)
        self.nav.setCurrentRow(row if row is not None else self._corner_nav_row())
        self.nav.blockSignals(False)
        self._set_nav_corner(row is None)
        self._sync_corner_buttons()
    def _nav_titles(self) -> list[str]:
        """Подписи пунктов меню без групп — для самопроверки локализации."""
        return [tr.t(key) for key in getattr(self, "_nav_keys", [])]
    def _page_index(self, page) -> int:
        """Номер страницы в стеке по самому виджету.

        В стеке лежат обёртки QScrollArea, поэтому stack.indexOf(page) не
        находит исходный виджет — сравниваем содержимое обёрток.
        """
        widget = page
        while widget is not None:
            idx = self.stack.indexOf(widget)
            if idx >= 0:
                return idx
            widget = widget.parentWidget()
        return -1
    def _go_page(self, index):
        """Переходит на страницу по номеру или по самому виджету страницы.

        Номер страницы зависит от состава меню, поэтому вызовы по виджету
        надёжнее: порядок вкладок уже менялся.
        """
        if not isinstance(index, int):
            index = self._page_index(index)
        if index < 0:
            return
        row = getattr(self, "_page_rows", {}).get(index)
        if row is None:
            # «Настройки» и «О программе» живут кнопками в нижнем углу, а не
            # в списке меню. CurrentRow при этом оставляем валидным: если его
            # сбросить в -1, то при передаче фокуса списку (например, когда
            # кнопка проверки обновлений становится неактивной) Qt сам
            # выбирает первый пункт — и приложение уезжает на другую страницу.
            self.nav.blockSignals(True)
            self.nav.setCurrentRow(self._corner_nav_row())
            self.nav.blockSignals(False)
            self._set_nav_corner(True)
            self.stack.setCurrentIndex(index)
            self._sync_corner_buttons()
            self._fade_current_page()
            return
        self._set_nav_corner(False)
        self.nav.setCurrentRow(row)
        # Пункт мог быть уже текущим (например, после страницы из угла),
        # тогда currentRowChanged не сработает — открываем страницу сами.
        page = getattr(self, "_nav_rows", [])[row] if row < len(getattr(self, "_nav_rows", [])) else -1
        stack = getattr(self, "stack", None)
        if stack is not None and 0 <= page < stack.count() and stack.currentIndex() != page:
            stack.setCurrentIndex(page)
            self._sync_corner_buttons()
            self._fade_current_page()
    def _fade_current_page(self) -> None:
        """Мягко проявляет открытую страницу; в тестах и offscreen — без анимации."""
        stack = getattr(self, "stack", None)
        if stack is None:
            return
        page = stack.currentWidget()
        if page is not None:
            fade_in(page)
        # Страница может обновлять данные при показе (например, диагностика
        # собирает отчёт из текущего профиля железа).
        hook = getattr(self, "_on_page_shown", None)
        if callable(hook):
            try:
                hook(stack.currentIndex())
            except Exception:
                pass

    def _corner_nav_row(self) -> int:
        """Строка меню, которая остаётся «текущей» на страницах угла."""
        rows = getattr(self, "_nav_rows", [])
        last = getattr(self, "_last_nav_row", 0)
        if 0 <= last < len(rows) and rows[last] >= 0:
            return last
        for i, page in enumerate(rows):
            if page >= 0:
                return i
        return 0
    def _set_nav_corner(self, active: bool) -> None:
        """Скрывает подсветку пункта меню, пока открыта страница из угла."""
        nav = getattr(self, "nav", None)
        if nav is None:
            return
        if bool(nav.property("corner")) == active:
            return
        nav.setProperty("corner", active)
        nav.style().unpolish(nav)
        nav.style().polish(nav)
        nav.update()
    def _retranslate_corner(self) -> None:
        """Переводит кнопки нижнего угла на текущий язык.

        Они создаются один раз в ``_build`` и не входят в набор страниц,
        поэтому при смене языка их подписи оставались на прежнем языке.
        """
        for btn, key in ((getattr(self, "btn_settings", None), "nav.settings"),
                         (getattr(self, "btn_about", None), "nav.about")):
            if btn is None:
                continue
            text = tr.t(key)
            btn.setText(text)
            btn.setToolTip(text)
    def _sync_corner_buttons(self):
        """Подсвечивает кнопку угла, если открыта её страница."""
        stack = getattr(self, "stack", None)
        for btn, page in (
            (getattr(self, "btn_settings", None), getattr(self, "page_settings", None)),
            (getattr(self, "btn_about", None), getattr(self, "page_about", None)),
        ):
            if btn is None or page is None or stack is None:
                continue
            btn.blockSignals(True)
            btn.setChecked(self._page_index(page) == stack.currentIndex())
            btn.blockSignals(False)
    def _on_nav_item_clicked(self, item) -> None:
        """Клик по пункту меню, в том числе по уже выделенному."""
        row = self.nav.row(item)
        rows = getattr(self, "_nav_rows", [])
        if 0 <= row < len(rows) and rows[row] >= 0:
            self._go_page(rows[row])
    def _on_nav(self, row):
        stack = getattr(self, "stack", None)
        if stack is None:
            return
        rows = getattr(self, "_nav_rows", [])
        if row < 0 or row >= len(rows):
            return
        page = rows[row]
        if 0 <= page < stack.count():
            self._last_nav_row = row
            self._set_nav_corner(False)
            stack.setCurrentIndex(page)
            self._sync_corner_buttons()
    def _on_lang(self):
        sender = self.sender()
        code = ""
        if isinstance(sender, QComboBox):
            code = sender.currentData() or ""
        if not code:
            code = tr.current
        if code == tr.current:
            return
        if self._workers_running():
            self._sync_lang_combos()
            QMessageBox.information(self, "HackicLab", tr.t("app.lang_busy"))
            return
        tr.set_lang(code)
        uistate.save(language=code)
        install_qt_translator(code)
        # пересобираем страницы после выхода из обработчика сигнала
        QTimer.singleShot(0, self._rebuild_pages)
    def _workers_running(self) -> bool:
        for name in self._WORKER_ATTRS:
            w = getattr(self, name, None)
            try:
                if w is not None and w.isRunning():
                    return True
            except Exception:
                continue
        return False
    def _sync_lang_combos(self):
        # Язык выбирается на странице настроек; нижнего списка больше нет.
        for combo in (getattr(self, "settings_lang", None),):
            if combo is None:
                continue
            i = combo.findData(tr.current)
            if i >= 0:
                combo.blockSignals(True)
                combo.setCurrentIndex(i)
                combo.blockSignals(False)
    def _rebuild_pages(self):
        """Пересоздаёт все страницы на текущем языке, сохраняя состояние."""
        if not hasattr(self, "stack"):
            return
        idx = self.stack.currentIndex()
        st = {
            "profile": getattr(self, "profile", None),
            "build_dest": getattr(self, "build_dest", None).text()
                          if hasattr(self, "build_dest") else "",
            "usb_source": getattr(self, "usb_source", None).text()
                          if hasattr(self, "usb_source") else "",
            "usb_mode": getattr(self, "usb_mode", None).currentIndex()
                        if hasattr(self, "usb_mode") else 0,
            "usb_rec": getattr(self, "usb_recovery_chk", None).isChecked()
                        if hasattr(self, "usb_recovery_chk") else True,
            "usb_ver": getattr(self, "usb_recovery_ver", None).currentData()
                        if hasattr(self, "usb_recovery_ver") else "",
            "build_log": getattr(self, "build_log", None).toPlainText()
                          if hasattr(self, "build_log") else "",
            "rationale": getattr(self, "build_rationale", None).toPlainText()
                          if hasattr(self, "build_rationale") else "",
            "last_build_dir": getattr(self, "last_build_dir", None),
            "val_config_path": getattr(self, "val_config_path", None),
            "opt_usb": getattr(self, "opt_usb", None).isChecked()
                        if hasattr(self, "opt_usb") else True,
            "opt_gui": getattr(self, "opt_gui", None).isChecked()
                        if hasattr(self, "opt_gui") else True,
            "macos": getattr(self, "macos_combo", None).currentData()
                      if hasattr(self, "macos_combo") else "",
            "smbios_model": (str(getattr(self, "manual_smbios", None).currentData() or "")
                             if hasattr(self, "manual_smbios") else ""),
            # Автоматическая сборка: без этого смена языка теряла журнал
            # и кнопку «Открыть папку».
            "wiz_log": getattr(self, "wiz_log", None).toPlainText()
                        if hasattr(self, "wiz_log") else "",
            "wiz_tone": (str(getattr(self, "wiz_result", None).property("tone") or "")
                         if hasattr(self, "wiz_result") else ""),
            "wiz_target": getattr(self, "_wiz_last_target", None),
        }
        while self.stack.count():
            w = self.stack.widget(0)
            if w is None:
                break
            self.stack.removeWidget(w)
            w.deleteLater()
        self._create_pages()
        self._rebuild_nav(idx)
        self._tagline_label.setText(tr.t("app.tagline"))
        self._retranslate_corner()

        self.last_build_dir = st["last_build_dir"]
        if st["val_config_path"] and hasattr(self, "val_config_path"):
            self.val_config_path = st["val_config_path"]
        if hasattr(self, "build_dest"):
            self.build_dest.setText(st["build_dest"])
        if hasattr(self, "usb_source"):
            self.usb_source.setText(st["usb_source"])
        if hasattr(self, "usb_mode"):
            self.usb_mode.setCurrentIndex(st["usb_mode"])
        if hasattr(self, "usb_recovery_chk"):
            self.usb_recovery_chk.setChecked(st["usb_rec"])
        if st["usb_ver"] and hasattr(self, "usb_recovery_ver"):
            i = self.usb_recovery_ver.findData(st["usb_ver"])
            if i >= 0:
                self.usb_recovery_ver.setCurrentIndex(i)
        if hasattr(self, "opt_usb"):
            self.opt_usb.setChecked(st["opt_usb"])
        if hasattr(self, "opt_gui"):
            self.opt_gui.setChecked(bool(st.get("opt_gui")))
        if st["macos"] and hasattr(self, "macos_combo"):
            i = self.macos_combo.findData(st["macos"])
            if i >= 0:
                self.macos_combo.setCurrentIndex(i)
        saved_smbios = str(st.get("smbios_model") or "")
        if saved_smbios and hasattr(self, "manual_smbios"):
            i = self.manual_smbios.findData(saved_smbios)
            if i >= 0:
                self.manual_smbios.setCurrentIndex(i)
        if hasattr(self, "build_log"):
            self.build_log.setPlainText(st["build_log"])
        if hasattr(self, "build_rationale"):
            self.build_rationale.setPlainText(st["rationale"])
            if st["rationale"].strip():
                self._rationale_text = st["rationale"]
        if hasattr(self, "rationale_save_btn"):
            self.rationale_save_btn.setEnabled(
                bool(st["rationale"].strip()) or bool(getattr(self, "profile", None)))
        # Статус проверки перерисовывается по сохранённому ключу: иначе после
        # смены языка на странице валидации остаётся прежний русский текст.
        val_status = getattr(self, "_val_status_apply", None)
        if callable(val_status):
            try:
                val_status()
            except Exception:
                pass
        if st["last_build_dir"]:
            try:
                self.val_last_label.setText(str(st["last_build_dir"]))
            except Exception:
                pass
        if st["profile"]:
            self.profile = st["profile"]
            self._scan_done(st["profile"])
        if st["val_config_path"]:
            try:
                self.val_path_label.setText(str(st["val_config_path"]))
                self.val_path_label.setVisible(True)
                self._load_quick()
            except Exception:
                pass
        macos_change = getattr(self, "_on_macos_change", None)
        if callable(macos_change):
            try:
                macos_change()
            except Exception:
                pass

        if st["wiz_log"] and hasattr(self, "wiz_log"):
            self.wiz_log.setPlainText(st["wiz_log"])
            if hasattr(self, "_wiz_toggle_log"):
                self._wiz_toggle_log(True)
        # Итог сборки восстанавливаем по тону, а не по тексту: текст должен
        # быть на новом языке, а не тем, что был до переключения.
        tone = str(st.get("wiz_tone") or "")
        if tone in ("ok", "err"):
            self.wiz_result.setText(
                tr.t("wizard.build.ok") if tone == "ok" else tr.t("wizard.build.fail"))
            self.wiz_result.setVisible(True)
            self.wiz_result.setProperty("tone", tone)
            self.wiz_result.style().unpolish(self.wiz_result)
            self.wiz_result.style().polish(self.wiz_result)
        self._wiz_last_target = st["wiz_target"]
        self.wiz_open_btn.setVisible(bool(st["wiz_target"]))

        self.stack.setCurrentIndex(max(0, min(idx, self.stack.count() - 1)))
        self._select_nav(self.stack.currentIndex())
        self._sync_lang_combos()
        self._sync_theme_tiles()
        self._sync_custom_colors()
        self.statusBar().showMessage(tr.t("app.lang_changed"), 2500)

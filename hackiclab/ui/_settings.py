"""Миксин SettingsMixin: методы главного окна (settings).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, QUrl
from PySide6.QtGui import (
    QColor,
    QDesktopServices,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .. import BUILD, __version__, uistate
from ..i18n import LANGS, tr
from ..themes import BASE_THEMES, BUILTIN_THEMES, accent_text_on
from ._common import FlowRow, _h2, _muted, _release_notes_text, _val
from ._workers import UpdateCheckWorker, UpdateDownloadWorker
from .theme_tiles import MonitorButton


def _check_icon(mark: str) -> QIcon:
    """Галочка для выбранного образца акцента: рисуется линиями, не глифом."""
    pix = QPixmap(32, 32)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(mark), 2.6)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    path = QPainterPath()
    path.moveTo(9, 16)
    path.lineTo(14, 21.5)
    path.lineTo(23, 10.5)
    painter.drawPath(path)
    painter.end()
    return QIcon(pix)


def _asset_path(*parts: str) -> Path:
    """Путь к ассету пакета — работает из исходников и из onefile-EXE."""
    bundled = getattr(sys, "_MEIPASS", None)
    if bundled:
        base = Path(bundled) / "hackiclab" / "assets"
    else:
        base = Path(__file__).resolve().parents[2] / "hackiclab" / "assets"
    return base / Path(*parts)


class SettingsMixin:
    _COMMUNITY_VK_URL = "https://vk.ru/hackiclab"
    _COMMUNITY_TG_URL = "https://t.me/+1i2afjeSEoxMTEy"
    _COMMUNITY_BOT_URL = "https://t.me/hackiclab_bot"

    def _open_external(self, url: str) -> None:
        QDesktopServices.openUrl(QUrl(url))

    def _social_button(self, parent, icon: str, label_key: str,
                       tip_key: str, url: str) -> QPushButton:
        """Кнопка-ссылка на сообщество с узнаваемой иконкой VK/Telegram."""
        btn = QPushButton(tr.t(label_key), parent)
        btn.setObjectName("socialButton")
        icon_path = _asset_path("brands", icon)
        if icon_path.is_file():
            btn.setIcon(QIcon(str(icon_path)))
        btn.setIconSize(QSize(24, 24))
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setToolTip(tr.t(tip_key))
        btn.setAccessibleName(tr.t(label_key))
        btn.setAccessibleDescription(tr.t(tip_key))
        btn.setMinimumHeight(44)
        btn.setMinimumWidth(210)
        btn.clicked.connect(
            lambda _checked=False, target=url: self._open_external(target))
        return btn

    def _build_settings(self):
        root = QWidget()
        outer = QVBoxLayout(root); outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        page = inner
        v = QVBoxLayout(page); v.setContentsMargins(28, 24, 28, 24)
        self._page_header(page, v, "settings.title", "settings.subtitle")

        # Язык
        gb_lang = QGroupBox(tr.t("settings.language"))
        lg = QHBoxLayout(gb_lang)
        self.settings_lang = QComboBox()
        for l in LANGS:
            self.settings_lang.addItem(l.native, l.code)
        idx = next((i for i in range(self.settings_lang.count()) if self.settings_lang.itemData(i) == tr.current), 0)
        self.settings_lang.setCurrentIndex(idx)
        self.settings_lang.currentIndexChanged.connect(self._on_lang)
        lg.addWidget(self.settings_lang, 1)
        v.addWidget(gb_lang)

        # Тема оформления — плитки-мониторы
        gb_theme = QGroupBox(tr.t("settings.theme"))
        tv = QVBoxLayout(gb_theme)
        theme_desc = _muted(page, tr.t("settings.theme_descr")); theme_desc.setWordWrap(True)
        tv.addWidget(theme_desc)

        self._theme_group = QButtonGroup(self)
        self._theme_group.setExclusive(True)
        self._theme_tiles: dict[str, MonitorButton] = {}
        base_labels = {
            "system": "settings.theme_system",
            "light": "settings.theme_light",
            "dark": "settings.theme_dark",
        }
        base_row = QHBoxLayout(); base_row.setSpacing(10)
        for key in BASE_THEMES:
            btn = MonitorButton(key, tr.t(base_labels[key]), gb_theme)
            self._theme_group.addButton(btn)
            self._theme_tiles[key] = btn
            base_row.addWidget(btn)
        base_row.addStretch()
        tv.addLayout(base_row)

        tv.addWidget(_h2(page, tr.t("settings.theme_builtin")))
        preset_labels = {
            "aqua": "settings.theme_aqua",
            "graphite": "settings.theme_graphite",
            "sonoma": "settings.theme_sonoma",
            "bigsur": "settings.theme_bigsur",
            "midnight": "settings.theme_midnight",
            "spacegray": "settings.theme_spacegray",
            "sequoia": "settings.theme_sequoia",
            "monterey": "settings.theme_monterey",
        }
        preset_row = QGridLayout()
        preset_row.setSpacing(10)
        # Плитки встроенных тем переносятся по 4 в строку: расширяемый список
        # macOS-тем не должен уезжать за правый край окна.
        for index, key in enumerate(BUILTIN_THEMES):
            btn = MonitorButton(key, tr.t(preset_labels[key]), gb_theme)
            self._theme_group.addButton(btn)
            self._theme_tiles[key] = btn
            preset_row.addWidget(btn, index // 4, index % 4)
        preset_row.setColumnStretch(4, 1)
        tv.addLayout(preset_row)
        self._theme_group.buttonClicked.connect(self._on_theme_tile)

        # Акцентный цвет: отдельная настройка поверх любой темы.
        accent_row = QHBoxLayout()
        accent_row.setSpacing(8)
        accent_row.addWidget(_h2(page, tr.t("settings.accent")))
        self._accent_group = QButtonGroup(self)
        self._accent_group.setExclusive(True)
        self._accent_buttons: dict[str, QPushButton] = {}
        for _key, color, label_key in (
            ("", "", "settings.accent_theme"),
            ("#8b5cf6", "#8b5cf6", ""),
            ("#3b82f6", "#3b82f6", ""),
            ("#06b6d4", "#06b6d4", ""),
            ("#10b981", "#10b981", ""),
            ("#f59e0b", "#f59e0b", ""),
            ("#ef4444", "#ef4444", ""),
            ("#ec4899", "#ec4899", ""),
        ):
            swatch = QPushButton(tr.t(label_key) if label_key else "")
            swatch.setObjectName("accentSwatch")
            swatch.setCheckable(True)
            swatch.setFixedSize(96 if label_key else 28, 28)
            swatch.setProperty("accent", color)
            if color:
                # Толщину и скругление задаём здесь, цвет рамки — в
                # _sync_accent_buttons: псевдосостояние :checked в QSS
                # перекрывалось общим стилем кнопок и не рисовалось.
                swatch.setStyleSheet(
                    f"QPushButton#accentSwatch {{ background: {color};"
                    f" border: 2px solid transparent; border-radius: 14px; }}")
            swatch.setToolTip(color or tr.t("settings.accent_theme"))
            swatch.clicked.connect(
                lambda _=False, value=color: self._set_accent(value))
            self._accent_group.addButton(swatch)
            self._accent_buttons[color] = swatch
            accent_row.addWidget(swatch)
        accent_row.addStretch()
        tv.addLayout(accent_row)
        accent_hint = _muted(page, tr.t("settings.accent_hint"))
        accent_hint.setWordWrap(True)
        tv.addWidget(accent_hint)
        v.addWidget(gb_theme)
        self._sync_theme_tiles()
        self._sync_accent_buttons()

        # Всё бесплатно: вместо фейковой активации — честное объяснение модели.
        gb_free = QGroupBox(tr.t("settings.free_title"))
        fv = QVBoxLayout(gb_free)
        free_text = _muted(page, tr.t("settings.free_text"))
        free_text.setWordWrap(True)
        fv.addWidget(free_text)
        free_plan = _muted(page, tr.t("settings.free_plan"))
        free_plan.setWordWrap(True)
        fv.addWidget(free_plan)
        v.addWidget(gb_free)

        # Обновления
        gb_upd = QGroupBox(tr.t("settings.updates"))
        uv = QVBoxLayout(gb_upd)
        self.upd_version = _val(page, f"{tr.t('settings.updates_version')}: {__version__}")
        uv.addWidget(self.upd_version)
        self.upd_auto = QCheckBox(tr.t("settings.updates_auto"))
        self.upd_auto.setChecked(bool(uistate.get("check_updates", True)))
        self.upd_auto.toggled.connect(
            lambda on: uistate.save(check_updates=bool(on)))
        uv.addWidget(self.upd_auto)

        upd_row = QHBoxLayout()
        self.upd_check_btn = QPushButton(tr.t("settings.updates_check"))
        self.upd_check_btn.clicked.connect(self._check_updates)
        upd_row.addWidget(self.upd_check_btn)
        self.upd_status = _muted(page, tr.t("settings.updates_idle"))
        self.upd_status.setWordWrap(True)
        upd_row.addWidget(self.upd_status, 1)
        uv.addLayout(upd_row)

        self.upd_notes = QPlainTextEdit()
        self.upd_notes.setReadOnly(True)
        self.upd_notes.setMaximumHeight(150)
        self.upd_notes.setVisible(False)
        uv.addWidget(self.upd_notes)

        self.upd_actions = QWidget(page)
        av = QHBoxLayout(self.upd_actions); av.setContentsMargins(0, 0, 0, 0)
        self.upd_now_btn = QPushButton(tr.t("settings.updates_now"))
        self.upd_now_btn.clicked.connect(self._install_update)
        self.upd_later_btn = QPushButton(tr.t("settings.updates_later"))
        self.upd_later_btn.setObjectName("ghost")
        self.upd_later_btn.clicked.connect(self._postpone_update)
        av.addWidget(self.upd_now_btn)
        av.addWidget(self.upd_later_btn)
        av.addStretch()
        self.upd_actions.setVisible(False)
        uv.addWidget(self.upd_actions)

        # Запасной путь: при лимите GitHub открыть страницу релиза вручную
        self.upd_fallback = QWidget(page)
        fb = QHBoxLayout(self.upd_fallback); fb.setContentsMargins(0, 0, 0, 0)
        self.upd_page_btn = QPushButton(tr.t("settings.updates_open_page"))
        self.upd_page_btn.setObjectName("ghost")
        self.upd_page_btn.clicked.connect(self._open_release_page)
        fb.addWidget(self.upd_page_btn)
        fb.addStretch()
        self.upd_fallback.setVisible(False)
        uv.addWidget(self.upd_fallback)

        self.upd_warning = _muted(page, tr.t("settings.updates_warning"))
        self.upd_warning.setWordWrap(True)
        self.upd_warning.setVisible(False)
        uv.addWidget(self.upd_warning)
        v.addWidget(gb_upd)
        self._pending_update = None

        # Сообщество и связь: VK и Telegram рядом с обновлениями и диагностикой.
        gb_comm = QGroupBox(tr.t("settings.community"))
        cv = QVBoxLayout(gb_comm)
        comm_desc = _muted(page, tr.t("settings.community_desc"))
        comm_desc.setWordWrap(True)
        cv.addWidget(comm_desc)
        comm_row = FlowRow(gb_comm, spacing=8)
        self.settings_vk_btn = self._social_button(
            gb_comm, "vk.png", "settings.community_vk",
            "settings.community_vk_tip", self._COMMUNITY_VK_URL)
        self.settings_tg_btn = self._social_button(
            gb_comm, "telegram.png", "settings.community_tg",
            "settings.community_tg_tip", self._COMMUNITY_TG_URL)
        comm_row.addWidget(self.settings_vk_btn)
        comm_row.addWidget(self.settings_tg_btn)
        cv.addWidget(comm_row)
        v.addWidget(gb_comm)

        # Диагностика: отчёт для поддержки, только локально (см. telemetry).
        self._build_diagnostics_section(page, v)

        v.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll)
        return root
    def _check_updates(self, silent: bool = False):
        """Запускает проверку релиза на GitHub в фоновом потоке."""
        if getattr(self, "_upd_worker", None) and self._upd_worker.isRunning():
            return
        if not hasattr(self, "upd_check_btn"):
            return
        self.upd_check_btn.setEnabled(False)
        self.upd_status.setText(tr.t("settings.updates_checking"))
        self.upd_warning.setVisible(False)
        self._upd_silent = bool(silent)
        worker = UpdateCheckWorker()
        self._upd_worker = worker
        worker.found.connect(self._updates_found)
        worker.up_to_date.connect(self._updates_up_to_date)
        worker.failed.connect(self._updates_failed)
        worker.finished.connect(lambda: self.upd_check_btn.setEnabled(True))
        worker.start()
    def _auto_check_updates(self):
        if os.environ.get("HACKICLAB_NO_UPDATES"):
            return
        if bool(uistate.get("check_updates", True)):
            self._check_updates(silent=True)
    def _updates_found(self, info):
        self._pending_update = info
        uistate.save(postponed_update="")
        key = ("settings.updates_rebuild" if getattr(info, "is_rebuild", False)
               else "settings.updates_available")
        text = tr.t(key).format(version=info.version)
        self.upd_status.setText(text)
        notes = _release_notes_text(info.notes)
        self.upd_notes.setPlainText(notes)
        self.upd_notes.setVisible(bool(notes))
        self.upd_now_btn.setText(
            tr.t("settings.updates_now") if info.has_asset
            else tr.t("settings.updates_open_page"))
        self.upd_actions.setVisible(True)
        self.statusBar().showMessage(text, 8000)
        # Пересборку той же версии не предлагаем модальным окном при старте:
        # пользователь только что мог собрать её сам. В «Настройках» она видна.
        if (getattr(self, "_upd_silent", False) and info.has_asset
                and not getattr(info, "is_rebuild", False)):
            # предложение при старте: обновиться сейчас или отложить с напоминанием
            if self._confirm(
                tr.t("settings.updates"),
                f"{text}\n\n{tr.t('settings.updates_warning')}",
                tr.t("settings.updates_now"), tr.t("settings.updates_later"),
            ):
                self._install_update()
            else:
                self._postpone_update()
        self._upd_silent = False
    def _updates_up_to_date(self):
        self._pending_update = None
        self.upd_status.setText(tr.t("settings.updates_latest"))
        self.upd_notes.setVisible(False)
        self.upd_actions.setVisible(False)
        self.upd_fallback.setVisible(False)
    def _updates_failed(self, err: str):
        """Понятное сообщение вместо HTTP-кода: лимит GitHub — не поломка."""
        self._pending_update = None
        message = str(err).strip() or tr.t("settings.updates_hint")
        self.upd_status.setText(tr.t("settings.updates_failed").format(error=message))
        self.upd_actions.setVisible(False)
        self.upd_notes.setVisible(False)
        self.upd_fallback.setVisible(True)
    def _open_release_page(self):
        from .. import updater

        url = getattr(self, "_release_page_url", "") or updater.RELEASES_PAGE
        updater.open_release_page(url)
        self.upd_status.setText(tr.t("settings.updates_browser"))
    def _install_update(self):
        """Скачивает обновление под текущий режим (Setup.exe или ZIP)."""
        from .. import updater
        info = getattr(self, "_pending_update", None)
        if info is None:
            return
        if not (info.has_asset and updater.can_self_update()):
            updater.open_release_page(info.page_url)
            self.upd_status.setText(tr.t("settings.updates_browser"))
            return
        if getattr(self, "_upd_dl", None) and self._upd_dl.isRunning():
            return
        self.upd_now_btn.setEnabled(False)
        self.upd_status.setText(tr.t("settings.updates_downloading"))
        worker = UpdateDownloadWorker(info)
        self._upd_dl = worker
        worker.done.connect(self._update_downloaded)
        worker.failed.connect(self._update_download_failed)
        worker.start()
    def _update_downloaded(self, path):
        from .. import updater
        self.upd_now_btn.setEnabled(True)
        info = getattr(self, "_pending_update", None)
        version = info.version if info else ""
        if not updater.start_update(Path(path), version):
            self.upd_status.setText(tr.t("settings.updates_manual"))
            return
        self.upd_status.setText(tr.t("settings.updates_restarting"))
        # Помощник дождётся выхода процесса, поставит обновление и запустит
        # новую версию. Штатный выход не оставляет временных файлов.
        QTimer.singleShot(300, QApplication.quit)
    def _update_download_failed(self, err):
        self.upd_now_btn.setEnabled(True)
        if getattr(err, "already_installed", False):
            # Скачалась ровно та сборка, что уже запущена: обновляться некуда.
            self._pending_update = None
            self.upd_status.setText(tr.t("settings.updates_latest"))
            self.upd_notes.setVisible(False)
            self.upd_actions.setVisible(False)
            self.upd_fallback.setVisible(False)
            return
        self.upd_status.setText(tr.t("settings.updates_failed").format(error=str(err)))
        self.upd_fallback.setVisible(True)
    def _postpone_update(self):
        info = getattr(self, "_pending_update", None)
        version = info.version if info else ""
        uistate.save(postponed_update=version, skipped_version=version)
        self.upd_actions.setVisible(False)
        self.upd_warning.setText(tr.t("settings.updates_postponed"))
        self.upd_warning.setVisible(True)
    def _sync_accent_buttons(self):
        """Отмечает выбранный акцентный цвет галочкой на образце."""
        current = getattr(self, "_accent", "")
        # Цвет текста берём из палитры HackicLab для текущей темы (QSS не
        # меняет QPalette Qt, поэтому она всегда оставалась бы тёмной).
        from ..themes import palette

        text_color = palette(getattr(self, "_theme", "system")).text
        for key, btn in getattr(self, "_accent_buttons", {}).items():
            btn.blockSignals(True)
            btn.setChecked(key == current)
            btn.blockSignals(False)
            if not key:
                continue
            # Галочка контрастна самому образцу: тёмная на светлых акцентах,
            # белая на тёмных. На невыбранном — цвет текста окна, чтобы
            # галочка читалась и на светлых, и на тёмных темах.
            checked = key == current
            mark = accent_text_on(key) if checked else text_color
            btn.setText("")
            btn.setIcon(_check_icon(mark) if checked else QIcon())
            btn.setIconSize(QSize(18, 18))
            btn.setStyleSheet(
                f"QPushButton#accentSwatch {{ background: {key};"
                f" border: 2px solid transparent; border-radius: 13px;"
                f" padding: 0px; }}")

    def _set_accent(self, value: str):
        """Сохраняет акцент и сразу перекрашивает интерфейс."""
        self._accent = value or ""
        uistate.save(accent=self._accent)
        self.apply_theme()
        self.statusBar().showMessage(
            value if value else tr.t("settings.accent_theme"), 3000)

    def _on_theme_tile(self, btn):
        key = getattr(btn, "key", "")
        if not key:
            return
        self.apply_theme(key)
        uistate.save(theme=key)
        self._hook_system_theme()
    def _build_about(self):
        page = QWidget()
        outer = QVBoxLayout(page); outer.setContentsMargins(0, 0, 0, 0)
        area = QScrollArea(); area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        v = QVBoxLayout(body); v.setContentsMargins(28, 24, 28, 24)
        self._page_header(body, v, "about.title", "about.subtitle")

        # Витрина: логотип, версия, описание и основные ссылки.
        hero = self._card(body)
        hv = QVBoxLayout(hero); hv.setSpacing(12)
        top = QHBoxLayout(); top.setSpacing(16)
        logo = QLabel(hero)
        logo.setObjectName("aboutLogo")
        logo.setFixedSize(88, 88)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_pix = QPixmap(str(_asset_path("branding", "logo-512.png")))
        if not logo_pix.isNull():
            logo_pix = logo_pix.scaled(
                176, 176, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo_pix.setDevicePixelRatio(2.0)
            logo.setPixmap(logo_pix)
        top.addWidget(logo, 0, Qt.AlignmentFlag.AlignTop)
        info = QVBoxLayout(); info.setSpacing(4)
        app_name = QLabel("HackicLab", hero)
        app_name.setObjectName("aboutName")
        info.addWidget(app_name)
        meta = _muted(hero, tr.t("about.version_build").format(
            version=__version__, build=BUILD,
            license=tr.t("about.license")))
        info.addWidget(meta)
        tagline = _muted(hero, tr.t("about.tagline")); tagline.setWordWrap(True)
        info.addWidget(tagline)
        info.addWidget(_muted(hero, tr.t("about.platform")))
        top.addLayout(info, 1)
        hv.addLayout(top)

        from ..knowledge.configs import CONFIGS

        stats = FlowRow(hero, spacing=8)
        for text in (
            tr.t("about.stat_configs").format(count=len(CONFIGS)),
            tr.t("about.stat_builds"),
            tr.t("about.stat_languages"),
            tr.t("about.stat_local"),
        ):
            badge = QLabel(text, hero)
            badge.setObjectName("aboutStat")
            stats.add(badge)
        hv.addWidget(stats)

        links = FlowRow(hero, spacing=8)
        for key, url, primary in (
            ("about.link_release_latest",
             "https://github.com/slep-komp-labs/HackicLab/releases/latest", True),
            ("about.link_whats_new",
             f"https://github.com/slep-komp-labs/HackicLab/releases/tag/v{__version__}", False),
            ("about.link_github",
             "https://github.com/slep-komp-labs/HackicLab", False),
            ("about.link_issues",
             "https://github.com/slep-komp-labs/HackicLab/issues", False),
        ):
            btn = QPushButton(tr.t(key), hero)
            if not primary:
                btn.setObjectName("ghost")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setAccessibleName(tr.t(key))
            btn.clicked.connect(
                lambda _checked=False, target=url: self._open_external(target))
            links.addWidget(btn)
        hv.addWidget(links)
        v.addWidget(hero)

        # Что это
        c_what = self._card(body)
        wv = QVBoxLayout(c_what)
        wv.addWidget(_h2(body, tr.t("about.whatis")))
        what = _muted(body, tr.t("about.whatis_text")); what.setWordWrap(True)
        wv.addWidget(what)
        v.addWidget(c_what)

        # Возможности
        c_feat = self._card(body)
        fv = QVBoxLayout(c_feat); fv.setSpacing(4)
        fv.addWidget(_h2(body, tr.t("about.features_title")))
        for key in ("about.feature1", "about.feature2", "about.feature3",
                    "about.feature4", "about.feature5", "about.feature6",
                    "about.feature7"):
            item = _muted(body, "▸  " + tr.t(key)); item.setWordWrap(True)
            fv.addWidget(item)
        v.addWidget(c_feat)

        # Сообщество и связь
        c_comm = self._card(body)
        cv = QVBoxLayout(c_comm); cv.setSpacing(8)
        cv.addWidget(_h2(body, tr.t("about.community")))
        comm_note = _muted(body, tr.t("about.community_text"))
        comm_note.setWordWrap(True)
        cv.addWidget(comm_note)
        comm_row = FlowRow(c_comm, spacing=8)
        self.about_vk_btn = self._social_button(
            c_comm, "vk.png", "about.community_vk",
            "about.community_vk_tip", self._COMMUNITY_VK_URL)
        self.about_tg_btn = self._social_button(
            c_comm, "telegram.png", "about.community_tg",
            "about.community_tg_tip", self._COMMUNITY_TG_URL)
        comm_row.addWidget(self.about_vk_btn)
        comm_row.addWidget(self.about_tg_btn)
        cv.addWidget(comm_row)
        bot_row = FlowRow(c_comm, spacing=8)
        self.about_bot_btn = QPushButton(tr.t("about.community_bot"), c_comm)
        self.about_bot_btn.setObjectName("ghost")
        bot_icon = _asset_path("brands", "telegram.png")
        if bot_icon.is_file():
            self.about_bot_btn.setIcon(QIcon(str(bot_icon)))
        self.about_bot_btn.setIconSize(QSize(20, 20))
        self.about_bot_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.about_bot_btn.setToolTip(tr.t("about.community_bot_tip"))
        self.about_bot_btn.setAccessibleName(tr.t("about.community_bot"))
        self.about_bot_btn.setAccessibleDescription(tr.t("about.community_bot_tip"))
        self.about_bot_btn.clicked.connect(
            lambda _checked=False: self._open_external(self._COMMUNITY_BOT_URL))
        bot_row.addWidget(self.about_bot_btn)
        cv.addWidget(bot_row)
        v.addWidget(c_comm)

        # Технологии
        c_tech = self._card(body)
        tv = QVBoxLayout(c_tech)
        tv.addWidget(_h2(body, tr.t("about.tech_title")))
        tech = _muted(body, tr.t("about.tech_text")); tech.setWordWrap(True)
        tv.addWidget(tech)
        tv.addSpacing(6)
        import PySide6

        tv.addWidget(_muted(body, f"Python · PySide6 {PySide6.__version__} · "
                                  f"{tr.t('about.license')}"))
        v.addWidget(c_tech)

        # Дисклеймер
        c_disc = self._card(body)
        dv = QVBoxLayout(c_disc)
        dv.addWidget(_h2(body, tr.t("about.disc")))
        disc = _muted(body, tr.t("about.disc_text")); disc.setWordWrap(True)
        dv.addWidget(disc)
        v.addWidget(c_disc)

        v.addStretch()
        area.setWidget(body)
        outer.addWidget(area)
        return page

"""Общий блок опций сборки — один источник правды.

Мастер (вкладка «Автоматическая сборка») и страница «Ручная сборка» раньше
собирали опции по отдельности, и они разъезжались: в мастере была карта
USB, темы и мультизагрузка без патчей, в ручной — патчи без мультизагрузки,
плюс два разных переключателя графического меню. Здесь один набор виджетов
и один способ прочитать его в ``BuildOptions``.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ._common import FlowRow, _h2, _muted
from .theme_cards import ThemeCards
from .usb_picker import UsbMapPanel


def manual_download_kexts() -> list[str]:
    """Кексты ручной загрузки, которых нет ни в релизах, ни в офлайн-наборе.

    Так список кнопок «Скачать …» всегда совпадает с тем, что реально
    осталось вручную: Radeonized и NullArc уже встроены в программу.
    """
    from ..builder import kext_offline
    from ..knowledge.kexts import KEXT_DB

    bundled = kext_offline.available_names()
    names: list[str] = []
    for key, entry in sorted(KEXT_DB.items()):
        if not entry.manual_url or entry.url or entry.internal:
            continue
        if key in bundled:
            continue
        names.append(key)
    return names


class OptionsPanel(QWidget):
    """Опции, одинаковые для авто- и ручной сборки."""

    changed = Signal()

    def __init__(self, parent=None, *, smbios: bool = True,
                 thunderbolt: bool = True):
        super().__init__(parent)
        self._profile_fn = None
        self._macos_fn = None
        # На странице ручной сборки SMBIOS и Thunderbolt живут в форме
        # железа (это часть описания машины), в мастере — здесь.
        self._smbios_fn = None
        self._tb_fn = None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)

        # --- мультизагрузка ---
        self._dual_group = QGroupBox(tr.t("wizard.options.dual"))
        dv = QVBoxLayout(self._dual_group)
        self.dual_box = QHBoxLayout()
        self.dual_box.setSpacing(14)
        self._dual_buttons: dict[str, QRadioButton] = {}
        for value, key in (
            ("", "wizard.options.dual.none"),
            ("windows", "wizard.options.dual.windows"),
            ("linux", "wizard.options.dual.linux"),
            ("both", "wizard.options.dual.both"),
        ):
            btn = QRadioButton(tr.t(key))
            btn.setChecked(value == "")
            btn.toggled.connect(
                lambda on, name=value: self._dual_changed(name, on))
            self.dual_box.addWidget(btn)
            self._dual_buttons[value] = btn
        self.dual_box.addStretch(1)
        dv.addLayout(self.dual_box)
        dual_hint = _muted(self, tr.t("wizard.options.dual_desc"))
        dual_hint.setWordWrap(True)
        dv.addWidget(dual_hint)
        v.addWidget(self._dual_group)

        # --- меню загрузчика: ровно один переключатель + темы ---
        self._menu_group = QGroupBox(tr.t("options.menu_title"))
        mv = QVBoxLayout(self._menu_group)
        self.gui_chk = QCheckBox(tr.t("build.gui_picker"))
        # Графическое меню OpenCanopy — современный вариант по умолчанию;
        # текстовое остаётся выбором пользователя, если галочку снять.
        self.gui_chk.setChecked(True)
        self.gui_chk.toggled.connect(self._gui_toggled)
        mv.addWidget(self.gui_chk)
        gui_hint = _muted(self, tr.t("build.gui_picker_desc"))
        gui_hint.setWordWrap(True)
        mv.addWidget(gui_hint)
        theme_hint = _muted(self, tr.t("themes.hint"))
        theme_hint.setWordWrap(True)
        mv.addWidget(theme_hint)
        self.themes = ThemeCards(self)
        self.themes.changed.connect(self._themes_changed)
        mv.addWidget(self.themes)
        mv.addWidget(_muted(self, tr.t("options.themes_need_gui")))
        v.addWidget(self._menu_group)

        # --- карта USB-портов ---
        self.usb_map = UsbMapPanel(self)
        self.usb_map.changed.connect(self._emit)
        v.addWidget(self.usb_map)

        # --- патчи ---
        self._patch_group = QGroupBox(tr.t("patches.title"))
        pv = QVBoxLayout(self._patch_group)
        phint = _muted(self, tr.t("patches.hint"))
        phint.setWordWrap(True)
        pv.addWidget(phint)
        prow = QHBoxLayout()
        self.patch_auto = QRadioButton(tr.t("patches.auto"))
        self.patch_auto.setChecked(True)
        self.patch_manual = QRadioButton(tr.t("patches.manual"))
        prow.addWidget(self.patch_auto)
        prow.addWidget(self.patch_manual)
        prow.addStretch(1)
        self.patch_refresh_btn = QPushButton(tr.t("patches.refresh"))
        self.patch_refresh_btn.setObjectName("ghost")
        self.patch_refresh_btn.clicked.connect(self.refresh_patches)
        prow.addWidget(self.patch_refresh_btn)
        pv.addLayout(prow)
        self.patch_list = QVBoxLayout()
        pv.addLayout(self.patch_list)
        pv.addWidget(_h2(self, tr.t("patches.report")))
        self.patch_report = QPlainTextEdit()
        self.patch_report.setReadOnly(True)
        self.patch_report.setMinimumHeight(140)
        pv.addWidget(self.patch_report)
        self.patch_copy_btn = QPushButton(tr.t("patches.copy"))
        self.patch_copy_btn.setObjectName("ghost")
        self.patch_copy_btn.clicked.connect(self._copy_report)
        pv.addWidget(self.patch_copy_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        self.patch_auto.toggled.connect(lambda _on: self.refresh_patches())
        self._patch_checks: dict[str, QCheckBox] = {}
        v.addWidget(self._patch_group)

        # --- модель SMBIOS ---
        self.smbios = None
        if smbios:
            self._smbios_row = QHBoxLayout()
            label = QLabel(tr.t("manual.smbios"), self)
            label.setObjectName("kv")
            label.setMinimumWidth(150)
            self.smbios = QComboBox()
            self.smbios.currentIndexChanged.connect(self._emit)
            self._smbios_row.addWidget(label)
            self._smbios_row.addWidget(self.smbios, 1)
            v.addLayout(self._smbios_row)
            smbios_hint = _muted(self, tr.t("manual.smbios_desc"))
            smbios_hint.setWordWrap(True)
            v.addWidget(smbios_hint)
            self.smbios_hint = smbios_hint

        # --- дополнительное ---
        extras = QGroupBox(tr.t("options.extras_title"))
        ev = QVBoxLayout(extras)
        self.tb_chk = None
        if thunderbolt:
            self.tb_chk = QCheckBox(tr.t("build.thunderbolt"))
            self.tb_chk.toggled.connect(self._emit)
            ev.addWidget(self.tb_chk)
            tb_hint = _muted(self, tr.t("build.thunderbolt_desc"))
            tb_hint.setWordWrap(True)
            ev.addWidget(tb_hint)
        self.dgpu_chk = QCheckBox(tr.t("wizard.options.dgpu"))
        self.dgpu_chk.toggled.connect(self._emit)
        ev.addWidget(self.dgpu_chk)
        dgpu_hint = _muted(self, tr.t("wizard.options.dgpu_desc"))
        dgpu_hint.setWordWrap(True)
        ev.addWidget(dgpu_hint)
        v.addWidget(extras)

        # --- кексты, которых нет в релизах GitHub ---
        kexts = QGroupBox(tr.t("options.kexts_title"))
        kv = QVBoxLayout(kexts)
        kext_hint = _muted(self, tr.t("build.kext_import_desc"))
        kext_hint.setWordWrap(True)
        kv.addWidget(kext_hint)
        kext_row = QHBoxLayout()
        self.kext_import_btn = QPushButton(tr.t("build.kext_import"))
        self.kext_import_btn.setObjectName("ghost")
        self.kext_import_btn.clicked.connect(self._import_kext)
        kext_row.addWidget(self.kext_import_btn)
        kext_row.addStretch(1)
        kv.addLayout(kext_row)
        # По кнопке на каждый кекст, оставшийся ручной загрузкой: кнопка
        # открывает официальную страницу, архив из «Загрузок» сборка подхватит сама.
        self.kext_download_btns: dict[str, QPushButton] = {}
        self.kext_download_row = FlowRow(self, spacing=6)
        for name in manual_download_kexts():
            btn = QPushButton(tr.t("build.kext_download_name").format(name=name))
            btn.setObjectName("ghost")
            btn.setToolTip(tr.t("build.kext_download_hint").format(name=name))
            btn.clicked.connect(
                lambda _checked=False, kext=name: self._download_kext(kext))
            self.kext_download_btns[name] = btn
            self.kext_download_row.addWidget(btn)
        kv.addWidget(self.kext_download_row)
        # Прежнее имя — кнопка NootRX: на неё могли ссылаться снаружи.
        self.kext_download_btn = self.kext_download_btns.get("NootRX")
        v.addWidget(kexts)

        self._gui_toggled(self.gui_chk.isChecked())

    # ------------------------------------------------------------------
    # связи с владельцем страницы
    # ------------------------------------------------------------------
    def set_context(self, profile_fn, macos_fn,
                    smbios_fn=None, thunderbolt_fn=None) -> None:
        """Провайдеры профиля и целевой macOS: от них зависят патчи и SMBIOS.

        ``smbios_fn`` и ``thunderbolt_fn`` нужны, когда эти поля живут в другом
        месте страницы (форма железа ручной сборки): панель тогда только
        читает их значения.
        """
        self._profile_fn = profile_fn
        self._macos_fn = macos_fn
        self._smbios_fn = smbios_fn
        self._tb_fn = thunderbolt_fn
        self.refresh_smbios()
        self.refresh_patches()
        self.refresh_kext_download()

    def _profile(self):
        try:
            return self._profile_fn() if self._profile_fn else None
        except Exception:
            return None

    def _target_macos(self) -> str:
        try:
            return str(self._macos_fn() or "") if self._macos_fn else ""
        except Exception:
            return ""

    # ------------------------------------------------------------------
    # значения
    # ------------------------------------------------------------------
    def dual_boot(self) -> str:
        for value, btn in self._dual_buttons.items():
            if btn.isChecked():
                return value
        return ""

    def gui_picker(self) -> bool:
        """Единственный источник решения о графическом меню — эта галочка.

        Выбор тем её только включает (см. ``_themes_changed``), но не
        подменяет: иначе снятая галочка всё равно тянула бы OpenCanopy в EFI.
        """
        return bool(self.gui_chk.isChecked())

    def themes_selection(self) -> list:
        return sorted(self.themes.selection()) if self.gui_picker() else []

    def theme_variant(self) -> str:
        chosen = self.themes_selection()
        return chosen[0] if chosen else ""

    def custom_themes(self) -> dict:
        return dict(getattr(self.themes, "custom_dirs", {}) or {})

    def menu_font(self) -> str:
        return self.themes.menu_font() if self.gui_picker() else ""

    def usb_enabled(self) -> bool:
        return bool(self.usb_map.enabled())

    def usb_ports(self):
        return (self.usb_map.ports() if self.usb_enabled() else None)

    def smbios_model(self) -> str:
        if self.smbios is not None:
            return str(self.smbios.currentData() or "")
        try:
            return str(self._smbios_fn() or "") if self._smbios_fn else ""
        except Exception:
            return ""

    def thunderbolt(self) -> bool:
        if self.tb_chk is not None:
            return bool(self.tb_chk.isChecked())
        try:
            return bool(self._tb_fn()) if self._tb_fn else False
        except Exception:
            return False

    def disable_dgpu(self) -> bool:
        return bool(self.dgpu_chk.isChecked())

    def patch_ids(self):
        """None — «Авто» (apply everything the profile needs)."""
        if self.patch_auto.isChecked():
            return None
        return {i for i, cb in self._patch_checks.items() if cb.isChecked()}

    def build_kwargs(self) -> dict:
        """Аргументы BuildOptions, одинаковые для обеих сборок."""
        return {
            "usb_toolbox": self.usb_enabled(),
            "usb_ports": self.usb_ports(),
            "themes": set(self.themes_selection()) or None,
            "picker_variant": self.theme_variant(),
            "custom_themes": self.custom_themes(),
            "menu_font": self.menu_font(),
            "gui_picker": self.gui_picker(),
            "dual_boot": self.dual_boot(),
            "thunderbolt": self.thunderbolt(),
            "disable_dgpu": self.disable_dgpu(),
            "smbios_model": self.smbios_model(),
            "patches": self.patch_ids(),
        }

    # ------------------------------------------------------------------
    # внутреннее
    # ------------------------------------------------------------------
    def _emit(self, *_args):
        self.refresh_kext_download()
        self.changed.emit()

    def refresh_kext_download(self):
        """Подсказки кнопок «Скачать …»: какие ручные кексты нужны профилю.

        Кнопки всегда активны — они лишь открывают официальную страницу.
        Если кекст реально выбирается под выбранное железо, подсказка прямо
        об этом говорит.
        """
        buttons = getattr(self, "kext_download_btns", None)
        if not buttons:
            return
        needed: set[str] = set()
        profile = self._profile()
        if profile is not None:
            try:
                from ..knowledge.kexts import select_kexts

                needed = {e.name for e in select_kexts(
                    profile, "itlwm", usb_toolbox=True,
                    target_macos=self._target_macos())}
            except Exception:
                needed = set()
        for name, btn in buttons.items():
            key = ("build.kext_download_hint_needed"
                   if name in needed else "build.kext_download_hint")
            btn.setToolTip(tr.t(key).format(name=name))


    def resizeEvent(self, event):
        super().resizeEvent(event)
        flow = getattr(self.themes, "_flow_cards", None)
        if flow is not None:
            flow()

    def _dual_changed(self, value: str, on: bool):
        if on:
            self._emit()

    def _gui_toggled(self, on: bool):
        # темы без графического меню — противоречие: гасим блок, но выбор помним
        self.themes.setEnabled(bool(on))
        self._emit()

    def _themes_changed(self):
        # выбрал тему — значит хочет графическое меню: включаем сами
        if self.themes.selection() and not self.gui_chk.isChecked():
            self.gui_chk.setChecked(True)
        self._emit()

    def _import_kext(self):
        owner = self.window()
        handler = getattr(owner, "_import_kext", None)
        if handler is not None:
            handler()
            return
        handler = getattr(owner, "_wiz_import_kext", None)
        if handler is not None:
            handler()

    def _download_kext(self, name: str = "NootRX"):
        owner = self.window()
        handler = getattr(owner, "_download_kext", None)
        if handler is not None:
            handler(name)

    def _copy_report(self):
        QApplication.clipboard().setText(self.patch_report.toPlainText())

    def refresh_smbios(self):
        """Модели SMBIOS под платформу и поколение выбранного железа."""
        from ..knowledge import manual_hw

        if self.smbios is None:
            return
        current = self.smbios.currentData() or ""
        profile = self._profile()
        self.smbios.blockSignals(True)
        self.smbios.clear()
        self.smbios.addItem(tr.t("manual.smbios_auto"), "")
        if profile is not None:
            try:
                for model in manual_hw.smbios_options(profile):
                    self.smbios.addItem(model, model)
            except Exception:
                pass
        index = self.smbios.findData(current)
        self.smbios.setCurrentIndex(index if index >= 0 else 0)
        self.smbios.blockSignals(False)

    def refresh_patches(self):
        """Список патчей и отчёт под текущее железо и целевую macOS."""
        from ..knowledge import patches as patch_kb

        # очистка старого списка
        while self.patch_list.count():
            item = self.patch_list.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.deleteLater()
        # чистим на месте: словарь-ссылка остаётся живой у владельца страницы
        self._patch_checks.clear()
        profile = self._profile()
        target = self._target_macos()
        items = []
        if profile is not None:
            try:
                items = patch_kb.plan(profile, target)
            except Exception:
                items = []
        manual = not self.patch_auto.isChecked()
        if not items:
            self.patch_list.addWidget(_muted(self, tr.t("patches.empty")))
        for patch in items:
            box = QCheckBox(patch.title(tr.current))
            box.setToolTip(patch.detail(tr.current))
            # patch.auto = «попадает в EFI без выбора пользователя»: в «Авто»
            # галочки показывают реальное содержимое сборки, в ручном режиме
            # это же значение становится значением по умолчанию.
            box.setChecked(patch.auto)
            box.setEnabled(manual)
            box.toggled.connect(lambda _on: self._render_report())
            self.patch_list.addWidget(box)
            self._patch_checks[patch.id] = box
        self._render_report()

    def _render_report(self):
        from ..knowledge import patches as patch_kb

        profile = self._profile()
        if profile is None:
            self.patch_report.setPlainText("")
            return
        self.patch_report.setPlainText(
            patch_kb.report(profile, self._target_macos(), self.patch_ids(), tr.current))

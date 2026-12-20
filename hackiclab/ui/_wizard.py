"""Миксин WizardMixin: методы главного окна (wizard).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QCompleter,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..builder import BuildOptions, BuildPlan
from ..i18n import tr
from ._common import FlowRow, _efi_root_for, _h2, _muted, _val, netboot_options
from ._workers import BuildWorker, ScanWorker, UsbListWorker
from .apple_progress import AppleProgressBar
from .hwview import hardware_rows
from .options_panel import OptionsPanel


class WizardMixin:
    def _wiz_state(self) -> dict:
        state = getattr(self, "_wiz", None)
        if state is None:
            state = {
                "step": 0, "profile": None, "macos": "", "kind": "usb",
                "device": "", "folder": "", "mode": "full", "wifi": "itlwm",
                "usb_toolbox": True, "dual_boot": "", "disable_dgpu": False,
                "usb_mode": "auto", "usb_ports": None,
                "gui_picker": True,
                "thunderbolt": False,
                "smbios_model": "",

            }
            self._wiz = state
        return state
    def _build_wizard(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(28, 24, 28, 24)
        v.setSpacing(10)
        self._page_header(page, v, "wizard.title", "wizard.subtitle")
        self._stat_tiles(page, v, [
            (tr.t("tile.scan_engine_v"), tr.t("tile.scan_engine")),
            (tr.t("tile.scan_offline_v"), tr.t("tile.scan_offline")),
            (tr.t("tile.scan_safe_v"), tr.t("tile.scan_safe")),
        ])

        steps = FlowRow(page)
        self.wiz_chips = []
        step_keys = ("wizard.step.hw", "wizard.step.macos", "wizard.step.target",
                     "wizard.step.mode", "wizard.step.wifi", "wizard.step.options",
                     "wizard.step.summary")
        for index, key in enumerate(step_keys):
            chip = QLabel(f"{index + 1}. {tr.t(key)}", page)
            chip.setObjectName("stepChip")
            chip.setProperty("active", "false")
            self.wiz_chips.append(chip)
            steps.addWidget(chip)
        v.addWidget(steps)

        self.wiz_stack = QStackedWidget()
        self.wiz_stack.addWidget(self._wiz_step_hw(page))
        self.wiz_stack.addWidget(self._wiz_step_macos(page))
        self.wiz_stack.addWidget(self._wiz_step_target(page))
        self.wiz_stack.addWidget(self._wiz_step_mode(page))
        self.wiz_stack.addWidget(self._wiz_step_wifi(page))
        self.wiz_stack.addWidget(self._wiz_scroll(self._wiz_step_options(page)))
        self.wiz_stack.addWidget(self._wiz_step_summary(page))
        v.addWidget(self.wiz_stack, 1)

        foot = QHBoxLayout()
        self.wiz_back = QPushButton(tr.t("wizard.back"))
        self.wiz_back.setObjectName("ghost")
        self.wiz_back.clicked.connect(self._wiz_back)
        foot.addWidget(self.wiz_back)
        self.wiz_hint = _muted(page, "")
        self.wiz_hint.setWordWrap(True)
        foot.addWidget(self.wiz_hint, 1)
        self.wiz_next = QPushButton(tr.t("wizard.next"))
        self.wiz_next.clicked.connect(self._wiz_next)
        foot.addWidget(self.wiz_next)
        v.addLayout(foot)

        self._wiz_show(int(self._wiz_state().get("step", 0)))
        return page
    def _wiz_intro(self, page, layout, title_key: str, sub_key: str) -> None:
        """Единый заголовок шага: название и короткое пояснение."""
        layout.addWidget(_h2(page, tr.t(title_key)))
        sub = _muted(page, tr.t(sub_key))
        sub.setWordWrap(True)
        layout.addWidget(sub)

    def _wiz_pill(self, parent, text: str, tone: str = "muted") -> QLabel:
        pill = QLabel(text, parent)
        pill.setObjectName("badge")
        pill.setProperty("tone", tone)
        pill.setWordWrap(False)
        return pill

    def _wiz_banner(self, parent, text: str, tone: str = "info") -> QLabel:
        banner = QLabel(text, parent)
        banner.setObjectName("banner")
        banner.setProperty("tone", tone)
        banner.setWordWrap(True)
        return banner

    def _wiz_option(self, parent, layout, key: str, value: str,
                    title: str, desc: str = "") -> QPushButton:
        """Карточка-переключатель для шага мастера."""
        text = title if not desc else f"{title}\n{desc}"
        btn = QPushButton(text, parent)
        btn.setObjectName("optionCard")
        btn.setCheckable(True)
        btn.setProperty("value", value)
        # Имя для скринридеров: без него карточка читается как «кнопка».
        btn.setAccessibleName(title)
        if desc:
            btn.setAccessibleDescription(desc)
            btn.setToolTip(desc)
        btn.clicked.connect(lambda: self._wiz_select(key, value, layout))
        layout.addWidget(btn)
        return btn
    def _wiz_select(self, key: str, value: str, layout):
        state = self._wiz_state()
        state[key] = value
        if key == "macos":
            panel = getattr(self, "wiz_options", None)
            if panel is not None:
                # патчи и SMBIOS зависят от версии macOS
                panel.refresh_patches()
        if key in ("device", "folder"):
            # цель сменилась — «Режим» должен спрашивать про неё, а не про
            # прошлую флешку (после выбора папки «формат флешки» пугает).
            state["kind"] = "folder" if key == "folder" else "usb"
            state["mode"] = self._wiz_default_mode()
            self._wiz_target_cache = None
            self._wiz_build_mode_options()
        elif key == "mode":
            self._wiz_sync_folder_ui()
        for i in range(layout.count()):
            widget = layout.itemAt(i).widget()
            if isinstance(widget, QPushButton) and widget.property("value") is not None:
                widget.setChecked(str(widget.property("value")) == value)
        self._wiz_update_hint()
    def _wiz_step_hw(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        self._wiz_intro(page, lay, "wizard.title.hw", "wizard.sub.hw")
        card = self._card(page)
        cv = QVBoxLayout(card)
        cv.setContentsMargins(16, 12, 16, 12)
        cv.setSpacing(6)
        self.wiz_hw_rows = QVBoxLayout()
        self.wiz_hw_rows.setSpacing(6)
        cv.addLayout(self.wiz_hw_rows)
        self.wiz_hw_empty = _muted(page, tr.t("wizard.hw.empty"))
        self.wiz_hw_empty.setWordWrap(True)
        cv.addWidget(self.wiz_hw_empty)
        lay.addWidget(card)
        row = QHBoxLayout()
        self.wiz_scan_btn = QPushButton(tr.t("wizard.hw.scan"))
        self.wiz_scan_btn.clicked.connect(self._wiz_scan)
        row.addWidget(self.wiz_scan_btn)
        self.wiz_scan_bar = QProgressBar()
        self.wiz_scan_bar.setMaximum(0)
        self.wiz_scan_bar.setVisible(False)
        row.addWidget(self.wiz_scan_bar, 1)
        lay.addLayout(row)

        self.wiz_scan_next = QWidget(page)
        next_row = QHBoxLayout(self.wiz_scan_next)
        next_row.setContentsMargins(0, 0, 0, 0)
        self.wiz_scan_hint = _muted(page, tr.t("wizard.hw.next_hint"))
        self.wiz_scan_hint.setWordWrap(True)
        next_row.addWidget(self.wiz_scan_hint, 1)
        self.wiz_manual_btn = QPushButton(tr.t("wizard.hw.open_manual"))
        self.wiz_manual_btn.setObjectName("ghost")
        self.wiz_manual_btn.clicked.connect(self._wiz_open_manual)
        next_row.addWidget(self.wiz_manual_btn)
        self.wiz_scan_next.setVisible(False)
        lay.addWidget(self.wiz_scan_next)

        # Скан живёт здесь: отдельной страницы «Сканирование» больше нет,
        # а эти имена используют общие обработчики _do_scan/_scan_done.
        self.hw_grid = self.wiz_hw_rows
        self.scan_progress = self.wiz_scan_bar
        self.scan_empty_card = self.wiz_hw_empty
        self.scan_save_btn = QPushButton(tr.t("scan.save"))
        self.scan_save_btn.setObjectName("ghost")
        self.scan_save_btn.setVisible(False)
        self.scan_save_btn.clicked.connect(self._save_profile)
        lay.addWidget(self.scan_save_btn)
        lay.addStretch()
        return widget
    def _wiz_step_macos(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self._wiz_intro(page, lay, "wizard.title.macos", "wizard.sub.macos")
        self.wiz_macos_hint = _muted(page, "")
        self.wiz_macos_hint.setWordWrap(True)
        lay.addWidget(self.wiz_macos_hint)
        self.wiz_macos_box = QVBoxLayout()
        self.wiz_macos_box.setSpacing(8)
        lay.addLayout(self.wiz_macos_box)
        lay.addStretch()
        return widget
    def _wiz_step_target(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self._wiz_intro(page, lay, "wizard.title.target", "wizard.sub.target")
        self.wiz_target_box = QVBoxLayout()
        self.wiz_target_box.setSpacing(8)
        lay.addLayout(self.wiz_target_box)
        row = QHBoxLayout()
        self.wiz_usb_refresh_btn = QPushButton(tr.t("usb.refresh"))
        self.wiz_usb_refresh_btn.setObjectName("ghost")
        self.wiz_usb_refresh_btn.clicked.connect(self._wiz_refresh_usb)
        row.addWidget(self.wiz_usb_refresh_btn)
        self.wiz_folder_btn = QPushButton(tr.t("wizard.target.folder"))
        self.wiz_folder_btn.setObjectName("ghost")
        self.wiz_folder_btn.clicked.connect(self._wiz_pick_folder)
        row.addWidget(self.wiz_folder_btn)
        row.addStretch()
        lay.addLayout(row)
        lay.addStretch()
        return widget
    #: Карточки шага «Режим»: у флешки и у папки разные вопросы, поэтому и
    #: варианты разные. Показывать «форматирование флешки» после выбора папки
    #: нельзя — человек решает, что сейчас что-то сотрётся.
    _MODE_CARDS = {
        "usb": (
            ("full", "wizard.mode.full", "wizard.mode.full_desc"),
            ("formatted", "wizard.mode.formatted", "wizard.mode.formatted_desc"),
            ("repair", "wizard.mode.repair", "wizard.mode.repair_desc"),
        ),
        "folder": (
            ("folder_new", "wizard.mode.folder_new", "wizard.mode.folder_new_desc"),
            ("folder_replace", "wizard.mode.folder_replace",
             "wizard.mode.folder_replace_desc"),
        ),
    }

    def _wiz_mode_kind(self) -> str:
        return "folder" if self._wiz_state().get("kind") == "folder" else "usb"

    def _wiz_default_mode(self) -> str:
        return "folder_new" if self._wiz_mode_kind() == "folder" else "full"

    def _wiz_build_mode_options(self) -> None:
        """Пересобирает шаг «Режим» под выбранную цель: флешка или папка."""
        layout = getattr(self, "wiz_mode_box", None)
        if layout is None:
            return
        kind = self._wiz_mode_kind()
        cards = self._MODE_CARDS[kind]
        allowed = {value for value, _t, _d in cards}
        state = self._wiz_state()
        if str(state.get("mode") or "") not in allowed:
            state["mode"] = self._wiz_default_mode()
        note = getattr(self, "wiz_mode_note", None)
        if note is not None:
            # Явные ключи, а не склейка: тест локализации ищет ключи в коде.
            key = {"usb": "wizard.mode.head_usb",
                   "folder": "wizard.mode.head_folder"}[kind]
            note.setText(tr.t(key))
        self._clear_layout(layout)
        for value, title, desc in cards:
            btn = self._wiz_option(None, layout, "mode", value,
                                   tr.t(title), tr.t(desc))
            btn.setChecked(value == state.get("mode"))
        self._wiz_sync_folder_ui()

    def _wiz_set_preview(self, text: str, tone: str = "ok") -> None:
        preview = getattr(self, "wiz_folder_preview", None)
        if preview is None:
            return
        preview.setText(text)
        preview.setProperty("tone", tone)
        preview.style().unpolish(preview)
        preview.style().polish(preview)
        preview.setVisible(True)

    def _wiz_sync_folder_ui(self) -> None:
        """Показывает выбранную папку и путь, куда реально ляжет EFI."""
        state = self._wiz_state()
        kind = self._wiz_mode_kind()
        box = getattr(self, "wiz_folder_box", None)
        if box is not None:
            box.setVisible(kind == "folder")
        edit = getattr(self, "wiz_folder_edit", None)
        if edit is not None and kind == "folder":
            text = str(state.get("folder") or "")
            if edit.text().strip() != text:
                edit.setText(text)
        preview = getattr(self, "wiz_folder_preview", None)
        if preview is not None:
            folder = str(state.get("folder") or "")
            if kind == "folder" and folder:
                self._wiz_set_preview(
                    tr.t("wizard.mode.folder_will_be").format(
                        path=self._wiz_planned_target()), "ok")
            else:
                preview.setVisible(False)

    def _wiz_apply_folder_text(self) -> None:
        """Применяет путь, вписанный вручную в шаге «Режим»."""
        edit = getattr(self, "wiz_folder_edit", None)
        if edit is None:
            return
        text = edit.text().strip().strip('"')
        if not text:
            return
        path = Path(text).expanduser()
        if not path.is_absolute():
            self._wiz_set_preview(tr.t("wizard.mode.folder_need_abs"), "err")
            return
        if not path.is_dir() and not path.parent.is_dir():
            self._wiz_set_preview(
                tr.t("wizard.mode.folder_not_found").format(path=path), "err")
            return
        state = self._wiz_state()
        if state.get("folder") == str(path) and state.get("kind") == "folder":
            self._wiz_sync_folder_ui()
            return
        state["folder"] = str(path)
        state["kind"] = "folder"
        state["device"] = ""
        state["mode"] = state.get("mode") if state.get("mode") in (
            "folder_new", "folder_replace") else "folder_new"
        self._wiz_target_cache = None
        self._wiz_fill_target()
        self._wiz_build_mode_options()
        self._wiz_update_hint()

    def _wiz_step_mode(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        self._wiz_intro(page, lay, "wizard.title.mode", "wizard.sub.mode")
        # Своя папка: выбрать кнопкой или вписать путь вручную.
        self.wiz_folder_box = self._card(page)
        fbox = QVBoxLayout(self.wiz_folder_box)
        fbox.setContentsMargins(16, 12, 16, 12)
        fbox.setSpacing(6)
        fbox.addWidget(_h2(self.wiz_folder_box, tr.t("wizard.mode.folder_path")))
        frow = QHBoxLayout()
        frow.setSpacing(8)
        self.wiz_folder_edit = QLineEdit()
        self.wiz_folder_edit.setPlaceholderText(
            tr.t("wizard.target.folder"))
        self.wiz_folder_edit.setToolTip(tr.t("wizard.mode.folder_manual_hint"))
        self.wiz_folder_edit.editingFinished.connect(self._wiz_apply_folder_text)
        frow.addWidget(self.wiz_folder_edit, 1)
        self.wiz_folder_pick = QPushButton(tr.t("wizard.mode.folder_pick"))
        self.wiz_folder_pick.setObjectName("ghost")
        self.wiz_folder_pick.clicked.connect(self._wiz_pick_folder)
        frow.addWidget(self.wiz_folder_pick)
        fbox.addLayout(frow)
        self.wiz_folder_preview = _val(self.wiz_folder_box, "")
        self.wiz_folder_preview.setProperty("tone", "ok")
        self.wiz_folder_preview.setWordWrap(True)
        fbox.addWidget(self.wiz_folder_preview)
        lay.addWidget(self.wiz_folder_box)
        self.wiz_mode_note = _h2(page, tr.t("wizard.mode.head_usb"))
        self.wiz_mode_note.setWordWrap(True)
        lay.addWidget(self.wiz_mode_note)
        self.wiz_mode_box = QVBoxLayout()
        self.wiz_mode_box.setSpacing(8)
        lay.addLayout(self.wiz_mode_box)
        lay.addStretch()
        self._wiz_build_mode_options()
        return widget
    def _wiz_step_wifi(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        self._wiz_intro(page, lay, "wizard.title.wifi", "wizard.sub.wifi")
        card = self._card(page)
        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(16, 12, 16, 12)
        card_lay.setSpacing(8)
        self.wiz_wifi_box = QVBoxLayout()
        self.wiz_wifi_box.setSpacing(8)
        card_lay.addLayout(self.wiz_wifi_box)
        lay.addWidget(card)
        lay.addStretch()
        self._wiz_build_wifi_options()
        return widget

    def _wiz_wifi_changed(self, on: bool) -> None:
        state = self._wiz_state()
        ok = bool(getattr(self, "_wiz_airport_ok", False))
        state["wifi"] = "airport" if (on and ok) else "itlwm"
        self._wiz_build_wifi_options()
        self._wiz_update_hint()

    def _wiz_wifi_kexts(self, profile, target: str, mode: str) -> list[str]:
        from ..knowledge.kexts import select_kexts

        relevant = {
            "itlwm", "AirportItlwm", "AirportBrcmFixup", "AMFIPass",
            "IOSkywalkFamily", "IO80211FamilyLegacy", "SimpleBCM",
            "AirPortBrcmNIC-Tahoe", "ATH9KFixup", "IntelBluetoothFirmware",
            "IntelBTPatcher", "BlueToolFixup", "BrcmPatchRAM3",
            "BrcmFirmwareData",
        }
        try:
            entries = select_kexts(profile, mode, target_macos=target)
        except Exception:
            return []
        return [entry.name for entry in entries if entry.name in relevant]

    def _wiz_bt_line(self, net) -> str:
        if not getattr(net, "has_bt", False):
            return ""
        if getattr(net, "bt_native_apple", False):
            key = "wizard.wifi.bt_native"
        else:
            chip = (getattr(net, "bt_chipset", "") or "").lower()
            if chip == "intel":
                key = "wizard.wifi.bt_intel"
            elif chip == "broadcom":
                key = "wizard.wifi.bt_brcm"
            else:
                key = "wizard.wifi.bt_none"
        return tr.t(key)

    def _wiz_build_wifi_options(self) -> None:
        """Шаг «Wi-Fi»: найденный адаптер, режим, кексты и ограничения."""
        layout = getattr(self, "wiz_wifi_box", None)
        if layout is None:
            return
        self._clear_layout(layout)
        state = self._wiz_state()
        profile = state.get("profile")
        if profile is None:
            layout.addWidget(_muted(self, tr.t("wizard.wifi.need_scan")))
            return
        from ..knowledge import wifi_bt
        from ..knowledge.mac_range import index_of
        from .hwview import wifi_model

        net = getattr(profile, "net", None)
        chipset = (getattr(net, "wifi_chipset", "") or "").lower()
        name = (getattr(net, "wifi_name", "") or "").strip()
        pci = (getattr(net, "wifi_pci_id", "") or "").strip()
        if not name and not chipset:
            state["wifi"] = "none"
            layout.addWidget(_muted(self, tr.t("wizard.wifi.none_found")))
            missing = [str(n).strip() for n in
                       (getattr(net, "missing_wifi", None) or []) if str(n).strip()]
            if missing:
                layout.addWidget(_muted(self, tr.t("hw.wifi.missing").format(
                    name=missing[0])))
            return
        target = str(state.get("macos") or "")
        if not target:
            try:
                from ..knowledge.oc_platforms import max_macos_for
                target = max_macos_for(profile)
            except Exception:
                target = ""
        model = wifi_model(name, chipset)
        if model in ("Broadcom", "Intel", "Atheros", "Realtek", "MediaTek") and pci:
            from ..knowledge.pci_names import device_name
            chip_name = device_name(pci).split(" ")[0]
            if chip_name:
                model = chip_name
        adapter = name or model
        if model and model.lower() not in adapter.lower():
            adapter = f"{adapter} — {model}" if adapter else model
        info = wifi_bt.support(name, chipset, pci)
        lang = "en" if tr.current == "en" else "ru"
        desc = str(info.get(lang) or "")
        supported = bool(info.get("supported", True))

        layout.addWidget(_muted(self, tr.t("wizard.wifi.adapter")))
        title = _h2(self, adapter or "—")
        title.setWordWrap(True)
        layout.addWidget(title)
        pills_row = QWidget(self)
        pills = QHBoxLayout(pills_row)
        pills.setContentsMargins(0, 0, 0, 0)
        pills.setSpacing(6)
        if chipset:
            pills.addWidget(self._wiz_pill(pills_row, chipset.capitalize(), "muted"))
        if pci:
            pills.addWidget(self._wiz_pill(
                pills_row, "PCI " + pci.replace("-", ":").upper(), "muted"))
        pills.addWidget(self._wiz_pill(
            pills_row,
            tr.t("wizard.wifi.pill_ok" if supported else "wizard.wifi.pill_unsupported"),
            "ok" if supported else "err"))
        if getattr(net, "wifi_inactive", False):
            pills.addWidget(self._wiz_pill(
                pills_row, tr.t("wizard.wifi.pill_inactive"), "warn"))
        pills.addStretch(1)
        layout.addWidget(pills_row)
        if desc:
            body = _muted(self, desc)
            body.setWordWrap(True)
            layout.addWidget(body)
        if getattr(net, "wifi_inactive", False):
            layout.addWidget(self._wiz_banner(
                self, tr.t("wizard.wifi.inactive"), "warn"))

        layout.addWidget(_h2(self, tr.t("wizard.wifi.plan_title")))
        airport_ok = bool(chipset == "intel" and index_of("Sonoma") >= 0
                          and 0 <= index_of(target) <= index_of("Sonoma"))
        self._wiz_airport_ok = airport_ok
        if supported and chipset == "intel":
            if state.get("wifi") not in ("itlwm", "airport"):
                state["wifi"] = "itlwm"
            if state.get("wifi") == "airport" and not airport_ok:
                state["wifi"] = "itlwm"
            chk = QCheckBox(tr.t("build.wifi_airport_native"), self)
            chk.setToolTip(tr.t("build.wifi_airport_desc"))
            chk.setEnabled(airport_ok)
            chk.setChecked(state.get("wifi") == "airport" and airport_ok)
            chk.toggled.connect(self._wiz_wifi_changed)
            layout.addWidget(chk)
            cpu = getattr(profile, "cpu", None)
            vendor = (getattr(cpu, "vendor", "") or "").lower() if cpu is not None else ""
            if vendor and vendor != "intel" and wifi_bt.needs_intel_cnvi(name):
                layout.addWidget(_muted(self, tr.t("hw.wifi.cnvio2")))
        elif supported and chipset == "broadcom":
            state["wifi"] = "native"
        elif supported and chipset == "atheros":
            state["wifi"] = "atheros"
        else:
            state["wifi"] = "none"
        if supported:
            plan = _muted(self, tr.t("wizard.wifi." + str(state.get("wifi") or "none")))
            plan.setWordWrap(True)
            layout.addWidget(plan)

        if supported:
            kexts = self._wiz_wifi_kexts(profile, target, state["wifi"])
            layout.addWidget(_h2(self, tr.t("wizard.wifi.kexts_label")))
            if kexts:
                layout.addWidget(self._wiz_banner(
                    self, tr.t("wizard.wifi.kexts_list").format(
                        list=", ".join(kexts)), "info"))
            elif chipset == "broadcom" and index_of(target) >= index_of("Tahoe"):
                layout.addWidget(self._wiz_banner(
                    self, tr.t("wizard.wifi.tahoe_kexts"), "warn"))
            else:
                layout.addWidget(_muted(self, tr.t("wizard.wifi.kexts_none")))
            if (chipset == "broadcom" and target and "IOSkywalkFamily" in kexts):
                layout.addWidget(self._wiz_banner(
                    self, tr.t("wizard.wifi.oclp_note").format(macos=target), "warn"))
        else:
            warn_text = tr.t("validate.wifi_unsupported_title").format(
                model=model or chipset)
            layout.addWidget(self._wiz_banner(self, warn_text, "err"))
            hint = _muted(self, tr.t("validate.wifi_unsupported_desc"))
            hint.setWordWrap(True)
            layout.addWidget(hint)
            missing = [str(n).strip() for n in
                       (getattr(net, "missing_wifi", None) or []) if str(n).strip()]
            if missing:
                layout.addWidget(_muted(self, tr.t("hw.wifi.missing").format(
                    name=missing[0])))

        bt_line = self._wiz_bt_line(net)
        if bt_line:
            layout.addWidget(_h2(self, tr.t("wizard.wifi.bt_label")))
            layout.addWidget(_muted(self, bt_line))
    def _wiz_scroll(self, widget) -> QScrollArea:
        """Длинные шаги (параметры и порты) прокручиваются, а не обрезаются."""
        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QScrollArea.Shape.NoFrame)
        area.setWidget(widget)
        return area

    def _wiz_step_options(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        self._wiz_intro(page, lay, "wizard.title.options", "wizard.sub.options")
        # Тот же блок опций, что и в ручной сборке. В мастере он же отвечает
        # за SMBIOS и Thunderbolt: формы железа здесь нет, есть сканирование.
        self.wiz_options = OptionsPanel(widget)
        self.wiz_options.set_context(
            lambda: self._wiz_state().get("profile"),
            lambda: str(self._wiz_state().get("macos") or ""))
        # прежние имена остаются: на них завязаны навигация, тесты и сборка
        self.wiz_dual_box = self.wiz_options.dual_box
        self.wiz_usb_map = self.wiz_options.usb_map
        self.wiz_usb_chk = self.wiz_usb_map.enable_chk
        self.wiz_themes = self.wiz_options.themes
        self.wiz_gui_chk = self.wiz_options.gui_chk
        self.wiz_dgpu_chk = self.wiz_options.dgpu_chk
        self.wiz_smbios = self.wiz_options.smbios
        self.wiz_options.changed.connect(self._wiz_options_changed)
        lay.addWidget(self.wiz_options)
        lay.addStretch()
        return widget
    def _wiz_options_changed(self):
        """Любая правка общего блока сразу попадает в состояние мастера."""
        panel = getattr(self, "wiz_options", None)
        if panel is None or getattr(self, "_wiz_filling", False):
            return
        state = self._wiz_state()
        state["dual_boot"] = panel.dual_boot()
        state["disable_dgpu"] = panel.disable_dgpu()
        state["thunderbolt"] = panel.thunderbolt()
        state["smbios_model"] = panel.smbios_model()
        state["gui_picker"] = panel.gui_picker()
        chosen = panel.themes_selection()
        state["themes"] = set(chosen) or None
        state["picker_variant"] = chosen[0] if chosen else ""
        state["usb_toolbox"] = panel.usb_enabled()
        state["usb_mode"] = self.wiz_usb_map.mode()
        state["usb_ports"] = panel.usb_ports()

    def _wiz_themes_changed(self):
        """Совместимость: темы теперь живут в общем блоке опций."""
        self._wiz_options_changed()

    def _wiz_fill_options(self):
        """Переносит состояние мастера в общий блок опций."""
        panel = getattr(self, "wiz_options", None)
        if panel is None:
            return
        self._wiz_filling = True
        try:
            state = self._wiz_state()
            profile = state.get("profile")
            dgpu = getattr(profile, "dgpu", None) if profile is not None else None
            has_dgpu = bool(dgpu)
            panel.dgpu_chk.setVisible(has_dgpu)
            if not has_dgpu:
                state["disable_dgpu"] = False
                panel.dgpu_chk.setChecked(False)
            elif getattr(dgpu, "vendor", "") == "nvidia":
                # Nvidia в macOS не работает: предлагаем отключить сразу
                panel.dgpu_chk.setChecked(True)
                state["disable_dgpu"] = True
            panel.tb_chk.setChecked(bool(state.get("thunderbolt", False)))
            panel.usb_map.set_state(bool(state.get("usb_toolbox", True)),
                                    str(state.get("usb_mode") or "auto"),
                                    state.get("usb_ports"))
            panel.refresh_smbios()
            index = panel.smbios.findData(str(state.get("smbios_model") or ""))
            panel.smbios.setCurrentIndex(index if index >= 0 else 0)
            chosen = state.get("themes")
            if chosen:
                panel.gui_chk.setChecked(True)
                panel.themes.set_selection(set(chosen))
            else:
                panel.gui_chk.setChecked(bool(state.get("gui_picker", True)))
            for value, btn in panel._dual_buttons.items():
                if value == str(state.get("dual_boot") or ""):
                    btn.setChecked(True)
            panel.refresh_patches()
        finally:
            self._wiz_filling = False

    def _wiz_usb_changed(self):
        """Совместимость: карта портов теперь в общем блоке опций."""
        self._wiz_options_changed()

    def _wiz_step_summary(self, page) -> QWidget:
        widget = QWidget()
        lay = QVBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        self._wiz_intro(page, lay, "wizard.title.summary", "wizard.sub.summary")
        card = self._card(page)
        cv = QVBoxLayout(card)
        cv.setContentsMargins(16, 12, 16, 12)
        cv.setSpacing(6)
        self.wiz_sum_rows = QVBoxLayout()
        self.wiz_sum_rows.setSpacing(6)
        cv.addLayout(self.wiz_sum_rows)
        lay.addWidget(card)
        self.wiz_badges = QHBoxLayout()
        self.wiz_badges.setSpacing(8)
        lay.addLayout(self.wiz_badges)

        build_card = self._card(page)
        bv = QVBoxLayout(build_card)
        bv.setContentsMargins(16, 12, 16, 12)
        bv.setSpacing(8)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)
        self.wiz_build_btn = QPushButton(tr.t("wizard.build.start"))
        self.wiz_build_btn.clicked.connect(self._wiz_build)
        btn_row.addWidget(self.wiz_build_btn)
        note = _muted(build_card, tr.t("wizard.build.note"))
        note.setWordWrap(True)
        btn_row.addWidget(note, 1)
        bv.addLayout(btn_row)
        self.wiz_progress = AppleProgressBar()
        self.wiz_progress.setRange(0, 100)
        self.wiz_progress.setVisible(False)
        bv.addWidget(self.wiz_progress)
        self.wiz_result = _val(build_card, "")
        self.wiz_result.setWordWrap(True)
        self.wiz_result.setVisible(False)
        bv.addWidget(self.wiz_result)
        self.wiz_log_title = _h2(build_card, tr.t("wizard.build.log_title"))
        self.wiz_log_title.setVisible(False)
        bv.addWidget(self.wiz_log_title)
        self.wiz_log = QPlainTextEdit()
        self.wiz_log.setReadOnly(True)
        self.wiz_log.setPlaceholderText(tr.t("wizard.build.log_placeholder"))
        self.wiz_log.setMaximumHeight(210)
        self.wiz_log.setVisible(False)
        bv.addWidget(self.wiz_log)
        row = QHBoxLayout()
        self.wiz_open_btn = QPushButton(tr.t("wizard.build.open"))
        self.wiz_open_btn.setObjectName("ghost")
        self.wiz_open_btn.setVisible(False)
        self.wiz_open_btn.clicked.connect(self._wiz_open_folder)
        row.addWidget(self.wiz_open_btn)
        self.wiz_usb_btn = QPushButton(tr.t("wizard.build.to_usb"))
        self.wiz_usb_btn.setObjectName("ghost")
        self.wiz_usb_btn.setVisible(False)
        self.wiz_usb_btn.clicked.connect(self._wiz_to_usb)
        row.addWidget(self.wiz_usb_btn)
        row.addStretch()
        bv.addLayout(row)
        lay.addWidget(build_card)
        lay.addStretch()
        return widget

    def _wiz_toggle_log(self, visible: bool) -> None:
        for name in ("wiz_log_title", "wiz_log"):
            widget = getattr(self, name, None)
            if widget is not None:
                widget.setVisible(bool(visible))
    def _wiz_fill_smbios(self):
        """Модели SMBIOS в мастере — под платформу выбранного железа."""
        panel = getattr(self, "wiz_options", None)
        if panel is None:
            return
        panel.refresh_smbios()
        state = self._wiz_state()
        index = panel.smbios.findData(str(state.get("smbios_model") or ""))
        panel.smbios.setCurrentIndex(index if index >= 0 else 0)

    def _wiz_show(self, step: int):
        state = self._wiz_state()
        step = max(0, min(step, self.wiz_stack.count() - 1))
        state["step"] = step
        self.wiz_stack.setCurrentIndex(step)
        for index, chip in enumerate(self.wiz_chips):
            chip.setProperty("active", "true" if index == step else "false")
            chip.style().unpolish(chip)
            chip.style().polish(chip)
        self.wiz_back.setVisible(step > 0)
        self.wiz_next.setVisible(step < self.wiz_stack.count() - 1)
        if step == 0:
            self._wiz_scan_ready(bool(state.get("profile")))
        elif step == 1:
            self._wiz_fill_macos()
        elif step == 2:
            self._wiz_fill_target()
        elif step == 3:
            self._wiz_build_mode_options()
        elif step == 4:
            self._wiz_build_wifi_options()
        elif step == 5:
            self._wiz_fill_options()
        elif step == 6:
            self._wiz_fill_summary()
        self._wiz_update_hint()
    def _wiz_back(self):
        self._wiz_show(self._wiz_state()["step"] - 1)
    def _wiz_next(self):
        state = self._wiz_state()
        step = state["step"]
        if step == 0 and not state.get("profile"):
            self.wiz_hint.setText(tr.t("wizard.hw.need_scan"))
            return
        if step == 1 and not state.get("macos"):
            self.wiz_hint.setText(tr.t("wizard.macos.need"))
            return
        if step == 2 and not (state.get("device") or state.get("folder")):
            self.wiz_hint.setText(tr.t("wizard.target.need"))
            return
        self._wiz_show(step + 1)
    def _wiz_update_hint(self):
        label = getattr(self, "wiz_hint", None)
        if label is None:
            return
        state = self._wiz_state()
        step = state["step"]
        text = ""
        if step == 0:
            text = tr.t("wizard.hint.hw") if state.get("profile") else tr.t("wizard.hint.scan")
        elif step == 1:
            text = tr.t("wizard.hint.macos")
        elif step == 2:
            text = tr.t("wizard.hint.target")
        elif step == 3:
            kind = self._wiz_mode_kind()
            mode = str(state.get("mode") or ("full" if kind == "usb" else "folder_new"))
            hint_key = f"wizard.mode.{mode}_hint"
            if mode in ("full", "formatted", "repair", "folder_new", "folder_replace"):
                text = tr.t(hint_key)
        elif step == 4:
            text = tr.t("wizard.wifi.hint")
            profile = state.get("profile")
            net = getattr(profile, "net", None) if profile is not None else None
            chip = (getattr(net, "wifi_chipset", "") or "").lower()
            if chip and chip != "intel":
                if chip in ("mediatek", "realtek", "qualcomm"):
                    text = tr.t("wizard.wifi.hint_none")
                else:
                    text = tr.t("wizard.wifi.hint_ready")
        elif step == 5:
            text = tr.t("wizard.hint.options")
        label.setText(text)
    def _wiz_fill_hw(self):
        layout = getattr(self, "wiz_hw_rows", None)
        if layout is None:
            return
        self._clear_layout(layout)
        state = self._wiz_state()
        rows = hardware_rows(state.get("profile"), state.get("macos") or "")
        self.wiz_hw_empty.setVisible(not rows)
        for item in rows:
            row = QWidget()
            rl = QVBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(2)
            top = QHBoxLayout()
            top.setContentsMargins(0, 0, 0, 0)
            top.setSpacing(10)
            name = QLabel(tr.t(item["key"]), row)
            name.setObjectName("kv")
            name.setMinimumWidth(130)
            top.addWidget(name)
            value = _val(row, item["value"])
            value.setWordWrap(True)
            top.addWidget(value, 1)
            rl.addLayout(top)
            note = item.get("note") or ""
            if note:
                hint = tr.t(note) if note.startswith("hw.") else note
                note_label = _muted(row, hint)
                note_label.setWordWrap(True)
                rl.addWidget(note_label)
            layout.addWidget(row)
    def _wiz_fill_macos(self):
        layout = getattr(self, "wiz_macos_box", None)
        if layout is None:
            return
        self._clear_layout(layout)
        state = self._wiz_state()
        profile = state.get("profile")
        if profile is None:
            self.wiz_macos_hint.setText(tr.t("wizard.macos.no_profile"))
            return
        from ..knowledge.mac_range import ORDER as MACOS_ORDER
        from ..knowledge.oc_platforms import BUILDABLE_MACOS, max_macos_for
        # Потолок — та же функция, что у сборки: у AMD и Skylake-X он выше,
        # чем «поколение по таблице», и список версий расходился с результатом.
        ceiling = max_macos_for(profile)
        order = list(MACOS_ORDER)

        def rank(name: str) -> int:
            low = (name or "").lower()
            return next((i for i, item in enumerate(order) if item.lower() in low), -1)

        limit = rank(ceiling)
        self.wiz_macos_hint.setText(tr.t("wizard.macos.hint").format(max=ceiling))
        for entry in BUILDABLE_MACOS:
            name = entry.get("name", "")
            if limit >= 0 and rank(name) > limit:
                continue
            desc = f"{entry.get('version', '')} · {entry.get('release', '')}"
            if rank(name) == limit:
                desc += " · " + tr.t("wizard.macos.max")
            ver = str(entry.get("version") or "")
            btn = self._wiz_option(None, layout, "macos", name,
                                   f"{name} ({ver})" if ver else name, desc)
            btn.setChecked(state.get("macos") == name)
    def _wiz_fill_target(self):
        layout = getattr(self, "wiz_target_box", None)
        if layout is None:
            return
        self._clear_layout(layout)
        state = self._wiz_state()
        devices = list(getattr(self, "usb_devices", []) or [])
        for device in devices:
            letter = getattr(device, "letter", "") or ""
            size = getattr(device, "size", "") or ""
            model = getattr(device, "model", "") or getattr(device, "label", "") or "USB"
            title = f"{letter or 'RAW'} · {model}"
            btn = self._wiz_option(None, layout, "device", str(getattr(device, "device", "")),
                                   title, size)
            btn.setChecked(state.get("device") == str(getattr(device, "device", "")))
        if state.get("folder"):
            btn = self._wiz_option(None, layout, "folder", state["folder"],
                                   tr.t("wizard.target.folder_ready"), state["folder"])
            btn.setChecked(True)
        if not devices and not state.get("folder"):
            empty = _muted(None, tr.t("wizard.target.empty"))
            empty.setWordWrap(True)
            layout.addWidget(empty)
        elif state.get("folder"):
            state["kind"] = "folder"
    def _wiz_fill_summary(self):
        layout = getattr(self, "wiz_sum_rows", None)
        if layout is None:
            return
        self._clear_layout(layout)
        state = self._wiz_state()
        profile = state.get("profile")
        self._fill_badges(getattr(self, "wiz_badges", None), profile)
        if profile is None:
            return
        smbios = ""
        try:
            from ..knowledge.kexts import smbios_model_for
            chosen = str(state.get("smbios_model") or "")
            smbios = chosen or smbios_model_for(profile, state.get("macos") or "")
        except Exception:
            smbios = ""
        rows = [
            ("wizard.sum.macos", state.get("macos") or "—"),
            ("wizard.sum.target", self._wiz_target_label()),
            ("wizard.sum.mode", tr.t("wizard.mode." + str(state.get("mode") or "full"))),
            ("wizard.sum.wifi", tr.t("wizard.wifi." + str(state.get("wifi") or "itlwm"))),
            ("hw.smbios", smbios or "—"),
        ]
        dual = str(state.get("dual_boot") or "")
        if dual:
            rows.append(("wizard.sum.dual", tr.t("wizard.options.dual." + dual)))
        if state.get("disable_dgpu"):
            rows.append(("wizard.sum.dgpu", tr.t("wizard.sum.dgpu_off")))
        gui_on = bool(state.get("gui_picker")) or bool(state.get("themes"))
        rows.append(("wizard.sum.gui",
                     tr.t("wizard.sum.gui_on" if gui_on else "wizard.sum.gui_off")))
        if state.get("usb_toolbox"):
            usb_mode = str(state.get("usb_mode") or "auto")
            if usb_mode == "manual":
                ports = state.get("usb_ports")
                value = (tr.t("wizard.sum.usb_manual_count").format(count=len(ports))
                         if ports else tr.t("wizard.sum.usb_manual_empty"))
            else:
                value = tr.t("usbmap.mode_auto")
            rows.append(("usbmap.ports_title", value))
        if state.get("thunderbolt"):
            rows.append(("build.thunderbolt", tr.t("wizard.sum.tb_on")))
        for key, value in rows:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            name = QLabel(tr.t(key), row)
            name.setObjectName("kv")
            name.setMinimumWidth(130)
            rl.addWidget(name)
            text = _val(row, value)
            text.setWordWrap(True)
            rl.addWidget(text, 1)
            layout.addWidget(row)
        if hasattr(self, "wiz_log"):
            self._wiz_toggle_log(bool(self.wiz_log.toPlainText().strip()))
        if hasattr(self, "wiz_result"):
            self.wiz_result.setVisible(bool(self.wiz_result.text().strip()))
    def _wiz_target_label(self) -> str:
        state = self._wiz_state()
        if state.get("kind") == "folder" and state.get("folder"):
            # Показываем реальную папку сборки, а не выбранную: в режиме
            # «новая подпапка» EFI ложится внутрь HackicLab-EFI-дата.
            return str(self._wiz_planned_target())
        for device in getattr(self, "usb_devices", []) or []:
            if str(getattr(device, "device", "")) == str(state.get("device")):
                letter = getattr(device, "letter", "") or "RAW"
                model = getattr(device, "model", "") or getattr(device, "label", "") or "USB"
                return f"{letter} · {model}"
        return "—"
    def _wiz_scan_ready(self, ready: bool):
        widget = getattr(self, "wiz_scan_next", None)
        if widget is not None:
            widget.setVisible(bool(ready))

    def _wiz_open_manual(self):
        """Переход в ручную сборку: форма заполняется кнопкой «Взять из сканирования»."""
        self._go_page(self.page_build)
        if hasattr(self, "_manual_update_scan_hint"):
            self._manual_update_scan_hint()

    def _wiz_scan(self):
        if getattr(self, "_worker_scan", None) and self._worker_scan.isRunning():
            return
        self._wiz_scan_ready(False)
        self.wiz_scan_btn.setEnabled(False)
        self.wiz_scan_bar.setVisible(True)
        self._worker_scan = ScanWorker()
        self._worker_scan.done.connect(self._wiz_scan_done)
        self._worker_scan.failed.connect(self._wiz_scan_failed)
        self._worker_scan.start()
    def _wiz_scan_done(self, profile):
        self.wiz_scan_btn.setEnabled(True)
        self.wiz_scan_bar.setVisible(False)
        self._wiz_state()["profile"] = profile
        self._wiz_fill_options()
        self._scan_done(profile)
        self._wiz_fill_hw()
        self._wiz_scan_ready(True)
        self._wiz_update_hint()
    def _wiz_scan_failed(self, err):
        self.wiz_scan_btn.setEnabled(True)
        self.wiz_scan_bar.setVisible(False)
        self._wiz_scan_ready(bool(self._wiz_state().get("profile")))
        QMessageBox.critical(self, tr.t("wizard.title"), str(err))
    def _wiz_refresh_usb(self):
        if getattr(self, "usb_list_worker", None) and self.usb_list_worker.isRunning():
            return
        self.wiz_usb_refresh_btn.setEnabled(False)
        self.usb_list_worker = UsbListWorker(self)
        self.usb_list_worker.done.connect(self._wiz_usb_devices)
        self.usb_list_worker.failed.connect(
            lambda err: self.wiz_hint.setText(str(err)))
        self.usb_list_worker.finished.connect(
            lambda: self.wiz_usb_refresh_btn.setEnabled(True))
        self.usb_list_worker.start()
    def _wiz_usb_devices(self, devices: list):
        self.usb_devices = devices or []
        self._wiz_fill_target()
    def _wiz_pick_folder(self):
        # Повторный клик открывал второй диалог: путь вводился в одном окне,
        # а подтверждался пустой в другом, и выбор «терялся».
        if getattr(self, "_wiz_folder_busy", False):
            return
        self._wiz_folder_busy = True
        try:
            folder = QFileDialog.getExistingDirectory(
                self, tr.t("wizard.target.folder"))
        finally:
            self._wiz_folder_busy = False
        folder = (folder or "").strip()
        if not folder or not Path(folder).is_dir():
            return
        state = self._wiz_state()
        if state.get("folder") == folder and state.get("kind") == "folder":
            return
        state["folder"] = folder
        state["kind"] = "folder"
        state["device"] = ""
        state["mode"] = self._wiz_default_mode()
        self._wiz_fill_target()
        self._wiz_build_mode_options()
        self._wiz_update_hint()
    def _wiz_target_dir(self) -> Path:
        state = self._wiz_state()
        import time

        stamp = time.strftime("%Y%m%d-%H%M")
        kind = str(state.get("kind") or "")
        folder = str(state.get("folder") or "")
        mode = str(state.get("mode") or "")
        if kind == "folder" and folder:
            base = _efi_root_for(folder)
            # По умолчанию не трогаем то, что уже лежит в папке: собираем
            # EFI в новую подпапку. Замена внутри папки — отдельный выбор.
            if mode == "folder_replace":
                return base
            return base / f"HackicLab-EFI-{stamp}"
        return Path.home() / "Documents" / f"HackicLab-EFI-{stamp}"

    def _wiz_planned_target(self) -> Path:
        """Куда именно ляжет EFI — то же значение в сводке и в сборке.

        Путь с меткой времени считался дважды (в сводке и при сборке), и на
        границе минуты они расходились: пользователь видел одну папку, а EFI
        появлялся в другой.
        """
        state = self._wiz_state()
        key = (str(state.get("kind") or ""), str(state.get("folder") or ""),
               str(state.get("mode") or ""))
        cached = getattr(self, "_wiz_target_cache", None)
        if cached and cached[0] == key:
            return cached[1]
        path = self._wiz_target_dir()
        self._wiz_target_cache = (key, path)
        return path
    def _wiz_build(self):
        if getattr(self, "_worker_wiz", None) and self._worker_wiz.isRunning():
            return
        state = self._wiz_state()
        profile = state.get("profile")
        if profile is None:
            QMessageBox.information(self, tr.t("wizard.title"), tr.t("wizard.hw.need_scan"))
            return
        panel = getattr(self, "wiz_options", None)
        if panel is not None:
            self._wiz_options_changed()
        opts = BuildOptions(
            **(panel.build_kwargs() if panel is not None else {}),
            disable_sip=True,
            wifi_kext_mode=str(state.get("wifi") or "itlwm"),
            target_macos=str(state.get("macos") or ""),
            netboot=netboot_options(),
        )
        target = self._wiz_planned_target()
        self._wiz_last_target = target
        # Замена EFI в папке — тоже перезапись: сначала копия старой EFI.
        if (state.get("kind") == "folder"
                and str(state.get("mode") or "") == "folder_replace"):
            existing = target / "EFI"
            if existing.is_dir():
                try:
                    from ..builder.usb_writer import backup_efi

                    where = backup_efi(existing)
                    self.wiz_log.appendPlainText(
                        tr.t("wizard.mode.folder_backup").format(path=where))
                except Exception as exc:
                    self.wiz_log.appendPlainText(f"[warn] backup: {exc}")
        plan = BuildPlan(profile=profile, options=opts)
        self._last_build_profile = profile
        self._last_build_options = opts
        self._last_build_smbios = plan.smbios
        self.wiz_log.clear()
        self._wiz_toggle_log(True)
        self.wiz_progress.setVisible(True)
        self.wiz_progress.setValue(0)
        self.wiz_result.setText("")
        self.wiz_result.setVisible(False)
        self.wiz_open_btn.setVisible(False)
        self.wiz_usb_btn.setVisible(False)
        self.wiz_build_btn.setEnabled(False)
        self._worker_wiz = BuildWorker(plan, target)
        self._worker_wiz.progress.connect(self._wiz_progress)
        self._worker_wiz.done.connect(self._wiz_done)
        self._worker_wiz.failed.connect(self._wiz_failed)
        self._worker_wiz.start()
    def _wiz_progress(self, percent: int, message: str):
        self.wiz_log.appendPlainText(f"[{percent:3d}%] {message}")
        self.wiz_log.verticalScrollBar().setValue(
            self.wiz_log.verticalScrollBar().maximum())
        self.wiz_progress.setValue(percent)
    def _wiz_done(self, res):
        self._last_build_result = res
        if hasattr(self, "_diag_refresh"):
            try:
                self._diag_refresh(silent=True)
            except Exception:
                pass
        self.wiz_build_btn.setEnabled(True)
        self.wiz_progress.setValue(100)
        ok = bool(getattr(res, "ok", False))
        root = getattr(res, "root", None) or getattr(self, "_wiz_last_target", None)
        if root:
            self.last_build_dir = Path(root)
            self._wiz_last_target = Path(root)
            try:
                self.val_last_label.setText(str(root))
            except Exception:
                pass
        self.wiz_result.setText(
            tr.t("wizard.build.ok") if ok else tr.t("wizard.build.fail"))
        self.wiz_result.setVisible(True)
        self.wiz_result.setProperty("tone", "ok" if ok else "err")
        self.wiz_result.style().unpolish(self.wiz_result)
        self.wiz_result.style().polish(self.wiz_result)
        self.wiz_open_btn.setVisible(bool(root))
        if self._wiz_state().get("kind") == "usb":
            self.wiz_usb_btn.setVisible(bool(root))
        errors = list(getattr(res, "errors", []) or [])
        for error in errors[:10]:
            self.wiz_log.appendPlainText(f"[err] {error}")
        warnings = list(getattr(res, "warnings", []) or [])
        for warning in warnings[:10]:
            self.wiz_log.appendPlainText(f"[warn] {warning}")
        missing = list(getattr(res, "stats", {}).get("kexts_missing", []) or [])
        if missing:
            # Молча собрать EFI без кекста GPU нельзя: NootRX и E1000e нет в
            # релизах GitHub, их пользователь добавляет вручную.
            self.wiz_log.appendPlainText(
                tr.t("build.log_kexts_missing").format(list=", ".join(missing)))
            try:
                from ..knowledge.kexts import KEXT_DB

                for name in missing:
                    entry = KEXT_DB.get(name)
                    url = str(getattr(entry, "manual_url", "") or "")
                    if url:
                        self.wiz_log.appendPlainText(
                            tr.t("wizard.build.kext_manual").format(name=name, url=url))
            except Exception:
                pass
            self.wiz_result.setText(
                tr.t("wizard.build.warn_missing").format(list=", ".join(missing)))
            self.wiz_result.setProperty("tone", "warn")
            self.wiz_result.style().unpolish(self.wiz_result)
            self.wiz_result.style().polish(self.wiz_result)
        if root:
            self.wiz_log.appendPlainText(tr.t("wizard.build.saved").format(path=root))
        for line in (getattr(res, "log", []) or [])[-40:]:
            self.wiz_log.appendPlainText(line)
        self._wiz_toggle_log(True)
    def _wiz_failed(self, err):
        self.wiz_build_btn.setEnabled(True)
        self.wiz_progress.setVisible(False)
        self.wiz_result.setText(str(err))
        self.wiz_result.setVisible(True)
        self.wiz_result.setProperty("tone", "err")
        self.wiz_result.style().unpolish(self.wiz_result)
        self.wiz_result.style().polish(self.wiz_result)
    def _wiz_open_folder(self):
        target = getattr(self, "_wiz_last_target", None)
        if target:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
    def _wiz_to_usb(self):
        state = self._wiz_state()
        target = getattr(self, "_wiz_last_target", None)
        if target:
            self.usb_source.setText(str(target))
        device = str(state.get("device") or "")
        index = self.usb_combo.findData(device) if device else -1
        if index >= 0:
            self.usb_combo.setCurrentIndex(index)
        # Режим записи, выбранный в мастере, переносим на вкладку записи:
        # иначе выбор «Полная/Formatted/Repair» ни на что не влиял.
        mode = str(state.get("mode") or "")
        mode_index = self.usb_mode.findData(mode) if mode else -1
        if mode_index >= 0 and mode_index != self.usb_mode.currentIndex():
            self.usb_mode.setCurrentIndex(mode_index)
        self._sync_recovery_version(str(state.get("macos") or ""))
        self._go_page(self.page_usb)
    def _badge(self, parent, text: str, tone: str) -> QLabel:
        badge = QLabel(text, parent)
        color = self._VENDOR_TONES.get(tone, self._VENDOR_TONES["other"])
        badge.setStyleSheet(
            f"background:{color}; color:#ffffff; border-radius:9px;"
            "padding:3px 10px; font-weight:600;")
        badge.setWordWrap(False)
        return badge
    def _badge_texts(self, profile) -> list[tuple[str, str]]:
        """Короткие подписи железа: CPU, GPU, аудиокодек."""
        items: list[tuple[str, str]] = []
        cpu = getattr(profile, "cpu", None)
        if cpu is not None and getattr(cpu, "name", ""):
            tone = "amd" if (getattr(cpu, "vendor", "") or "").lower() == "amd" else "intel"
            items.append((str(cpu.name), tone))
        for gpu in (getattr(profile, "dgpu", None), getattr(profile, "igpu", None)):
            name = getattr(gpu, "name", "") if gpu is not None else ""
            if not name:
                continue
            vendor = (getattr(gpu, "vendor", "") or "").lower()
            items.append((str(name), vendor if vendor in ("intel", "amd", "nvidia") else "other"))
        audio = getattr(profile, "audio", None)
        codec = getattr(audio, "codec", "") if audio is not None else ""
        if codec:
            items.append((str(codec), "audio"))
        return items
    def _fill_badges(self, layout, profile) -> None:
        if layout is None:
            return
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.deleteLater()
        if profile is None:
            return
        for text, tone_name in self._badge_texts(profile):
            layout.addWidget(self._badge(self, text, tone_name))
        layout.addStretch()
    def _make_searchable(self, combo) -> None:
        """Включает поиск по списку: набрал «Ryzen 5 3600» — выбрал строку.

        Обычный QComboBox прокручивается к текущему элементу, и мышью легко
        попасть в соседнее поколение. С completer выбор становится точным.
        """
        combo.setEditable(True)
        combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        completer = combo.completer()
        if completer is None:
            return
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)

    def _widen_combo_popup(self, combo) -> None:
        """Выпадающий список по ширине самой длинной подписи, а не поля."""
        view = combo.view()
        if view is None:
            return
        metrics = combo.fontMetrics()
        widest = max((metrics.horizontalAdvance(combo.itemText(i))
                      for i in range(combo.count())), default=0)
        view.setMinimumWidth(min(640, widest + 56))
    def _select_data(self, combo, value: str) -> bool:
        index = combo.findData(value)
        if index < 0:
            return False
        combo.setCurrentIndex(index)
        # Редактируемый комбобокс после программного выбора прокручен в конец
        # длинной подписи («… / 94350 (кесты)»); возвращаем курсор к началу.
        line = combo.lineEdit()
        if line is not None:
            line.setCursorPosition(0)
        return True

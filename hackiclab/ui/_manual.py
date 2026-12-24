"""Миксин ManualBuildMixin: методы главного окна (manual).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ..knowledge import manual_hw
from ._common import _h2, _muted, _val


class ManualBuildMixin:
    def _manual_update_scan_hint(self, loaded: bool = False) -> None:
        label = getattr(self, "manual_scan_hint", None)
        if label is None:
            return
        if loaded:
            key = "manual.scan_hint_loaded"
        elif getattr(self, "profile", None) is not None:
            key = "manual.scan_hint_ready"
        else:
            key = "manual.scan_hint_missing"
        label.setText(tr.t(key))

    def _manual_go_scan(self) -> None:
        if hasattr(self, "_wiz_show"):
            self._wiz_show(0)
        self._go_page(self.page_auto)

    def _manual_fill_cpus(self, laptop: bool, preferred: str = "") -> None:
        combo = getattr(self, "manual_cpu", None)
        if combo is None:
            return
        wanted = preferred or str(combo.currentData() or "")
        fallback = "intel-8kr" if laptop else "intel-8d"
        combo.blockSignals(True)
        combo.clear()
        for option in manual_hw.cpu_options_for(laptop):
            combo.addItem(manual_hw.ui_title(option.title, tr.current), option.key)
        index = combo.findData(wanted)
        if index < 0:
            index = combo.findData(fallback)
        combo.setCurrentIndex(max(0, index))
        combo.blockSignals(False)

    def _manual_fill_gpus(self, laptop: bool, preferred: str = "") -> None:
        combo = getattr(self, "manual_gpu", None)
        if combo is None:
            return
        wanted = preferred or str(combo.currentData() or "")
        combo.blockSignals(True)
        combo.clear()
        for option in manual_hw.gpu_options_for(laptop):
            combo.addItem(manual_hw.ui_title(option.title, tr.current), option.key)
        index = combo.findData(wanted)
        combo.setCurrentIndex(max(0, index))
        combo.blockSignals(False)

    def _manual_laptop_changed(self, laptop: bool) -> None:
        current = manual_hw.CPU_BY_KEY.get(str(self.manual_cpu.currentData() or ""))
        preferred = ""
        if current is not None:
            if current.vendor == "amd":
                preferred = "amd-zen2m" if laptop else "amd-zen2d"
            else:
                preferred = "intel-8kr" if laptop else "intel-8d"
        self._manual_fill_cpus(bool(laptop), preferred)
        self._manual_fill_gpus(bool(laptop))
        self.manual_touchpad.setEnabled(bool(laptop))
        if laptop:
            if str(self.manual_touchpad.currentData() or "") == "none":
                self._select_data(self.manual_touchpad, "ps2")
        else:
            self._select_data(self.manual_touchpad, "none")
        self._manual_refresh()

    def _manual_from_scan(self) -> None:
        """Заполняет ручную форму железом из последнего сканирования."""
        profile = getattr(self, "profile", None)
        if profile is None:
            self._manual_update_scan_hint()
            self.statusBar().showMessage(tr.t("manual.need_scan"), 6000)
            return
        cpu = getattr(profile, "cpu", None)
        laptop = profile.platform == "laptop"
        self.manual_laptop.blockSignals(True)
        self.manual_laptop.setChecked(laptop)
        self.manual_laptop.blockSignals(False)
        self.manual_touchpad.setEnabled(laptop)
        self.manual_cores.setValue(max(2, min(64, int(getattr(cpu, "core_count", 0) or getattr(cpu, "cores", 4) or 4))))
        key = manual_hw.cpu_option_key_for(cpu, laptop=laptop) if cpu is not None else ""
        self._manual_fill_cpus(laptop, key)
        self._manual_fill_gpus(laptop)

        gpu = getattr(profile, "dgpu", None) or getattr(profile, "igpu", None)
        gpu_key = ""
        if gpu is not None:
            vendor_gpu = (getattr(gpu, "vendor", "") or "").lower()
            device = (getattr(gpu, "device_id", "") or "").lower().replace("0x", "")
            if vendor_gpu in ("amd", "nvidia"):
                # сначала точный device-id (RX 580 2048SP), потом общий вендор
                gpu_key = device if device and self.manual_gpu.findData(device) >= 0 \
                    else vendor_gpu
            elif device and self.manual_gpu.findData(device) >= 0:
                gpu_key = device
        if gpu_key:
            self._select_data(self.manual_gpu, gpu_key)

        audio = getattr(profile, "audio", None)
        if audio is not None and getattr(audio, "codec", ""):
            self.manual_audio.setText(str(audio.codec))

        eth = (getattr(getattr(profile, "net", None), "eth_chipset", "") or "").lower()
        if self.manual_eth.findData(eth) < 0:
            eth = ""
        self._select_data(self.manual_eth, eth)

        net = getattr(profile, "net", None)
        option = manual_hw.wifi_option_for_profile(net)
        wifi = option.key if option is not None else ""
        if self.manual_wifi.findData(wifi) < 0:
            wifi = ""
        self._select_data(self.manual_wifi, wifi)

        touch = str(getattr(profile, "touchpad_type", "") or "none")
        if not laptop or self.manual_touchpad.findData(touch) < 0:
            touch = "ps2" if laptop else "none"
        self._select_data(self.manual_touchpad, touch)

        storage = getattr(profile, "storage", None)
        if storage is not None:
            self.manual_nvme.setChecked(bool(getattr(storage, "nvme_present", False)))
        self.manual_tb.setChecked(bool(getattr(profile, "has_thunderbolt", False)))
        model = str(getattr(profile, "tb_model", "") or "")
        idx = self.manual_tb_model.findData(model) if model else -1
        if idx < 0 and model:
            idx = self.manual_tb_model.findText(model)
        self.manual_tb_model.setCurrentIndex(idx if idx >= 0 else 0)
        self._manual_refresh()
        self._manual_update_scan_hint(loaded=True)
        if getattr(net, "wifi_inactive", False) and self.manual_scan_hint is not None:
            self.manual_scan_hint.setText(
                self.manual_scan_hint.text() + " " + tr.t("hw.wifi.inactive"))
        else:
            missing = getattr(net, "missing_wifi", None) or []
            from ..knowledge.wifi_bt import is_unsupported
            if (missing and self.manual_scan_hint is not None
                    and (not wifi or is_unsupported(
                        wifi, getattr(net, "wifi_name", "")))):
                self.manual_scan_hint.setText(
                    self.manual_scan_hint.text() + " "
                    + tr.t("hw.wifi.missing").format(name=missing[0]))

    def _build_manual(self):
        # Страница встроена в «Ручную сборку» как шаг 1, поэтому без своего
        # заголовка и внешних отступов: их уже даёт страница-хозяин.
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(10)
        scan_row = QHBoxLayout()
        from_scan = QPushButton(tr.t("manual.from_scan"))
        from_scan.clicked.connect(self._manual_from_scan)
        scan_row.addWidget(from_scan)
        self.manual_scan_hint = _muted(page, "")
        self.manual_scan_hint.setWordWrap(True)
        scan_row.addWidget(self.manual_scan_hint, 1)
        self.manual_go_scan_btn = QPushButton(tr.t("manual.go_scan"))
        self.manual_go_scan_btn.setObjectName("ghost")
        self.manual_go_scan_btn.clicked.connect(self._manual_go_scan)
        scan_row.addWidget(self.manual_go_scan_btn)
        v.addLayout(scan_row)

        cols = QHBoxLayout()
        cols.setSpacing(18)
        form = QVBoxLayout()
        form.setSpacing(8)
        cols.addLayout(form, 3)

        self.manual_cpu = QComboBox()
        for option in manual_hw.cpu_options_for(False):
            self.manual_cpu.addItem(manual_hw.ui_title(option.title, tr.current), option.key)
        default_index = self.manual_cpu.findData("intel-8d")
        if default_index >= 0:
            self.manual_cpu.setCurrentIndex(default_index)
        self._make_searchable(self.manual_cpu)
        self.manual_cpu.currentIndexChanged.connect(self._manual_refresh)
        self._manual_field(page, form, "manual.cpu", self.manual_cpu)

        row = QHBoxLayout()
        self.manual_laptop = QCheckBox(tr.t("manual.laptop"))
        self.manual_laptop.toggled.connect(self._manual_laptop_changed)
        row.addWidget(self.manual_laptop)
        row.addSpacing(12)
        row.addWidget(QLabel(tr.t("manual.cores")))
        self.manual_cores = QSpinBox()
        self.manual_cores.setRange(2, 64)
        self.manual_cores.setValue(4)
        self.manual_cores.valueChanged.connect(self._manual_refresh)
        row.addWidget(self.manual_cores)
        row.addStretch()
        form.addLayout(row)

        self.manual_gpu = QComboBox()
        for option in manual_hw.gpu_options_for(False):
            self.manual_gpu.addItem(manual_hw.ui_title(option.title, tr.current), option.key)
        self._make_searchable(self.manual_gpu)
        self.manual_gpu.currentIndexChanged.connect(self._manual_refresh)
        # Отключение дискретной видеокарты — рядом с выбором графики,
        # как чекбокс «Нативный интерфейс» у Wi-Fi.
        gpu_row = QWidget(page)
        gpu_lay = QHBoxLayout(gpu_row)
        gpu_lay.setContentsMargins(0, 0, 0, 0)
        gpu_lay.addWidget(self.manual_gpu, 1)
        self.manual_dgpu_off = QCheckBox(tr.t("manual.dgpu_off"))
        self.manual_dgpu_off.setToolTip(tr.t("wizard.options.dgpu_desc"))
        self.manual_dgpu_off.toggled.connect(self._manual_refresh)
        gpu_lay.addWidget(self.manual_dgpu_off)
        self._manual_field(page, form, "manual.gpu", gpu_row)

        self.manual_audio = QLineEdit()
        self.manual_audio.setPlaceholderText(tr.t("manual.audio_ph"))
        self.manual_audio.textChanged.connect(self._manual_refresh)
        self._manual_field(page, form, "manual.audio", self.manual_audio)

        self.manual_eth = QComboBox()
        for value, title in manual_hw.ETHERNET_OPTIONS:
            self.manual_eth.addItem(manual_hw.ui_title(title, tr.current), value)
        self._make_searchable(self.manual_eth)
        self.manual_eth.currentIndexChanged.connect(self._manual_refresh)
        self._manual_field(page, form, "manual.eth", self.manual_eth)

        self.manual_wifi = QComboBox()
        self._fill_wifi_combo(self.manual_wifi)
        self._make_searchable(self.manual_wifi)
        self._widen_combo_popup(self.manual_wifi)
        self.manual_wifi.currentIndexChanged.connect(self._manual_refresh)
        # Режим Intel Wi-Fi: справа от списка — галочка нативного интерфейса
        # (AirportItlwm подробно описан в подсказке при наведении).
        wifi_row = QWidget(page)
        wifi_lay = QHBoxLayout(wifi_row)
        wifi_lay.setContentsMargins(0, 0, 0, 0)
        wifi_lay.addWidget(self.manual_wifi, 1)
        self.opt_airport = QCheckBox(tr.t("build.wifi_airport_native"))
        self.opt_airport.setToolTip(tr.t("build.wifi_airport_desc"))
        self.opt_airport.toggled.connect(self._manual_refresh)
        wifi_lay.addWidget(self.opt_airport)
        self._manual_field(page, form, "manual.wifi", wifi_row)

        self.manual_touchpad = QComboBox()
        for value, title in manual_hw.TOUCHPAD_OPTIONS:
            self.manual_touchpad.addItem(manual_hw.ui_title(title, tr.current), value)
        self.manual_touchpad.setEnabled(False)
        none_index = self.manual_touchpad.findData("none")
        if none_index >= 0:
            self.manual_touchpad.setCurrentIndex(none_index)
        self._make_searchable(self.manual_touchpad)
        self.manual_touchpad.currentIndexChanged.connect(self._manual_refresh)
        self._manual_field(page, form, "manual.touchpad", self.manual_touchpad)

        other = QHBoxLayout()
        self.manual_nvme = QCheckBox(tr.t("manual.nvme"))
        self.manual_nvme.setChecked(True)
        self.manual_nvme.toggled.connect(self._manual_refresh)
        other.addWidget(self.manual_nvme)
        other.addStretch()
        form.addLayout(other)

        # Thunderbolt: список моделей и галочка с подсказкой в конце строки.
        tb_row = QWidget(page)
        tb_lay = QHBoxLayout(tb_row)
        tb_lay.setContentsMargins(0, 0, 0, 0)
        self.manual_tb_model = QComboBox()
        self.manual_tb_model.addItem(tr.t("manual.tb_auto"), "")
        from ..knowledge.thunderbolt import CONTROLLERS
        for controller in CONTROLLERS:
            self.manual_tb_model.addItem(controller.name, controller.key)
        self._make_searchable(self.manual_tb_model)
        self.manual_tb_model.currentIndexChanged.connect(self._manual_refresh)
        tb_lay.addWidget(self.manual_tb_model, 1)
        self.manual_tb = QCheckBox(tr.t("manual.tb"))
        self.manual_tb.setToolTip(tr.t("build.thunderbolt_desc"))
        self.manual_tb.toggled.connect(self._manual_refresh)
        tb_lay.addWidget(self.manual_tb)
        self._manual_field(page, form, "manual.tb_row", tb_row)

        self.manual_smbios = QComboBox()
        self._make_searchable(self.manual_smbios)
        self.manual_smbios.currentIndexChanged.connect(self._manual_refresh)
        self._manual_field(page, form, "manual.smbios", self.manual_smbios)

        self.manual_result = _val(page, "")
        self.manual_result.setWordWrap(True)
        form.addWidget(self.manual_result)
        form.addStretch()

        review_card = self._card(page)
        rv = QVBoxLayout(review_card)
        rv.setContentsMargins(16, 12, 16, 12)
        rv.addWidget(_h2(page, tr.t("manual.review")))
        self.manual_review_box = QVBoxLayout()
        self.manual_review_box.setSpacing(6)
        rv.addLayout(self.manual_review_box)
        rv.addStretch()
        cols.addWidget(review_card, 2, Qt.AlignmentFlag.AlignTop)
        v.addLayout(cols, 1)

        self._manual_refresh()
        self._manual_update_scan_hint()
        return page
    def _manual_field(self, page, layout, label_key: str, widget):
        row = QHBoxLayout()
        label = QLabel(tr.t(label_key), page)
        label.setObjectName("kv")
        label.setMinimumWidth(150)
        row.addWidget(label)
        row.addWidget(widget, 1)
        layout.addLayout(row)
    def _fill_wifi_combo(self, combo) -> None:
        """Список моделей Wi-Fi с заголовками групп (заголовки не выбираются)."""
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(
            manual_hw.wifi_ui_title(manual_hw.WIFI_MODEL_BY_KEY[""], tr.current), "")
        for group, options in manual_hw.wifi_ui_groups():
            combo.addItem(group)
            header = combo.model().item(combo.count() - 1)
            if header is not None:
                header.setEnabled(False)
            for option in options:
                combo.addItem(manual_hw.wifi_ui_title(option, tr.current), option.key)
        combo.blockSignals(False)

    def _manual_selection(self):
        return manual_hw.ManualSelection(
            cpu=str(self.manual_cpu.currentData() or "intel-8d"),
            laptop=self.manual_laptop.isChecked(),
            cores=self.manual_cores.value(),
            gpu=str(self.manual_gpu.currentData() or ""),
            audio_codec=self.manual_audio.text().strip(),
            ethernet=str(self.manual_eth.currentData() or ""),
            wifi=str(self.manual_wifi.currentData() or ""),
            nvme=self.manual_nvme.isChecked(),
            thunderbolt=self.manual_tb.isChecked(),
            tb_model=str(self.manual_tb_model.currentData() or ""),
            touchpad=str(self.manual_touchpad.currentData() or "ps2"),
        )
    def _manual_fill_smbios(self, profile):
        """Список моделей SMBIOS под платформу: ноутбук/AMD/Intel различаются."""
        combo = getattr(self, "manual_smbios", None)
        if combo is None:
            return
        current = str(combo.currentData() or "")
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(tr.t("manual.smbios_auto"), "")
        for model in manual_hw.smbios_options(profile):
            combo.addItem(model, model)
        index = combo.findData(current)
        combo.setCurrentIndex(index if index >= 0 else 0)
        combo.blockSignals(False)

    def _manual_refresh(self, *_args):
        if not hasattr(self, "manual_review_box"):
            return
        profile = manual_hw.build_profile(self._manual_selection())
        self.manual_profile = profile
        self._manual_fill_smbios(profile)
        if hasattr(self, "_refresh_tb_wifi_labels"):
            self._refresh_tb_wifi_labels()
        target = self._manual_target()
        override = str(self.manual_smbios.currentData() or "")
        mode = (self._wifi_kext_mode(profile)
                if hasattr(self, "_wifi_kext_mode") else "itlwm")
        self._manual_render(profile, manual_hw.review(
            profile, target, mode, smbios_override=override))
        # патчи зависят от железа и macOS — пересчитываем сразу после правки формы
        if hasattr(self, "_refresh_patches"):
            self._refresh_patches()
    def _manual_target(self) -> str:
        """Целевая macOS ручной сборки: единый селектор шага 2.

        Отдельного списка версий в шаге 1 нет: раньше их было два, и обзор
        с патчами считались по одному, а сборка шла по другому.
        """
        combo = getattr(self, "macos_combo", None)
        return str(combo.currentData() or "") if combo is not None else ""

    def _manual_render(self, profile, data):
        self._clear_layout(self.manual_review_box)
        platform_key = f"hw.platform.{data['platform']}"
        platform_text = tr.t(platform_key) if data["platform"] in (
            "laptop", "desktop", "mini", "workstation") else data["platform"]
        rows = [
            ("manual.r.gen", f"{data['generation']} · {data['codename']}"),
            ("manual.r.platform", platform_text),
            ("manual.r.max", data["max_macos"]),
            ("manual.r.smbios", data["smbios"] or "—"),
            ("manual.r.kexts", f"{data['kext_count']}: " + ", ".join(data["kexts"][:8])
             + ("…" if data["kext_count"] > 8 else "")),
            ("manual.r.ssdts", ", ".join(data["ssdts"]) or "—"),
        ]
        for key, value in rows:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            label = QLabel(tr.t(key), row)
            label.setObjectName("kv")
            label.setMinimumWidth(110)
            rl.addWidget(label)
            text = _val(row, value)
            text.setWordWrap(True)
            rl.addWidget(text, 1)
            self.manual_review_box.addWidget(row)
        for issue in data["issues"]:
            prefix = {"ok": "✔", "warn": "⚠", "err": "✖"}.get(issue["level"], "•")
            label = QLabel(f"{prefix} {manual_hw.ui_issue(issue['text'], tr.current)}",
                           self.manual_review_box.parentWidget())
            label.setWordWrap(True)
            label.setObjectName(issue["level"] if issue["level"] in ("ok", "warn", "err") else "muted")
            self.manual_review_box.addWidget(label)
    def _manual_open(self):
        target = getattr(self, "_manual_last_target", None)
        if target:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
    def _sync_recovery_version(self, target: str) -> None:
        """Ставит в «Записи на USB» ту же macOS, под которую собрана EFI.

        Иначе под Sonoma легко записать установщик Tahoe: EFI не загрузит
        чужой recovery.
        """
        combo = getattr(self, "usb_recovery_ver", None)
        name = (target or "").strip()
        if combo is None or not name:
            return
        for i in range(combo.count()):
            data = str(combo.itemData(i) or "")
            if name.lower() in data.lower() or data.lower() in name.lower():
                combo.setCurrentIndex(i)
                return

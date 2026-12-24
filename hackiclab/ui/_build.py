"""Миксин BuildPageMixin: методы главного окна (build).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..builder import BuildOptions, BuildPlan
from ..i18n import tr
from ..knowledge import manual_hw
from ._common import _efi_root_for, _h2, _muted, _val, netboot_options
from ._workers import BuildWorker, KextUpdateWorker
from .apple_progress import AppleProgressBar


class BuildPageMixin:
    def _build_build(self):
        page = QWidget()
        self._build_page = page
        v = QVBoxLayout(page); v.setContentsMargins(28, 24, 28, 24)
        self._page_header(page, v, "build.title")
        self._stat_tiles(page, v, [
            (tr.t("tile.build_kexts_v"), tr.t("tile.build_kexts")),
            (tr.t("tile.build_oc_v"), tr.t("tile.build_oc")),
            (tr.t("tile.build_check_v"), tr.t("tile.build_check")),
        ])

        # Шаг 1: железо вручную. Форма переехала сюда со страницы сканирования.
        v.addWidget(_h2(page, tr.t("manual.step_hw")))
        v.addWidget(self._build_manual())

        # Шаг 2: параметры сборки и журнал.
        v.addWidget(_h2(page, tr.t("manual.step_build")))

        main = QVBoxLayout(); main.setSpacing(12)
        v.addLayout(main, 1)

        # macOS version selection
        mb = QGroupBox(tr.t("build.macos"))
        mv = QVBoxLayout(mb)
        mrow = QHBoxLayout()
        self.macos_combo = QComboBox()
        from ..knowledge.oc_platforms import BUILDABLE_MACOS
        self.macos_combo.addItem(tr.t("build.macos_auto"), "")
        for mver in BUILDABLE_MACOS:
            # номер версии в подписи: по «15» ориентироваться проще, чем по имени
            self.macos_combo.addItem(
                f"{mver['name']} ({mver['version']})", mver["name"])
        # пометим подсказкой о возможной несовместимости (tooltip)
        mrow.addWidget(self.macos_combo, 1)
        mv.addLayout(mrow)
        mac_desc = _muted(page, tr.t("build.macos_desc")); mac_desc.setWordWrap(True)
        mv.addWidget(mac_desc)
        self.macos_incompat = _muted(page, ""); self.macos_incompat.setWordWrap(True)
        self.macos_incompat.setObjectName("warn")
        self.macos_incompat.setVisible(False)
        mv.addWidget(self.macos_incompat)
        # Диапазон macOS под железо: минимум, потолок и рекомендация с причинами в подсказке.
        self.macos_range = _muted(page, ""); self.macos_range.setWordWrap(True)
        mv.addWidget(self.macos_range)
        self.macos_combo.currentIndexChanged.connect(self._on_macos_change)
        self.macos_combo.currentIndexChanged.connect(
            lambda _i: self._refresh_patches())
        # обзор шага 1 считает совместимость по той же версии, что пойдёт в сборку
        self.macos_combo.currentIndexChanged.connect(
            lambda _i: self._manual_refresh())
        # macOS — до опций: от версии зависят SMBIOS, патчи и кексты,
        # поэтому её логично выбрать первой.
        main.addWidget(mb)

        # Общие опции: тот же блок, что и в мастере. В ручной сборке SMBIOS
        # и Thunderbolt живут в форме железа, поэтому панель их только читает.
        from .options_panel import OptionsPanel
        self.options_panel = OptionsPanel(
            page, smbios=False, thunderbolt=False, show_dgpu=False)
        self.options_panel.set_context(
            self._resolved_profile,
            lambda: self.macos_combo.currentData() or "",
            smbios_fn=lambda: str(getattr(getattr(self, "manual_smbios", None),
                                          "currentData", lambda: "")() or ""),
            thunderbolt_fn=lambda: bool(
                getattr(getattr(self, "manual_tb", None), "isChecked", lambda: False)()),
            dgpu_fn=lambda: bool(
                getattr(getattr(self, "manual_dgpu_off", None),
                        "isChecked", lambda: False)()),
        )
        # прежние имена остаются: на них завязаны сборка и тесты
        self.build_usb_map = self.options_panel.usb_map
        self.opt_usb = self.build_usb_map.enable_chk
        self.opt_gui = self.options_panel.gui_chk
        self.build_themes = self.options_panel.themes
        self.patch_auto = self.options_panel.patch_auto
        self.patch_manual = self.options_panel.patch_manual
        self.patch_list = self.options_panel.patch_list
        self.patch_report = self.options_panel.patch_report
        self.patch_copy_btn = self.options_panel.patch_copy_btn
        self.patch_refresh_btn = self.options_panel.patch_refresh_btn
        self._patch_checks = self.options_panel._patch_checks
        self.options_panel.changed.connect(self._on_options_changed)
        main.addWidget(self.options_panel)

        # destination with explicit button
        dest_card = self._card(page)
        dv = QVBoxLayout(dest_card)
        dv.addWidget(_h2(page, tr.t("build.pick")))
        dest_row = QHBoxLayout()
        self.build_dest = QLabel("—"); self.build_dest.setObjectName("muted")
        self.build_dest.setWordWrap(True)
        dest_row.addWidget(self.build_dest, 1)
        dest_btn = QPushButton(tr.t("analyze.browse"))
        dest_btn.clicked.connect(self._pick_build_dir)
        dest_row.addWidget(dest_btn)
        dv.addLayout(dest_row)
        dest_desc = _muted(page, tr.t("build.dest_desc")); dest_desc.setWordWrap(True)
        dv.addWidget(dest_desc)
        note = _muted(page, tr.t("build.note_online")); note.setWordWrap(True)
        note.setObjectName("ok")
        dv.addWidget(note)
        main.addWidget(dest_card)

        build_row = QHBoxLayout()
        build_btn = QPushButton(tr.t("build.button"))
        build_btn.clicked.connect(self._do_build)
        build_row.addWidget(build_btn)
        self.manual_open_btn = QPushButton(tr.t("manual.open"))
        self.manual_open_btn.setObjectName("ghost")
        self.manual_open_btn.setVisible(False)
        self.manual_open_btn.clicked.connect(self._manual_open)
        build_row.addWidget(self.manual_open_btn)
        self.kext_upd_btn = QPushButton(tr.t("build.kext_updates"))
        self.kext_upd_btn.setObjectName("ghost")
        self.kext_upd_btn.setToolTip(tr.t("build.kext_updates_desc"))
        self.kext_upd_btn.clicked.connect(self._check_kext_updates)
        build_row.addWidget(self.kext_upd_btn)
        build_row.addStretch()
        main.addLayout(build_row)

        self.manual_result = _val(page, "")
        self.manual_result.setWordWrap(True)
        main.addWidget(self.manual_result)

        self.build_progress = AppleProgressBar(); self.build_progress.setMaximum(0)
        self.build_progress.setVisible(False)
        main.addWidget(self.build_progress)

        lbl = _h2(page, tr.t("build.log"))
        main.addWidget(lbl)
        self.build_log = QPlainTextEdit(); self.build_log.setReadOnly(True); self.build_log.setMinimumHeight(160)
        self.build_log.setPlaceholderText(tr.t("common.log_placeholder"))
        main.addWidget(self.build_log, 1)

        # --- Почему так собрано (объяснение решений) ---
        rrow = QHBoxLayout()
        rrow.addWidget(_h2(page, tr.t("build.rationale")))
        rrow.addStretch()
        self.rationale_save_btn = QPushButton(tr.t("build.rationale_save"))
        self.rationale_save_btn.setObjectName("ghost")
        self.rationale_save_btn.setEnabled(False)
        self.rationale_save_btn.clicked.connect(self._save_rationale)
        rrow.addWidget(self.rationale_save_btn)
        main.addLayout(rrow)
        self.build_rationale = QPlainTextEdit(); self.build_rationale.setReadOnly(True)
        self.build_rationale.setMinimumHeight(140)
        self.build_rationale.setPlaceholderText(tr.t("build.rationale_empty"))
        main.addWidget(self.build_rationale, 1)
        return page
    def _wifi_airport_applicable(self, profile=None) -> bool:
        """AirportItlwm существует только для Intel и macOS ≤ Sonoma 14.4."""
        profile = profile or getattr(self, "manual_profile", None)
        if profile is None:
            return False
        chip = (getattr(getattr(profile, "net", None), "wifi_chipset", "") or "").lower()
        if chip != "intel":
            return False
        from ..knowledge.mac_range import index_of
        combo = getattr(self, "macos_combo", None)
        target = str(combo.currentData() or "") if combo is not None else ""
        if not target:
            try:
                from ..knowledge.oc_platforms import max_macos_for
                target = max_macos_for(profile)
            except Exception:
                target = ""
        limit = index_of("Sonoma")
        pos = index_of(target)
        return limit >= 0 and 0 <= pos <= limit

    def _wifi_kext_mode(self, profile=None) -> str:
        """itlwm/AirportItlwm: выбор автоматический, галочка только уточняет."""
        if (getattr(self, "opt_airport", None) is not None
                and self.opt_airport.isChecked()
                and self._wifi_airport_applicable(profile)):
            return "airport"
        return "itlwm"

    def _refresh_tb_wifi_labels(self):
        """Галочка AirportItlwm активна только для Intel и macOS ≤ Sonoma."""
        profile = getattr(self, "manual_profile", None)
        if not hasattr(self, "opt_airport"):
            return
        chip = (getattr(getattr(profile, "net", None), "wifi_chipset", "")
                or "").lower()
        # Галочка нативного интерфейса видна всегда, как и раньше; она меняет
        # режим только для Intel и macOS ≤ Sonoma, в остальных случаях неактивна.
        self.opt_airport.setVisible(True)
        applicable = self._wifi_airport_applicable(profile)
        self.opt_airport.setEnabled(applicable)
        if not applicable:
            self.opt_airport.setChecked(False)
        # Подсказка показывает, какой режим уйдёт в сборку сейчас.
        mode = ""
        if chip in ("mediatek", "realtek", "qualcomm", "broadcom"):
            mode = tr.t("build.wifi_no_driver") if chip != "broadcom" else ""
        if not mode and chip:
            if self._wifi_kext_mode(profile) == "airport":
                name = "AirportItlwm"
            elif chip == "intel":
                name = "itlwm + HeliPort"
            elif chip == "broadcom":
                name = "native / AirportBrcmFixup"
            elif chip:
                name = "native / ATH9KFixup"
            else:
                name = ""
            if name:
                mode = tr.t("build.wifi_auto").format(mode=name)
        tip = tr.t("build.wifi_airport_desc")
        if mode:
            tip = f"{tip}\n\n{mode}"
        self.opt_airport.setToolTip(tip)

    def _resolved_profile(self):
        """Профиль сборки: ручной выбор + UEFI-пути из последнего сканирования."""
        from ..knowledge import patches as patch_kb
        profile = getattr(self, "manual_profile", None) or manual_hw.build_profile(
            self._manual_selection())
        return patch_kb.merge_scan_paths(profile, getattr(self, "profile", None))

    def _patch_items(self):
        """План патчей для текущего профиля и целевой macOS."""
        from ..knowledge import patches as patch_kb
        try:
            profile = self._resolved_profile()
        except Exception:
            profile = None
        target = self.macos_combo.currentData() or ""
        if profile is None:
            return patch_kb, [], None, target
        return patch_kb, patch_kb.plan(profile, target), profile, target

    def _patch_ids(self):
        """None — «Авто» (всё нужное), иначе набор отмеченных id."""
        panel = getattr(self, "options_panel", None)
        if panel is None:
            return None
        return panel.patch_ids()

    def _refresh_mac_range(self):
        """Подпись с диапазоном macOS под железо; причины — в подсказке."""
        if not hasattr(self, "macos_range") or not hasattr(self, "macos_combo"):
            return
        from ..knowledge.mac_range import label, mac_range
        try:
            profile = self._resolved_profile()
        except Exception:
            profile = None
        if profile is None:
            self.macos_range.setText("")
            self.macos_range.setToolTip("")
            return
        rng = mac_range(profile, self.macos_combo.currentData() or "")
        self.macos_range.setText(tr.t("build.range").format(
            recommended=label(rng.recommended),
            lowest=label(rng.lowest),
            highest=label(rng.highest)))
        pick = 0 if tr.current == "ru" else 1
        self.macos_range.setToolTip("\n".join(r[pick] for r in rng.reasons))

    def _refresh_patches(self):
        """Пересобирает список патчей и отчёт: этим занимается общая панель."""
        panel = getattr(self, "options_panel", None)
        if panel is not None:
            panel.refresh_patches()
        self._refresh_mac_range()

    def page_build_owner(self):
        """Родитель для виджетов патчей (первая найденная страница)."""
        return self.build_log if hasattr(self, "build_log") else self

    def _render_patch_report(self):
        panel = getattr(self, "options_panel", None)
        if panel is not None:
            panel._render_report()

    def _copy_patch_report(self):
        panel = getattr(self, "options_panel", None)
        if panel is not None:
            QApplication.clipboard().setText(panel.patch_report.toPlainText())
        self.manual_result.setText(tr.t("patches.copied"))

    def _on_options_changed(self):
        """Опции поменялись: обновляем подписи, зависящие от них."""
        self._refresh_mac_range()

    def _do_build(self):
        if getattr(self, "_worker_build", None) and self._worker_build.isRunning():
            return
        dest = (self.build_dest.text() or "").strip()
        if dest in ("", "—"):
            self._pick_build_dir()
            dest = (self.build_dest.text() or "").strip()
            if dest in ("", "—"):
                QMessageBox.warning(self, "HackicLab", tr.t("build.pick"))
                return
        profile = self._resolved_profile()
        opts = BuildOptions(
            **self.options_panel.build_kwargs(),
            netboot=netboot_options(),
            wifi_kext_mode=self._wifi_kext_mode(profile),
            target_macos=self.macos_combo.currentData() or "",
        )
        plan = BuildPlan(profile=profile, options=opts)
        target = _efi_root_for(dest)
        self._manual_last_target = target
        self._last_build_profile = profile
        self.manual_result.setText("")
        self.manual_open_btn.setVisible(False)
        self._last_build_options = opts
        self._last_build_smbios = plan.smbios
        self._rationale_text = ""
        self.build_rationale.clear()
        self.rationale_save_btn.setEnabled(False)
        self.build_progress.setVisible(True)
        self.build_progress.setRange(0, 100)
        self.build_progress.setValue(0)
        self.build_log.clear()
        self.build_log.appendPlainText(tr.t("build.building"))
        self._worker_build = BuildWorker(plan, target)
        self._worker_build.progress.connect(self._build_progress)
        self._worker_build.done.connect(self._build_done)
        self._worker_build.failed.connect(self._build_failed)
        self._worker_build.start()
    def _build_progress(self, percent: int, message: str):
        """Живой журнал сборки: каждая строка появляется сразу, с процентом."""
        self.build_log.appendPlainText(f"[{percent:3d}%] {message}")
        self.build_log.verticalScrollBar().setValue(
            self.build_log.verticalScrollBar().maximum())
        self.build_progress.setValue(percent)
        self.statusBar().showMessage(message, 4000)
    def _build_done(self, res):
        self._last_build_result = res
        if hasattr(self, "_diag_refresh"):
            try:
                self._diag_refresh(silent=True)
            except Exception:
                pass
        self.build_progress.setValue(100)
        self.build_progress.setVisible(False)
        self.last_build_dir = Path(res.root) if res and res.root else None
        if self.last_build_dir:
            self.val_last_label.setText(str(self.last_build_dir))
        ok = bool(getattr(res, "ok", False))
        result = getattr(self, "manual_result", None)
        if result is not None:
            result.setText(tr.t("manual.build.ok") if ok else tr.t("manual.build.fail"))
            result.setProperty("tone", "ok" if ok else "err")
            result.style().unpolish(result)
            result.style().polish(result)
        open_btn = getattr(self, "manual_open_btn", None)
        if open_btn is not None:
            open_btn.setVisible(bool(self.last_build_dir))
        log = f"target: {res.root}\n" + "\n".join(getattr(res, "log", []) or [])
        if res.stats:
            log += f"\n\n--- {tr.t('build.log_summary')} ---"
            log += f"\nOpenCore: {res.stats.get('opencore', '—')}"
            kexts_done = res.stats.get("kexts_downloaded", []) or []
            log += "\n" + tr.t("build.log_kexts").format(
                count=len(kexts_done), list=", ".join(kexts_done))
            kexts_missing = res.stats.get("kexts_missing", []) or []
            if kexts_missing:
                log += "\n" + tr.t("build.log_kexts_missing").format(
                    list=", ".join(kexts_missing))
                try:
                    from ..knowledge.kexts import KEXT_DB

                    for name in kexts_missing:
                        entry = KEXT_DB.get(name)
                        url = str(getattr(entry, "manual_url", "") or "")
                        if url:
                            log += "\n" + tr.t("wizard.build.kext_manual").format(
                                name=name, url=url)
                except Exception:
                    pass
            log += f"\nSSDT: {', '.join(res.stats.get('ssdt_placed', []) or [])}"
            log += f"\nSMBIOS: {res.stats.get('smbios', '')}"
            # ocvalidate
            ocv_ok = res.stats.get("ocvalidate_ok")
            ocv_err = res.stats.get("ocvalidate_errors", [])
            ocv_warn = res.stats.get("ocvalidate_warnings", [])
            log += "\n\n--- ocvalidate ---"
            if ocv_ok is None:
                log += "\n" + tr.t("build.log_ocv_skipped")
            elif ocv_ok:
                log += "\n" + tr.t("build.log_ocv_ok")
            else:
                log += "\n" + tr.t("build.log_ocv_problems").format(
                    errors=len(ocv_err), warnings=len(ocv_warn))
                for e in ocv_err[:25]:
                    log += f"\n  [err] {e}"
                for w in ocv_warn[:15]:
                    log += f"\n  [warn] {w}"
        self.build_log.setPlainText(log)
        # --- объяснение решений ---
        self._render_rationale()
        self._sync_recovery_version(
            getattr(getattr(self, "_last_build_options", None), "target_macos", "") or "")
        # статус
        missing = (res.stats or {}).get("kexts_missing", []) or []
        if missing:
            if result is not None:
                result.setText(tr.t("wizard.build.warn_missing").format(
                    list=", ".join(missing)))
                result.setProperty("tone", "warn")
                result.style().unpolish(result)
                result.style().polish(result)
            self.statusBar().showMessage(
                tr.t("build.done_missing").format(list=", ".join(missing)), 8000)
        elif res.stats and res.stats.get("ocvalidate_ok") is False:
            self.statusBar().showMessage(
                tr.t("build.ocv_status_errors").format(
                    count=len(res.stats.get("ocvalidate_errors", []))), 6000)
        else:
            self.statusBar().showMessage(tr.t("build.done"), 4000)
    def _render_rationale(self):
        """Блок «Почему так собрано» по реально сгенерированному config.plist."""
        text = ""
        profile = getattr(self, "_last_build_profile", None) or self.profile
        if profile:
            try:
                from ..knowledge.rationale import explain, render
                decisions = explain(
                    profile,
                    getattr(self, "_last_build_options", None),
                    smbios=getattr(self, "_last_build_smbios", None),
                    lang=tr.current,
                )
                text = render(decisions)
            except Exception as e:
                text = f"rationale: {e}"
        self._rationale_text = text
        self.build_rationale.setPlainText(text)
        # Кнопка живая всегда, когда есть профиль: текст досчитается по клику,
        # иначе после перезапуска с сохранённым состоянием она оставалась серой.
        self.rationale_save_btn.setEnabled(bool(text.strip()) or bool(self.profile))
    def _import_kext(self):
        """Импорт кекста, которого нет в GitHub-релизах (NootRX, E1000e).

        Файл один раз кладётся в кэш, и все следующие сборки берут кекст
        оттуда — без повторных вопросов и без ручной раскладки по EFI.
        """
        from ..builder.kext_manual import import_path
        from ..knowledge.kexts import KEXT_DB

        path, _selected = QFileDialog.getOpenFileName(
            self, tr.t("build.kext_import_caption"), "",
            tr.t("build.kext_import_filter"))
        if not path:
            return
        src = Path(path)
        # имя кекста угадывается по имени файла: NootRX-2.0.0-RELEASE.zip
        name = max((key for key in KEXT_DB if key.lower() in src.name.lower()),
                   key=len, default=src.stem.split("-")[0])
        dst, msg = import_path(src, name)
        text = tr.t("build.kext_import_ok" if dst else "build.kext_import_fail").format(msg=msg)
        self.build_log.appendPlainText(text)
        if dst:
            self.statusBar().showMessage(text, 8000)
            QMessageBox.information(self, tr.t("build.kext_import"), text)
        else:
            self.statusBar().showMessage(text, 8000)
            QMessageBox.warning(self, tr.t("build.kext_import"),
                                text + "\n\n" + tr.t("build.kext_import_hint"))

    def _download_kext(self, name: str = "NootRX"):
        """Открывает в браузере официальную страницу кекста без GitHub-релизов.

        Скачать такой кекст за пользователя нельзя (Cloudflare, запрет автора на
        перепубликацию), поэтому кнопка ведёт на страницу загрузки: после неё
        сборка сама подхватывает архив из «Загрузок».
        """
        from ..knowledge.kexts import KEXT_DB

        entry = KEXT_DB.get(name)
        url = str(getattr(entry, "manual_url", "") or "") if entry else ""
        if not url and entry is not None and entry.repo:
            url = f"https://github.com/{entry.repo}"
        if not url:
            url = "https://chefkiss.dev/applehax/nootrx/"
        self.build_log.appendPlainText(
            tr.t("build.kext_download_log").format(name=name, url=url))
        self.statusBar().showMessage(
            tr.t("build.kext_download_status").format(name=name), 8000)
        QDesktopServices.openUrl(QUrl(url))

    def _check_kext_updates(self):
        """Сверяет кексты собранного EFI с последними релизами GitHub."""
        worker = getattr(self, "_worker_kext_upd", None)
        if worker is not None and worker.isRunning():
            return
        root = getattr(self, "last_build_dir", None)
        if not root:
            self.statusBar().showMessage(tr.t("build.ku_need_efi"), 6000)
            return
        self.kext_upd_btn.setEnabled(False)
        self.statusBar().showMessage(tr.t("build.ku_running"), 0)
        self._worker_kext_upd = KextUpdateWorker(Path(root))
        self._worker_kext_upd.done.connect(self._kext_updates_done)
        self._worker_kext_upd.failed.connect(self._kext_updates_failed)
        self._worker_kext_upd.start()

    def _kext_updates_done(self, states):
        self.kext_upd_btn.setEnabled(True)
        updates = [s for s in states if s.status == "update"]
        message = (tr.t("build.ku_done").format(updates=len(updates),
                                               total=len(states))
                   if updates else tr.t("build.ku_none").format(total=len(states)))
        lines = [message]
        for state in states:
            if state.status == "update":
                lines.append("  ↑ " + tr.t("build.ku_line").format(
                    name=state.name, installed=state.installed,
                    latest=state.latest))
            elif state.status == "ok":
                lines.append("  ✓ " + tr.t("build.ku_ok").format(
                    name=state.name, version=state.installed))
            else:
                lines.append("  ? " + tr.t("build.ku_unknown").format(
                    name=state.name))
        self.build_log.appendPlainText("\n" + "\n".join(lines))
        self.statusBar().showMessage(message, 8000)

    def _kext_updates_failed(self, error):
        self.kext_upd_btn.setEnabled(True)
        self.statusBar().showMessage(
            tr.t("build.ku_failed").format(err=error), 8000)

    def _save_rationale(self):
        """Сохраняет объяснение решений в выбранное пользователем место."""
        text = getattr(self, "_rationale_text", "") or ""
        if not text.strip():
            self._render_rationale()
            text = getattr(self, "_rationale_text", "") or ""
        if not text.strip():
            self.statusBar().showMessage(tr.t("build.rationale_empty"), 6000)
            return
        default = ""
        build_dir = getattr(self, "last_build_dir", None)
        if build_dir:
            default = str(Path(build_dir) / "REASONING.md")
        else:
            base = Path.home() / "Documents"
            default = str((base if base.is_dir() else Path.home()) / "HackicLab-reasoning.md")
        path, _ = QFileDialog.getSaveFileName(
            self, tr.t("build.rationale_save"), default,
            f"{tr.t('file.markdown')};;{tr.t('file.text')}")
        if not path:
            return
        try:
            Path(path).write_text(text, encoding="utf-8")
            self.statusBar().showMessage(tr.t("build.rationale_saved"), 5000)
        except OSError as e:
            QMessageBox.critical(self, tr.t("build.rationale"), str(e))
    def _build_failed(self, err):
        self.build_progress.setVisible(False)
        self.build_log.setPlainText(str(err))
        result = getattr(self, "manual_result", None)
        if result is not None:
            result.setText(str(err))
        QMessageBox.critical(self, tr.t("build.title"), str(err))

"""Миксин DiagnosticsMixin: блок «Диагностика» на странице настроек.

Отчёт собирается локально из текущего профиля железа и результата сборки,
проходит скруббер и показывается превью. Кнопки: сохранить JSON, скопировать,
открыть форму GitHub. Ничего не отправляется само: форму в браузере
отправляет пользователь.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from .. import telemetry
from ..i18n import tr
from ._common import FlowRow, _muted

#: Кексты без GitHub-релизов: их кладут в «Загрузки» вручную.
_MANUAL_KEXTS = {
    "NootRX", "AppleIntelE1000e", "RealtekRTL8100",
    "SATA-unsupported", "Sinetek-rtsx", "VoodooTSCSync",
    "ACPIBatteryManager", "FakePCIID", "FakePCIID_Intel_HDMI_Audio",
}


def _kext_source_rows() -> list[tuple[str, str, str]]:
    """Строки таблицы «кекст → как получить → ссылка» — без сети."""
    from ..builder import kext_offline
    from ..knowledge.kexts import KEXT_DB

    builtin = kext_offline.available_names()
    rows: list[tuple[str, str, str]] = []
    for name, entry in sorted(KEXT_DB.items()):
        url = entry.manual_url or entry.url
        display = entry.name or name
        direct_markers = ("/raw/", "/releases/download/", "/blob/",
                          "raw.githubusercontent.com")
        if name in builtin or display in builtin:
            kind = "diag.kind_builtin"
        elif ("chefkiss" in url or "chefkiss" in (entry.repo or "")
                or name in _MANUAL_KEXTS or display in _MANUAL_KEXTS):
            kind = "diag.kind_manual"
        elif entry.url and (
                any(m in entry.url for m in direct_markers)
                or entry.url.lower().endswith((".zip", ".kext.zip"))
                or "github.com" not in entry.url):
            kind = "diag.kind_direct"
        else:
            kind = "diag.kind_release"
        link = url or f"https://github.com/{entry.repo}"
        rows.append((display, kind, link))
        if display == "IntelMausiEthernet":
            # В карточках каталога кекст указан по имени бандла — дублируем
            # строку, чтобы источник находился и по «IntelMausi».
            rows.append(("IntelMausi", kind, link))
        if name == "USBToolBox":
            # UTBMap не скачивается: сборщик создаёт его из карты USB-портов.
            rows.append((
                "UTBMap", "diag.kind_generated",
                "https://github.com/USBToolBox/kext",
            ))
    return rows


def _open_link(table, rows, row_number: int) -> None:
    """Открывает ссылку из двойного клика по строке таблицы."""
    if not 0 <= row_number < len(rows):
        return
    QDesktopServices.openUrl(QUrl(rows[row_number][2]))


class DiagnosticsMixin:
    def _build_diagnostics_section(self, page, layout) -> None:
        """Карточка с отчётом для поддержки: превью и четыре действия."""
        gb = QGroupBox(tr.t("diag.title"))
        v = QVBoxLayout(gb)

        hint = _muted(gb, tr.t("diag.hint"))
        hint.setWordWrap(True)
        v.addWidget(hint)

        self.diag_build_btn = QPushButton(tr.t("diag.build"))
        self.diag_build_btn.clicked.connect(lambda: self._diag_refresh())
        self.diag_save_btn = QPushButton(tr.t("diag.save"))
        self.diag_save_btn.setObjectName("ghost")
        self.diag_save_btn.clicked.connect(self._diag_save)
        self.diag_copy_btn = QPushButton(tr.t("diag.copy"))
        self.diag_copy_btn.setObjectName("ghost")
        self.diag_copy_btn.clicked.connect(self._diag_copy)
        self.diag_issue_btn = QPushButton(tr.t("diag.issue"))
        self.diag_issue_btn.setObjectName("ghost")
        self.diag_issue_btn.clicked.connect(self._diag_open_issue)
        self.diag_bot_btn = QPushButton(tr.t("diag.bot"))
        self.diag_bot_btn.setObjectName("ghost")
        self.diag_bot_btn.clicked.connect(self._diag_open_bot)
        self.diag_sources_btn = QPushButton(tr.t("diag.sources"))
        self.diag_sources_btn.setObjectName("ghost")
        self.diag_sources_btn.clicked.connect(self._diag_sources)
        # Кнопки переносятся по строкам: на 1024×768 три кнопки в ряд
        # не помещались и включали горизонтальную прокрутку страницы.
        primary = FlowRow(gb, spacing=8)
        for button in (self.diag_build_btn, self.diag_save_btn,
                       self.diag_copy_btn):
            primary.addWidget(button)

        secondary = FlowRow(gb, spacing=8)
        for button in (self.diag_issue_btn, self.diag_bot_btn,
                       self.diag_sources_btn):
            secondary.addWidget(button)

        # Ссылки остаются над отчётом, а действия с самим отчётом —
        # «Обновить отчёт», «Сохранить JSON», «Скопировать» — под ним.
        v.addWidget(secondary)
        self.diag_preview = QPlainTextEdit()
        self.diag_preview.setReadOnly(True)
        self.diag_preview.setMaximumHeight(260)
        self.diag_preview.setPlaceholderText(tr.t("diag.placeholder"))
        v.addWidget(self.diag_preview)
        v.addWidget(primary)

        self.diag_status = _muted(gb, "")
        self.diag_status.setWordWrap(True)
        v.addWidget(self.diag_status)

        layout.addWidget(gb)
        self._diag_report = None
        self._diag_refresh(silent=True)

    # ── данные ────────────────────────────────────────────────────────────

    def _diag_profile(self):
        """Профиль для отчёта: последняя сборка, скан или ручная форма.

        Ручная сборка не требует сканирования и может описывать железо,
        которого нет в каталоге, поэтому отчёт не должен зависеть только от
        ``self.profile``.
        """
        for attr in ("_last_build_profile", "profile", "manual_profile"):
            value = getattr(self, attr, None)
            if value is not None:
                return value
        return None

    def _diag_options(self, profile):
        """Опции отчёта: последняя сборка или выбранная цель macOS.

        Для ручного профиля берём селектор вкладки сборки, для остальных —
        цель мастера, если она выбрана.
        """
        options = getattr(self, "_last_build_options", None)
        if options is not None:
            return options
        target = ""
        try:
            manual_only = (
                profile is not None
                and profile is getattr(self, "manual_profile", None)
                and profile is not getattr(self, "profile", None)
                and profile is not getattr(self, "_last_build_profile", None)
            )
            if manual_only and hasattr(self, "_manual_target"):
                target = str(self._manual_target() or "")
            elif hasattr(self, "_wizard_macos"):
                target = str(self._wizard_macos() or "")
            elif hasattr(self, "macos_combo"):
                target = str(self.macos_combo.currentData() or "")
        except Exception:
            target = ""
        if target:
            return SimpleNamespace(target_macos=target)
        return None

    def _diag_kexts(self, profile, options, result):
        """Кексты последней сборки или текущего плана — если их можно получить."""
        stats = getattr(result, "stats", None) if result is not None else None
        if isinstance(stats, dict):
            placed = stats.get("kexts_placed") or stats.get("kexts")
            if isinstance(placed, (list, tuple)) and placed:
                return [str(item) for item in placed]
        if profile is None:
            return None
        try:
            from ..knowledge.kexts import select_kexts

            target = str(getattr(options, "target_macos", "") or "") \
                if options is not None else ""
            mode = "itlwm"
            if hasattr(self, "_wifi_kext_mode"):
                try:
                    mode = self._wifi_kext_mode(profile) or "itlwm"
                except Exception:
                    pass
            return [entry.name for entry in select_kexts(
                profile, mode, target_macos=target)]
        except Exception:
            return None

    def _diag_with_smbios(self, profile):
        """Подставляет SMBIOS последней сборки или выбранный вручную."""
        model = ""
        if profile is getattr(self, "_last_build_profile", None):
            smbios = getattr(self, "_last_build_smbios", None)
            model = str(getattr(smbios, "model", "") or smbios or "")
        if not model and profile is getattr(self, "manual_profile", None):
            combo = getattr(self, "manual_smbios", None)
            if combo is not None:
                model = str(combo.currentData() or "")
        if model and not str(getattr(profile, "smbios_model", "") or ""):
            try:
                return replace(profile, smbios_model=model)
            except Exception:
                pass
        return profile

    def _diag_collect(self) -> dict:
        """Собирает отчёт заново: профиль, опции и результат последней сборки."""
        profile = self._diag_profile()
        if profile is not None:
            profile = self._diag_with_smbios(profile)
        options = self._diag_options(profile)
        result = getattr(self, "_last_build_result", None)
        kexts = self._diag_kexts(profile, options, result)
        feature = "build" if result is not None else "scan"
        return telemetry.collect(profile, options=options, result=result,
                                 kexts=kexts, feature=feature)

    def _diag_refresh(self, silent: bool = False) -> None:
        """Пересобирает превью; молча — при открытии страницы и сборке окна."""
        report = self._diag_collect()
        self._diag_report = report
        self.diag_preview.setPlainText(telemetry.to_preview(report))
        has_profile = self._diag_profile() is not None
        # Отчёт есть всегда: без профиля он пустее, но сохранить и скопировать
        # его можно — иначе кнопки выглядят «сломанными» до первого скана.
        has_report = bool(report)
        for button in (getattr(self, "diag_save_btn", None),
                       getattr(self, "diag_copy_btn", None),
                       getattr(self, "diag_issue_btn", None)):
            if button is not None:
                button.setEnabled(has_report)
        if silent:
            return
        key = "diag.ready" if has_profile else "diag.empty"
        self.diag_status.setText(tr.t(key))

    def _on_page_shown(self, index: int) -> None:
        """Обновляет превью настроек и список USB при открытии вкладки."""
        page = getattr(self, "page_settings", None)
        if page is not None and hasattr(self, "diag_preview"):
            try:
                if self._page_index(page) == index:
                    self._diag_refresh(silent=True)
            except Exception:
                pass
        usb_page = getattr(self, "page_usb", None)
        if usb_page is not None and hasattr(self, "_usb_refresh"):
            try:
                if self._page_index(usb_page) == index:
                    self._usb_refresh()
            except Exception:
                pass

    # ── действия ──────────────────────────────────────────────────────────

    def _diag_save(self) -> None:
        if not getattr(self, "_diag_report", None):
            self._diag_refresh(silent=True)
        report = getattr(self, "_diag_report", None)
        if not report:
            return
        folder = Path.home() / "Downloads"
        if not folder.is_dir():
            folder = Path.home()
        default = folder / telemetry.filename(report)
        path, _ = QFileDialog.getSaveFileName(
            self, tr.t("diag.save_title"), str(default),
            f"{tr.t('file.json')};;{tr.t('file.all_files')}")
        if not path:
            return
        try:
            out = telemetry.save(report, path)
        except OSError as exc:
            QMessageBox.warning(self, tr.t("diag.title"), str(exc))
            return
        self.diag_status.setText(tr.t("diag.saved").format(path=out))
        self._toast(tr.t("diag.saved_short").format(name=out.name), 3200)

    def _diag_copy(self) -> None:
        if not getattr(self, "_diag_report", None):
            self._diag_refresh(silent=True)
        report = getattr(self, "_diag_report", None)
        if not report:
            return
        clipboard = QGuiApplication.clipboard()
        if clipboard is None:
            return
        clipboard.setText(telemetry.to_json(report))
        self.diag_status.setText(tr.t("diag.copied"))
        self._toast(tr.t("diag.copied"), 2400)

    def _diag_open_bot(self) -> None:
        """Открывает чат с ботом: файл отправляет сам пользователь."""
        QDesktopServices.openUrl(QUrl(telemetry.bot_url()))
        self.diag_status.setText(tr.t("diag.bot_opened"))

    def _diag_sources(self) -> None:
        """Показывает, откуда брать каждый кекст: релиз или ручная страница."""
        self._diag_sources_dialog().exec()

    def _diag_sources_dialog(self) -> QDialog:
        """Собирает окно со списком кекстов (без показа)."""
        dialog = QDialog(self)
        dialog.setWindowTitle(tr.t("diag.sources_title"))
        dialog.resize(760, 520)
        v = QVBoxLayout(dialog)
        hint = _muted(dialog, tr.t("diag.sources_hint"))
        hint.setWordWrap(True)
        v.addWidget(hint)
        rows = _kext_source_rows()
        table = QTableWidget(len(rows), 3, dialog)
        table.setHorizontalHeaderLabels([
            tr.t("diag.sources_name"), tr.t("diag.sources_kind"),
            tr.t("diag.sources_link")])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        table.setColumnWidth(0, 200)
        table.setColumnWidth(1, 240)
        for row, (name, kind_key, link) in enumerate(rows):
            for col, text in enumerate((name, tr.t(kind_key), link)):
                item = QTableWidgetItem(text)
                if col == 1:
                    item.setToolTip(tr.t(kind_key))
                table.setItem(row, col, item)
        table.cellDoubleClicked.connect(
            lambda row, _col: _open_link(table, rows, row))
        v.addWidget(table)
        row = QHBoxLayout()
        close = QPushButton(tr.t("diag.close"))
        close.clicked.connect(dialog.accept)
        row.addStretch(1)
        row.addWidget(close)
        v.addLayout(row)
        return dialog

    def _diag_open_issue(self) -> None:
        if not getattr(self, "_diag_report", None):
            self._diag_refresh(silent=True)
        report = getattr(self, "_diag_report", None)
        if not report or self._diag_profile() is None:
            self.diag_status.setText(tr.t("diag.empty"))
            return
        QDesktopServices.openUrl(QUrl(telemetry.issue_url(report)))
        self.diag_status.setText(tr.t("diag.issue_opened"))

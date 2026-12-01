"""Миксин InstallersMixin: загрузка официальных установщиков macOS."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import uistate
from ..i18n import tr
from ._common import _h2, _muted
from ._workers import InstallerDownloadWorker


class InstallersMixin:
    def _installer_destination(self) -> Path:
        from ..builder.installers import default_download_dir

        raw = str(uistate.get("installers_dir", "") or "").strip()
        path = Path(raw) if raw else default_download_dir()
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError:
            path = default_download_dir()
        return path

    def _installer_pick(self):
        folder = QFileDialog.getExistingDirectory(
            self, tr.t("installers.pick_title"), str(self._installer_destination()))
        if not folder:
            return
        uistate.save(installers_dir=folder)
        self.installer_dest_label.setText(str(Path(folder)))

    def _build_installers(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(28, 24, 28, 24)
        self._page_header(page, v, "installers.title", "installers.subtitle")

        card = self._card(page)
        cv = QVBoxLayout(card)
        kind_row = QHBoxLayout()
        kind_row.addWidget(_h2(page, tr.t("installers.kind")))
        self.installer_kind = QComboBox()
        self.installer_kind.addItem(tr.t("installers.kind_recovery"), "recovery")
        self.installer_kind.addItem(tr.t("installers.kind_full"), "full")
        kind_row.addWidget(self.installer_kind, 1)
        cv.addLayout(kind_row)

        ver_row = QHBoxLayout()
        ver_row.addWidget(_h2(page, tr.t("installers.version")))
        self.installer_version = QComboBox()
        ver_row.addWidget(self.installer_version, 1)
        cv.addLayout(ver_row)

        self.installer_note = _muted(page, tr.t("installers.note"))
        self.installer_note.setWordWrap(True)
        cv.addWidget(self.installer_note)

        btn_row = QHBoxLayout()
        self.installer_download_btn = QPushButton(tr.t("installers.download"))
        self.installer_download_btn.clicked.connect(self._installer_start)
        btn_row.addWidget(self.installer_download_btn)
        self.installer_open_btn = QPushButton(tr.t("installers.open"))
        self.installer_open_btn.setObjectName("ghost")
        self.installer_open_btn.clicked.connect(self._installer_open)
        btn_row.addWidget(self.installer_open_btn)
        self.installer_pick_btn = QPushButton(tr.t("installers.pick"))
        self.installer_pick_btn.setObjectName("ghost")
        self.installer_pick_btn.setToolTip(tr.t("installers.pick_hint"))
        self.installer_pick_btn.clicked.connect(self._installer_pick)
        btn_row.addWidget(self.installer_pick_btn)
        btn_row.addStretch()
        cv.addLayout(btn_row)

        dest_row = QHBoxLayout()
        dest_row.addWidget(_h2(page, tr.t("installers.dest")))
        self.installer_dest_label = _muted(page, str(self._installer_destination()))
        self.installer_dest_label.setWordWrap(True)
        dest_row.addWidget(self.installer_dest_label, 1)
        cv.addLayout(dest_row)
        v.addWidget(card)

        self.installer_progress = QProgressBar()
        self.installer_progress.setVisible(False)
        v.addWidget(self.installer_progress)
        self.installer_status = _muted(page, "")
        self.installer_status.setWordWrap(True)
        v.addWidget(self.installer_status)

        self.installer_log = QPlainTextEdit()
        self.installer_log.setReadOnly(True)
        self.installer_log.setMinimumHeight(180)
        v.addWidget(self.installer_log, 1)

        self.installer_kind.currentIndexChanged.connect(self._installer_fill_versions)
        self._installer_fill_versions()
        return page

    def _installer_fill_versions(self):
        if not hasattr(self, "installer_version"):
            return
        from ..builder.recovery import MACOS_VERSIONS
        saved = self.installer_version.currentText()
        self.installer_version.blockSignals(True)
        self.installer_version.clear()
        for version in MACOS_VERSIONS:
            self.installer_version.addItem(version.name, version.name)
        if saved:
            idx = self.installer_version.findText(saved)
            if idx >= 0:
                self.installer_version.setCurrentIndex(idx)
        self.installer_version.blockSignals(False)

    def _installer_start(self):
        if getattr(self, "_installer_worker", None) and self._installer_worker.isRunning():
            return
        kind = self.installer_kind.currentData() or "recovery"
        version = self.installer_version.currentText().strip()
        if not version:
            QMessageBox.warning(self, tr.t("installers.title"),
                                tr.t("installers.need_version"))
            return
        if kind == "full" and hasattr(self, "_ask_yes_no") and not self._ask_yes_no(
            tr.t("installers.title"),
            tr.t("installers.full_confirm").format(name=version, size="10–18"),
        ):
            return
        self.installer_log.clear()
        self.installer_log.appendPlainText(tr.t("installers.running"))
        self.installer_progress.setVisible(True)
        self.installer_progress.setRange(0, 0 if kind == "recovery" else 100)
        self.installer_progress.setValue(0)
        self.installer_download_btn.setEnabled(False)
        self._installer_worker = InstallerDownloadWorker(
            kind, version, dest_dir=str(self._installer_destination()))
        self._installer_worker.progress.connect(self._installer_progress)
        self._installer_worker.done.connect(self._installer_done)
        self._installer_worker.failed.connect(self._installer_failed)
        self._installer_worker.finished.connect(
            lambda: self.installer_download_btn.setEnabled(True))
        self._installer_worker.start()

    def _installer_progress(self, percent: int, message: str):
        if percent < 0:
            self.installer_progress.setRange(0, 0)
        else:
            self.installer_progress.setRange(0, 100)
            self.installer_progress.setValue(max(0, min(100, percent)))
        self.installer_status.setText(message)
        if percent < 0 or percent >= 100:
            self.installer_log.appendPlainText(message)

    def _installer_done(self, path: str):
        self.installer_progress.setVisible(False)
        self.installer_status.setText(tr.t("installers.done").format(path=path))
        self.installer_log.appendPlainText(tr.t("installers.done").format(path=path))

    def _installer_failed(self, error: str):
        self.installer_progress.setVisible(False)
        self.installer_status.setText(f"{tr.t('installers.failed')}: {error}")
        self.installer_log.appendPlainText(f"{tr.t('installers.failed')}: {error}")
        QMessageBox.critical(self, tr.t("installers.title"), error)

    def _installer_open(self):
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._installer_destination())))

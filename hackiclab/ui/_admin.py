"""Миксин AdminMixin: вкладка «Админ» — сетевая загрузка и развёртывание.

Всё, что здесь включено, попадает в следующие сборки — и автоматическую,
и ручную. Обычному пользователю вкладка не нужна: её настройки нужны
только для парка машин с PXE/HTTP(S)-сервером.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .. import uistate
from ..i18n import tr
from ..knowledge import netboot
from ._common import _muted, _val


class AdminMixin:
    # ------------------------------------------------------------------
    # состояние
    # ------------------------------------------------------------------
    def netboot_config(self) -> netboot.NetbootConfig:
        """Параметры сетевой загрузки из сохранённого состояния."""
        st = uistate.load()
        return netboot.NetbootConfig(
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

    # ------------------------------------------------------------------
    # страница
    # ------------------------------------------------------------------
    def _build_admin(self):
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(28, 24, 28, 24)
        self._page_header(page, v, "admin.title", "admin.subtitle")

        intro = _muted(page, tr.t("admin.intro"))
        intro.setWordWrap(True)
        v.addWidget(intro)

        cfg = self.netboot_config()

        # --- сетевая загрузка ---
        group = QGroupBox(tr.t("admin.netboot_title"))
        gv = QVBoxLayout(group)
        self.adm_enable = QCheckBox(tr.t("admin.enable"))
        self.adm_enable.setChecked(cfg.enabled)
        gv.addWidget(self.adm_enable)
        desc = _muted(page, tr.t("admin.netboot_desc"))
        desc.setWordWrap(True)
        gv.addWidget(desc)

        proto_row = QHBoxLayout()
        proto_row.addWidget(QLabel(tr.t("admin.protocol")))
        self.adm_protocol = QComboBox()
        for value, key in (("both", "admin.protocol_both"),
                           ("pxe", "admin.protocol_pxe"),
                           ("http", "admin.protocol_http")):
            self.adm_protocol.addItem(tr.t(key), value)
        idx = max(0, self.adm_protocol.findData(cfg.protocol))
        self.adm_protocol.setCurrentIndex(idx)
        proto_row.addWidget(self.adm_protocol, 1)
        gv.addLayout(proto_row)

        self.adm_https = QCheckBox(tr.t("admin.https_only"))
        self.adm_https.setChecked(cfg.https_only)
        gv.addWidget(self.adm_https)
        https_hint = _muted(page, tr.t("admin.https_only_desc"))
        https_hint.setWordWrap(True)
        gv.addWidget(https_hint)

        self.adm_ipv6 = QCheckBox(tr.t("admin.ipv6"))
        self.adm_ipv6.setChecked(cfg.ipv6)
        gv.addWidget(self.adm_ipv6)

        uri_row = QHBoxLayout()
        uri_row.addWidget(QLabel(tr.t("admin.uri")))
        self.adm_uri = QLineEdit(cfg.uri)
        self.adm_uri.setPlaceholderText(tr.t("admin.uri_placeholder"))
        self.adm_uri.setAccessibleName(tr.t("admin.uri"))
        uri_row.addWidget(self.adm_uri, 1)
        gv.addLayout(uri_row)
        uri_hint = _muted(page, tr.t("admin.uri_desc"))
        uri_hint.setWordWrap(True)
        gv.addWidget(uri_hint)

        self.adm_aux = QCheckBox(tr.t("admin.aux"))
        self.adm_aux.setChecked(cfg.aux)
        gv.addWidget(self.adm_aux)
        aux_hint = _muted(page, tr.t("admin.aux_desc"))
        aux_hint.setWordWrap(True)
        gv.addWidget(aux_hint)
        v.addWidget(group)

        # --- статический адрес ---
        static = QGroupBox(tr.t("admin.static_title"))
        sv = QVBoxLayout(static)
        static_hint = _muted(page, tr.t("admin.static_desc"))
        static_hint.setWordWrap(True)
        sv.addWidget(static_hint)

        def _field(label_key: str, value: str, placeholder: str = "") -> QLineEdit:
            row = QHBoxLayout()
            row.addWidget(QLabel(tr.t(label_key)))
            box = QLineEdit(value)
            box.setAccessibleName(tr.t(label_key))
            if placeholder:
                box.setPlaceholderText(placeholder)
            row.addWidget(box, 1)
            sv.addLayout(row)
            return box

        self.adm_mac = _field("admin.mac", cfg.mac, "AA:BB:CC:DD:EE:FF")
        self.adm_ip = _field("admin.ip", cfg.ip, "192.168.1.50")
        self.adm_mask = _field("admin.mask", cfg.mask, "255.255.255.0")
        self.adm_gw = _field("admin.gateway", cfg.gateway, "192.168.1.1")
        self.adm_dns = _field("admin.dns", cfg.dns, "192.168.1.1")
        v.addWidget(static)

        # --- сертификат HTTPS ---
        cert = QGroupBox(tr.t("admin.cert_title"))
        cv = QVBoxLayout(cert)
        cert_hint = _muted(page, tr.t("admin.cert_desc"))
        cert_hint.setWordWrap(True)
        cv.addWidget(cert_hint)
        cert_row = QHBoxLayout()
        self.adm_cert_btn = QPushButton(tr.t("admin.cert_pick"))
        self.adm_cert_btn.clicked.connect(self._admin_pick_cert)
        cert_row.addWidget(self.adm_cert_btn)
        self.adm_cert_btn_clear = QPushButton(tr.t("admin.cert_clear"))
        self.adm_cert_btn_clear.setObjectName("ghost")
        self.adm_cert_btn_clear.clicked.connect(self._admin_clear_cert)
        cert_row.addWidget(self.adm_cert_btn_clear)
        cert_row.addStretch(1)
        cv.addLayout(cert_row)
        self.adm_cert_state = _val(page, self._admin_cert_text(cfg.cert_pem))
        self.adm_cert_state.setWordWrap(True)
        cv.addWidget(self.adm_cert_state)
        v.addWidget(cert)

        # --- проверка и документ для сервера ---
        actions = QHBoxLayout()
        self.adm_check_btn = QPushButton(tr.t("admin.check"))
        self.adm_check_btn.clicked.connect(self._admin_check)
        actions.addWidget(self.adm_check_btn)
        self.adm_doc_btn = QPushButton(tr.t("admin.save_doc"))
        self.adm_doc_btn.setObjectName("ghost")
        self.adm_doc_btn.setToolTip(tr.t("admin.save_doc_hint"))
        self.adm_doc_btn.clicked.connect(self._admin_save_doc)
        actions.addWidget(self.adm_doc_btn)
        actions.addStretch(1)
        v.addLayout(actions)

        self.adm_summary = _val(page, "")
        self.adm_summary.setWordWrap(True)
        v.addWidget(self.adm_summary)
        v.addStretch(1)

        # любое изменение сразу сохраняется: сборка читает состояние, а не форму
        for widget in (self.adm_enable, self.adm_https, self.adm_ipv6, self.adm_aux):
            widget.toggled.connect(self._admin_persist)
        for widget in (self.adm_mac, self.adm_ip, self.adm_mask,
                       self.adm_gw, self.adm_dns, self.adm_uri):
            widget.textChanged.connect(self._admin_persist)
        self.adm_protocol.currentIndexChanged.connect(self._admin_persist)
        self._admin_refresh()
        return page

    # ------------------------------------------------------------------
    # реакция на изменения
    # ------------------------------------------------------------------
    def _admin_persist(self, *_args):
        """Сохраняет форму в состояние и обновляет сводку."""
        if not hasattr(self, "adm_enable"):
            return
        proto = str(self.adm_protocol.currentData() or "both")
        if proto == "pxe":
            # В режиме только PXE поля HTTP(S) отключены — иначе HTTPS/URI/
            # сертификат оставались бы в состоянии и проверка ругалась бы на
            # то, что пользователь не может исправить в форме.
            if self.adm_https.isChecked():
                self.adm_https.blockSignals(True)
                self.adm_https.setChecked(False)
                self.adm_https.blockSignals(False)
            if self.adm_uri.text().strip():
                self.adm_uri.blockSignals(True)
                self.adm_uri.clear()
                self.adm_uri.blockSignals(False)
            if uistate.get("netboot_cert"):
                uistate.save(netboot_cert="")
                if hasattr(self, "adm_cert_state"):
                    self.adm_cert_state.setText(self._admin_cert_text(""))
        uistate.save(
            netboot_enabled=bool(self.adm_enable.isChecked()),
            netboot_protocol=proto,
            netboot_https_only=bool(self.adm_https.isChecked()),
            netboot_ipv6=bool(self.adm_ipv6.isChecked()),
            netboot_uri=self.adm_uri.text().strip(),
            netboot_mac=self.adm_mac.text().strip(),
            netboot_ip=self.adm_ip.text().strip(),
            netboot_mask=self.adm_mask.text().strip(),
            netboot_gateway=self.adm_gw.text().strip(),
            netboot_dns=self.adm_dns.text().strip(),
            netboot_aux=bool(self.adm_aux.isChecked()),
        )
        self._admin_refresh()

    def _admin_set_summary(self, text: str, tone: str = "muted"):
        """Текст сводки с переприменением стиля после смены objectName."""
        self.adm_summary.setText(text)
        if self.adm_summary.objectName() != tone:
            self.adm_summary.setObjectName(tone)
            self.adm_summary.style().unpolish(self.adm_summary)
            self.adm_summary.style().polish(self.adm_summary)

    def _admin_refresh(self):
        """Включает нужные поля и пересказывает текущую настройку словами."""
        cfg = self.netboot_config()
        on = cfg.enabled
        for widget in (self.adm_protocol, self.adm_https, self.adm_ipv6,
                       self.adm_uri, self.adm_aux, self.adm_mac, self.adm_ip,
                       self.adm_mask, self.adm_gw, self.adm_dns,
                       self.adm_cert_btn, self.adm_cert_btn_clear,
                       self.adm_check_btn, self.adm_doc_btn):
            widget.setEnabled(on)
        http = cfg.wants_http
        self.adm_uri.setEnabled(on and http)
        self.adm_https.setEnabled(on and http)
        self.adm_cert_btn.setEnabled(on and http)
        self.adm_cert_btn_clear.setEnabled(on and http)
        if not on:
            self._admin_set_summary(tr.t("admin.summary_off"))
            return
        mode = {"both": tr.t("admin.protocol_both"),
                "pxe": tr.t("admin.protocol_pxe"),
                "http": tr.t("admin.protocol_http")}.get(cfg.protocol, "")
        if cfg.https_only:
            mode += " · " + tr.t("admin.https_only")
        self._admin_set_summary(tr.t("admin.summary_on").format(
            mode=mode, drivers=len(netboot.drivers(cfg))))

    def _admin_cert_text(self, pem: str) -> str:
        if not pem.strip():
            return tr.t("admin.cert_none")
        first = next((line.strip() for line in pem.splitlines() if line.strip()), "")
        count = pem.count("BEGIN CERTIFICATE")
        return tr.t("admin.cert_set").format(
            count=count, first=first[:48] if first else "—")

    def _admin_pick_cert(self):
        path, _selected = QFileDialog.getOpenFileName(
            self, tr.t("admin.cert_pick"), "",
            tr.t("admin.cert_filter"))
        if not path:
            return
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            QMessageBox.warning(self, tr.t("admin.cert_title"),
                                tr.t("admin.cert_read_error").format(error=exc))
            return
        if "BEGIN CERTIFICATE" not in text:
            QMessageBox.warning(self, tr.t("admin.cert_title"),
                                tr.t("admin.cert_bad"))
            return
        uistate.save(netboot_cert=text)
        self.adm_cert_state.setText(self._admin_cert_text(text))
        self._admin_refresh()

    def _admin_clear_cert(self):
        uistate.save(netboot_cert="")
        self.adm_cert_state.setText(self._admin_cert_text(""))
        self._admin_refresh()

    def _admin_check(self):
        cfg = self.netboot_config()
        errors = netboot.validate(cfg)
        if errors:
            QMessageBox.warning(self, tr.t("admin.check"),
                                tr.t("admin.check_bad") + "\n\n- " + "\n- ".join(errors))
        else:
            QMessageBox.information(self, tr.t("admin.check"), tr.t("admin.check_ok"))

    def _admin_save_doc(self):
        cfg = self.netboot_config()
        path, _selected = QFileDialog.getSaveFileName(
            self, tr.t("admin.save_doc"), "HackicLab-netboot.txt",
            tr.t("admin.doc_filter"))
        if not path:
            return
        try:
            Path(path).write_text(netboot.server_instructions(cfg), encoding="utf-8")
        except OSError as exc:
            QMessageBox.warning(self, tr.t("admin.save_doc"),
                                tr.t("admin.doc_error").format(error=exc))
            return
        self.statusBar().showMessage(
            tr.t("admin.doc_saved").format(path=path), 8000)

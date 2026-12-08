"""Новый интерфейс HackicLab на Qt Quick (QML).

Классический интерфейс на Qt Widgets остаётся рабочим; этот модуль запускает
QML-оболочку: сайдбар, мастер из семи шагов и проверку EFI. Логика (сканер,
конструктор EFI, валидатор) не дублируется — мост вызывает те же классы, что и
виджетный интерфейс.

Запуск: ``python main.py --qml`` или ``HACKICLAB_UI=qml``.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Property, QObject, QThread, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from . import __version__
from . import design_tokens as tokens
from .i18n import tr
from .knowledge.mac_range import ORDER as MACOS_ORDER
from .knowledge.oc_platforms import BUILDABLE_MACOS, max_macos_for
from .themes import with_accent

#: Ключи интерфейса, которые нужны QML. Список явный: так тест локализации
#: проверяет, что ни один ключ не остался непереведённым.
STRING_KEYS = (
    "app.title",
    # сайдбар
    "nav.group.start", "nav.group.build", "nav.group.more",
    "nav.auto", "nav.auto.sub", "nav.build", "nav.build.sub",
    "nav.validate", "nav.validate.sub",
    "usbmap.nav", "usbmap.nav.sub", "usb.nav", "usb.nav.sub",
    "nav.installers", "nav.installers.sub",
    "nav.sources", "nav.sources.sub", "donate.nav", "donate.nav.sub",
    "nav.admin", "nav.admin.sub",
    "nav.settings", "nav.settings.sub", "nav.about", "nav.about.sub",
    # мастер
    "wizard.title", "wizard.subtitle", "wizard.next", "wizard.back",
    "wizard.hw.scan", "wizard.hw.empty", "wizard.hw.need_scan",
    "wizard.hint.hw", "wizard.hint.scan", "wizard.hint.macos",
    "wizard.hint.target", "wizard.hint.options",
    "wizard.step.hw", "wizard.step.macos", "wizard.step.target",
    "wizard.step.mode", "wizard.step.wifi", "wizard.step.options",
    "wizard.step.summary",
    "wizard.macos.hint", "wizard.macos.max", "wizard.macos.need",
    "wizard.macos.no_profile",
    "wizard.target.hint", "wizard.target.folder", "wizard.target.folder_ready",
    "wizard.target.need", "wizard.target.empty",
    "wizard.mode.head_folder", "wizard.mode.folder_new",
    "wizard.mode.folder_replace", "wizard.mode.folder_new_desc",
    "wizard.mode.folder_replace_desc", "wizard.mode.folder_new_hint",
    "wizard.mode.folder_replace_hint",
    "wizard.wifi.hint", "wizard.wifi.native", "wizard.wifi.native_desc",
    "wizard.wifi.not_found", "wizard.options.canopy_desc",
    "wizard.options.utb_desc", "placeholder.note",
    "validate.pick_folder", "validate.last_build_btn",
    "settings.theme", "settings.theme_system", "settings.theme_dark",
    "settings.theme_light", "settings.accent", "settings.accent_theme",
    "settings.language", "settings.subtitle",
    "donate.title", "donate.subtitle", "donate.wallet", "donate.copy",
    "donate.pay", "donate.legal", "donate.da_title", "donate.da_text",
    "donate.da_button",
    "manual.step_hw", "manual.step_build", "manual.cpu", "manual.gpu",
    "manual.audio", "manual.audio_ph", "manual.eth", "manual.wifi",
    "manual.touchpad", "manual.nvme", "manual.tb_row", "manual.smbios",
    "manual.smbios_auto", "manual.laptop", "manual.cores",
    "manual.from_scan", "manual.need_scan", "manual.review",
    "manual.r.gen", "manual.r.platform", "manual.r.max", "manual.r.smbios",
    "manual.r.kexts", "manual.r.ssdts", "manual.pick", "manual.build",
    "manual.open", "manual.build.ok", "manual.build.fail",
    "build.wifi_airport_native",
    "usb.title", "usb.subtitle", "usb.source", "usb.source_hint",
    "usb.source_last", "usb.source_last_none", "usb.refresh",
    "usb.refreshing", "usb.no_devices", "usb.selected", "usb.choose",
    "usb.mode_title", "usb.mode_full", "usb.mode_formatted", "usb.mode_repair",
    "usb.warn_erase", "usb.warn_formatted", "usb.warn_repair",
    "usb.include_recovery", "usb.include_recovery_desc", "usb.recovery_version",
    "usb.raw_note", "usb.start", "usb.proceed", "usb.cancel",
    "usb.confirm_title", "usb.confirm_target", "usb.confirm_action",
    "usb.confirm_phrase", "usb.confirm_mismatch", "usb.need_source",
    "usb.need_admin", "usb.running", "usb.done", "usb.failed", "usb.log",
    "usb.log_clear", "usb.map_label", "usb.verify", "usb.verify_hint", "usb.verify_ok",
    "usb.verify_bad", "usb.verify_no_efi", "usb.verify_no_manifest",
    "usb.verify_need_device",
    "usbmap.limit_title", "usbmap.limit_text", "usbmap.ports_title",
    "usbmap.ports_desc", "usbmap.run", "usbmap.running", "usbmap.found",
    "usbmap.over_limit", "usbmap.port_no", "usbmap.count", "usbmap.save",
    "usbmap.saved", "usbmap.need_map", "usbmap.no_selection",
    "usbmap.log_title", "usbmap.log_hint", "usbmap.dsdt_note",
    "usbmap.hint_types", "usbmap.none", "usbmap.col_port", "usbmap.col_type",
    "usbmap.conn_usb2", "usbmap.conn_usb3", "usbmap.conn_internal",
    "usbmap.conn_unknown", "usbmap.conn_other",
    "storage.title", "storage.desc", "storage.none", "storage.scan",
    "diskmap.title", "diskmap.desc", "diskmap.scan", "diskmap.hint",
    "diskmap.running", "diskmap.empty", "diskmap.none_warn",
    "diskmap.warn_oc_dupe", "diskmap.warn_mbr", "diskmap.note",
    "installers.title", "installers.subtitle",
    "installers.kind", "installers.kind_recovery", "installers.kind_full",
    "installers.version", "installers.download", "installers.open",
    "installers.dest", "installers.pick", "installers.pick_hint",
    "installers.pick_title", "installers.note", "installers.running",
    "installers.done", "installers.failed", "installers.need_version",
    "installers.full_confirm",
    "sources.title", "sources.subtitle", "sources.hint", "sources.for_hw",
    "sources.no_profile", "sources.guides", "sources.hardware",
    "sources.efi", "sources.community", "sources.search", "sources.category",
    "sources.all",
    "sources.configs", "sources.details", "sources.kexts", "sources.ssdt",
    "sources.quirks", "sources.found", "sources.similar",
    "sources.cat.desktop_intel", "sources.cat.desktop_amd",
    "sources.cat.laptop", "sources.cat.mini", "sources.cat.workstation",
    "sources.status.native", "sources.status.patched",
    "sources.status.limited", "sources.unknown_title",
    "sources.unknown_hint", "sources.unknown_suggest",
    "sources.unknown_opened", "sources.unknown_failed",
    "issue.tone_err", "issue.tone_warn", "issue.tone_ok",
    "issue.tone_info", "issue.fix",
    "admin.title", "admin.subtitle", "admin.intro", "admin.netboot_title",
    "admin.enable", "admin.netboot_desc", "admin.protocol",
    "admin.protocol_both", "admin.protocol_pxe", "admin.protocol_http",
    "admin.https_only", "admin.https_only_desc", "admin.ipv6", "admin.uri",
    "admin.uri_placeholder", "admin.uri_desc", "admin.aux", "admin.aux_desc",
    "admin.static_title", "admin.static_desc", "admin.mac", "admin.ip",
    "admin.mask", "admin.gateway", "admin.dns", "admin.cert_title",
    "admin.cert_desc", "admin.cert_pick", "admin.cert_clear",
    "admin.cert_none", "admin.cert_set", "admin.cert_bad",
    "admin.cert_read_error", "admin.cert_filter", "admin.doc_filter",
    "admin.check", "admin.check_ok",
    "admin.check_bad", "admin.save_doc", "admin.save_doc_hint",
    "admin.doc_saved", "admin.doc_error", "admin.summary_off",
    "admin.summary_on",
    "about.tagline", "about.version", "about.whatis", "about.whatis_text",
    "about.disc", "about.disc_text", "about.link_releases",
    "about.link_github", "about.link_issues",
    "wizard.sum.macos", "wizard.sum.target", "wizard.sum.mode",
    "wizard.sum.wifi", "wizard.sum.dgpu", "wizard.sum.dual",
    "wizard.sum.dgpu_off",
    "wizard.build.start", "wizard.build.open", "wizard.build.ok",
    "wizard.build.fail", "wizard.build.saved", "patches.copied",
    "wizard.options.dgpu", "wizard.options.dgpu_desc",
    "build.gui_picker",
    # проверка
    "validate.title", "validate.subtitle", "validate.run", "validate.path",
    "validate.audit_run", "validate.audit_running", "validate.audit_title",
    "validate.audit_need_path", "validate.audit_no_findings",
    "validate.audit_hint", "validate.audit_summary",
    "validate.browse", "validate.invalid", "validate.no_result",
    "validate.detail", "validate.no_ocvalidate",
    # общее
    "hw.smbios", "file.plist", "common.yes", "common.no",
)


def strings() -> dict[str, str]:
    return {key: tr.t(key) for key in STRING_KEYS}


def nav_items() -> list[dict]:
    """Пункты меню в том же порядке и с теми же группами, что и в виджетах."""
    rows = (
        ("nav.group.start", "auto", "✨", "nav.auto", "nav.auto.sub", "wizard"),
        ("nav.group.build", "build", "⚙", "nav.build", "nav.build.sub", ""),
        ("", "validate", "✅", "nav.validate", "nav.validate.sub", "validation"),
        ("", "usbmap", "🔌", "usbmap.nav", "usbmap.nav.sub", ""),
        ("", "usb", "💾", "usb.nav", "usb.nav.sub", ""),
        ("", "installers", "⬇", "nav.installers", "nav.installers.sub", ""),
        ("nav.group.more", "sources", "📚", "nav.sources", "nav.sources.sub", ""),
        ("", "donate", "💛", "donate.nav", "donate.nav.sub", ""),
        ("", "admin", "🛡", "nav.admin", "nav.admin.sub", ""),
    )
    items = []
    for group, key, icon, title, sub, page in rows:
        items.append({
            "key": key,
            "icon": icon,
            "title": tr.t(title),
            "sub": tr.t(sub),
            "page": page,
            "group": tr.t(group) if group else "",
        })
    return items


def theme_map(theme: str = "dark", accent: str = "") -> dict:
    """Цвета и метрики для QML: один объект вместо десятков свойств."""
    p = with_accent(theme, accent)
    return {
        "bg": p.bg,
        "panel": p.panel,
        "surface": p.surface or p.panel,
        "border": p.border,
        "hover": p.hover,
        "input_bg": p.input_bg,
        "code_bg": p.code_bg,
        "text": p.text,
        "muted": p.muted,
        "accent": p.accent,
        "accent_hover": p.accent_hover,
        "accent_text": p.accent_text,
        "ok": p.ok,
        "warn": p.warn,
        "danger": p.danger,
        "radius_s": tokens.RADIUS_S,
        "radius_m": tokens.RADIUS_M,
        "radius_l": tokens.RADIUS_L,
        "radius_xl": tokens.RADIUS_XL,
        "space_xs": tokens.SPACE_XS,
        "space_s": tokens.SPACE_S,
        "space_m": tokens.SPACE_M,
        "space_l": tokens.SPACE_L,
        "space_xl": tokens.SPACE_XL,
        "space_2xl": tokens.SPACE_2XL,
        "font_small": tokens.FONT_SMALL,
        "font_muted": tokens.FONT_MUTED,
        "font_body": tokens.FONT_BODY,
        "font_h2": tokens.FONT_H2,
        "font_h1": tokens.FONT_H1,
        "duration": tokens.DURATION,
    }


_CONNECTOR_KEYS = {0: "usbmap.conn_usb2", 3: "usbmap.conn_usb3",
                   255: "usbmap.conn_internal"}

STATUS_TONES = {"native": "ok", "patched": "warn", "limited": "err"}
SUPPORT_TONES = {"full": "ok", "partial": "warn", "none": "err"}

#: Поле формы «Для админов» → ключ в uistate.
_NETBOOT_FIELDS = {
    "enabled": "netboot_enabled",
    "protocol": "netboot_protocol",
    "httpsOnly": "netboot_https_only",
    "ipv6": "netboot_ipv6",
    "uri": "netboot_uri",
    "mac": "netboot_mac",
    "ip": "netboot_ip",
    "mask": "netboot_mask",
    "gateway": "netboot_gateway",
    "dns": "netboot_dns",
    "aux": "netboot_aux",
}


#: Имя поля формы → атрибут NetbootConfig (совпадают, кроме одного).
_NETBOOT_ATTRS = {"httpsOnly": "https_only"}


def _netboot_attr(field: str) -> str:
    return _NETBOOT_ATTRS.get(field, field)


def netboot_config():
    """NetbootConfig из сохранённого состояния (общий для страницы и сборки)."""
    from . import uistate
    from .knowledge import netboot as nb

    state = uistate.load()
    blank = nb.NetbootConfig()
    values = {}
    for field, key in _NETBOOT_FIELDS.items():
        attr = _netboot_attr(field)
        stored = state.get(key)
        values[attr] = getattr(blank, attr) if stored is None else stored
    values["protocol"] = str(values["protocol"] or "both")
    values["mask"] = str(values["mask"] or "255.255.255.0")
    values["cert_pem"] = str(state.get("netboot_cert") or "")
    return nb.NetbootConfig(**values)


def netboot_cert_text(pem: str) -> str:
    """Короткая подпись загруженного сертификата."""
    if not (pem or "").strip():
        return tr.t("admin.cert_none")
    first = next((line.strip() for line in pem.splitlines() if line.strip()), "")
    count = pem.count("BEGIN CERTIFICATE")
    return tr.t("admin.cert_set").format(
        count=count, first=first[:48] if first else "—")


def netboot_summary(cfg) -> str:
    """Словами: что попадёт в следующую сборку."""
    from .knowledge import netboot as nb

    if not cfg.enabled:
        return tr.t("admin.summary_off")
    mode = {"both": tr.t("admin.protocol_both"),
            "pxe": tr.t("admin.protocol_pxe"),
            "http": tr.t("admin.protocol_http")}.get(cfg.protocol, "")
    if cfg.https_only:
        mode += " · " + tr.t("admin.https_only")
    return tr.t("admin.summary_on").format(
        mode=mode, drivers=len(nb.drivers(cfg)))


def config_meta(cfg) -> str:
    """Строка «категория · CPU · GPU · macOS» для карточки каталога."""
    from .knowledge.configs import localize

    return (f"{tr.t('sources.cat.' + cfg.category)} · "
            f"{localize(cfg.cpu, tr.current)} · "
            f"{localize(cfg.gpu, tr.current)} · "
            f"macOS: {localize(cfg.macos, tr.current)}")


def config_row(cfg) -> dict:
    """Словарь карточки каталога: статус, поддержка, кексты, ссылки."""
    from .knowledge.configs import localize
    from .knowledge.sources import SOURCES, title_of
    from .knowledge.support import support_report

    report = support_report(cfg)
    links = []
    for key in cfg.sources:
        src = SOURCES.get(key)
        if src is not None:
            links.append({"title": title_of(src, tr.current), "url": src.url})
    if cfg.url:
        links.append({"title": tr.t("sources.details"), "url": cfg.url})
    return {
        "key": cfg.key,
        "heading": cfg.heading(tr.current),
        "status": tr.t("sources.status." + cfg.status),
        "statusTone": STATUS_TONES.get(cfg.status, "muted"),
        "support": tr.t("support.level." + report.level),
        "supportTone": SUPPORT_TONES.get(report.level, "warn"),
        "supportTip": "\n".join([tr.t("support.tooltip")]
                                + ["- " + tr.t(key) for key in report.failed]),
        "meta": config_meta(cfg),
        "kexts": ", ".join(localize(v, tr.current) for v in cfg.kexts),
        "ssdts": ", ".join(localize(v, tr.current) for v in cfg.ssdts),
        "quirks": ", ".join(localize(v, tr.current) for v in cfg.quirks),
        "note": cfg.text(tr.current),
        "links": links,
    }


def connector_key(row: dict) -> str:
    """Ключ подписи типа разъёма для строки порта."""
    if not row.get("type_known", True):
        return "usbmap.conn_unknown"
    return _CONNECTOR_KEYS.get(int(row.get("connector") or 0), "")


def connector_text(row: dict) -> str:
    if not row.get("type_known", True):
        return tr.t("usbmap.conn_unknown")
    key = _CONNECTOR_KEYS.get(int(row.get("connector") or 0))
    if key:
        return tr.t(key)
    return tr.t("usbmap.conn_other").format(type=int(row.get("connector") or 0))


class CheckWorker(QThread):
    """Аудит EFI и ocvalidate в фоне: интерфейс не замирает."""

    done = Signal(object, object)
    failed = Signal(str)

    def __init__(self, efi_root: Path, config: Path):
        super().__init__()
        self.efi_root = efi_root
        self.config = config

    def run(self) -> None:
        try:
            from .analyzer.engine import audit_efi
            from .builder.ocvalidate import find_ocvalidate, run_ocvalidate

            audit = list(audit_efi(self.efi_root))
            result = {"errors": [], "warnings": [], "missing_keys": [],
                      "tool_missing": False}
            try:
                ocv = run_ocvalidate(self.config, ocvalidate=find_ocvalidate())
                result = {
                    "errors": list(ocv.errors),
                    "warnings": list(ocv.warnings),
                    "missing_keys": list(getattr(ocv, "missing_keys", []) or []),
                    "tool_missing": bool(getattr(ocv, "tool_missing", False)),
                }
            except Exception as exc:  # комментарий: аудит важнее ocvalidate
                result["warnings"] = [f"ocvalidate: {exc}"]
            self.done.emit(audit, result)
        except Exception as exc:
            self.failed.emit(f"{type(exc).__name__}: {exc}")


def manual_selection_dict(selection) -> dict:
    """ManualSelection → словарь для QML (и обратно в manual_selection)."""
    return {
        "cpu": selection.cpu,
        "laptop": selection.laptop,
        "cores": selection.cores,
        "gpu": selection.gpu,
        "audio": selection.audio_codec,
        "ethernet": selection.ethernet,
        "wifi": selection.wifi,
        "nvme": selection.nvme,
        "thunderbolt": selection.thunderbolt,
        "tb_model": selection.tb_model,
        "touchpad": selection.touchpad,
        "macos": "",
        "smbios": "",
        "airport": False,
    }


def manual_selection(values: dict):
    """Словарь из QML → ManualSelection."""
    from .knowledge import manual_hw

    return manual_hw.ManualSelection(
        cpu=str(values.get("cpu", "") or "intel-8d"),
        laptop=bool(values.get("laptop")),
        cores=int(values.get("cores", 0) or 0),
        gpu=str(values.get("gpu", "") or ""),
        audio_codec=str(values.get("audio", "") or ""),
        ethernet=str(values.get("ethernet", "") or ""),
        wifi=str(values.get("wifi", "") or ""),
        nvme=bool(values.get("nvme", True)),
        thunderbolt=bool(values.get("thunderbolt")),
        tb_model=str(values.get("tb_model", "") or ""),
        touchpad=str(values.get("touchpad", "ps2") or "ps2"),
    )


def selection_from_profile(profile) -> dict:
    """Железо из сканирования в терминах ручной формы."""
    from .knowledge import manual_hw

    cpu = getattr(profile, "cpu", None)
    vendor = (getattr(cpu, "vendor", "") or "").lower()
    generation = int(getattr(cpu, "generation", 0) or 0)
    laptop = str(getattr(profile, "platform", "")) == "laptop"
    key = ""
    if vendor == "amd":
        key = f"amd-zen{generation - 8 if generation > 8 else 1}d"
        if generation == 10:
            key = "amd-zen2d"
        elif generation == 11:
            key = "amd-zen3d"
        elif generation == 12:
            key = "amd-zen4d"
        key = key.replace("d", "m") if laptop else key
    elif vendor == "intel":
        key = manual_hw.intel_option_key(generation, laptop)
    gpu = getattr(profile, "dgpu", None) or getattr(profile, "igpu", None)
    gpu_key = ""
    if gpu is not None:
        vendor_gpu = (getattr(gpu, "vendor", "") or "").lower()
        device = (getattr(gpu, "device_id", "") or "").lower().replace("0x", "")
        if vendor_gpu in ("amd", "nvidia"):
            gpu_key = device or vendor_gpu
        elif device:
            gpu_key = device
    audio = getattr(profile, "audio", None)
    net = getattr(profile, "net", None)
    storage = getattr(profile, "storage", None)
    touch = str(getattr(profile, "touchpad_type", "") or "none")
    if not laptop or touch not in {key for key, _ in manual_hw.TOUCHPAD_OPTIONS}:
        touch = "ps2" if laptop else "none"
    return {
        "cpu": key,
        "laptop": laptop,
        "cores": max(2, min(64, int(getattr(cpu, "core_count", 0)
                                    or getattr(cpu, "cores", 4) or 4))),
        "gpu": gpu_key,
        "audio": str(getattr(audio, "codec", "") or ""),
        "ethernet": (getattr(net, "eth_chipset", "") or "").lower(),
        "wifi": (getattr(net, "wifi_chipset", "") or "").lower(),
        "nvme": bool(getattr(storage, "nvme_present", False)) if storage else True,
        "thunderbolt": bool(getattr(profile, "has_thunderbolt", False)),
        "tb_model": str(getattr(profile, "tb_model", "") or ""),
        "touchpad": touch,
        "macos": "",
        "smbios": "",
        "airport": False,
    }


class Bridge(QObject):
    """Мост QML ↔ Python: данные, сборка и проверка."""

    stringsChanged = Signal()
    themeChanged = Signal()
    profileChanged = Signal()
    macosChanged = Signal()
    busyChanged = Signal()
    progressChanged = Signal()
    buildResultChanged = Signal()
    issuesChanged = Signal()
    checkingChanged = Signal()
    usbBusyChanged = Signal()
    usbDevicesChanged = Signal()
    usbLogChanged = Signal()
    usbMapChanged = Signal()
    diskMapChanged = Signal()
    installersChanged = Signal()
    netbootChanged = Signal()
    message = Signal(str, str)  # текст, тон (ok/warn/err/info)

    def __init__(self, theme: str = "dark", accent: str = ""):
        super().__init__()
        self._theme = theme
        self._accent = accent
        self._profile = None
        self._macos: list[dict] = []
        self._macos_name = ""
        self._busy = False
        self._checking = False
        self._progress = 0
        self._status = ""
        self._build_ok = None
        self._build_dir = ""
        self._issues: list[dict] = []
        self._threads: list[object] = []
        self._default_dir = str(Path.home() / "Documents")
        self._usb_devices: list[dict] = []
        self._usb_log: list[str] = []
        self._usb_busy = False
        self._usb_worker = None
        self._map_ports: list[dict] = []
        self._map_info: dict = {"controllers": 0, "ports": 0}
        self._map_log: list[str] = []
        self._map_busy = False
        self._map_plist = None
        self._map_worker = None
        self._disk_busy = False
        self._disk_text = ""
        self._disk_warnings: list[str] = []
        self._disk_worker = None
        self._installer_busy = False
        self._installer_progress = 0
        self._installer_status = ""
        self._installer_log: list[str] = []
        self._installer_worker = None

    # --- свойства, которые читает QML ---
    @Property("QVariantMap", notify=stringsChanged)
    def strings(self):
        return strings()

    @Property("QVariantList", notify=stringsChanged)
    def navItems(self):
        return nav_items()

    @Property("QVariantMap", notify=themeChanged)
    def theme(self):
        return theme_map(self._theme, self._accent)

    @Property("QVariantMap", notify=profileChanged)
    def profile(self):
        return self._profile_dict()

    @Property("QVariantList", notify=macosChanged)
    def macosList(self):
        return self._macos

    @Property(str, notify=macosChanged)
    def macosName(self):
        return self._macos_name

    @Property(str, constant=True)
    def defaultDir(self):
        return self._default_dir

    @Property(str, constant=True)
    def version(self):
        return __version__

    @Property(str, notify=themeChanged)
    def themeName(self):
        return self._theme

    @Property(str, notify=themeChanged)
    def accent(self):
        return self._accent

    @Property("QVariantList", notify=stringsChanged)
    def languages(self):
        from .i18n import LANGS

        return [{"code": item.code, "native": item.native,
                 "active": item.code == tr.current} for item in LANGS]

    @Property("QVariantMap", constant=True)
    def links(self):
        from .ui.main_window import MainWindow

        return {
            "wallet": MainWindow._DONATE_WALLET,
            "yoomoney": MainWindow._DONATE_URL,
            "alerts": MainWindow._DONATE_ALERTS_URL,
            "releases": "https://github.com/SLEP-KOMP/HackicLab/releases",
            "github": "https://github.com/SLEP-KOMP/HackicLab",
            "issues": "https://github.com/SLEP-KOMP/HackicLab/issues",
        }

    @Property(str, constant=True)
    def licenseName(self):
        return "MIT"

    @Property(str, notify=stringsChanged)
    def language(self):
        return tr.current

    # --- USB ---
    @Property("QVariantList", notify=usbDevicesChanged)
    def usbDevices(self):
        return self._usb_devices

    @Property("QVariantList", notify=usbLogChanged)
    def usbLog(self):
        return self._usb_log

    @Property(bool, notify=usbBusyChanged)
    def usbBusy(self):
        return self._usb_busy

    @Property("QVariantList", constant=True)
    def recoveryVersions(self):
        from .builder.recovery import MACOS_VERSIONS

        return [{"key": item.name, "title": item.name} for item in MACOS_VERSIONS]

    @Property("QVariantMap", constant=True)
    def usbDefaults(self):
        from . import uistate

        return {
            "mode": str(uistate.get("usb_mode", "full") or "full"),
            "recovery": bool(uistate.get("usb_recovery", True)),
            "source": str(uistate.get("usb_source", "") or ""),
            "map": bool(uistate.get("usb_map", True)),
        }

    @Slot(str, result=str)
    def confirmPhrase(self, device: str) -> str:
        """Фраза подтверждения ровно по тому, что видно в поле."""
        raw = (device or "").strip().upper()
        if len(raw) == 2 and raw.endswith(":"):
            return f"WRITE {raw}"
        for item in self._usb_devices:
            if item.get("device") == device:
                number = str(item.get("disk_number", "") or "").strip()
                if number:
                    return f"WRITE DISK {number}"
        if raw.startswith("DISK"):
            return f"WRITE {raw}"
        return f"WRITE {raw}" if raw else ""

    @Property(bool, notify=busyChanged)
    def busy(self):
        return self._busy

    @Property(bool, notify=checkingChanged)
    def checking(self):
        return self._checking

    @Property(int, notify=progressChanged)
    def progress(self):
        return self._progress

    @Property(str, notify=progressChanged)
    def status(self):
        return self._status

    @Property(bool, notify=buildResultChanged)
    def buildOk(self):
        return bool(self._build_ok)

    @Property(str, notify=buildResultChanged)
    def buildDir(self):
        return self._build_dir

    @Property("QVariantList", notify=issuesChanged)
    def issues(self):
        return self._issues

    @Property("QVariantMap", notify=issuesChanged)
    def issueCounts(self):
        counts = {"err": 0, "warn": 0, "info": 0}
        for issue in self._issues:
            tone = issue.get("tone", "info")
            counts[tone] = counts.get(tone, 0) + 1
        return counts

    # --- действия ---
    def _set_busy(self, value: bool) -> None:
        if self._busy != value:
            self._busy = value
            self.busyChanged.emit()

    def _set_checking(self, value: bool) -> None:
        if self._checking != value:
            self._checking = value
            self.checkingChanged.emit()

    @Slot(str)
    def setTheme(self, name: str) -> None:
        from . import uistate

        self._theme = name or "dark"
        uistate.save(theme=self._theme)
        self.themeChanged.emit()

    @Slot(str)
    def setAccent(self, value: str) -> None:
        from . import uistate

        self._accent = value or ""
        uistate.save(accent=self._accent)
        self.themeChanged.emit()

    @Slot(str)
    def setLanguage(self, lang: str) -> None:
        from . import uistate

        tr.set_lang(lang or "ru")
        uistate.save(language=tr.current)
        self.stringsChanged.emit()
        self.macosChanged.emit()

    @Slot()
    def scan(self) -> None:
        from .ui._workers import ScanWorker

        if self._busy:
            return
        self._set_busy(True)
        self._progress = 0
        self._status = tr.t("wizard.hint.scan")
        self.progressChanged.emit()
        worker = ScanWorker()
        self._threads.append(worker)
        worker.done.connect(self._scan_done)
        worker.failed.connect(self._scan_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _drop(self, worker) -> None:
        if worker in self._threads:
            self._threads.remove(worker)

    def _scan_done(self, profile) -> None:
        self._profile = profile
        self._set_busy(False)
        self._status = ""
        self.progressChanged.emit()
        self.profileChanged.emit()
        self._rebuild_macos()
        self.message.emit(tr.t("wizard.hint.hw"), "ok")

    def _scan_failed(self, text: str) -> None:
        self._set_busy(False)
        self.progressChanged.emit()
        self.message.emit(text or "scan failed", "err")

    def _profile_dict(self) -> dict:
        p = self._profile
        if p is None:
            return {}
        cpu = getattr(p, "cpu", None)
        gpu = getattr(p, "dgpu", None) or getattr(p, "igpu", None)
        audio = getattr(p, "audio", None)
        net = getattr(p, "net", None)
        return {
            "cpu": str(getattr(cpu, "name", "") or ""),
            "vendor": str(getattr(cpu, "vendor", "") or ""),
            "generation": int(getattr(cpu, "generation", 0) or 0),
            "gpu": str(getattr(gpu, "name", "") or ""),
            "gpu_id": str(getattr(gpu, "device_id", "") or ""),
            "audio": str(getattr(audio, "codec", "") or ""),
            "ethernet": str(getattr(net, "eth_chipset", "") or ""),
            "wifi": str(getattr(net, "wifi_chipset", "") or ""),
            "platform": str(getattr(p, "platform", "") or ""),
            "smbios": str(getattr(p, "smbios", "") or ""),
        }

    def _rebuild_macos(self) -> None:
        p = self._profile
        self._macos = []
        self._macos_name = ""
        if p is not None:
            self._macos = self._macos_entries(p)
            if self._macos:
                self._macos_name = self._macos[0]["name"]
        self.macosChanged.emit()

    @staticmethod
    def _macos_entries(profile) -> list[dict]:
        """Версии macOS не выше потолка конкретного профиля."""
        ceiling = max_macos_for(profile)
        order = list(MACOS_ORDER)

        def rank(name: str) -> int:
            low = (name or "").lower()
            return next((i for i, item in enumerate(order)
                         if item.lower() in low), -1)

        limit = rank(ceiling)
        entries = []
        for entry in BUILDABLE_MACOS:
            name = entry.get("name", "")
            if limit >= 0 and rank(name) > limit:
                continue
            entries.append({
                "name": name,
                "version": str(entry.get("version", "")),
                "release": str(entry.get("release", "")),
                "max": rank(name) == limit,
            })
        return entries

    @Slot(str)
    def setMacos(self, name: str) -> None:
        self._macos_name = name
        self.macosChanged.emit()

    @Slot(str, bool, bool, str, bool)
    def build(self, folder: str, gui_picker: bool, usb_toolbox: bool,
              macos: str = "", replace: bool = False) -> None:
        if self._profile is None or self._busy:
            self.message.emit(tr.t("wizard.hw.need_scan"), "warn")
            return
        target_name = macos or self._macos_name
        if not target_name:
            self.message.emit(tr.t("wizard.macos.no_profile"), "warn")
            return
        self._start_build(self._profile, target_name, folder,
                          gui_picker, usb_toolbox, replace)

    def _start_build(self, profile, target_name: str, folder: str,
                     gui_picker: bool, usb_toolbox: bool,
                     replace: bool) -> None:
        from .builder import BuildOptions, BuildPlan
        from .ui._workers import BuildWorker

        base = Path(folder).expanduser() if folder else Path(self._default_dir)
        stamp = __import__("time").strftime("%Y%m%d-%H%M")
        target = base if replace else base / f"HackicLab-EFI-{stamp}"
        if replace:
            existing = target / "EFI"
            if existing.is_dir():
                try:
                    from .builder.usb_writer import backup_efi

                    backup_efi(existing)
                except Exception:
                    pass
        try:
            options = BuildOptions(target_macos=target_name,
                                   gui_picker=bool(gui_picker),
                                   usb_toolbox=bool(usb_toolbox))
            plan = BuildPlan(profile=profile, options=options)
        except Exception as exc:
            self.message.emit(f"{type(exc).__name__}: {exc}", "err")
            return
        self._set_busy(True)
        self._progress = 0
        self._status = ""
        self._build_ok = None
        self._build_dir = ""
        self.buildResultChanged.emit()
        self.progressChanged.emit()
        worker = BuildWorker(plan, target)
        self._threads.append(worker)
        worker.progress.connect(self._build_progress)
        worker.done.connect(self._build_done)
        worker.failed.connect(self._build_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _build_progress(self, percent: int, text: str) -> None:
        self._progress = int(percent)
        self._status = str(text)
        self.progressChanged.emit()

    def _build_done(self, result) -> None:
        ok = bool(getattr(result, "ok", False))
        root = str(getattr(result, "root", "") or "")
        self._set_busy(False)
        self._progress = 100
        self._build_ok = ok
        self._build_dir = root
        self.progressChanged.emit()
        self.buildResultChanged.emit()
        text = tr.t("wizard.build.saved").replace("{path}", root) if ok else \
            tr.t("wizard.build.fail")
        self.message.emit(text, "ok" if ok else "err")

    def _build_failed(self, text: str) -> None:
        self._set_busy(False)
        self._build_ok = False
        self.buildResultChanged.emit()
        self.message.emit(text or tr.t("wizard.build.fail"), "err")

    # --- ручная сборка ---
    @Slot(bool, result="QVariantMap")
    def manualCatalog(self, laptop: bool) -> dict:
        """Списки железа для формы: зависят от того, ноутбук это или ПК."""
        from .knowledge import manual_hw
        from .knowledge.thunderbolt import CONTROLLERS

        def title(text: str) -> str:
            return manual_hw.ui_title(text, tr.current) if text else ""

        return {
            "cpus": [{"key": item.key, "title": title(item.title)}
                     for item in manual_hw.cpu_options_for(laptop)],
            "gpus": [{"key": item.key, "title": title(item.title)}
                     for item in manual_hw.gpu_options_for(laptop)],
            "ethernets": [{"key": key, "title": title(text)}
                          for key, text in manual_hw.ETHERNET_OPTIONS],
            "wifis": [{"key": key, "title": title(text),
                       "note": title(manual_hw.WIFI_NOTES.get(key, ""))}
                      for key, text in manual_hw.WIFI_OPTIONS],
            "touchpads": [{"key": key, "title": title(text)}
                          for key, text in manual_hw.TOUCHPAD_OPTIONS],
            "thunderbolt": [{"key": "", "title": tr.t("manual.tb_auto")}]
            + [{"key": item.key, "title": item.name} for item in CONTROLLERS],
            "defaults": {"cpu": "intel-8d", "cores": 4, "touchpad": "none"},
        }

    @Slot(result="QVariantMap")
    def manualFromScan(self) -> dict:
        if self._profile is None:
            self.message.emit(tr.t("manual.need_scan"), "warn")
            return {}
        return selection_from_profile(self._profile)

    @Slot("QVariantMap", result="QVariantMap")
    def manualReview(self, values) -> dict:
        """Проверка ручного выбора по базам: что получится и где проблемы."""
        from .knowledge import manual_hw

        profile = manual_hw.build_profile(manual_selection(values))
        target = str(values.get("macos", "") or "")
        airport = bool(values.get("airport")) and self._airport_applicable(profile, target)
        data = manual_hw.review(
            profile, target, "airport" if airport else "itlwm",
            smbios_override=str(values.get("smbios", "") or ""),
        )
        platform = str(data["platform"] or "")
        platform_key = f"hw.platform.{platform}"
        platform_label = tr.t(platform_key)
        if platform_label == platform_key:
            platform_label = platform
        return {
            "generation": data["generation"],
            "codename": data["codename"],
            "platform": platform_label,
            "max_macos": data["max_macos"],
            "smbios": data["smbios"],
            "kexts": data["kexts"][:8],
            "kext_count": data["kext_count"],
            "ssdts": data["ssdts"],
            "issues": [{"level": item["level"],
                        "text": manual_hw.ui_issue(item["text"], tr.current)}
                       for item in data["issues"]],
            "macos": self._macos_entries(profile),
            "smbiosOptions": list(manual_hw.smbios_options(profile)),
            "airportApplicable": self._airport_applicable(profile, target),
        }

    @Slot("QVariantMap", str, bool, bool, bool)
    def manualBuild(self, values, folder: str, gui_picker: bool,
                    usb_toolbox: bool, replace: bool = False) -> None:
        from .knowledge import manual_hw

        if self._busy:
            return
        profile = manual_hw.build_profile(manual_selection(values))
        target = str(values.get("macos", "") or "")
        if not target:
            entries = self._macos_entries(profile)
            target = entries[0]["name"] if entries else ""
        if not target:
            self.message.emit(tr.t("wizard.macos.need"), "warn")
            return
        self._start_build(profile, target, folder, gui_picker,
                          usb_toolbox, replace)

    @staticmethod
    def _airport_applicable(profile, target: str) -> bool:
        """AirportItlwm есть только для Intel и macOS не новее Sonoma."""
        from .knowledge.mac_range import index_of
        from .knowledge.oc_platforms import max_macos_for

        chip = (getattr(getattr(profile, "net", None), "wifi_chipset", "") or "").lower()
        if chip != "intel":
            return False
        name = target or max_macos_for(profile)
        limit = index_of("Sonoma")
        pos = index_of(name)
        return limit >= 0 and 0 <= pos <= limit

    # --- USB: список флешек, запись, проверка ---
    @Slot()
    def refreshUsb(self) -> None:
        from .ui._workers import UsbListWorker

        if self._usb_busy:
            return
        worker = UsbListWorker()
        self._threads.append(worker)
        worker.done.connect(self._usb_devices_done)
        worker.failed.connect(self._usb_devices_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _usb_devices_done(self, devices) -> None:
        rows = []
        for dev in devices or []:
            rows.append({
                "device": str(getattr(dev, "device", "") or ""),
                "label": str(getattr(dev, "label", "") or ""),
                "model": str(getattr(dev, "model", "") or ""),
                "size": str(getattr(dev, "size", "") or ""),
                "letter": str(getattr(dev, "letter", "") or ""),
                "disk_number": str(getattr(dev, "disk_number", "") or ""),
                "raw": bool(getattr(dev, "raw", False)),
            })
        self._usb_devices = rows
        self.usbDevicesChanged.emit()
        if not rows:
            self.message.emit(tr.t("usb.no_devices"), "warn")

    def _usb_devices_failed(self, text: str) -> None:
        self._usb_devices = []
        self.usbDevicesChanged.emit()
        self.message.emit(text or tr.t("usb.no_devices"), "err")

    @Slot(str, bool, str, bool)
    def saveUsbSettings(self, mode: str, recovery: bool, source: str,
                        make_map: bool) -> None:
        from . import uistate

        if mode in ("full", "formatted", "repair"):
            uistate.save(usb_mode=mode)
        uistate.save(usb_recovery=bool(recovery), usb_source=str(source or ""),
                     usb_map=bool(make_map))

    @Slot()
    def clearUsbLog(self) -> None:
        self._usb_log = []
        self.usbLogChanged.emit()

    @Slot(str, result=str)
    def verifyUsb(self, path: str) -> str:
        """Сверка записанной флешки с манифестом сборки (только чтение)."""
        from .builder.integrity_manifest import verify_manifest

        raw = (path or "").strip().strip('"')
        if not raw:
            return tr.t("usb.verify_no_efi")
        root = Path(raw)
        if root.is_dir() and (root / "EFI").is_dir():
            root = root / "EFI"
        if not (root / "OC" / "config.plist").is_file():
            return tr.t("usb.verify_no_efi")
        report = verify_manifest(root)
        if report is None:
            return tr.t("usb.verify_no_manifest")
        if report.ok:
            return tr.t("usb.verify_ok").format(count=report.checked)
        return tr.t("usb.verify_bad").format(count=report.drift)

    @Slot("QVariantMap")
    def writeUsb(self, request) -> None:
        """Запись EFI на флешку. Запускается только с точной фразой-подтверждением."""
        from .builder.usb_writer import is_admin
        from .ui._workers import USBWriteWorker

        if self._usb_busy:
            return
        source_raw = str(request.get("source", "") or "").strip().strip('"')
        device = str(request.get("device", "") or "")
        mode = str(request.get("mode", "full") or "full")
        phrase = str(request.get("phrase", "") or "").strip().upper()
        recovery = str(request.get("recovery", "") or "")
        make_map = bool(request.get("map", False))
        if mode not in ("full", "formatted", "repair"):
            mode = "full"
        if not source_raw or not Path(source_raw).is_dir():
            self.message.emit(tr.t("usb.need_source"), "warn")
            return
        if device not in [item["device"] for item in self._usb_devices]:
            self.message.emit(tr.t("usb.no_devices"), "warn")
            return
        expected = self.confirmPhrase(device)
        if not expected or phrase != expected.upper():
            self.message.emit(f"{tr.t('usb.confirm_mismatch')} {expected}", "err")
            return
        if not is_admin():
            self.message.emit(tr.t("usb.need_admin"), "err")
            return

        self._usb_busy = True
        self._usb_log = [tr.t("usb.running")]
        self.usbBusyChanged.emit()
        self.usbLogChanged.emit()
        worker = USBWriteWorker(
            Path(source_raw), device, mode in ("formatted", "repair"),
            recovery, "", make_map,
        )
        self._usb_worker = worker
        worker.signal.connect(self._usb_log_line)
        worker.done.connect(self._usb_write_done)
        worker.failed.connect(self._usb_write_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _usb_log_line(self, text: str) -> None:
        self._usb_log.append(str(text))
        self.usbLogChanged.emit()

    def _usb_write_done(self, result) -> None:
        self._usb_busy = False
        self._usb_worker = None
        self.usbBusyChanged.emit()
        ok = bool(getattr(result, "ok", False))
        letter = str(getattr(result, "target_letter", "") or "")
        error = str(getattr(result, "error", "") or "")
        if ok:
            self._usb_log.append(f"{tr.t('usb.done')} → {letter}")
            self.usbLogChanged.emit()
            self.message.emit(f"{tr.t('usb.done')} → {letter}", "ok")
        else:
            self._usb_log.append(f"ERROR: {error}")
            self.usbLogChanged.emit()
            self.message.emit(error or tr.t("usb.failed"), "err")

    def _usb_write_failed(self, text: str) -> None:
        self._usb_busy = False
        self._usb_worker = None
        self.usbBusyChanged.emit()
        self._usb_log.append(f"ERROR: {text}")
        self.usbLogChanged.emit()
        self.message.emit(str(text), "err")

    # --- USB-карта: порты UTBMap и карта дисков ---
    @Property("QVariantList", notify=usbMapChanged)
    def usbMapPorts(self):
        return self._map_ports

    @Property("QVariantMap", notify=usbMapChanged)
    def usbMapInfo(self):
        return dict(self._map_info)

    @Property(bool, notify=usbMapChanged)
    def usbMapBusy(self):
        return self._map_busy

    @Property("QVariantList", notify=usbMapChanged)
    def usbMapLog(self):
        return self._map_log

    @Property("QVariantList", notify=profileChanged)
    def storageWarnings(self):
        from .knowledge.storage_support import warnings as storage_warnings

        storage = getattr(self._profile, "storage", None) \
            if self._profile is not None else None
        if storage is None:
            return []
        return [f"⚠ {line}" for line in storage_warnings(storage, tr.current)]

    @Property(bool, notify=diskMapChanged)
    def diskMapBusy(self):
        return self._disk_busy

    @Property(str, notify=diskMapChanged)
    def diskMapText(self):
        return self._disk_text

    @Property("QVariantList", notify=diskMapChanged)
    def diskMapWarnings(self):
        return self._disk_warnings

    @Slot()
    def runUsbMap(self) -> None:
        """Определение портов (DSDT → usbdump) в фоне; limit=None как во вкладке."""
        from .ui._workers import UsbMapWorker

        if self._map_busy:
            return
        self._map_busy = True
        self._map_log = [tr.t("usbmap.running")]
        self.usbMapChanged.emit()
        worker = UsbMapWorker()
        self._map_worker = worker
        worker.done.connect(self._map_done)
        worker.failed.connect(self._map_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _map_done(self, plist, log_text: str) -> None:
        from .builder.usb_map import port_rows, summarise

        self._map_busy = False
        self._map_worker = None
        self._map_plist = plist
        self._map_log = [line for line in str(log_text or "").splitlines() if line]
        rows = []
        for row in port_rows(plist):
            rows.append({
                "controller": str(row["controller"]),
                "name": str(row["name"]),
                "index": int(row["index"]),
                "connector": int(row["connector"]),
                "known": bool(row.get("type_known", True)),
                "connector_key": connector_key(row),
                "connector_text": connector_text(row),
            })
        self._map_ports = rows
        self._map_info = summarise(plist)
        self.usbMapChanged.emit()
        if not rows:
            self.message.emit(tr.t("usbmap.none"), "warn")
        else:
            self.message.emit(tr.t("usbmap.found").format(
                ports=len(rows),
                controllers=int(self._map_info.get("controllers", 0))), "ok")

    def _map_failed(self, text: str) -> None:
        self._map_busy = False
        self._map_worker = None
        self._map_log = [f"ERROR: {text}"]
        self.usbMapChanged.emit()
        self.message.emit(str(text), "err")

    @Slot("QVariantList", str, result=str)
    def saveUsbMap(self, selection, folder: str) -> str:
        """UTBMap.kext только с выбранными портами — в указанную папку EFI."""
        from .builder.usb_map import filter_ports, write_map_kext

        if not self._map_plist:
            return tr.t("usbmap.need_map")
        pairs = set()
        for item in selection or []:
            controller = str(item.get("controller", "") or "")
            name = str(item.get("name", "") or "")
            if controller and name:
                pairs.add((controller, name))
        if not pairs:
            return tr.t("usbmap.no_selection")
        raw = str(folder or "").strip().strip('"')
        if not raw:
            return tr.t("usbmap.need_map")
        base = Path(raw)
        if (base / "OC").is_dir():
            kexts = base / "OC" / "Kexts"
        elif base.name.lower() == "oc":
            kexts = base / "Kexts"
        else:
            kexts = base
        try:
            out = write_map_kext(filter_ports(self._map_plist, pairs), kexts)
        except Exception as exc:
            text = f"{type(exc).__name__}: {exc}"
            self.message.emit(text, "err")
            return text
        text = tr.t("usbmap.saved").format(path=out)
        self.message.emit(text, "ok")
        return text

    @Slot()
    def runDiskMap(self) -> None:
        """Карта дисков и загрузчиков (только чтение) в фоне."""
        from .ui._workers import DiskMapWorker

        if self._disk_busy:
            return
        self._disk_busy = True
        self._disk_warnings = []
        self.diskMapChanged.emit()
        worker = DiskMapWorker()
        self._disk_worker = worker
        worker.done.connect(self._disk_done)
        worker.failed.connect(self._disk_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _disk_done(self, tree: str, warnings: list) -> None:
        self._disk_busy = False
        self._disk_worker = None
        self._installer_busy = False
        self._installer_progress = 0
        self._installer_status = ""
        self._installer_log: list[str] = []
        self._installer_worker = None
        self._disk_text = str(tree or tr.t("diskmap.empty"))
        lines = []
        for item in warnings or []:
            key = str(item.get("key", ""))
            params = {k: v for k, v in item.items() if k != "key"}
            try:
                lines.append("⚠ " + tr.t(key).format(**params))
            except Exception:
                lines.append("⚠ " + key)
        self._disk_warnings = lines
        self.diskMapChanged.emit()

    def _disk_failed(self, text: str) -> None:
        self._disk_busy = False
        self._disk_worker = None
        self._installer_busy = False
        self._installer_progress = 0
        self._installer_status = ""
        self._installer_log: list[str] = []
        self._installer_worker = None
        self._disk_text = ""
        self._disk_warnings = [f"⚠ {text}"]
        self.diskMapChanged.emit()
        self.message.emit(str(text), "err")

    # --- установщики macOS: Recovery и полный InstallAssistant.pkg ---
    @Property(str, notify=installersChanged)
    def installersDir(self):
        from . import uistate

        raw = str(uistate.get("installers_dir", "") or "").strip()
        if raw:
            path = Path(raw)
            try:
                path.mkdir(parents=True, exist_ok=True)
                return str(path)
            except OSError:
                pass
        from .builder.installers import default_download_dir

        path = default_download_dir()
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        return str(path)

    @Property("QVariantList", notify=installersChanged)
    def installerLog(self):
        return self._installer_log

    @Property(bool, notify=installersChanged)
    def installerBusy(self):
        return self._installer_busy

    @Property(int, notify=installersChanged)
    def installerProgress(self):
        return self._installer_progress

    @Property(str, notify=installersChanged)
    def installerStatus(self):
        return self._installer_status

    @Slot(str)
    def setInstallersDir(self, folder: str) -> None:
        from . import uistate

        raw = str(folder or "").strip().strip('"')
        if not raw:
            return
        path = Path(raw)
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self.message.emit(str(exc), "err")
            return
        uistate.save(installers_dir=str(path))
        self.installersChanged.emit()

    @Slot()
    def openInstallersDir(self) -> None:
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        folder = self.installersDir
        fitted = QUrl.fromLocalFile(folder)
        if not QDesktopServices.openUrl(fitted):
            self.message.emit(folder, "warn")

    @Slot(str, str)
    def downloadInstaller(self, kind: str, version: str) -> None:
        from .ui._workers import InstallerDownloadWorker

        if self._installer_busy:
            return
        name = str(version or "").strip()
        if not name:
            self.message.emit(tr.t("installers.need_version"), "warn")
            return
        mode = "full" if str(kind) == "full" else "recovery"
        self._installer_busy = True
        self._installer_progress = -1 if mode == "recovery" else 0
        self._installer_status = tr.t("installers.running")
        self._installer_log = [self._installer_status]
        self.installersChanged.emit()
        worker = InstallerDownloadWorker(mode, name, dest_dir=self.installersDir)
        self._installer_worker = worker
        worker.progress.connect(self._installer_step)
        worker.done.connect(self._installer_done)
        worker.failed.connect(self._installer_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _installer_step(self, percent: int, text: str) -> None:
        self._installer_progress = -1 if percent < 0 else max(0, min(100, percent))
        if text:
            self._installer_status = str(text)
            self._installer_log.append(str(text))
        self.installersChanged.emit()

    def _installer_done(self, path: str) -> None:
        self._installer_busy = False
        self._installer_worker = None
        self._installer_progress = 100
        text = tr.t("installers.done").format(path=path)
        self._installer_status = text
        self._installer_log.append(text)
        self.installersChanged.emit()
        self.message.emit(text, "ok")

    def _installer_failed(self, text: str) -> None:
        self._installer_busy = False
        self._installer_worker = None
        self._installer_progress = 0
        self._installer_status = f"{tr.t('installers.failed')}: {text}"
        self._installer_log.append(self._installer_status)
        self.installersChanged.emit()
        self.message.emit(str(text), "err")

    # --- источники: каталог конфигураций и ссылки ---
    @Property("QVariantList", notify=stringsChanged)
    def sourceCategories(self):
        from .knowledge.configs import by_category, categories_of

        out = [{"key": "", "title": tr.t("sources.all"), "count": 0}]
        for cat in categories_of():
            count = len(by_category(cat))
            out.append({"key": cat, "count": count,
                        "title": f"{tr.t('sources.cat.' + cat)} ({count})"})
        return out

    @Slot(str, str, result="QVariantList")
    def sourceConfigs(self, query: str, category: str):
        """Карточки каталога под строку поиска и категорию."""
        from .knowledge.configs import search_configs

        return [config_row(cfg) for cfg in
                search_configs(query or "", category or "")]

    @Slot(result="QVariantList")
    def similarConfigs(self):
        """Две ближайшие конфигурации каталога под просканированное железо."""
        from .knowledge.configs import similar_configs

        if self._profile is None:
            return []
        return [{"heading": cfg.heading(tr.current),
                 "status": tr.t("sources.status." + cfg.status),
                 "tone": STATUS_TONES.get(cfg.status, "muted"),
                 "meta": config_meta(cfg)}
                for cfg in similar_configs(self._profile, limit=2)]

    @Slot(result="QVariantList")
    def sourceGroups(self):
        """Ссылки по группам: железо, гайды, EFI, сообщество."""
        from .knowledge.sources import (
            GROUP_COMMUNITY,
            GROUP_EFI,
            GROUP_GUIDES,
            GROUP_HARDWARE,
            note_of,
            sources_by_group,
            title_of,
        )

        out = []
        groups = ((GROUP_HARDWARE, "sources.hardware"),
                  (GROUP_GUIDES, "sources.guides"),
                  (GROUP_EFI, "sources.efi"),
                  (GROUP_COMMUNITY, "sources.community"))
        for group, key in groups:
            items = [{"title": title_of(src, tr.current),
                      "note": note_of(src, tr.current),
                      "url": src.url}
                     for src in sources_by_group(group, tr.current)]
            out.append({"title": tr.t(key), "items": items})
        return out

    @Slot(result=str)
    def suggestConfig(self) -> str:
        """Открывает issue с обезличенным описанием просканированного железа."""
        from .knowledge import registry as hw_registry

        if self._profile is None:
            text = tr.t("sources.no_profile")
            self.message.emit(text, "warn")
            return text
        try:
            record = hw_registry.find(self._profile) or hw_registry.register(
                self._profile)
        except Exception:
            record = None
        if record and hw_registry.open_issue(record):
            text = tr.t("sources.unknown_opened")
            self.message.emit(text, "ok")
            return text
        text = tr.t("sources.unknown_failed")
        self.message.emit(text, "warn")
        return text

    # --- для админов: сетевая загрузка (PXE / HTTP(S)) ---
    @Property("QVariantMap", notify=netbootChanged)
    def netbootDefaults(self):
        """Текущие сохранённые параметры сетевой загрузки."""
        from .knowledge import netboot as nb

        cfg = netboot_config()
        return {
            "enabled": cfg.enabled, "protocol": cfg.protocol,
            "httpsOnly": cfg.https_only, "ipv6": cfg.ipv6, "uri": cfg.uri,
            "mac": cfg.mac, "ip": cfg.ip, "mask": cfg.mask,
            "gateway": cfg.gateway, "dns": cfg.dns, "aux": cfg.aux,
            "hasCert": bool(cfg.cert_pem.strip()),
            "certText": netboot_cert_text(cfg.cert_pem),
            "http": cfg.wants_http,
            "summary": netboot_summary(cfg),
            "drivers": len(nb.drivers(cfg)) if cfg.enabled else 0,
        }

    @Slot("QVariantMap")
    def saveNetboot(self, values) -> None:
        """Сохраняет форму: сборка читает состояние, а не страницу."""
        from . import uistate

        changes = {}
        for field, key in _NETBOOT_FIELDS.items():
            if field not in values:
                continue
            raw = values[field]
            if field in ("enabled", "httpsOnly", "ipv6", "aux"):
                changes[key] = bool(raw)
            else:
                changes[key] = str(raw or "").strip()
        if not changes:
            return
        uistate.save(**changes)
        self.netbootChanged.emit()

    @Slot(result="QVariantList")
    def checkNetboot(self):
        """Ошибки параметров; пустой список — сборка готова их использовать."""
        from .knowledge import netboot as nb

        cfg = netboot_config()
        errors = [str(item) for item in nb.validate(cfg)]
        if errors:
            self.message.emit(tr.t("admin.check_bad"), "warn")
        else:
            self.message.emit(tr.t("admin.check_ok"), "ok")
        return errors

    @Slot(str, result=str)
    def netbootDocument(self) -> str:
        from .knowledge import netboot as nb

        return nb.server_instructions(netboot_config())

    @Slot(str, result=str)
    def saveNetbootDocument(self, path: str) -> str:
        from .knowledge import netboot as nb

        raw = str(path or "").strip().strip('"')
        if not raw:
            return tr.t("admin.doc_error").format(error="—")
        target = Path(raw)
        if target.suffix == "":
            target = target.with_suffix(".txt")
        try:
            target.write_text(nb.server_instructions(netboot_config()),
                              encoding="utf-8")
        except OSError as exc:
            text = tr.t("admin.doc_error").format(error=exc)
            self.message.emit(text, "err")
            return text
        text = tr.t("admin.doc_saved").format(path=target)
        self.message.emit(text, "ok")
        return text

    @Slot(str, result=str)
    def setNetbootCert(self, path: str) -> str:
        """Читает PEM-файл и сохраняет его содержимое для NVRAM."""
        from . import uistate

        raw = str(path or "").strip().strip('"')
        if not raw:
            return ""
        try:
            text = Path(raw).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            result = tr.t("admin.cert_read_error").format(error=exc)
            self.message.emit(result, "err")
            return result
        if "BEGIN CERTIFICATE" not in text:
            self.message.emit(tr.t("admin.cert_bad"), "err")
            return tr.t("admin.cert_bad")
        uistate.save(netboot_cert=text)
        self.netbootChanged.emit()
        return netboot_cert_text(text)

    @Slot(result=str)
    def clearNetbootCert(self) -> str:
        from . import uistate

        uistate.save(netboot_cert="")
        self.netbootChanged.emit()
        return netboot_cert_text("")

    @Slot(str)
    def check(self, path: str) -> None:
        """Аудит EFI и прогон ocvalidate; результат — список замечаний."""
        if self._checking:
            return
        raw = (path or "").strip().strip('"')
        if not raw:
            self.message.emit(tr.t("validate.audit_need_path"), "warn")
            return
        target = Path(raw)
        cfg = target
        if target.is_dir():
            for candidate in (target / "EFI" / "OC" / "config.plist",
                              target / "OC" / "config.plist",
                              target / "config.plist"):
                if candidate.is_file():
                    cfg = candidate
                    break
        if not cfg.is_file():
            self.message.emit(tr.t("validate.audit_need_path"), "warn")
            return
        efi_root = cfg.parent.parent if cfg.parent.name.upper() == "OC" else cfg.parent
        self._issues = []
        self.issuesChanged.emit()
        self._set_checking(True)
        worker = CheckWorker(efi_root, cfg)
        self._threads.append(worker)
        worker.done.connect(self._check_done)
        worker.failed.connect(self._check_failed)
        worker.finished.connect(lambda: self._drop(worker))
        worker.start()

    def _check_done(self, audit: list, ocv: dict) -> None:
        issues: list[dict] = []
        for issue in audit:
            issues.append(self._issue_dict(issue))
        for text in ocv.get("errors", []):
            issues.append({"tone": "err", "title": str(text),
                           "detail": "", "fix": ""})
        for text in ocv.get("warnings", []):
            issues.append({"tone": "warn", "title": str(text),
                           "detail": "", "fix": ""})
        if ocv.get("tool_missing"):
            issues.append({"tone": "info",
                           "title": tr.t("validate.no_ocvalidate"),
                           "detail": "", "fix": ""})
        self._issues = issues
        self.issuesChanged.emit()
        self._set_checking(False)
        if not issues:
            self.message.emit(tr.t("validate.audit_no_findings"), "ok")

    def _check_failed(self, text: str) -> None:
        self._set_checking(False)
        self.message.emit(text, "err")

    @staticmethod
    def _issue_dict(issue) -> dict:
        from .ui._common import _issue_title

        severity = int(getattr(issue, "severity", 0) or 0)
        tone = {2: "err", 1: "warn", 0: "info"}.get(severity, "info")
        code = getattr(issue, "code", "") or ""
        fix = tr.issue(code, "fix", getattr(issue, "suggestion", "") or "") \
            if code else ""
        return {
            "tone": tone,
            "title": _issue_title(issue),
            "detail": str(getattr(issue, "detail", "") or ""),
            "fix": str(fix or ""),
        }

    @Slot(str)
    def reveal(self, path: str) -> None:
        from PySide6.QtCore import QProcess

        raw = (path or "").strip()
        if raw and Path(raw).exists():
            QProcess.startDetached("explorer", [str(Path(raw))])

    @Slot(str)
    def openUrl(self, url: str) -> None:
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        raw = (url or "").strip()
        if raw.startswith("https://"):
            QDesktopServices.openUrl(QUrl(raw))

    @Slot(str)
    def copyText(self, text: str) -> None:
        app = QGuiApplication.instance()
        if app is not None:
            app.clipboard().setText(text or "")
            self.message.emit(tr.t("patches.copied"), "ok")


def qml_dir() -> Path:
    return Path(__file__).resolve().parent / "qml"


def run_qml_app() -> int:
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    app.setApplicationName("HackicLab")
    app.setApplicationDisplayName("HackicLab")
    from . import uistate

    lang = str(uistate.get("language", "") or "")
    tr.set_lang(lang or tr.current or "ru")
    engine = QQmlApplicationEngine()
    bridge = Bridge(theme=str(uistate.get("theme", "dark") or "dark"),
                    accent=str(uistate.get("accent", "") or ""))
    context = engine.rootContext()
    context.setContextProperty("bridge", bridge)

    def push_theme() -> None:
        context.setContextProperty("theme", bridge.theme)

    bridge.themeChanged.connect(push_theme)
    push_theme()
    source = qml_dir() / "Main.qml"
    engine.load(QUrl.fromLocalFile(str(source)))
    if not engine.rootObjects():
        print(f"QML не загрузился: {source}", file=sys.stderr)
        return 1
    return app.exec()


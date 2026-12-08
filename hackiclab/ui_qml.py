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
    "validate.title", "validate.subtitle", "validate.run",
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
            ceiling = max_macos_for(p)
            order = list(MACOS_ORDER)

            def rank(name: str) -> int:
                low = (name or "").lower()
                return next((i for i, item in enumerate(order)
                             if item.lower() in low), -1)

            limit = rank(ceiling)
            for entry in BUILDABLE_MACOS:
                name = entry.get("name", "")
                if limit >= 0 and rank(name) > limit:
                    continue
                self._macos.append({
                    "name": name,
                    "version": str(entry.get("version", "")),
                    "release": str(entry.get("release", "")),
                    "max": rank(name) == limit,
                })
            if self._macos:
                self._macos_name = self._macos[0]["name"]
        self.macosChanged.emit()

    @Slot(str)
    def setMacos(self, name: str) -> None:
        self._macos_name = name
        self.macosChanged.emit()

    @Slot(str, bool, bool, str, bool)
    def build(self, folder: str, gui_picker: bool, usb_toolbox: bool,
              macos: str = "", replace: bool = False) -> None:
        from .builder import BuildOptions, BuildPlan
        from .ui._workers import BuildWorker

        if self._profile is None or self._busy:
            self.message.emit(tr.t("wizard.hw.need_scan"), "warn")
            return
        target_name = macos or self._macos_name
        if not target_name:
            self.message.emit(tr.t("wizard.macos.no_profile"), "warn")
            return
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
            plan = BuildPlan(profile=self._profile, options=options)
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


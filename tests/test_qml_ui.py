"""QML-интерфейс: файлы, ключи локализации, цвета темы и мост в Python."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab import __version__, i18n, ui_qml

ROOT = Path(__file__).resolve().parent.parent
QML = ROOT / "hackiclab" / "qml"

#: Все разделы меню и страницы угла уже в QML; заглушка остаётся только
#: на случай индекса вне списка.
REAL_PAGES = {
    0: "wizardPage", 1: "manualPage", 2: "validationPage", 3: "usbMapPage",
    4: "usbPage", 5: "installersPage", 6: "sourcesPage", 7: "supportPage",
    8: "adminPage", 9: "settingsPage", 10: "aboutPage",
}

STRING_RE = re.compile(r"""s\["([a-z0-9_.]+)"\]""")
THEME_RE = re.compile(r"\btheme\.([a-z0-9_]+)")


def qml_files() -> list[Path]:
    return sorted(QML.rglob("*.qml"))


def qml_text() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in qml_files())


class QmlFilesTests(unittest.TestCase):
    def test_entry_points_exist(self):
        self.assertTrue((QML / "Main.qml").is_file())
        for page in ("WizardPage", "ManualPage", "ValidationPage", "SettingsPage",
                     "SupportPage", "AboutPage"):
            self.assertTrue((QML / "pages" / f"{page}.qml").is_file(), page)

    def test_support_page_hides_yoomoney_in_english(self):
        text = (QML / "pages" / "SupportPage.qml").read_text(encoding="utf-8")
        self.assertIn('bridge.language === "ru"', text)
        self.assertIn("visible: page.isRu", text)
        self.assertIn("bridge.openUrl", text)

    def test_settings_page_switches_theme_and_language(self):
        text = (QML / "pages" / "SettingsPage.qml").read_text(encoding="utf-8")
        self.assertIn("bridge.setTheme", text)
        self.assertIn("bridge.setAccent", text)
        self.assertIn("bridge.setLanguage", text)
        self.assertIn('bridge.themeName', text)

    def test_main_uses_settings_component(self):
        text = (QML / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("settingsIndex", text)
        self.assertIn("Component { id: settingsPage; SettingsPage {} }", text)

    def test_main_py_knows_qml_flag(self):
        text = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("--qml", text)
        self.assertIn("run_qml_app", text)
        self.assertIn("HACKICLAB_UI", text)

    def test_wizard_has_seven_steps(self):
        text = (QML / "pages" / "WizardPage.qml").read_text(encoding="utf-8")
        for step in ("hw", "macos", "target", "mode", "wifi", "options", "summary"):
            self.assertIn(f'wizard.step.{step}', text)
        self.assertIn("step >= 6", text)

    def test_pages_have_object_names(self):
        text = qml_text()
        for name in ("wizardPage", "validationPage"):
            self.assertIn(f'objectName: "{name}"', text)


class QmlLocalizationTests(unittest.TestCase):
    def setUp(self):
        i18n.tr.set_lang("ru")

    def tearDown(self):
        i18n.tr.set_lang("ru")

    def test_every_used_key_is_declared(self):
        used = set(STRING_RE.findall(qml_text()))
        missing = sorted(used - set(ui_qml.STRING_KEYS))
        self.assertEqual(missing, [], f"ключи не объявлены в STRING_KEYS: {missing}")

    def test_every_declared_key_exists_in_both_languages(self):
        for lang in ("ru", "en"):
            table = i18n.T[lang]
            for key in ui_qml.STRING_KEYS:
                self.assertIn(key, table, f"{lang}: нет ключа {key}")
                self.assertTrue(table[key].strip(), f"{lang}: пустой {key}")

    def test_strings_payload_has_all_keys(self):
        payload = ui_qml.strings()
        self.assertEqual(set(payload), set(ui_qml.STRING_KEYS))
        self.assertTrue(all(value.strip() for value in payload.values()))

    def test_theme_payload_covers_qml_references(self):
        used = set(THEME_RE.findall(qml_text()))
        used -= {"text", "font", "color", "width", "height", "padding"}  # не свойства theme.*
        missing = sorted(used - set(ui_qml.theme_map()))
        self.assertEqual(missing, [], f"нет в theme_map(): {missing}")

    def test_no_russian_literals_outside_fallbacks(self):
        """Русский текст в QML допустим только как запасной после || и в комментариях."""
        cyrillic = re.compile("[\u0400-\u04FF]")
        offenders = []
        for path in qml_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not cyrillic.search(line):
                    continue
                stripped = line.strip()
                if stripped.startswith("//"):
                    continue
                if "||" not in line:
                    offenders.append(f"{path.name}:{number}: {stripped[:80]}")
        self.assertEqual(offenders, [], "текст без ключа локализации: "
                         + "; ".join(offenders))

    def test_nav_items_follow_sidebar_groups(self):
        items = ui_qml.nav_items()
        self.assertEqual(len(items), 9)
        self.assertEqual(items[0]["group"], i18n.tr.t("nav.group.start"))
        self.assertEqual(items[0]["page"], "wizard")
        self.assertEqual(items[2]["page"], "validation")
        self.assertEqual(
            [item for item in items if item["group"] != ""][2]["group"],
            i18n.tr.t("nav.group.more"),
        )
        for item in items:
            self.assertTrue(item["title"])
            self.assertTrue(item["sub"])

    def test_page_indices_match_nav_order(self):
        items = ui_qml.nav_items()
        for index, item in enumerate(items):
            self.assertEqual(item["key"], [
                "auto", "build", "validate", "usbmap", "usb",
                "installers", "sources", "donate", "admin",
            ][index])
        main = (QML / "Main.qml").read_text(encoding="utf-8")
        for index, page in REAL_PAGES.items():
            self.assertIn("index === %d ? %s" % (index, page), main)


class BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()

    def test_defaults(self):
        self.assertEqual(self.bridge.profile, {})
        self.assertEqual(self.bridge.macosList, [])
        self.assertEqual(self.bridge.macosName, "")
        self.assertFalse(self.bridge.busy)
        self.assertFalse(self.bridge.checking)
        self.assertEqual(self.bridge.issueCounts, {"err": 0, "warn": 0, "info": 0})
        self.assertTrue(self.bridge.defaultDir)

    def test_version_matches_package(self):
        self.assertEqual(self.bridge.version, __version__)

    def test_check_without_path_warns(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.check("")
        self.assertEqual(tones, ["warn"])
        self.assertFalse(self.bridge.checking)

    def test_check_missing_folder_warns(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.check(str(ROOT / "нет-такой-папки"))
        self.assertEqual(tones, ["warn"])

    def test_issue_counts_are_grouped(self):
        self.bridge._issues = [
            {"tone": "err", "title": "a", "detail": "", "fix": ""},
            {"tone": "warn", "title": "b", "detail": "", "fix": ""},
            {"tone": "warn", "title": "c", "detail": "", "fix": ""},
            {"tone": "info", "title": "d", "detail": "", "fix": ""},
        ]
        self.assertEqual(self.bridge.issueCounts, {"err": 1, "warn": 2, "info": 1})


class ManualBridgeTests(unittest.TestCase):
    """Ручная сборка: каталог железа, обзор и перенос данных сканирования."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()

    def selection(self, **changes):
        values = {
            "cpu": "amd-zen2d", "laptop": False, "cores": 6, "gpu": "amd",
            "audio": "", "ethernet": "intel", "wifi": "", "nvme": True,
            "thunderbolt": False, "tb_model": "", "touchpad": "none",
            "macos": "", "smbios": "", "airport": False,
        }
        values.update(changes)
        return values

    def test_catalog_has_all_lists(self):
        catalog = self.bridge.manualCatalog(False)
        for key in ("cpus", "gpus", "ethernets", "wifis", "touchpads",
                    "thunderbolt"):
            self.assertTrue(catalog[key], key)
            self.assertIn("key", catalog[key][0])
            self.assertIn("title", catalog[key][0])

    def test_laptop_catalog_differs(self):
        desktop = self.bridge.manualCatalog(False)
        laptop = self.bridge.manualCatalog(True)
        self.assertNotEqual([row["key"] for row in desktop["cpus"]],
                            [row["key"] for row in laptop["cpus"]])

    def test_review_matches_desktop_amd(self):
        review = self.bridge.manualReview(self.selection())
        self.assertEqual(review["generation"], 10)
        self.assertIn("Zen", review["codename"])
        self.assertTrue(review["max_macos"])
        self.assertTrue(review["smbios"])
        self.assertGreater(review["kext_count"], 0)
        self.assertIn("SSDT-EC", review["ssdts"])
        self.assertTrue(review["macos"])
        self.assertIn("issues", review)

    def test_review_limits_macos_by_profile(self):
        modern = self.bridge.manualReview(self.selection())
        old = self.bridge.manualReview(self.selection(cpu="intel-2"))
        self.assertGreaterEqual(len(modern["macos"]), len(old["macos"]))
        self.assertEqual(sum(1 for row in modern["macos"] if row["max"]), 1)

    def test_airport_only_for_intel_up_to_sonoma(self):
        sonoma = self.bridge.manualReview(
            self.selection(cpu="intel-8d", wifi="intel", macos="macOS Sonoma"))
        broadcom = self.bridge.manualReview(
            self.selection(cpu="intel-8d", wifi="broadcom", macos="macOS Sonoma"))
        self.assertTrue(sonoma["airportApplicable"])
        self.assertFalse(broadcom["airportApplicable"])
        sequoia = self.bridge.manualReview(
            self.selection(cpu="intel-8d", wifi="intel", macos="macOS Sequoia"))
        self.assertFalse(sequoia["airportApplicable"])

    def test_selection_round_trip_from_profile(self):
        from hackiclab.knowledge import manual_hw

        profile = manual_hw.build_profile(
            manual_hw.ManualSelection(cpu="amd-zen2d", cores=6, ethernet="intel"))
        values = ui_qml.selection_from_profile(profile)
        self.assertEqual(values["cpu"], "amd-zen2d")
        self.assertEqual(values["cores"], 6)
        self.assertEqual(values["ethernet"], "intel")
        rebuilt = manual_hw.build_profile(ui_qml.manual_selection(values))
        self.assertEqual(rebuilt.cpu.generation, profile.cpu.generation)

    def test_manual_from_scan_needs_profile(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.assertEqual(self.bridge.manualFromScan(), {})
        self.assertEqual(tones, ["warn"])


class UsbBridgeTests(unittest.TestCase):
    """USB: список, фраза подтверждения и отказы. Запись на реальный носитель
    тесты не запускают — проверяются только защитные ветки."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()
        self.bridge._usb_devices = [
            {"device": "F:", "letter": "F:", "disk_number": "3",
             "label": "USB", "model": "General UDisk", "size": "29 GB",
             "raw": False},
        ]

    def test_defaults_come_from_uistate(self):
        defaults = self.bridge.usbDefaults
        self.assertIn(defaults["mode"], ("full", "formatted", "repair"))
        self.assertIn("recovery", defaults)

    def test_recovery_versions_are_available(self):
        self.assertTrue(self.bridge.recoveryVersions)
        self.assertIn("key", self.bridge.recoveryVersions[0])

    def test_confirm_phrase_uses_letter(self):
        self.assertEqual(self.bridge.confirmPhrase("F:"), "WRITE F:")

    def test_confirm_phrase_uses_disk_number(self):
        self.assertEqual(self.bridge.confirmPhrase("DISK3"), "WRITE DISK3")
        self.assertEqual(self.bridge.confirmPhrase("DISK 3"), "WRITE DISK 3")

    def test_write_refused_without_source(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.writeUsb({"source": "", "device": "F:", "mode": "full",
                              "phrase": "WRITE F:"})
        self.assertEqual(tones, ["warn"])
        self.assertFalse(self.bridge.usbBusy)
        self.assertIsNone(self.bridge._usb_worker)

    def test_write_refused_for_unknown_device(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.writeUsb({"source": str(ROOT), "device": "Z:",
                              "mode": "full", "phrase": "WRITE Z:"})
        self.assertEqual(tones, ["warn"])
        self.assertFalse(self.bridge.usbBusy)

    def test_write_refused_on_wrong_phrase(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.writeUsb({"source": str(ROOT), "device": "F:",
                              "mode": "full", "phrase": "WRITE G:"})
        self.assertEqual(tones, ["err"])
        self.assertFalse(self.bridge.usbBusy)
        self.assertIsNone(self.bridge._usb_worker)

    def test_write_refused_without_phrase(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.writeUsb({"source": str(ROOT), "device": "F:",
                              "mode": "full", "phrase": ""})
        self.assertEqual(tones, ["err"])
        self.assertIsNone(self.bridge._usb_worker)

    def test_verify_needs_real_efi(self):
        self.assertEqual(self.bridge.verifyUsb(""),
                         i18n.tr.t("usb.verify_no_efi"))
        self.assertEqual(self.bridge.verifyUsb(str(ROOT / "нет-папки")),
                         i18n.tr.t("usb.verify_no_efi"))

    def test_clear_log(self):
        self.bridge._usb_log = ["строка"]
        self.bridge.clearUsbLog()
        self.assertEqual(self.bridge.usbLog, [])


class UsbMapBridgeTests(unittest.TestCase):
    """USB-карта: типы разъёмов, сохранение UTBMap.kext и защитные ветки."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()

    def test_connector_labels(self):
        self.assertEqual(ui_qml.connector_key({"type_known": True, "connector": 0}),
                         "usbmap.conn_usb2")
        self.assertEqual(ui_qml.connector_key({"type_known": True, "connector": 3}),
                         "usbmap.conn_usb3")
        self.assertEqual(ui_qml.connector_key({"type_known": True, "connector": 255}),
                         "usbmap.conn_internal")
        self.assertEqual(ui_qml.connector_key({"type_known": False, "connector": 0}),
                         "usbmap.conn_unknown")
        self.assertIn("9", ui_qml.connector_text({"type_known": True, "connector": 9}))

    def test_page_is_wired_into_nav(self):
        main = (ROOT / "hackiclab" / "qml" / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("UsbMapPage {}", main)
        self.assertIn("index === 3 ? usbMapPage", main)
        self.assertIn("[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]", main)

    def test_save_needs_map(self):
        self.assertEqual(self.bridge.saveUsbMap([], str(ROOT)),
                         i18n.tr.t("usbmap.need_map"))

    def test_save_needs_selection(self):
        self.bridge._map_plist = {"IOKitPersonalities": {}}
        self.assertEqual(self.bridge.saveUsbMap([], str(ROOT)),
                         i18n.tr.t("usbmap.no_selection"))

    def test_save_writes_only_selected_ports(self):
        import plistlib
        import tempfile

        plist = {
            "IOKitPersonalities": {
                "12-0-3": {
                    "IOProviderMergeProperties": {
                        "port-count": b"\x02\x00\x00\x00",
                        "ports": {
                            "PRT1": {"port": b"\x01\x00\x00\x00",
                                     "UsbConnector": 3},
                            "PRT2": {"port": b"\x02\x00\x00\x00",
                                     "UsbConnector": 0},
                        },
                    },
                },
            },
        }
        self.bridge._map_plist = plist
        with tempfile.TemporaryDirectory() as tmp:
            text = self.bridge.saveUsbMap(
                [{"controller": "12-0-3", "name": "PRT1"}], tmp)
            self.assertIn("UTBMap.kext", text)
            info = Path(tmp) / "UTBMap.kext" / "Contents" / "Info.plist"
            self.assertTrue(info.is_file())
            written = plistlib.loads(info.read_bytes())
            ports = written["IOKitPersonalities"]["12-0-3"][
                "IOProviderMergeProperties"]["ports"]
            self.assertEqual(list(ports), ["PRT1"])

    def test_disk_map_starts_empty(self):
        self.assertEqual(self.bridge.diskMapText, "")
        self.assertFalse(self.bridge.diskMapBusy)
        self.assertEqual(self.bridge.diskMapWarnings, [])

    def test_storage_warnings_need_profile(self):
        self.assertEqual(self.bridge.storageWarnings, [])


class InstallersBridgeTests(unittest.TestCase):
    """Установщики: папка загрузок, версии и защитные ветки скачивания."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()

    def test_versions_are_available(self):
        versions = self.bridge.recoveryVersions
        self.assertGreaterEqual(len(versions), 5)
        self.assertTrue(all("key" in item for item in versions))

    def test_default_dir_is_created(self):
        folder = Path(self.bridge.installersDir)
        self.assertTrue(folder.is_dir())

    def test_pick_folder_is_saved(self):
        from hackiclab import uistate

        saved = uistate.get("installers_dir", "")
        with tempfile.TemporaryDirectory() as tmp:
            self.bridge.setInstallersDir(tmp)
            self.assertEqual(Path(self.bridge.installersDir), Path(tmp))
            self.assertEqual(Path(str(uistate.get("installers_dir", ""))), Path(tmp))
        try:
            if saved:
                uistate.save(installers_dir=str(saved))
            else:
                uistate.save(installers_dir="")
        except Exception:
            pass

    def test_download_needs_version(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        self.bridge.downloadInstaller("recovery", "   ")
        self.assertEqual(tones, ["warn"])
        self.assertFalse(self.bridge.installerBusy)
        self.assertIsNone(self.bridge._installer_worker)

    def test_page_is_wired_into_nav(self):
        main = (ROOT / "hackiclab" / "qml" / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("InstallersPage {}", main)
        self.assertIn("index === 5 ? installersPage", main)
        self.assertIn("[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]", main)


class SourcesBridgeTests(unittest.TestCase):
    """Источники: каталог, фильтры, ссылки и подсказка для своего железа."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        self.bridge = ui_qml.Bridge()

    def test_categories_cover_catalog(self):
        cats = self.bridge.sourceCategories
        self.assertEqual(cats[0]["key"], "")
        keys = [item["key"] for item in cats[1:]]
        self.assertIn("desktop_amd", keys)
        self.assertIn("laptop", keys)

    def test_configs_have_badges_and_links(self):
        rows = self.bridge.sourceConfigs("", "")
        self.assertGreaterEqual(len(rows), 40)
        row = next(item for item in rows if item["kexts"] != "")
        for key in ("heading", "status", "statusTone", "support",
                    "supportTone", "meta", "note", "links"):
            self.assertIn(key, row)
        self.assertIn(row["statusTone"], ("ok", "warn", "err", "muted"))
        self.assertTrue(row["links"])

    def test_search_and_category_filter(self):
        laptop = self.bridge.sourceConfigs("", "laptop")
        self.assertTrue(laptop)
        self.assertTrue(all("Ноутбук" in item["meta"] for item in laptop))
        narrowed = self.bridge.sourceConfigs("thinkpad", "laptop")
        self.assertLess(len(narrowed), len(laptop))
        self.assertTrue(all("ThinkPad" in item["heading"] for item in narrowed))

    def test_link_groups_are_split(self):
        groups = self.bridge.sourceGroups()
        titles = [group["title"] for group in groups]
        self.assertEqual(len(groups), 4)
        self.assertIn(i18n.tr.t("sources.guides"), titles)
        self.assertTrue(all(group["items"] for group in groups))
        self.assertTrue(all(item["url"].startswith("https://")
                            for group in groups for item in group["items"]))

    def test_similar_configs_need_profile(self):
        self.assertEqual(self.bridge.similarConfigs(), [])

    def test_suggest_needs_profile(self):
        tones: list[str] = []
        self.bridge.message.connect(lambda text, tone: tones.append(tone))
        text = self.bridge.suggestConfig()
        self.assertEqual(text, i18n.tr.t("sources.no_profile"))
        self.assertEqual(tones, ["warn"])

    def test_page_is_wired_into_nav(self):
        main = (ROOT / "hackiclab" / "qml" / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("SourcesPage {}", main)
        self.assertIn("index === 6 ? sourcesPage", main)


class AdminBridgeTests(unittest.TestCase):
    """Для админов: параметры сетевой загрузки, проверка, сертификат и памятка."""

    KEYS = ("netboot_enabled", "netboot_protocol", "netboot_https_only",
            "netboot_ipv6", "netboot_uri", "netboot_mac", "netboot_ip",
            "netboot_mask", "netboot_gateway", "netboot_dns", "netboot_cert",
            "netboot_aux")

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtCore import QCoreApplication

        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        i18n.tr.set_lang("ru")
        from hackiclab import uistate

        state = uistate.load()
        self.saved = {key: state.get(key) for key in self.KEYS}
        self.bridge = ui_qml.Bridge()

    def tearDown(self):
        from hackiclab import uistate

        uistate.save(**self.saved)

    def test_defaults_carry_every_field(self):
        data = self.bridge.netbootDefaults
        for key in ("enabled", "protocol", "httpsOnly", "ipv6", "uri", "mac",
                    "ip", "mask", "gateway", "dns", "aux", "certText",
                    "summary", "hasCert", "http"):
            self.assertIn(key, data)

    def test_form_is_saved(self):
        from hackiclab import uistate

        self.bridge.saveNetboot({"enabled": True, "protocol": "http",
                                 "httpsOnly": True, "ipv6": False,
                                 "uri": "https://pxe.lan/boot.dmg",
                                 "mask": "255.255.0.0"})
        self.assertTrue(uistate.get("netboot_enabled"))
        self.assertEqual(uistate.get("netboot_protocol"), "http")
        self.assertTrue(uistate.get("netboot_https_only"))
        self.assertFalse(uistate.get("netboot_ipv6"))
        self.assertEqual(uistate.get("netboot_mask"), "255.255.0.0")
        data = self.bridge.netbootDefaults
        self.assertTrue(data["enabled"])
        self.assertTrue(data["http"])

    def test_unknown_fields_are_ignored(self):
        from hackiclab import uistate

        before = uistate.get("netboot_protocol")
        self.bridge.saveNetboot({"nonsense": "x"})
        self.assertEqual(uistate.get("netboot_protocol"), before)

    def test_check_accepts_empty_config(self):
        self.bridge.saveNetboot({"enabled": True, "protocol": "both",
                                 "uri": "", "mac": "", "ip": "", "gateway": "",
                                 "dns": ""})
        self.assertEqual(self.bridge.checkNetboot(), [])

    def test_check_reports_broken_static_ip(self):
        self.bridge.saveNetboot({"enabled": True, "mac": "aabbccddeeff",
                                 "ip": "не-адрес", "gateway": "192.168.1.1"})
        errors = self.bridge.checkNetboot()
        self.assertTrue(errors)

    def test_certificate_round_trip(self):
        pem = ("-----BEGIN CERTIFICATE-----\n"
               "MIIBszCCAVmgAwIBAgIU\n"
               "-----END CERTIFICATE-----\n")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "server.pem"
            path.write_text(pem, encoding="utf-8")
            text = self.bridge.setNetbootCert(str(path))
            self.assertIn("1", text)
            self.assertTrue(self.bridge.netbootDefaults["hasCert"])
            self.assertEqual(self.bridge.clearNetbootCert(),
                             i18n.tr.t("admin.cert_none"))
            self.assertFalse(self.bridge.netbootDefaults["hasCert"])

    def test_certificate_without_pem_is_refused(self):
        from hackiclab import uistate

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "notes.txt"
            path.write_text("просто текст", encoding="utf-8")
            self.assertEqual(self.bridge.setNetbootCert(str(path)),
                             i18n.tr.t("admin.cert_bad"))
            self.assertEqual(uistate.get("netboot_cert"), "")

    def test_document_saved_to_disk(self):
        self.bridge.saveNetboot({"enabled": True, "protocol": "pxe",
                                 "uri": "tftp://192.168.1.2/boot"})
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "netboot"
            text = self.bridge.saveNetbootDocument(str(target))
            self.assertIn("netboot", text)
            written = target.with_suffix(".txt")
            self.assertTrue(written.is_file())
            self.assertIn("PXE", written.read_text(encoding="utf-8"))

    def test_page_is_wired_into_nav(self):
        main = (ROOT / "hackiclab" / "qml" / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("AdminPage {}", main)
        self.assertIn("index === 8 ? adminPage", main)
        self.assertIn("[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]", main)

    def test_switch_component_is_shared(self):
        components = ROOT / "hackiclab" / "qml" / "components"
        self.assertTrue((components / "AppSwitch.qml").is_file())
        for name in ("AdminPage.qml", "ManualPage.qml"):
            text = (ROOT / "hackiclab" / "qml" / "pages" / name).read_text(
                encoding="utf-8")
            self.assertIn("AppSwitch {", text)
            self.assertIsNone(re.search(r"(?<!App)Switch \{", text))


class QmlLoadTests(unittest.TestCase):
    """Загрузка QML проверяется в отдельном процессе: Qt Quick не дружит
    с виджетным QApplication, который создают соседние тесты."""

    def test_qml_window_loads_without_warnings(self):
        code = (
            "import os, sys\n"
            "os.environ['QT_QPA_PLATFORM'] = 'offscreen'\n"
            "sys.path.insert(0, r'%s')\n"
            "from PySide6.QtCore import QUrl\n"
            "from PySide6.QtGui import QGuiApplication\n"
            "from PySide6.QtQml import QQmlApplicationEngine\n"
            "from PySide6.QtQuickControls2 import QQuickStyle\n"
            "QQuickStyle.setStyle('Basic')\n"
            "app = QGuiApplication([])\n"
            "from hackiclab.ui_qml import Bridge, qml_dir, theme_map\n"
            "engine = QQmlApplicationEngine()\n"
            "ctx = engine.rootContext()\n"
            "bridge = Bridge()\nctx.setContextProperty('bridge', bridge)\n"
            "ctx.setContextProperty('theme', theme_map())\n"
            "warnings = []\n"
            "engine.warnings.connect(lambda ws: warnings.extend(w.toString() for w in ws))\n"
            "engine.load(QUrl.fromLocalFile(str(qml_dir() / 'Main.qml')))\n"
            "if not engine.rootObjects():\n"
            "    print('QML не загрузился:', warnings)\n"
            "    raise SystemExit(1)\n"
            "if warnings:\n"
            "    print('предупреждения:', warnings)\n"
            "    raise SystemExit(2)\n"
            "print('ok')\n"
        ) % str(ROOT)
        result = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT),
                                capture_output=True, text=True, timeout=180)
        self.assertEqual(result.returncode, 0,
                         result.stdout + result.stderr)
        self.assertIn("ok", result.stdout)


class QmlAccessibilityTests(unittest.TestCase):
    """Управляющие элементы доступны с клавиатуры и читаются скринридером."""

    EXPECTED = {
        "AppButton.qml": ["Accessible.role: Accessible.Button",
                          "Accessible.name: control.text",
                          "focusPolicy: Qt.StrongFocus",
                          "Accessible.onPressAction"],
        "AppField.qml": ["Accessible.role: Accessible.EditableText",
                         "accessibleLabel"],
        "AppSwitch.qml": ["Accessible.role: Accessible.CheckBox",
                          "Accessible.checked: control.checked",
                          "accessibleLabel"],
        "AppCombo.qml": ["Accessible.role: Accessible.ComboBox",
                         "activeFocusOnTab",
                         "Keys.onPressed",
                         "Accessible.onPressAction"],
        "NavItem.qml": ["Accessible.role: Accessible.ListItem",
                        "activeFocusOnTab",
                        "Accessible.onPressAction"],
        "StepChip.qml": ["Accessible.role: Accessible.PageTab",
                         "activeFocusOnTab"],
        "IssueRow.qml": ["Accessible.role: Accessible.StaticText"],
        "Card.qml": ["Accessible.role: Accessible.Grouping"],
        "Toast.qml": ["Accessible.announce"],
    }

    def test_components_expose_accessibility(self):
        for name, parts in self.EXPECTED.items():
            text = (QML / "components" / name).read_text(encoding="utf-8")
            for part in parts:
                self.assertIn(part, text, f"{name}: нет {part}")

    def test_every_input_has_a_label(self):
        for path in sorted((QML / "pages").glob("*.qml")):
            lines = path.read_text(encoding="utf-8").splitlines()
            for index, line in enumerate(lines):
                if line.strip() not in ("AppSwitch {", "AppField {", "AppCombo {"):
                    continue
                window = lines[index + 1:index + 6]
                self.assertTrue(
                    any(item.strip().startswith("accessibleLabel:")
                        for item in window),
                    f"{path.name}: у {line.strip()} нет accessibleLabel",
                )

    def test_no_raw_switch_left(self):
        for path in sorted((QML / "pages").glob("*.qml")):
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"(?<!App)Switch \{", text), path.name)

    def test_navigation_and_steps_are_announced(self):
        main = (QML / "Main.qml").read_text(encoding="utf-8")
        self.assertIn("function announcePage()", main)
        self.assertIn("Accessible.announce(", main)
        self.assertIn("accessibility.role: Accessible.Heading",
                      main.replace("Accessible.role", "accessibility.role"))
        self.assertIn("root.announcePage()", main)

        wizard = (QML / "pages" / "WizardPage.qml").read_text(encoding="utf-8")
        self.assertIn("function announceStep()", wizard)
        self.assertIn("onStepChanged: page.announceStep()", wizard)


if __name__ == "__main__":
    unittest.main()


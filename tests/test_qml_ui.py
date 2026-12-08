"""QML-интерфейс: файлы, ключи локализации, цвета темы и мост в Python."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab import __version__, i18n, ui_qml

ROOT = Path(__file__).resolve().parent.parent
QML = ROOT / "hackiclab" / "qml"

#: Какие страницы уже перенесены в QML. Остальные показывают заглушку.
REAL_PAGES = {0: "wizardPage", 2: "validationPage"}

STRING_RE = re.compile(r"""s\["([a-z0-9_.]+)"\]""")
THEME_RE = re.compile(r"\btheme\.([a-z0-9_]+)")


def qml_files() -> list[Path]:
    return sorted(QML.rglob("*.qml"))


def qml_text() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in qml_files())


class QmlFilesTests(unittest.TestCase):
    def test_entry_points_exist(self):
        self.assertTrue((QML / "Main.qml").is_file())
        for page in ("WizardPage", "ValidationPage", "SettingsPage",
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
        self.assertIn(0, REAL_PAGES)
        self.assertIn(2, REAL_PAGES)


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


if __name__ == "__main__":
    unittest.main()


"""Тесты диагностического отчёта: allowlist, скруббер, лимиты, сохранение.

Главная проверка — «в отчёт не попадает ничего лишнего»: поля вне схемы,
пути, имена компьютеров, серийники и MAC-адреса.
"""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab import telemetry
from hackiclab.scanner.models import (
    AudioInfo,
    CPUInfo,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)


def profile() -> HardwareProfile:
    p = HardwareProfile(platform="laptop", board_vendor="LENOVO", board_name="20L5S0AB00",
                        chipset="Kaby Lake", host_os="windows")
    p.cpu = CPUInfo(name="Intel(R) Core(TM) i5-8350U CPU @ 1.70GHz", vendor="intel",
                    generation=8, codename="Kaby Lake-R", family="laptop",
                    core_count=4, thread_count=8, brand="Core", model_number="i5-8350U")
    p.igpu = GPUInfo(name="Intel UHD Graphics 620", vendor="intel", device_id="5917",
                     is_integrated=True, vram_mb=1024)
    p.audio = AudioInfo(name="Realtek High Definition Audio", codec="ALC257", layout_id=11)
    p.net = NetInfo(eth_name="Intel I219-V", eth_chipset="i219v",
                    wifi_name="Intel Dual Band Wireless-AC 8265", wifi_chipset="intel")
    p.storage = StorageInfo(nvme_present=True, sata_present=False)
    p.has_touchpad = True
    p.touchpad_type = "i2c-hid"
    p.smbios_model = "MacBookPro15,2"
    return p


class Result:
    def __init__(self, ok=True, errors=None, warnings=None):
        self.ok = ok
        self.errors = list(errors or [])
        self.warnings = list(warnings or [])


class Options:
    def __init__(self, macos="Sequoia"):
        self.target_macos = macos


class SchemaTests(unittest.TestCase):
    def test_report_matches_allowlist(self):
        report = telemetry.collect(profile(), options=Options(), result=Result(),
                                   kexts=["Lilu.kext", "WhateverGreen.kext"])
        self.assertEqual(telemetry.validate(report), [])
        self.assertEqual(report["schema"], telemetry.SCHEMA)

    def test_unknown_field_is_reported(self):
        report = telemetry.collect(profile())
        report["hardware"]["gpu_serial"] = "X"
        problems = telemetry.validate(report)
        self.assertTrue(any("gpu_serial" in item for item in problems))

    def test_forbidden_key_is_reported(self):
        report = telemetry.collect(profile())
        report["hardware"]["serial"] = "C02X"
        problems = telemetry.validate(report)
        self.assertTrue(any("serial" in item for item in problems))

    def test_no_personal_keys_anywhere(self):
        report = telemetry.collect(profile(), options=Options(), result=Result())
        text = telemetry.to_json(report).lower()

        def keys(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    yield str(key).lower()
                    yield from keys(value)
            elif isinstance(node, list):
                for item in node:
                    yield from keys(item)

        for key in keys(report):
            for forbidden in ("serial", "mlb", "uuid", "hostname", "path", "user"):
                self.assertNotIn(forbidden, key)
        self.assertNotIn("c:\\users", text)

    def test_hardware_and_target_are_filled(self):
        report = telemetry.collect(profile(), options=Options(), result=Result())
        self.assertEqual(report["hardware"]["cpu"]["generation"], 8)
        self.assertEqual(report["hardware"]["cpu"]["codename"], "Kaby Lake-R")
        self.assertEqual(report["hardware"]["igpu"]["device_id"], "5917")
        self.assertEqual(report["hardware"]["audio"]["codec"], "ALC257")
        self.assertEqual(report["target"]["macos"], "Sequoia")
        self.assertEqual(report["target"]["smbios"], "MacBookPro15,2")
        self.assertEqual(report["target"]["platform_class"], "laptop")
        self.assertTrue(report["anon"]["hardware_key"])


class OutcomeTests(unittest.TestCase):
    def test_outcomes(self):
        self.assertEqual(
            telemetry.collect(profile(), result=Result(ok=True))["result"]["outcome"], "ok")
        self.assertEqual(
            telemetry.collect(profile(), result=Result(ok=False))["result"]["outcome"], "fail")
        self.assertEqual(
            telemetry.collect(profile())["result"]["outcome"], "none")

    def test_empty_profile_does_not_crash(self):
        report = telemetry.collect(None, feature="scan")
        self.assertEqual(telemetry.validate(report), [])
        self.assertEqual(report["hardware"]["cpu"]["name"], "")
        self.assertEqual(report["result"]["outcome"], "none")


class ScrubberTests(unittest.TestCase):
    def test_windows_user_path(self):
        text = telemetry.scrub_text(r"C:\Users\Ivan\AppData\Local\Temp\hackiclab_x.log")
        self.assertNotIn("Ivan", text)
        self.assertTrue("<user>" in text or "<path>" in text)

    def test_posix_paths(self):
        for raw in ("/Users/ivan/Library/Logs/x.log", "/home/ivan/build/config.plist"):
            self.assertNotIn("ivan", telemetry.scrub_text(raw))

    def test_computer_name(self):
        text = telemetry.scrub_text("On computer: DESKTOP-SECRET")
        self.assertIn("<host>", text)
        self.assertNotIn("SECRET", text)

    def test_mac_address(self):
        text = telemetry.scrub_text("adapter A4:5E:60:1B:2C:3D up")
        self.assertIn("<mac>", text)
        self.assertNotIn("A4:5E", text)

    def test_serial_and_email_and_uuid(self):
        text = telemetry.scrub_text(
            "Serial: C02XK1ABCD mail ivan@example.com uuid "
            "3F2504E0-4F89-11D3-9A0C-0305E82C3301")
        self.assertNotIn("C02XK1ABCD", text)
        self.assertNotIn("ivan@example.com", text)
        self.assertNotIn("3F2504E0", text)

    def test_hardware_names_are_untouched(self):
        raw = "Intel(R) Core(TM) i5-8350U · ALC257 · Intel I219-V · B450"
        self.assertEqual(telemetry.scrub_text(raw), raw)

    def test_long_line_is_truncated(self):
        text = telemetry.scrub_text("x" * 5000)
        self.assertLessEqual(len(text), telemetry.MAX_FIELD)

    def test_errors_are_scrubbed(self):
        result = Result(ok=False, errors=[
            r"diskpart failed: C:\Users\Ivan\AppData\Local\Temp\tmp123\x.txt",
            "On computer: DESKTOP-SECRET",
            "rom A4:5E:60:1B:2C:3D",
        ])
        report = telemetry.collect(profile(), result=result)
        text = telemetry.to_json(report)
        self.assertNotIn("Ivan", text)
        self.assertNotIn("SECRET", text)
        self.assertNotIn("A4:5E", text)


class LimitsTests(unittest.TestCase):
    def test_many_long_errors_fit(self):
        result = Result(ok=False, errors=[("e" * 400 + str(i)) for i in range(60)])
        report = telemetry.collect(profile(), result=result)
        size = len(json.dumps(report, ensure_ascii=False).encode("utf-8"))
        self.assertLessEqual(size, telemetry.MAX_BYTES)
        self.assertLessEqual(len(report["result"]["errors"]), telemetry.MAX_LIST)

    def test_issue_url_is_bounded(self):
        result = Result(ok=False, errors=["x" * 300] * 20, warnings=["y" * 300] * 20)
        report = telemetry.collect(profile(), options=Options(), result=result)
        url = telemetry.issue_url(report)
        self.assertTrue(url.startswith("https://github.com/"))
        self.assertLess(len(url), 8000)
        self.assertNotIn("c%3A%5Cusers", url.lower())

    def test_issue_url_carries_label(self):
        report = telemetry.collect(profile())
        url = telemetry.issue_url(report)
        self.assertEqual(telemetry.LABEL, "diagnostics")
        self.assertIn("labels=diagnostics", url)

    def test_bot_url_is_telegram_link(self):
        url = telemetry.bot_url()
        self.assertEqual(url, telemetry.BOT_URL)
        self.assertTrue(url.startswith("https://t.me/"))
        self.assertIn("hackiclab_bot", url)

    def test_huge_report_falls_back_to_hardware_key(self):
        # Кириллица в URL-кодировании раздувается втрое — так ссылка выходит
        # за предел браузера и включается короткая форма с hardware_key.
        result = Result(ok=False, errors=[("ж" * 400 + str(i)) for i in range(40)],
                        warnings=[("я" * 400) for _ in range(40)])
        report = telemetry.collect(profile(), options=Options(), result=result)
        url = telemetry.issue_url(report)
        self.assertLess(len(url), 7500)
        key = report["anon"]["hardware_key"]
        self.assertIn(key, url)


class SaveTests(unittest.TestCase):
    def test_filename_has_date_and_key(self):
        report = telemetry.collect(profile())
        name = telemetry.filename(report)
        self.assertTrue(name.startswith("HackicLab-report-"))
        self.assertTrue(name.endswith(".json"))
        self.assertTrue(re.fullmatch(r"HackicLab-report-\d{8}-[0-9a-f]{8}\.json", name),
                        name)

    def test_save_and_read_back(self):
        report = telemetry.collect(profile(), options=Options(), result=Result())
        with tempfile.TemporaryDirectory() as tmp:
            path = telemetry.save(report, Path(tmp) / "report")
            self.assertEqual(path.suffix, ".json")
            self.assertTrue(path.exists())
            loaded = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(loaded, json.loads(telemetry.to_json(report)))

    def test_preview_mentions_key_fields(self):
        report = telemetry.collect(profile(), options=Options(), result=Result())
        text = telemetry.to_preview(report)
        self.assertIn("cpu:", text)
        self.assertIn("i5-8350U", text)
        self.assertIn("macos", text.lower())
        self.assertIn("result: ok", text)
        self.assertNotIn("C:\\Users", text)


class DiagnosticsUiTests(unittest.TestCase):
    """Блок «Диагностика» в настройках: превью следует за профилем железа."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_preview_follows_profile(self):
        from PySide6.QtWidgets import QTableWidget

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            self.assertTrue(hasattr(window, "diag_preview"))
            self.assertIn("cpu:", window.diag_preview.toPlainText())
            self.assertFalse(window.diag_save_btn.isEnabled())
            window.profile = profile()
            window._diag_refresh()
            text = window.diag_preview.toPlainText()
            self.assertIn("i5-8350U", text)
            self.assertIn("target macos", text)
            self.assertTrue(window.diag_save_btn.isEnabled())
            self.assertTrue(window.diag_issue_btn.isEnabled())
            self.assertTrue(window.diag_sources_btn.isEnabled())
            dialog = window._diag_sources_dialog()
            try:
                table = dialog.findChild(QTableWidget)
                self.assertIsNotNone(table)
                self.assertGreater(table.rowCount(), 20)
                kinds = [table.item(r, 1).text() for r in range(table.rowCount())]
                names = [table.item(r, 0).text() for r in range(table.rowCount())]
                from hackiclab.i18n import tr
                manual = kinds[names.index("NootRX")]
                self.assertEqual(manual, tr.t("diag.kind_manual"))
                self.assertNotEqual(manual, tr.t("diag.kind_release"))
            finally:
                dialog.deleteLater()
        finally:
            window.close()
            window.deleteLater()

    def test_save_writes_json(self):
        from hackiclab.ui import _diagnostics as mod
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            window.profile = profile()
            window._diag_refresh()
            with tempfile.TemporaryDirectory() as tmp:
                target = str(Path(tmp) / "diag.json")
                with mock.patch.object(mod.QFileDialog, "getSaveFileName",
                                       return_value=(target, "")):
                    window._diag_save()
                saved = Path(target)
                self.assertTrue(saved.is_file())
                loaded = json.loads(saved.read_text(encoding="utf-8"))
                self.assertEqual(loaded["hardware"]["cpu"]["name"],
                                 "Intel(R) Core(TM) i5-8350U CPU @ 1.70GHz")
        finally:
            window.close()
            window.deleteLater()

    def test_copy_puts_json_into_clipboard(self):
        from hackiclab.ui import _diagnostics as mod
        from hackiclab.ui.main_window import MainWindow

        fake = mock.Mock()
        window = MainWindow()
        try:
            window.profile = profile()
            window._diag_refresh()
            with mock.patch.object(mod.QGuiApplication, "clipboard",
                                   return_value=fake):
                window._diag_copy()
            text = fake.setText.call_args.args[0]
            self.assertEqual(json.loads(text)["schema"], telemetry.SCHEMA)
        finally:
            window.close()
            window.deleteLater()

    def test_open_issue_uses_telemetry_url(self):
        from hackiclab.ui import _diagnostics as mod
        from hackiclab.ui.main_window import MainWindow

        opened: list[str] = []
        window = MainWindow()
        try:
            window.profile = profile()
            window._diag_refresh()
            with mock.patch.object(mod.QDesktopServices, "openUrl",
                                   side_effect=lambda url: opened.append(url.toString())):
                window._diag_open_issue()
            self.assertEqual(len(opened), 1)
            self.assertTrue(opened[0].startswith(
                "https://github.com/SLEP-KOMP/HackicLab/issues/new?"))
            self.assertIn("labels=diagnostics", opened[0])
        finally:
            window.close()
            window.deleteLater()

    def test_open_issue_without_profile_shows_hint(self):
        from hackiclab.i18n import tr
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            window.profile = None
            window._diag_refresh()
            window._diag_open_issue()
            self.assertEqual(window.diag_status.text(), tr.t("diag.empty"))
        finally:
            window.close()
            window.deleteLater()

    def test_open_bot_opens_telegram_chat(self):
        from hackiclab.ui import _diagnostics as mod
        from hackiclab.ui.main_window import MainWindow

        opened: list[str] = []
        window = MainWindow()
        try:
            self.assertTrue(window.diag_bot_btn.isEnabled())
            with mock.patch.object(mod.QDesktopServices, "openUrl",
                                   side_effect=lambda url: opened.append(url.toString())):
                window._diag_open_bot()
            self.assertEqual(opened, [telemetry.bot_url()])
        finally:
            window.close()
            window.deleteLater()


if __name__ == "__main__":
    unittest.main()

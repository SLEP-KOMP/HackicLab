"""Тесты вкладки «Админ»: состояние, драйверы и аргументы в config.plist."""

from __future__ import annotations

import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder.builder import want_drivers
from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
from hackiclab.builder.efi_layout import EFILayout
from hackiclab.knowledge import netboot
from hackiclab.scanner.models import CPUInfo, HardwareProfile
from hackiclab.ui._common import netboot_options

STATE = {
    "netboot_enabled": True,
    "netboot_protocol": "http",
    "netboot_https_only": True,
    "netboot_ipv6": False,
    "netboot_uri": "https://pxe.lan/r.dmg",
    "netboot_mac": "AA:BB:CC:DD:EE:FF",
    "netboot_ip": "10.0.0.5",
    "netboot_mask": "255.255.255.0",
    "netboot_gateway": "10.0.0.1",
    "netboot_dns": "10.0.0.1",
    "netboot_cert": "",
    "netboot_aux": True,
}


def _desktop() -> HardwareProfile:
    profile = HardwareProfile(platform="desktop")
    profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
    return profile


class NetbootOptionsTests(unittest.TestCase):
    def test_disabled_returns_none(self):
        with mock.patch("hackiclab.uistate.load", return_value={}):
            self.assertIsNone(netboot_options())

    def test_reads_state(self):
        with mock.patch("hackiclab.uistate.load", return_value=STATE):
            cfg = netboot_options()
        self.assertIsNotNone(cfg)
        self.assertTrue(cfg.enabled)
        self.assertEqual(cfg.protocol, "http")
        self.assertTrue(cfg.https_only)
        self.assertFalse(cfg.ipv6)
        self.assertEqual(cfg.uri, "https://pxe.lan/r.dmg")
        self.assertTrue(cfg.aux)
        self.assertEqual(netboot.validate(cfg), [])


class DriversTests(unittest.TestCase):
    def test_no_netboot_drivers_by_default(self):
        names = want_drivers(BuildOptions())
        self.assertNotIn("OpenNetworkBoot.efi", names)
        self.assertNotIn("SnpDxe.efi", names)

    def test_netboot_config_adds_stack(self):
        cfg = netboot.NetbootConfig(enabled=True, protocol="http")
        names = want_drivers(BuildOptions(netboot=cfg))
        self.assertIn("OpenNetworkBoot.efi", names)
        self.assertIn("TlsDxe.efi", names)
        self.assertEqual(names[-1], "OpenNetworkBoot.efi")

    def test_legacy_flag_still_works(self):
        names = want_drivers(BuildOptions(network_boot=True))
        self.assertIn("OpenNetworkBoot.efi", names)

    def test_pxe_only_skips_http_stack(self):
        cfg = netboot.NetbootConfig(enabled=True, protocol="pxe")
        names = want_drivers(BuildOptions(netboot=cfg))
        self.assertIn("UefiPxeBcDxe.efi", names)
        self.assertNotIn("HttpBootDxe.efi", names)


class ConfigArgumentsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_arguments_are_written_for_plugin_only(self):
        cfg = netboot.NetbootConfig(
            enabled=True, protocol="http", uri="https://pxe.lan/r.dmg")
        args = {netboot.PLUGIN: netboot.driver_arguments(cfg)}
        layout = EFILayout(self.root)
        entries = layout._driver_entries(
            ["OpenRuntime.efi", "SnpDxe.efi", "OpenNetworkBoot.efi"],
            arguments=args)
        by_path = {e["Path"]: e for e in entries}
        self.assertIn("uri:https://pxe.lan/r.dmg", by_path["OpenNetworkBoot.efi"]["Arguments"])
        self.assertEqual(by_path["SnpDxe.efi"]["Arguments"], "")

    def test_empty_arguments_written_as_empty_string(self):
        layout = EFILayout(self.root)
        entries = layout._driver_entries(["OpenRuntime.efi"])
        self.assertEqual(entries[0]["Arguments"], "")

    def test_base_config_has_two_drivers(self):
        cfg = plistlib.loads(generate_config_plist(_desktop(), BuildOptions()))
        paths = [d["Path"] for d in cfg["UEFI"]["Drivers"]]
        self.assertEqual(paths, ["OpenRuntime.efi", "OpenHfsPlus.efi"])


class AdminPageTests(unittest.TestCase):
    def test_nav_has_admin_after_donate(self):
        from hackiclab.ui.main_window import MainWindow

        keys = [key for _group, items in MainWindow.NAV_GROUPS
                for key, _icon, _sub in items]
        self.assertIn("nav.admin", keys)
        self.assertLess(keys.index("donate.nav"), keys.index("nav.admin"))
        # «Настройки» и «О программе» переехали в кнопки нижнего угла.
        self.assertNotIn("nav.settings", keys)
        self.assertNotIn("nav.about", keys)

    def test_manual_and_wizard_have_no_netboot_checkbox(self):
        source = Path("hackiclab/ui/_build.py").read_text(encoding="utf-8")
        wizard = Path("hackiclab/ui/_wizard.py").read_text(encoding="utf-8")
        self.assertNotIn("opt_netboot", source)
        self.assertNotIn('"network_boot"', wizard)
        self.assertIn("netboot=netboot_options()", source)
        self.assertIn("netboot=netboot_options()", wizard)


class AdminPageWidgetTests(unittest.TestCase):
    """Реальное взаимодействие с вкладкой «Админ» (PySide6, без сети)."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication

            from hackiclab.ui.main_window import MainWindow
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])
        cls.tmp = tempfile.TemporaryDirectory()
        cls.ui_path = Path(cls.tmp.name) / "ui.json"
        cls.patch = mock.patch("hackiclab.uistate._file", return_value=cls.ui_path)
        cls.patch.start()
        cls.win = MainWindow()
        cls.addClassCleanup(cls._cleanup_class)

    @classmethod
    def _cleanup_class(cls):
        try:
            cls.win.close()
            cls.win.deleteLater()
        except Exception:
            pass
        try:
            cls.patch.stop()
        finally:
            cls.tmp.cleanup()

    def setUp(self):
        self.tmp = type(self).tmp
        self._reset_admin()

    def _reset_admin(self):
        w = self.win
        w.adm_enable.setChecked(False)
        w.adm_protocol.setCurrentIndex(w.adm_protocol.findData("both"))
        w.adm_https.setChecked(False)
        w.adm_ipv6.setChecked(True)
        w.adm_uri.setText("")
        w.adm_aux.setChecked(False)
        w.adm_mac.setText("")
        w.adm_ip.setText("")
        w.adm_mask.setText("255.255.255.0")
        w.adm_gw.setText("")
        w.adm_dns.setText("")
        w._admin_clear_cert()

    def _open_admin(self):
        idx = self.win._pages.index(self.win.page_admin)
        self.win._go_page(idx)
        current = self.win.stack.currentWidget()
        shell = current.widget()
        self.assertTrue(shell is self.win.page_admin or
                        shell.isAncestorOf(self.win.page_admin))

    def test_defaults_off_and_page_opens(self):
        from hackiclab.i18n import tr

        self._open_admin()
        self.assertFalse(self.win.adm_enable.isChecked())
        self.assertFalse(self.win.adm_protocol.isEnabled())
        self.assertFalse(self.win.adm_uri.isEnabled())
        self.assertEqual(self.win.adm_summary.text(), tr.t("admin.summary_off"))
        self.assertIsNone(netboot_options())

    def test_enable_persists_and_netboot_options_returns_config(self):
        self.win.adm_enable.setChecked(True)
        self.assertTrue(self.win.adm_protocol.isEnabled())
        self.assertTrue(self.win.adm_uri.isEnabled())
        cfg = netboot_options()
        self.assertIsNotNone(cfg)
        self.assertTrue(cfg.enabled)
        self.assertTrue(self.win.adm_summary.text())

        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("http"))
        self.win.adm_https.setChecked(True)
        self.win.adm_uri.setText("https://pxe.lan/r.dmg")
        self.win.adm_aux.setChecked(True)
        self.win.adm_mac.setText("AA:BB:CC:DD:EE:FF")
        self.win.adm_ip.setText("10.0.0.5")
        self.win.adm_mask.setText("255.255.255.0")
        self.win.adm_gw.setText("10.0.0.1")
        self.win.adm_dns.setText("10.0.0.1")
        cfg = netboot_options()
        self.assertEqual(cfg.protocol, "http")
        self.assertTrue(cfg.https_only)
        self.assertEqual(cfg.uri, "https://pxe.lan/r.dmg")
        self.assertTrue(cfg.aux)
        self.assertEqual(netboot.validate(cfg), [])

    def test_switch_to_pxe_clears_http_only_fields(self):
        self.win.adm_enable.setChecked(True)
        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("http"))
        self.win.adm_https.setChecked(True)
        self.win.adm_uri.setText("https://pxe.lan/r.dmg")
        pem = "-----BEGIN CERTIFICATE-----\nAAAA\n-----END CERTIFICATE-----\n"
        cert_file = Path(self.tmp.name) / "ca.pem"
        cert_file.write_text(pem, encoding="utf-8")
        with mock.patch("hackiclab.ui._admin.QFileDialog.getOpenFileName",
                        return_value=(str(cert_file), "")):
            self.win._admin_pick_cert()
        self.assertIn("BEGIN CERTIFICATE", str(netboot_options().cert_pem))

        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("pxe"))
        self.assertFalse(self.win.adm_https.isChecked())
        self.assertEqual(self.win.adm_uri.text(), "")
        cfg = netboot_options()
        self.assertEqual(cfg.protocol, "pxe")
        self.assertFalse(cfg.https_only)
        self.assertEqual(cfg.uri, "")
        self.assertEqual(cfg.cert_pem, "")
        self.assertEqual(netboot.validate(cfg), [])
        self.assertFalse(self.win.adm_uri.isEnabled())
        self.assertFalse(self.win.adm_https.isEnabled())

    def test_check_button_reports_bad_then_good_config(self):
        self.win.adm_enable.setChecked(True)
        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("http"))
        self.win.adm_uri.setText("pxe.lan/r.dmg")  # схема не http(s)
        with mock.patch("hackiclab.ui._admin.QMessageBox.warning") as warn, \
                mock.patch("hackiclab.ui._admin.QMessageBox.information") as info:
            self.win._admin_check()
            self.assertTrue(warn.called)
            self.assertFalse(info.called)
            self.win.adm_uri.setText("https://pxe.lan/r.dmg")
            self.win._admin_check()
            self.assertTrue(info.called)

    def test_save_doc_writes_instructions(self):
        self.win.adm_enable.setChecked(True)
        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("http"))
        self.win.adm_uri.setText("https://pxe.lan/r.dmg")
        out = Path(self.tmp.name) / "netboot.txt"
        with mock.patch("hackiclab.ui._admin.QFileDialog.getSaveFileName",
                        return_value=(str(out), "")):
            self.win._admin_save_doc()
        self.assertTrue(out.is_file())
        text = out.read_text(encoding="utf-8")
        self.assertIn("OpenNetworkBoot", text)
        self.assertIn("https://pxe.lan/r.dmg", text)

    def test_state_restored_on_new_window(self):
        from hackiclab.ui.main_window import MainWindow

        self.win.adm_enable.setChecked(True)
        self.win.adm_protocol.setCurrentIndex(self.win.adm_protocol.findData("both"))
        self.win.adm_uri.setText("http://pxe.lan/img.dmg")
        self.win.adm_ipv6.setChecked(False)
        other = MainWindow()
        try:
            self.assertTrue(other.adm_enable.isChecked())
            self.assertEqual(other.adm_protocol.currentData(), "both")
            self.assertEqual(other.adm_uri.text(), "http://pxe.lan/img.dmg")
            self.assertFalse(other.adm_ipv6.isChecked())
            cfg = netboot_options()
            self.assertEqual(cfg.uri, "http://pxe.lan/img.dmg")
        finally:
            other.close()
            other.deleteLater()


if __name__ == "__main__":
    unittest.main()

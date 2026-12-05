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


if __name__ == "__main__":
    unittest.main()

"""Тесты PCI-ID базы: нормализация, семейства, неподдерживаемые контроллеры."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import pci_db


class NormalizeTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(pci_db.normalize("8086", "0x51F0"), "8086-51f0")
        self.assertEqual(pci_db.normalize("0BDA", "C822"), "0bda-c822")
        self.assertEqual(pci_db.normalize("8086", "51f0"), "8086-51f0")

    def test_normalize_rejects_bad(self):
        self.assertEqual(pci_db.normalize("", "1234"), "")
        self.assertEqual(pci_db.normalize("zzzz", "1234"), "")
        self.assertEqual(pci_db.normalize("8086"), "")


class WifiTests(unittest.TestCase):
    def test_intel_ax210(self):
        self.assertEqual(pci_db.wifi_family("8086-2725"), "intel")
        self.assertTrue(pci_db.wifi_has_driver("8086-2725"))

    def test_broadcom(self):
        self.assertEqual(pci_db.wifi_family("14e4-43ba"), "broadcom")

    def test_realtek_without_driver(self):
        self.assertEqual(pci_db.wifi_family("10ec-8852"), "realtek")
        self.assertFalse(pci_db.wifi_has_driver("10ec-8852"))

    def test_unknown(self):
        self.assertEqual(pci_db.wifi_family("ffff-ffff"), "")
        self.assertFalse(pci_db.wifi_has_driver(""))
        self.assertTrue(pci_db.wifi_has_driver("8086-2725"))


class NameTests(unittest.TestCase):
    def test_names_for_known_ids(self):
        from hackiclab.knowledge.pci_names import PCI_NAMES, device_name

        self.assertIn("RTL8111", device_name("10ec-8168"))
        self.assertIn("I225", device_name("8086-15f3"))
        self.assertEqual(device_name("ffff-0000"), "")
        self.assertGreater(len(PCI_NAMES), 300)


class ControllerTests(unittest.TestCase):
    def test_ethernet(self):
        self.assertEqual(pci_db.ethernet_family("8086-15f3"), "intel")
        self.assertEqual(pci_db.ethernet_family("10ec-8168"), "realtek")
        self.assertEqual(pci_db.ethernet_family("1d6a-0001"), "aquantia")

    def test_unsupported_sata(self):
        self.assertTrue(pci_db.is_unsupported_sata("1022-7901"))
        self.assertFalse(pci_db.is_unsupported_sata("8086-15f3"))

    def test_unsupported_usb(self):
        self.assertTrue(pci_db.is_unsupported_usb("8086-02ed"))
        self.assertFalse(pci_db.is_unsupported_usb("8086-a182"))

    def test_bt(self):
        self.assertEqual(pci_db.bt_family("8087-0029"), "intel")
        self.assertEqual(pci_db.bt_family("0bda-b00c"), "realtek")

    def test_tables_not_empty(self):
        self.assertGreater(len(pci_db.WIFI_IDS), 100)
        self.assertGreater(len(pci_db.BT_IDS), 200)
        self.assertGreater(len(pci_db.ETHERNET_IDS), 150)


class ScannerTests(unittest.TestCase):
    def test_pci_id_from_pnp(self):
        from hackiclab.scanner.windows_scanner import pci_family, pci_id_from_pnp

        self.assertEqual(
            pci_id_from_pnp(r"PCI\VEN_8086&DEV_2725&SUBSYS_00848086&REV_1A\4&1"),
            "8086-2725")
        self.assertEqual(pci_id_from_pnp("USB\\VID_05AC&PID_8280"), "")
        self.assertEqual(pci_family("8086-2725"), "intel")
        self.assertEqual(pci_family("10ec-8168"), "realtek")
        self.assertEqual(pci_family("ffff-0000"), "")


class CompatTests(unittest.TestCase):
    def test_warns_about_unsupported_controllers(self):
        from hackiclab.knowledge.compat import warnings_for
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile()
        profile.cpu = CPUInfo(vendor="intel", generation=10)
        profile.sata_unsupported = ["1022-7901 (AMD SATA)"]
        profile.usb_unsupported = ["8086-02ed (Intel USB 3.1)"]
        text = " ".join(ru for ru, _en in warnings_for(profile, "Sonoma"))
        self.assertIn("CtlnaAHCIPort", text)
        self.assertIn("XHCI-unsupported", text)


if __name__ == "__main__":
    unittest.main()

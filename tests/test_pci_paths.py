"""Тесты PCI-путей и авто-набора патчей (без запуска PowerShell)."""

from __future__ import annotations

import unittest

from hackiclab.builder.config_gen import BuildOptions, _patch_on
from hackiclab.scanner import pci_paths


def _row(instance: str, addr=None, parent=None, name: str = "") -> dict:
    return {"id": instance, "addr": addr, "parent": parent, "name": name}


class ComposePathTests(unittest.TestCase):
    def test_chain_is_reversed_to_root(self):
        rows = [
            _row(r"PCI\VEN_1002&DEV_6FDF", addr=0, parent=r"PCI\VEN_1022&DEV_1483"),
            _row(r"PCI\VEN_1022&DEV_1483", addr=(3 << 16) | 1, parent=r"ACPI\PNP0A08"),
        ]
        table = pci_paths.table(rows)
        self.assertEqual(
            pci_paths.compose_path(r"PCI\VEN_1002&DEV_6FDF", table),
            "PciRoot(0x0)/Pci(0x3,0x1)/Pci(0x0,0x0)",
        )

    def test_missing_address_breaks_path(self):
        rows = [
            _row(r"PCI\A", addr=None, parent=r"PCI\B"),
            _row(r"PCI\B", addr=(0x1 << 16) | 1, parent=r"ACPI\PNP0A08"),
        ]
        table = pci_paths.table(rows)
        self.assertEqual(pci_paths.compose_path(r"PCI\A", table), "")

    def test_lone_zero_address_is_rejected(self):
        table = pci_paths.table([_row(r"PCI\A", addr=0, parent=r"ACPI\PNP0A08")])
        self.assertEqual(pci_paths.compose_path(r"PCI\A", table), "")

    def test_unknown_instance(self):
        self.assertEqual(pci_paths.compose_path(r"PCI\X", {}), "")

    def test_string_address_is_parsed(self):
        table = pci_paths.table([_row(r"PCI\A", addr="196609", parent=None)])
        self.assertEqual(pci_paths.compose_path(r"PCI\A", table),
                         "PciRoot(0x0)/Pci(0x3,0x1)")

    def test_out_of_range_address_rejected(self):
        table = pci_paths.table([_row(r"PCI\A", addr=(99 << 16) | 0, parent=None)])
        self.assertEqual(pci_paths.compose_path(r"PCI\A", table), "")


class AutoPatchSetTests(unittest.TestCase):
    def _profile(self):
        from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile, NetInfo

        p = HardwareProfile(host_os="windows", board_name="X470")
        p.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10,
                        core_count=6, thread_count=12)
        p.dgpu = GPUInfo(name="AMD Radeon RX 580 2048SP", vendor="amd",
                         device_id="6fdf", pci_path="PciRoot(0x0)/Pci(0x3,0x1)/Pci(0x0,0x0)")
        p.net = NetInfo(wifi_name="Broadcom 802.11ac", wifi_chipset="broadcom",
                        has_bt=True, bt_chipset="broadcom", bt_native_apple=True)
        return p

    def test_auto_ignores_foreign_patch(self):
        opts = BuildOptions(target_macos="macOS Tahoe")
        self.assertFalse(_patch_on(opts, "bt_intel_26", self._profile()))
        self.assertTrue(_patch_on(opts, "ota_updates", self._profile()))
        self.assertTrue(_patch_on(opts, "wifi_broadcom_tahoe", self._profile()))

    def test_explicit_selection_is_respected(self):
        opts = BuildOptions(target_macos="macOS Tahoe", patches=set())
        self.assertFalse(_patch_on(opts, "ota_updates", self._profile()))
        self.assertFalse(_patch_on(opts, "gpu_rx580_spoof", self._profile()))

    def test_without_profile_means_not_excluded(self):
        opts = BuildOptions()
        self.assertTrue(_patch_on(opts, "whatever"))


class ProfileRoundTripTests(unittest.TestCase):
    def test_gpu_pci_path_survives_dict_and_spoof_lands_there(self):
        """Сохранённый профиль не теряет путь GPU: иначе device-id уйдёт не туда."""
        import plistlib

        from hackiclab.builder.config_gen import generate_config_plist
        from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile

        path = "PciRoot(0x0)/Pci(0x3,0x1)/Pci(0x0,0x0)"
        p = HardwareProfile(host_os="windows")
        p.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10)
        p.dgpu = GPUInfo(name="AMD Radeon RX 580 2048SP", vendor="amd",
                         device_id="6fdf", pci_path=path)

        restored = HardwareProfile.from_dict(p.to_dict())
        self.assertEqual(restored.dgpu.pci_path, path)

        cfg = plistlib.loads(generate_config_plist(
            restored, BuildOptions(target_macos="Ventura")))
        props = cfg["DeviceProperties"]["Add"]
        self.assertIn(path, props)
        self.assertEqual(props[path].get("device-id"), bytes([0xDF, 0x67, 0x00, 0x00]))
        self.assertNotIn("PciRoot(0x0)/Pci(0x1,0x0)/Pci(0x0,0x0)", props)


if __name__ == "__main__":
    unittest.main()

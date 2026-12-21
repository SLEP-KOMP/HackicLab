"""Тесты сканера железа: определение накопителей и сериализация профиля."""

from __future__ import annotations

import unittest
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.scanner import windows_scanner
from hackiclab.scanner.models import GPUInfo, HardwareProfile


class StorageDetectionTests(unittest.TestCase):
    def _storage(self, output: str):
        profile = HardwareProfile()
        with mock.patch.object(windows_scanner.ps, "run", return_value=output):
            windows_scanner.WindowsScanner()._detect_storage(profile)
        return profile.storage

    def test_nvme_and_sata_are_both_detected(self):
        storage = self._storage("2|3")
        self.assertTrue(storage.nvme_present)
        self.assertTrue(storage.sata_present)

    def test_sata_only(self):
        storage = self._storage("0|1")
        self.assertFalse(storage.nvme_present)
        self.assertTrue(storage.sata_present)

    def test_empty_output_disables_both(self):
        storage = self._storage("")
        self.assertFalse(storage.nvme_present)
        self.assertFalse(storage.sata_present)


class TouchpadDetectionTests(unittest.TestCase):
    def _detect(self, platform: str, replies: dict[str, str]):
        from hackiclab.scanner.models import HardwareProfile

        profile = HardwareProfile(platform=platform)

        def fake_run(cmd, *args, **kwargs):
            for marker, value in replies.items():
                if marker in cmd:
                    return value
            return ""

        with mock.patch.object(windows_scanner.WindowsScanner,
                               "_detect_thunderbolt", lambda self, p: None), \
             mock.patch.object(windows_scanner.ps, "run", side_effect=fake_run):
            windows_scanner.WindowsScanner()._detect_peripherals(profile)
        return profile

    def test_pnp0c50_marks_i2c_touchpad(self):
        profile = self._detect("laptop", {"PNP0C50": "1", "HIDClass": "0"})
        self.assertTrue(profile.has_touchpad)
        self.assertEqual(profile.touchpad_type, "i2c")

    def test_laptop_without_detection_falls_back_to_ps2(self):
        profile = self._detect("laptop", {"PNP0C50": "0", "HIDClass": "0"})
        self.assertTrue(profile.has_touchpad)
        self.assertEqual(profile.touchpad_type, "ps2")

    def test_mini_pc_without_touchpad_stays_none(self):
        profile = self._detect("mini", {"PNP0C50": "0", "HIDClass": "0"})
        self.assertFalse(profile.has_touchpad)
        self.assertEqual(profile.touchpad_type, "none")


class ProfileSerializationTests(unittest.TestCase):
    def test_gpu_pci_path_is_serialized(self):
        path = "PciRoot(0x0)/Pci(0x3,0x1)/Pci(0x0,0x0)"
        profile = HardwareProfile()
        profile.dgpu = GPUInfo(name="AMD Radeon RX 580 2048SP", vendor="amd",
                               device_id="6fdf", pci_path=path)
        data = profile.to_dict()
        self.assertEqual(data["dgpu"]["pci_path"], path)


if __name__ == "__main__":
    unittest.main()

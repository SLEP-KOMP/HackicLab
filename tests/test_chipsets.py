"""Тесты базы чипсетов: ключи, поиск по DMI и догадка по поколению."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import chipsets
from hackiclab.scanner.models import CPUInfo, HardwareProfile


def profile(vendor: str = "intel", generation: int = 9,
            platform: str = "desktop", chipset: str = "") -> HardwareProfile:
    p = HardwareProfile(platform=platform, chipset=chipset)
    p.cpu = CPUInfo(name="CPU", vendor=vendor, generation=generation)
    return p


class DataTests(unittest.TestCase):
    def test_keys_unique(self):
        keys = [chip.key for chip in chipsets.CHIPSETS]
        self.assertEqual(len(keys), len(set(keys)))

    def test_every_chipset_has_note_and_source(self):
        for chip in chipsets.CHIPSETS:
            with self.subTest(chip=chip.key):
                self.assertTrue(chip.name.strip())
                self.assertTrue(chip.macos.strip())
                self.assertTrue(chip.sources)

    def test_no_foreign_characters(self):
        for chip in chipsets.CHIPSETS:
            text = chip.macos + " " + " ".join(chip.quirks)
            self.assertFalse(
                any("\u4e00" <= ch <= "\u9fff" for ch in text),
                f"иероглифы в {chip.key}")


class FindTests(unittest.TestCase):
    def test_find_by_short_name(self):
        self.assertEqual(chipsets.find("B550").key, "amd_b550")
        self.assertEqual(chipsets.find("Intel Z390").key, "intel_z390")
        self.assertEqual(chipsets.find("X670E").key, "amd_x670e")
        self.assertEqual(chipsets.find("TRX40").key, "amd_trx40")
        self.assertEqual(chipsets.find("X79").key, "intel_x79")
        self.assertEqual(chipsets.find("B850").key, "amd_b850")
        self.assertEqual(chipsets.find("B860").key, "intel_b860")
        self.assertEqual(chipsets.find("H170").key, "intel_h170")
        self.assertEqual(chipsets.find("H270").key, "intel_h270")
        self.assertEqual(chipsets.find("C624").key, "intel_c624")
        self.assertEqual(chipsets.find("SP3").key, "amd_sp3")

    def test_find_unknown(self):
        self.assertIsNone(chipsets.find(""))
        self.assertIsNone(chipsets.find("Неизвестный чипсет"))

    def test_profile_prefers_dmi_string(self):
        p = profile(chipset="Intel B460")
        self.assertEqual(chipsets.for_profile(p).key, "intel_b460")

    def test_guess_by_generation(self):
        cases = [
            (profile("intel", 9), "intel_z390"),
            (profile("intel", 10), "intel_z490"),
            (profile("intel", 11), "intel_z590"),
            (profile("intel", 12), "intel_z690"),
            (profile("intel", 14), "intel_z790"),
            (profile("intel", 8, "laptop"), "intel_hm370"),
            (profile("intel", 12, "laptop"), "intel_hm670"),
            (profile("intel", 5, "hedt"), "intel_x99"),
            (profile("intel", 7, "hedt"), "intel_x299"),
            (profile("amd", 9), "amd_b450"),
            (profile("amd", 11), "amd_b550"),
            (profile("amd", 12), "amd_b650"),
            (profile("amd", 13), "amd_x870"),
            (profile("amd", 11, "hedt"), "amd_trx40"),
        ]
        for prof, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(chipsets.for_profile(prof).key, expected)

    def test_amd_laptop_has_no_desktop_chipset_guess(self):
        # У Ryzen-ноутбуков чипсет встроен в SoC: B450/B550 там не угадываем.
        for gen in (8, 9, 10, 11, 12, 13):
            self.assertIsNone(chipsets.for_profile(profile("amd", gen, "laptop")))

    def test_note_is_non_empty(self):
        self.assertTrue(chipsets.note_for(profile("intel", 9)))
        self.assertEqual(chipsets.note_for(profile("arm", 1)), "")


if __name__ == "__main__":
    unittest.main()

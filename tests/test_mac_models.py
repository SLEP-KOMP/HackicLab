"""Тесты каталога моделей Mac: диапазоны macOS, подписи, выбор SMBIOS."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import mac_models, smbios_support
from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile


class CatalogTests(unittest.TestCase):
    def test_unique_names(self):
        names = [m.name for m in mac_models.MAC_MODELS]
        self.assertEqual(len(names), len(set(names)))

    def test_ranges_are_inside_known_versions(self):
        order = smbios_support.ORDER
        for model in mac_models.MAC_MODELS:
            with self.subTest(model=model.name):
                self.assertIn(model.high, order)
                if model.low in order:
                    self.assertLessEqual(order.index(model.low),
                                         order.index(model.high))

    def test_support_derived_from_catalog(self):
        for model in mac_models.MAC_MODELS:
            self.assertEqual(smbios_support.support(model.name),
                             (model.low, model.high))

    def test_known_ceilings(self):
        # Проверено по спискам Apple: Tahoe держит только 2019–2020 Intel.
        self.assertEqual(mac_models.last_macos("MacPro7,1"), "Tahoe")
        self.assertEqual(mac_models.last_macos("iMac20,1"), "Tahoe")
        self.assertEqual(mac_models.last_macos("iMac19,1"), "Sequoia")
        self.assertEqual(mac_models.last_macos("iMacPro1,1"), "Sequoia")
        # Big Sur — последняя для Late 2013 / Late 2014 (Monterey требует 2015+).
        self.assertEqual(mac_models.last_macos("MacBookPro11,1"), "Big Sur")
        self.assertEqual(mac_models.last_macos("iMac15,1"), "Big Sur")

    def test_summary(self):
        text = mac_models.summary("iMac19,1")
        self.assertIn("iMac", text)
        self.assertIn("Sequoia", text)
        self.assertEqual(mac_models.summary("nope"), "")
        self.assertIn("last macOS", mac_models.summary("iMac19,1", english=True))


class ChoiceTests(unittest.TestCase):
    def test_suggestion_is_in_catalog(self):
        profile = HardwareProfile()
        profile.cpu = CPUInfo(vendor="intel", generation=9, name="i5-9400")
        profile.dgpu = GPUInfo(vendor="amd", name="Radeon RX 580")
        model = smbios_support.suggest_for(profile, "Sequoia")
        self.assertIsNotNone(mac_models.get(model))
        self.assertTrue(smbios_support.supports(model, "Sequoia"))

    def test_old_laptop_falls_back_to_supported(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(vendor="intel", generation=4, name="i5-4200U")
        model = smbios_support.suggest_for(profile, "Big Sur")
        self.assertEqual(model, "MacBookPro11,1")
        self.assertTrue(smbios_support.supports(model, "Big Sur"))

    def test_unknown_target_keeps_model(self):
        profile = HardwareProfile()
        profile.cpu = CPUInfo(vendor="amd", generation=11, name="Ryzen 5 5600")
        self.assertEqual(smbios_support.suggest_for(profile, ""), "MacPro7,1")


if __name__ == "__main__":
    unittest.main()

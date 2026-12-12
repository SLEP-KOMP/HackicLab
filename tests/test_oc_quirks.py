"""Сверка сгенерированного config.plist с рекомендациями OCAT по квиркам."""

from __future__ import annotations

import plistlib
import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
from hackiclab.knowledge import manual_hw, oc_quirks


class RecommendedTests(unittest.TestCase):
    def test_known_generations(self):
        self.assertIn("ProvideCurrentCpuInfo", oc_quirks.recommended(12))
        self.assertIn("ProvideCurrentCpuInfo", oc_quirks.recommended(13))
        self.assertNotIn("ProvideCurrentCpuInfo", oc_quirks.recommended(10))

    def test_nearest_generation(self):
        self.assertEqual(oc_quirks.recommended(9), oc_quirks.recommended(8))
        self.assertEqual(oc_quirks.recommended(5), oc_quirks.recommended(4))
        self.assertEqual(oc_quirks.recommended(3), oc_quirks.recommended(2))

    def test_amd_has_no_table(self):
        self.assertEqual(oc_quirks.recommended(10, "amd"), ())

    def test_missing(self):
        quirks = {"AppleXcpmCfgLock": True}
        lost = oc_quirks.missing(quirks, 12)
        self.assertNotIn("AppleXcpmCfgLock", lost)
        self.assertIn("ProvideCurrentCpuInfo", lost)


class GeneratedConfigTests(unittest.TestCase):
    def _quirks(self, cpu_key: str) -> dict:
        profile = manual_hw.build_profile(manual_hw.ManualSelection(cpu=cpu_key))
        data = generate_config_plist(profile, BuildOptions())
        cfg = plistlib.loads(data)
        return cfg["Kernel"]["Quirks"], int(profile.cpu.generation or 0)

    def test_recommended_quirks_present(self):
        for key, gen in (("intel-6d", 6), ("intel-10d", 10),
                         ("intel-12d", 12), ("intel-13d", 13)):
            quirks, generation = self._quirks(key)
            self.assertEqual(generation, gen, key)
            lost = oc_quirks.missing(quirks, generation)
            self.assertEqual(lost, [], f"{key}: пропущены {lost}")

    def test_amd_profile_skips_table(self):
        profile = manual_hw.build_profile(manual_hw.ManualSelection(cpu="amd-zen3" if
                                          "amd-zen3" in manual_hw.CPU_BY_KEY
                                          else "amd-5600x"))
        self.assertEqual(oc_quirks.recommended(profile.cpu.generation, "amd"), ())


if __name__ == "__main__":
    unittest.main()

"""boot-args, лог OpenCore, ig-platform-id и подбор SMBIOS."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder import config_editor as ce
from hackiclab.ui.boot_args import join_args, split_args


class BootArgsTextTests(unittest.TestCase):
    def test_split_keeps_order_and_drops_duplicates(self):
        self.assertEqual(split_args("-v  alcid=11 -v debug=0x100"),
                         ["-v", "alcid=11", "debug=0x100"])

    def test_join_roundtrip(self):
        args = ["-v", "alcid=11"]
        self.assertEqual(split_args(join_args(args)), args)

    def test_empty(self):
        self.assertEqual(split_args("   "), [])
        self.assertEqual(join_args([]), "")


class ConfigEditorToolsTests(unittest.TestCase):
    def test_oc_file_log_preserves_other_bits(self):
        cfg = {"Misc": {"Debug": {"Target": 0x40}}}
        self.assertFalse(ce.get_oc_file_log(cfg))
        ce.set_oc_file_log(cfg, True)
        self.assertTrue(ce.get_oc_file_log(cfg))
        self.assertEqual(cfg["Misc"]["Debug"]["Target"], 0x48)
        ce.set_oc_file_log(cfg, False)
        self.assertEqual(cfg["Misc"]["Debug"]["Target"], 0x40)

    def test_igpu_platform_id_roundtrip(self):
        cfg: dict = {}
        ce.set_igpu_platform_id(cfg, "0x3E9B0007")
        self.assertEqual(ce.get_igpu_platform_id(cfg), "0x3E9B0007")

    def test_igpu_platform_id_rejects_garbage(self):
        with self.assertRaises(ValueError):
            ce.set_igpu_platform_id({}, "pikera")

    def test_get_without_property_is_empty(self):
        self.assertEqual(ce.get_igpu_platform_id({}), "")


class SmbiosSuggestionTests(unittest.TestCase):
    class _Cpu:
        def __init__(self, vendor, generation, codename=""):
            self.vendor = vendor
            self.generation = generation
            self.codename = codename

    class _Profile:
        def __init__(self, platform, cpu, dgpu=None):
            self.platform = platform
            self.cpu = cpu
            self.dgpu = dgpu

    def _suggest(self, profile, macos=""):
        from hackiclab.knowledge.smbios_support import suggest_for

        return suggest_for(profile, macos)

    def test_intel_igpu_desktop_uses_imac_by_generation(self):
        profile = self._Profile("desktop", self._Cpu("intel", 9))
        self.assertEqual(self._suggest(profile, "Ventura"), "iMac19,1")

    def test_desktop_with_dgpu_uses_macpro(self):
        profile = self._Profile("desktop", self._Cpu("intel", 9), dgpu=object())
        self.assertEqual(self._suggest(profile, "Tahoe"), "MacPro7,1")

    def test_amd_desktop_uses_macpro(self):
        profile = self._Profile("desktop", self._Cpu("amd", 8))
        self.assertEqual(self._suggest(profile, "Sequoia"), "MacPro7,1")

    def test_laptop_uses_macbookpro(self):
        profile = self._Profile("laptop", self._Cpu("amd", 11))
        self.assertEqual(self._suggest(profile, "Sonoma"), "MacBookPro16,2")

    def test_old_imac_falls_back_when_target_too_new(self):
        profile = self._Profile("desktop", self._Cpu("intel", 7))
        # iMac18,3 держит максимум Ventura — для Tahoe берём MacPro7,1.
        self.assertEqual(self._suggest(profile, "Tahoe"), "MacPro7,1")


if __name__ == "__main__":
    unittest.main()

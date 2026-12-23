"""Регрессии по итогам сверки с OCBoot: классификация, ключи, Wi-Fi/сеть, каталог."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401


class ClassifyOcbootTests(unittest.TestCase):
    def test_intel_core_m_and_xeon_models(self):
        from hackiclab.scanner.classify import parse_intel_model
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) m3-7Y30 CPU @ 1.00GHz"),
                         (7, "Kaby Lake"))
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) m5-6Y54 CPU"),
                         (6, "Skylake"))
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) M-5Y70 CPU @ 1.10GHz"),
                         (5, "Broadwell"))
        self.assertEqual(parse_intel_model("Intel(R) Xeon(R) E-2176M CPU @ 2.70GHz"),
                         (8, "Coffee Lake"))
        self.assertEqual(parse_intel_model("Intel(R) Xeon(R) W-1250 CPU @ 3.30GHz")[0], 10)
        self.assertEqual(parse_intel_model("Intel Core Ultra 200S")[0], 15)

    def test_amd_generations_are_not_swapped(self):
        from hackiclab.scanner.classify import detect_amd_gen
        expected = {
            "AMD Ryzen 5 4500U with Radeon Graphics": (10, "Zen 2"),
            "AMD Ryzen 5 3500U": (9, "Zen+"),
            "AMD Ryzen 5 PRO 4650G": (10, "Zen 2"),
            "AMD Ryzen 5 5500U": (10, "Zen 2"),
            "AMD Ryzen 7 5800H": (11, "Zen 3"),
            "AMD Ryzen 5 7535U": (11, "Zen 3+"),
            "AMD Ryzen 5 7530U": (11, "Zen 3"),
            "AMD Ryzen 7 9700X": (13, "Zen 5"),
            "AMD Ryzen 7 9800X3D": (13, "Zen 5"),
            "AMD Ryzen 5 2600": (9, "Zen+"),
            "AMD Ryzen 5 3600": (10, "Zen 2"),
            "AMD Ryzen 5 3200G": (9, "Zen+"),
            "AMD Ryzen 5 2400G": (8, "Zen"),
            "AMD Ryzen 5 1600": (8, "Zen"),
        }
        for name, (gen, codename) in expected.items():
            with self.subTest(name=name):
                got_gen, got_codename, _platform = detect_amd_gen(name)
                self.assertEqual((got_gen, got_codename), (gen, codename))

    def test_ethernet_new_killer_and_spaces(self):
        from hackiclab.scanner.classify import eth_chipset_from_name
        self.assertEqual(
            eth_chipset_from_name("Killer E2600 Gigabit Ethernet Controller"), "rtl8111")
        self.assertEqual(
            eth_chipset_from_name("Killer E3000 2.5GbE Controller"), "rtl8125")
        self.assertEqual(
            eth_chipset_from_name("Killer E3100X 2.5GbE"), "i225")
        self.assertEqual(
            eth_chipset_from_name("Intel(R) 82579LM Gigabit Network Connection"),
            "intel-legacy")
        self.assertEqual(eth_chipset_from_name("RTL 8111"), "rtl8111")
        self.assertEqual(eth_chipset_from_name("Realtek RTL8106E"), "rtl8100")
        self.assertEqual(
            eth_chipset_from_name("Realtek PCIe 2.5 GbE Family Controller"), "rtl8125")
        self.assertEqual(eth_chipset_from_name("AR8171"), "killer")


class ManualKeyOcbootTests(unittest.TestCase):
    def _key(self, name: str, gen: int, codename: str, laptop: bool) -> str:
        from hackiclab.knowledge.manual_hw import cpu_option_key_for
        from hackiclab.scanner.models import CPUInfo
        vendor = "amd" if "AMD" in name else "intel"
        return cpu_option_key_for(
            CPUInfo(name=name, vendor=vendor, generation=gen, codename=codename),
            laptop=laptop)

    def test_intel_notebook_keys(self):
        self.assertEqual(self._key("Intel Core i5-8250U", 8, "Kaby Lake-R", True),
                         "intel-8kr")
        self.assertEqual(self._key("Intel Core i5-8265U", 8, "Whiskey Lake", True),
                         "intel-8wl")
        self.assertEqual(self._key("Intel Core i7-8750H", 8, "Coffee Lake-H", True),
                         "intel-8cl")
        self.assertEqual(self._key("Intel Core i7-1065G7", 10, "Ice Lake", True),
                         "intel-10il")
        self.assertEqual(self._key("Intel Core i5-10300H", 10, "Comet Lake-H", True),
                         "intel-10cm")

    def test_amd_keys_zen_plus_three_plus_and_five(self):
        self.assertEqual(self._key("AMD Ryzen 5 3500U", 9, "Zen+", True),
                         "amd-zenpm")
        self.assertEqual(self._key("AMD Ryzen 7 5700U", 10, "Zen 2", True),
                         "amd-zen2m")
        self.assertEqual(self._key("AMD Ryzen 7 5800H", 11, "Zen 3", True),
                         "amd-zen3m")
        self.assertEqual(self._key("AMD Ryzen 5 7535U", 11, "Zen 3+", True),
                         "amd-zen3pm")
        self.assertEqual(self._key("AMD Ryzen 7 9700X", 13, "Zen 5", False),
                         "amd-zen5d")
        self.assertEqual(self._key("AMD Ryzen 7 9800X3D", 13, "Zen 5", False),
                         "amd-zen5d")
        self.assertEqual(self._key("AMD Ryzen 7 7840HS", 12, "Zen 4", True),
                         "amd-zen4m")


class AudioAndWifiOcbootTests(unittest.TestCase):
    def test_audio_aliases(self):
        from hackiclab.knowledge.audio_layouts import LAYOUTS, canonical
        self.assertEqual(canonical("ALC269VB"), "ALC269")
        self.assertIn("ALC1220P", LAYOUTS)
        self.assertEqual(LAYOUTS["ALC1220P"], (88,))

    def test_killer_ax1650_manual_options(self):
        from hackiclab.knowledge.manual_hw import wifi_option_for_profile
        from hackiclab.scanner.models import NetInfo
        opt = wifi_option_for_profile(NetInfo(
            wifi_name="Killer Wi-Fi 6 AX1650", wifi_chipset="intel"))
        self.assertIsNotNone(opt)
        self.assertEqual(opt.key, "intel-ax1650")
        opt_i = wifi_option_for_profile(NetInfo(
            wifi_name="Killer Wi-Fi 6 AX1650i", wifi_chipset="intel"))
        self.assertIsNotNone(opt_i)
        self.assertEqual(opt_i.key, "intel-ax1650i")

    def test_bcm43602_and_bcm4350_options(self):
        from hackiclab.knowledge.manual_hw import wifi_option_for_profile
        from hackiclab.scanner.models import NetInfo
        opt = wifi_option_for_profile(NetInfo(
            wifi_name="Broadcom 802.11ac Network Adapter",
            wifi_chipset="broadcom", wifi_pci_id="14e4-43ba"))
        self.assertIsNotNone(opt)
        self.assertEqual(opt.key, "bcm43602")
        opt2 = wifi_option_for_profile(NetInfo(
            wifi_name="Broadcom BCM4350", wifi_chipset="broadcom"))
        self.assertIsNotNone(opt2)
        self.assertEqual(opt2.key, "bcm4350")


class ComponentsFreshnessTests(unittest.TestCase):
    def test_rtl8125_uses_maintained_rtl812xlucy(self):
        from hackiclab.knowledge.kexts import KEXT_DB
        entry = KEXT_DB["RealtekRTL8125"]
        self.assertEqual(entry.repo, "Mieze/RTL812xLucy")
        self.assertEqual(entry.bundle_name, "RTL812xLucy")
        self.assertEqual(entry.asset_pattern, "RTL812xLucy-")

    def test_simplehda_requires_tahoe(self):
        from hackiclab.knowledge.kexts import KEXT_DB
        self.assertEqual(KEXT_DB["SimpleHDA"].os_min, "tahoe")

    def test_intel_legacy_ethernet_gets_intelmausi(self):
        from hackiclab.knowledge.kexts import select_kexts
        from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile, NetInfo
        p = HardwareProfile(platform="desktop")
        p.cpu = CPUInfo(name="Intel Xeon E3-1230 v3", vendor="intel", generation=4)
        p.igpu = GPUInfo(name="HD 4600", vendor="intel", device_id="0412", is_integrated=True)
        p.net = NetInfo(eth_chipset="intel-legacy", eth_name="Intel 82579LM")
        names = [e.name for e in select_kexts(p, target_macos="Monterey")]
        self.assertIn("IntelMausiEthernet", names)


class Rx550LexaPatchTests(unittest.TestCase):
    def _profile(self):
        from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile
        p = HardwareProfile(platform="desktop")
        p.cpu = CPUInfo(name="Intel Core i5-12400", vendor="intel", generation=12)
        p.dgpu = GPUInfo(name="AMD Radeon RX 550 (Lexa)", vendor="amd",
                         device_id="699F")
        return p

    def test_lexa_gets_spoof_patch_and_device_id(self):
        import plistlib

        from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
        from hackiclab.knowledge.patches import plan
        profile = self._profile()
        ids = {p.id for p in plan(profile, "Sonoma")}
        self.assertIn("gpu_rx550_spoof", ids)
        cfg = plistlib.loads(generate_config_plist(
            profile, BuildOptions(target_macos="Sonoma")))
        props = cfg["DeviceProperties"]["Add"]
        self.assertTrue(any(v.get("device-id") == bytes([0xFF, 0x67, 0x00, 0x00])
                            for v in props.values()))


class KextSourceRowsTests(unittest.TestCase):
    def test_sources_dialog_shows_updated_rtl812xlucy_and_kinds(self):
        from hackiclab.knowledge.kexts import KEXT_DB
        from hackiclab.ui._diagnostics import _kext_source_rows
        rows_list = _kext_source_rows()
        rows = {name: (kind, link) for name, kind, link in rows_list}
        self.assertEqual(len(rows_list), len(KEXT_DB) + 2)
        self.assertIn("IntelMausi", rows)
        for legacy in ("ACPIBatteryManager", "BCM5722D", "FakePCIID",
                       "FakePCIID_Intel_HDMI_Audio", "VoodooHDA"):
            self.assertIn(legacy, rows)
        self.assertEqual(rows["ACPIBatteryManager"][0], "diag.kind_builtin")
        self.assertEqual(rows["BCM5722D"][0], "diag.kind_release")
        self.assertEqual(rows["VoodooHDA"][0], "diag.kind_release")
        self.assertIn("RTL812xLucy", rows)
        self.assertNotIn("RealtekRTL8125", rows)
        self.assertEqual(rows["RTL812xLucy"][1], "https://github.com/Mieze/RTL812xLucy")
        self.assertEqual(rows["AMFIPass"][0], "diag.kind_direct")
        self.assertEqual(rows["AppleMCEReporterDisabler"][0], "diag.kind_direct")
        self.assertEqual(rows["RealtekRTL8100"][0], "diag.kind_builtin")
        self.assertEqual(rows["NootRX"][0], "diag.kind_builtin")
        self.assertEqual(rows["UTBMap"][0], "diag.kind_generated")
        # Либо встроен в офлайн-набор (kind_builtin), либо качается из релизов.
        self.assertIn(rows["AppleALC"][0],
                      ("diag.kind_builtin", "diag.kind_release"))
        self.assertIn(rows["RestrictEvents"][0],
                      ("diag.kind_builtin", "diag.kind_release"))
        # Кекст не из офлайн-набора: должен остаться обычным релизом.
        self.assertEqual(rows["DebugEnhancer"][0], "diag.kind_release")


class OcbootCatalogTests(unittest.TestCase):
    """Сгенерированный каталог OCBoot должен быть влит в CONFIGS без дублей."""

    def test_ocboot_catalog_is_present_and_consistent(self):
        from hackiclab.knowledge import ocboot_catalog
        from hackiclab.knowledge.configs import CONFIGS, HwConfig
        ocb = ocboot_catalog.build_configs(HwConfig)
        self.assertGreaterEqual(len(ocb), 700)
        all_keys = [c.key for c in CONFIGS]
        self.assertEqual(len(all_keys), len(set(all_keys)))
        urls = {c.url.rstrip("/") for c in CONFIGS if c.url.startswith("https://ocboot.com/")}
        for c in ocb:
            self.assertIn(c.key, all_keys)
            self.assertIn("ocboot", c.sources)
            self.assertTrue(c.url.startswith("https://ocboot.com/"), c.key)
        self.assertEqual(len(urls), 25 + len(ocb))
        sample = next(c for c in ocb if "X670E-PRO WIFI" in c.title)
        self.assertEqual(sample.category, "desktop_amd")
        self.assertEqual(sample.status, "patched")
        self.assertEqual(sample.platform, "desktop")


if __name__ == "__main__":
    unittest.main()

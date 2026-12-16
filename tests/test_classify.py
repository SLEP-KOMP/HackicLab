"""Тесты чистой классификации чипсетов Ethernet."""

from __future__ import annotations

import unittest

from hackiclab.scanner.classify import eth_chipset_from_name


class EthChipsetTests(unittest.TestCase):
    def test_intel_i211_is_not_generic_intel(self):
        self.assertEqual(
            eth_chipset_from_name("Intel(R) I211 Gigabit Network Connection"), "i211")

    def test_intel_families(self):
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet Connection I219-V"), "i219")
        self.assertEqual(eth_chipset_from_name("Intel(R) I210 Gigabit Network Connection"), "i210")
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet Controller I225-V"), "i225")
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet Controller I226-V"), "i226")
        self.assertEqual(eth_chipset_from_name("Intel(R) I350 Gigabit Network Connection"), "i350")

    def test_realtek_families(self):
        self.assertEqual(eth_chipset_from_name("Realtek Gaming 2.5GbE Family Controller"), "rtl8125")
        self.assertEqual(eth_chipset_from_name("Realtek PCIe GbE Family Controller"), "rtl8111")
        self.assertEqual(eth_chipset_from_name("Realtek PCIe FE Family Controller"), "rtl8100")
        self.assertEqual(eth_chipset_from_name("Realtek Ethernet Controller"), "realtek")

    def test_intel_10gbe(self):
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet 10G 2P X520 Adapter"),
                         "intel-10g")
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet Converged Network Adapter X550"),
                         "intel-10g")

    def test_unknown_and_generic(self):
        self.assertEqual(eth_chipset_from_name("Intel(R) Ethernet Connection"), "intel")
        self.assertEqual(eth_chipset_from_name(""), "")
        self.assertEqual(eth_chipset_from_name("Some USB NIC"), "")



class IntelModelTests(unittest.TestCase):
    """Windows пишет «Core(TM) Ultra»: разбор не должен срываться в Core 2."""

    def test_core_ultra_meteor_lake(self):
        from hackiclab.scanner.classify import parse_intel_model
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) Ultra 7 155H"),
                         (12, "Meteor Lake"))

    def test_core_ultra_arrow_lake(self):
        from hackiclab.scanner.classify import parse_intel_model
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) Ultra 9 285K"),
                         (15, "Arrow Lake"))

    def test_regular_core_still_parses(self):
        from hackiclab.scanner.classify import parse_intel_model
        self.assertEqual(parse_intel_model("Intel(R) Core(TM) i5-7200U"),
                         (7, "Kaby Lake"))


class AmdApuSupportTests(unittest.TestCase):
    def test_vega_apu_is_supported(self):
        from hackiclab.knowledge.gpu_support import nootedred_supported
        self.assertTrue(nootedred_supported("AMD Ryzen 5 4500U with Radeon Graphics"))
        self.assertTrue(nootedred_supported("AMD Ryzen 7 5700U"))

    def test_rdna2_and_rdna3_apus_are_not(self):
        from hackiclab.knowledge.gpu_support import nootedred_supported
        for name in ("AMD Ryzen 7 7735HS", "AMD Ryzen 7 7840U",
                     "AMD Ryzen 5 7520U", "AMD Ryzen AI 9 365"):
            self.assertFalse(nootedred_supported(name), name)


if __name__ == "__main__":
    unittest.main()

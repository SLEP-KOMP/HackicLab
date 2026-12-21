"""База Wi-Fi/BT-адаптеров: что macOS поддерживает, а что нет."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import manual_hw, wifi_bt


class AdapterDbTests(unittest.TestCase):
    def test_supported_families(self):
        for name in (
            "Broadcom 802.11ac Network Adapter",
            "Broadcom BCM94360CD",
            "Intel(R) Wi-Fi 6 AX201 160MHz",
            "Intel(R) Wi-Fi 6E AX211 160MHz",
            "Killer(R) Wi-Fi 6 AX1650i 160MHz Wireless Network Adapter (201NGW)",
            "Atheros AR9285 Wireless Network Adapter",
            "Intel(R) Dual Band Wireless-AC 8265",
        ):
            self.assertFalse(wifi_bt.is_unsupported("", name), name)

    def test_qca61x4a_is_qca6174_and_skips_ath9kfixup(self):
        name = "Qualcomm Atheros QCA61x4A Wireless Network Adapter"
        self.assertEqual(wifi_bt.find_adapter(name).key, "qca6174")
        self.assertEqual(wifi_bt.adapter_by_pci("168c-003e").key, "qca6174")
        self.assertTrue(wifi_bt.is_unsupported("atheros", name))
        from hackiclab.knowledge.kexts import select_kexts
        from hackiclab.scanner.models import CPUInfo, HardwareProfile, NetInfo
        p = HardwareProfile(platform="laptop")
        p.cpu = CPUInfo(name="AMD Ryzen 7 4800H", vendor="amd", generation=10)
        p.net = NetInfo(wifi_chipset="atheros", wifi_name=name,
                        wifi_pci_id="168c-003e", has_bt=True)
        names = {e.name for e in select_kexts(p, target_macos="Sonoma")}
        self.assertNotIn("ATH9KFixup", names)

    def test_unsupported_models(self):
        for name in (
            "MediaTek Wi-Fi 7 MT7925 Wireless LAN Card",
            "MediaTek MT7921",
            "Realtek RTL8852BE WiFi 6 802.11ax PCIe Adapter",
            "Realtek RTL8822CE",
            "Qualcomm Atheros QCA6174 802.11ac Wireless Network Adapter",
            "Intel(R) Wi-Fi 7 BE200 320MHz",
            "Killer Wi-Fi 6E 1675x",
            "Broadcom BCM43142",
        ):
            self.assertTrue(wifi_bt.is_unsupported("", name), name)

    def test_chipset_only_fallback(self):
        self.assertTrue(wifi_bt.is_unsupported("mediatek"))
        self.assertTrue(wifi_bt.is_unsupported("realtek"))
        self.assertTrue(wifi_bt.is_unsupported("qualcomm"))
        self.assertFalse(wifi_bt.is_unsupported("intel"))
        self.assertFalse(wifi_bt.is_unsupported("broadcom"))

    def test_support_details(self):
        info = wifi_bt.support("Intel(R) Wi-Fi 6 AX201 160MHz")
        self.assertTrue(info["supported"])
        self.assertIn("itlwm", info["kexts"])
        bad = wifi_bt.support("MediaTek Wi-Fi 7 MT7925")
        self.assertFalse(bad["supported"])
        self.assertTrue(bad["ru"])

    def test_manual_wifi_options_are_supported_models(self):
        keys = {option.key for option in manual_hw.WIFI_MODELS}
        # Пунктов «не знаю модель адаптера» в списке нет: модель берётся из
        # сканирования или выбирается конкретная.
        self.assertFalse({"intel", "broadcom", "atheros"} & keys)
        # Конкретные поддерживаемые модели присутствуют.
        self.assertTrue({"intel-ax210", "intel-ax200", "bcm94360cd",
                         "bcm94352", "bcm94350", "ar9285", "ar9462",
                         "ar9565"} <= keys)
        # Неподдерживаемых чипов в списке нет.
        self.assertNotIn("mediatek", keys)
        self.assertNotIn("realtek", keys)
        self.assertNotIn("qualcomm", keys)
        self.assertNotIn("intel-be200", keys)
        self.assertEqual([g for g, _ in manual_hw.wifi_ui_groups()],
                         ["Intel", "Broadcom", "Atheros"])
        # Любой распознанный adapter в списке — поддерживаемая модель базы.
        for option in manual_hw.WIFI_MODELS:
            if not option.adapter:
                continue
            info = wifi_bt.support(option.adapter, option.family)
            self.assertTrue(info["supported"], option.key)

    def test_manual_wifi_model_build_profiles_per_model(self):
        from hackiclab.knowledge.kexts import select_kexts

        # Нативный Apple-модуль: BT без кекстов, до Ventura без AirportBrcmFixup.
        p = manual_hw.build_profile(manual_hw.ManualSelection(wifi="bcm94360cd"))
        self.assertEqual(p.net.wifi_chipset, "broadcom")
        self.assertTrue(p.net.bt_native_apple)
        self.assertFalse(
            any(e.name == "AirportBrcmFixup"
                for e in select_kexts(p, target_macos="Ventura")))
        # BCM94352 — комбо-карта: AirportBrcmFixup + BrcmPatchRAM.
        q = manual_hw.build_profile(manual_hw.ManualSelection(wifi="bcm94352"))
        self.assertFalse(q.net.bt_native_apple)
        names = {e.name for e in select_kexts(q, target_macos="Ventura")}
        self.assertIn("AirportBrcmFixup", names)
        self.assertIn("BrcmPatchRAM3", names)
        # Intel AX210: itlwm + Intel BT.
        r = manual_hw.build_profile(manual_hw.ManualSelection(wifi="intel-ax210"))
        self.assertEqual(r.net.wifi_chipset, "intel")
        names = {e.name for e in select_kexts(r, target_macos="Sequoia")}
        self.assertIn("itlwm", names)
        self.assertIn("IntelBluetoothFirmware", names)
        # Старый Atheros AR92xx нативен до High Sierra: ATH9KFixup не нужен.
        s = manual_hw.build_profile(manual_hw.ManualSelection(wifi="ar9285"))
        self.assertEqual(s.net.wifi_chipset, "atheros")
        self.assertFalse(s.net.has_bt)
        names = {e.name for e in select_kexts(s, target_macos="High Sierra")}
        self.assertNotIn("ATH9KFixup", names)
        # AR9565 — младшая модель: нужен ATH9KFixup (до Mojave).
        t = manual_hw.build_profile(manual_hw.ManualSelection(wifi="ar9565"))
        names = {e.name for e in select_kexts(t, target_macos="Mojave")}
        self.assertIn("ATH9KFixup", names)


class BroadcomDetailsTests(unittest.TestCase):
    """Данные из Dortania: PCI-ID, модули Bluetooth и старые чипсеты."""

    def test_bcm4360_is_native_apple_chip(self):
        info = wifi_bt.support("Broadcom BCM4360", "broadcom")
        self.assertEqual(info["key"], "bcm4360")
        self.assertTrue(info["supported"])
        self.assertIn("43a0", info["models"])

    def test_bcm94360_lists_bluetooth_modules(self):
        info = wifi_bt.support("BCM94360CD", "broadcom")
        self.assertIn("20702", info["models"])

    def test_bcm43602_is_not_confused_with_bcm4360(self):
        self.assertEqual(wifi_bt.find_adapter("BCM43602").key, "bcm43602")
        self.assertEqual(wifi_bt.find_adapter("BCM4360").key, "bcm4360")

    def test_old_ar_chipsets(self):
        self.assertFalse(wifi_bt.is_unsupported("", "Atheros AR2425"))
        self.assertFalse(wifi_bt.is_unsupported("", "Atheros AR5418"))
        # AR5424 Dortania перечисляет как неподдерживаемый
        self.assertTrue(wifi_bt.is_unsupported("", "Atheros AR5424"))

    def test_old_broadcom_reaches_el_capitan_only(self):
        info = wifi_bt.support("Broadcom BCM4311")
        self.assertFalse(info["supported"])
        self.assertIn("El Capitan", info["macos"])


class CnviTests(unittest.TestCase):
    """CNVio2 (AX201/AX211/AX411) работает только с Intel PCH."""

    def test_cnvio2_detected(self):
        for name in ("Intel(R) Wi-Fi 6 AX201 160MHz",
                     "Intel(R) Wi-Fi 6E AX211 160MHz",
                     "Intel(R) Wi-Fi 6E AX411 160MHz"):
            self.assertTrue(wifi_bt.needs_intel_cnvi(name), name)

    def test_plain_pcie_intel_is_not_cnvio2(self):
        for name in ("Intel(R) Wi-Fi 6 AX200 160MHz",
                     "Intel(R) Wi-Fi 6E AX210 160MHz"):
            self.assertFalse(wifi_bt.needs_intel_cnvi(name), name)


if __name__ == "__main__":
    unittest.main()

"""Выбор Wi-Fi-адаптера: поддерживаемый важнее первого в списке Windows."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.scanner.models import HardwareProfile, NetInfo
from hackiclab.scanner.windows_scanner import (
    pick_wifi,
    pick_wifi_with_inactive,
    wifi_chipset_of,
)
from hackiclab.ui.hwview import hardware_rows


class PickWifiTests(unittest.TestCase):
    def test_supported_wins_over_first_enabled(self):
        names = ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card",
                 "Broadcom 802.11ac Network Adapter"]
        self.assertEqual("Broadcom 802.11ac Network Adapter", pick_wifi(names))

    def test_only_unsupported_enabled_returns_it(self):
        names = ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"]
        self.assertEqual(names[0], pick_wifi(names))

    def test_empty_list(self):
        self.assertEqual("", pick_wifi([]))

    def test_chipset_detection(self):
        self.assertEqual("mediatek", wifi_chipset_of("MediaTek MT7925"))
        self.assertEqual("broadcom", wifi_chipset_of("Broadcom BCM94360"))
        self.assertEqual("intel", wifi_chipset_of("Intel Wi-Fi 6 AX210"))
        self.assertEqual("", wifi_chipset_of("Unknown adapter"))


class InactiveWifiPickTests(unittest.TestCase):
    """Отключённый, но поддерживаемый адаптер важнее включённого без драйвера."""

    def test_disabled_broadcom_chosen_over_enabled_mediatek(self):
        name, inactive = pick_wifi_with_inactive(
            ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"],
            ["Broadcom 802.11ac Network Adapter"])
        self.assertEqual(name, "Broadcom 802.11ac Network Adapter")
        self.assertTrue(inactive)

    def test_enabled_supported_wins_over_disabled(self):
        name, inactive = pick_wifi_with_inactive(
            ["Broadcom 802.11ac Network Adapter"],
            ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"])
        self.assertEqual(name, "Broadcom 802.11ac Network Adapter")
        self.assertFalse(inactive)

    def test_only_unsupported_stays_as_is(self):
        name, inactive = pick_wifi_with_inactive(
            ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"],
            ["Realtek RTL8852BE Wireless LAN"])
        self.assertEqual(name, "MediaTek Wi-Fi 7 MT7925 Wireless LAN Card")
        self.assertFalse(inactive)

    def test_no_enabled_at_all_takes_disabled_supported(self):
        name, inactive = pick_wifi_with_inactive(
            ["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"],
            ["Intel(R) Wi-Fi 6 AX210 160MHz"])
        self.assertEqual(name, "Intel(R) Wi-Fi 6 AX210 160MHz")
        self.assertTrue(inactive)

    def test_empty_lists(self):
        self.assertEqual(pick_wifi_with_inactive([], []), ("", False))

    def test_note_marks_adapter_as_disabled(self):
        profile = HardwareProfile()
        profile.net = NetInfo(wifi_name="Broadcom 802.11ac Network Adapter",
                              wifi_chipset="broadcom", wifi_inactive=True)
        note = {row["key"]: row for row in hardware_rows(profile, "Sequoia")}["hw.wifi"]["note"]
        self.assertIn("отключён", note)
        self.assertNotIn("нет драйвера macOS", note)

    def test_ghost_adapter_is_not_offered_to_enable(self):
        # Вынутая карта остаётся в записях Windows, но её нет в системе:
        # подсказывать «включите» нельзя, только сообщить, что не найдена.
        profile = HardwareProfile()
        profile.net = NetInfo(
            wifi_name="MediaTek Wi-Fi 7 MT7925 Wireless LAN Card",
            wifi_chipset="mediatek",
            missing_wifi=["Broadcom 802.11ac Network Adapter (BCM4360)"])
        note = {row["key"]: row for row in hardware_rows(profile, "Sequoia")}["hw.wifi"]["note"]
        self.assertIn("не найдено", note)
        self.assertIn("BCM4360", note)
        self.assertNotIn("включите", note)

    def test_cnvio2_note_on_amd(self):
        from hackiclab.scanner.models import CPUInfo

        profile = HardwareProfile()
        profile.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10)
        profile.net = NetInfo(wifi_name="Intel(R) Wi-Fi 6E AX211 160MHz",
                              wifi_chipset="intel")
        note = {row["key"]: row for row in hardware_rows(profile, "Sequoia")}["hw.wifi"]["note"]
        self.assertIn("CNVio2", note)

    def test_no_cnvio2_note_on_intel(self):
        from hackiclab.scanner.models import CPUInfo

        profile = HardwareProfile()
        profile.cpu = CPUInfo(name="Intel Core i5-10400", vendor="intel", generation=10)
        profile.net = NetInfo(wifi_name="Intel(R) Wi-Fi 6E AX211 160MHz",
                              wifi_chipset="intel")
        note = {row["key"]: row for row in hardware_rows(profile, "Sequoia")}["hw.wifi"]["note"]
        self.assertNotIn("CNVio2", note)


class WifiNoteTests(unittest.TestCase):
    def _rows(self, net: NetInfo) -> dict:
        profile = HardwareProfile()
        profile.net = net
        return {row["key"]: row for row in hardware_rows(profile, "Sequoia")}

    def test_no_inactive_note_when_supported_adapter_active(self):
        net = NetInfo(wifi_name="Broadcom 802.11ac Network Adapter",
                      wifi_chipset="broadcom",
                      ignored_wifi=["MediaTek Wi-Fi 7 MT7925 Wireless LAN Card"])
        note = self._rows(net)["hw.wifi"]["note"]
        self.assertNotIn("неактивен", note)
        self.assertNotIn("MediaTek", note)

    def test_hint_to_enable_supported_adapter(self):
        net = NetInfo(wifi_name="MediaTek Wi-Fi 7 MT7925 Wireless LAN Card",
                      wifi_chipset="mediatek",
                      ignored_wifi=["Broadcom 802.11ac Network Adapter"])
        note = self._rows(net)["hw.wifi"]["note"]
        self.assertIn("нет драйвера macOS", note)
        self.assertIn("Broadcom", note)


if __name__ == "__main__":
    unittest.main()

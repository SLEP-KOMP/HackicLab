"""Тесты подбора кекстов: версии под macOS, целостность архивов, iGPU."""

from __future__ import annotations

import io
import plistlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder import downloader as dl_mod
from hackiclab.builder import fetcher
from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
from hackiclab.builder.downloader import Downloader
from hackiclab.knowledge.kexts import (
    KEXT_DB,
    asset_variant,
    macos_in_range,
    select_kexts,
)
from hackiclab.scanner.models import AudioInfo, CPUInfo, GPUInfo, HardwareProfile, NetInfo

ASSET_NAMES = [
    "itlwm_v2.3.0_stable.kext.zip",
    "AirportItlwm_v2.3.0_stable_BigSur.kext.zip",
    "AirportItlwm_v2.3.0_stable_Monterey.kext.zip",
    "AirportItlwm_v2.3.0_stable_Sonoma14.0.kext.zip",
    "AirportItlwm_v2.3.0_stable_Sonoma14.4.kext.zip",
    "AirportItlwm_v2.3.0_stable_Ventura.kext.zip",
]
RELEASE_HTML = "\n".join(
    f'<a href="/OpenIntelWireless/itlwm/releases/download/v2.3.0/{name}">{name}</a>'
    for name in ASSET_NAMES
)


def laptop_intel(gen: int = 8, wifi: str = "intel") -> HardwareProfile:
    profile = HardwareProfile(platform="laptop")
    profile.cpu = CPUInfo(name="Intel Core i7-8550U", vendor="intel", generation=gen,
                          codename="Kaby Lake-R")
    profile.net = NetInfo(wifi_chipset=wifi, has_bt=False)
    return profile


class VariantTests(unittest.TestCase):
    def test_variant_follows_target_macos(self):
        entry = KEXT_DB["AirportItlwm"]
        self.assertEqual(asset_variant(entry, "Monterey"), "Monterey")
        self.assertEqual(asset_variant(entry, "Ventura"), "Ventura")
        self.assertEqual(asset_variant(entry, "Sonoma"), "Sonoma")
        self.assertEqual(asset_variant(entry, ""), "")

    def test_variant_uses_newest_fitting_build(self):
        entry = KEXT_DB["AirportItlwm"]
        self.assertEqual(asset_variant(entry, "Sequoia"), "Sonoma")

    def test_macos_range(self):
        entry = KEXT_DB["AirportItlwm"]
        self.assertTrue(macos_in_range(entry, "Monterey"))
        self.assertTrue(macos_in_range(entry, "Sonoma"))
        self.assertFalse(macos_in_range(entry, "Sequoia"))
        self.assertFalse(macos_in_range(entry, "High Sierra"))
        self.assertTrue(macos_in_range(entry, ""))

    def test_selection_falls_back_to_itlwm_on_sequoia(self):
        names = [e.name for e in select_kexts(laptop_intel(), "airport",
                                              target_macos="Sequoia")]
        self.assertIn("itlwm", names)
        self.assertNotIn("AirportItlwm", names)

    def test_selection_keeps_airport_on_monterey(self):
        names = [e.name for e in select_kexts(laptop_intel(), "airport",
                                              target_macos="Monterey")]
        self.assertIn("AirportItlwm", names)


class ReleaseFileTests(unittest.TestCase):
    def test_picks_build_for_target_macos(self):
        d = Downloader()
        with mock.patch.object(Downloader, "_fetch_release_html", return_value=RELEASE_HTML):
            for target, expected in (
                ("Monterey", "AirportItlwm_v2.3.0_stable_Monterey.kext.zip"),
                ("Ventura", "AirportItlwm_v2.3.0_stable_Ventura.kext.zip"),
                ("Sonoma", "AirportItlwm_v2.3.0_stable_Sonoma14.4.kext.zip"),
            ):
                self.assertEqual(
                    d.kext_release_file(KEXT_DB["AirportItlwm"], "v2.3.0",
                                        target_macos=target),
                    expected)

    def test_release_builds_prefer_latest_sonoma(self):
        d = Downloader()
        with mock.patch.object(Downloader, "_fetch_release_html", return_value=RELEASE_HTML):
            picked = d.kext_release_file(KEXT_DB["AirportItlwm"], "v2.3.0",
                                         target_macos="Sonoma")
        self.assertIn("Sonoma14.4", picked)

    def test_itlwm_asset_not_confused_with_airportitlwm(self):
        # Шаблон itlwm_ совпадает и внутри AirportItlwm_*; раньше в EFI
        # уезжала сборка AirportItlwm под чужую macOS.
        d = Downloader()
        with mock.patch.object(Downloader, "_fetch_release_html", return_value=RELEASE_HTML):
            for target in ("Sonoma", "Tahoe"):
                with self.subTest(target=target):
                    self.assertEqual(
                        d.kext_release_file(KEXT_DB["itlwm"], "v2.3.0",
                                            target_macos=target),
                        "itlwm_v2.3.0_stable.kext.zip")

    def test_fakesmc_laptop_has_no_virtualsmc_battery_plugin(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="Intel Core i5-2520M", vendor="intel",
                              generation=2, codename="Sandy Bridge")
        profile.has_touchpad = True
        profile.touchpad_type = "ps2"
        names = [e.name for e in select_kexts(profile, target_macos="High Sierra")]
        self.assertIn("FakeSMC", names)
        self.assertNotIn("VirtualSMC", names)
        self.assertNotIn("SMCBatteryManager", names)
        self.assertIn("ECEnabler", names)

    def test_apu_bundle_names_point_to_real_efi_kexts(self):
        self.assertEqual(KEXT_DB["Radeonized"].bundle_name, "RembrandtGPU")
        self.assertEqual(KEXT_DB["NullArc"].bundle_name, "PhxBringup")

    def test_voodooi2c_archive_is_downloaded(self):
        # Все спутники internal, но сам VoodooI2C должен тянуть архив.
        self.assertFalse(KEXT_DB["VoodooI2C"].internal)
        self.assertTrue(KEXT_DB["VoodooI2CHID"].internal)
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="Intel Core i7-8550U", vendor="intel",
                              generation=8, codename="Kaby Lake-R")
        profile.has_touchpad = True
        profile.touchpad_type = "i2c"
        names = [e.name for e in select_kexts(profile, target_macos="Sonoma")]
        self.assertIn("VoodooI2C", names)
        self.assertIn("VoodooI2CHID", names)
        # Встроенная клавиатура ноутбука остаётся PS/2 даже при I2C-тачпаде.
        self.assertIn("VoodooPS2Controller", names)

    def test_checksum_asset_is_not_picked_over_zip(self):
        picked = dl_mod.pick_release_asset([
            "Radeonized-0.1.1.zip", "Radeonized-0.1.1.zip.sha256"])
        self.assertEqual(picked, "Radeonized-0.1.1.zip")

    def test_bluetoolfixup_is_downloadable_for_intel_bt(self):
        # На Monterey+ BlueToolFixup нужен и Intel BT: если он internal,
        # архив BrcmPatchRAM не качается и файла в EFI нет.
        self.assertFalse(KEXT_DB["BlueToolFixup"].internal)
        profile = laptop_intel(wifi="intel")
        profile.net = NetInfo(wifi_chipset="intel", has_bt=True)
        names = [e.name for e in select_kexts(profile, target_macos="Tahoe")]
        self.assertIn("BlueToolFixup", names)


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        patcher = mock.patch.object(dl_mod, "cache_dir", return_value=self.tmp / "cache")
        patcher.start()
        self.addCleanup(patcher.stop)
        patch_cache = mock.patch.object(fetcher, "cache_dir",
                                        return_value=self.tmp / "cache2")
        patch_cache.start()
        self.addCleanup(patch_cache.stop)

    def _asset(self, name: str = "Test.zip", size: int = 0) -> dict:
        return {"assets": [{"name": name, "size": size,
                            "browser_download_url": f"https://example.com/{name}"}]}

    def test_download_asset_rejects_html_page(self):
        with mock.patch.object(fetcher, "download_bytes", return_value=b"<html>404</html>"):
            with self.assertRaises(IOError):
                fetcher.download_asset(self._asset(), ".zip", self.tmp / "out")

    def test_download_asset_accepts_real_zip(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("a.txt", "x" * 2000)
        data = buf.getvalue()
        with mock.patch.object(fetcher, "download_bytes", return_value=data):
            out = fetcher.download_asset(self._asset(size=len(data)), ".zip",
                                         self.tmp / "out")
        assert out is not None
        self.assertEqual(out.read_bytes(), data)

    def test_download_asset_rejects_size_mismatch(self):
        with mock.patch.object(fetcher, "download_bytes", return_value=b"x" * 100):
            with self.assertRaises(IOError):
                fetcher.download_asset(self._asset(size=5000), ".zip", self.tmp / "out")

    def test_download_kext_rejects_non_zip(self):
        entry = KEXT_DB["AirportItlwm"]
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag", return_value="v2.3.0"), \
                mock.patch.object(Downloader, "_fetch_release_html", return_value=RELEASE_HTML), \
                mock.patch.object(dl_mod, "download_bytes", return_value=b"not a zip" * 100):
            result = Downloader().download_kext(entry, self.tmp / "kexts",
                                                target_macos="Ventura")
        self.assertIsNone(result)


class IgpuTests(unittest.TestCase):
    def _props(self, gen: int, platform: str, name: str) -> dict:
        profile = HardwareProfile(platform=platform)
        profile.cpu = CPUInfo(name="Intel", vendor="intel", generation=gen)
        profile.igpu = GPUInfo(name=name, vendor="intel", is_integrated=True)
        cfg = plistlib.loads(generate_config_plist(profile, BuildOptions()))
        return cfg["DeviceProperties"]["Add"].get("PciRoot(0x0)/Pci(0x2,0x0)", {})

    def test_kaby_lake_laptop_uses_recommended_id(self):
        props = self._props(7, "laptop", "Intel HD Graphics 630")
        self.assertEqual(props["AAPL,ig-platform-id"], bytes([0x00, 0x00, 0x1B, 0x59]))

    def test_kaby_lake_laptop_gets_framebuffer_patches(self):
        props = self._props(7, "laptop", "Intel HD Graphics 620")
        self.assertEqual(props["framebuffer-patch-enable"], bytes([0x01, 0x00, 0x00, 0x00]))
        self.assertEqual(props["framebuffer-stolenmem"], bytes([0x00, 0x00, 0x30, 0x01]))
        self.assertEqual(props["framebuffer-fbmem"], bytes([0x00, 0x00, 0x90, 0x00]))

    def test_kaby_lake_desktop_uses_desktop_id(self):
        props = self._props(7, "desktop", "Intel HD Graphics 630")
        self.assertEqual(props["AAPL,ig-platform-id"], bytes([0x00, 0x00, 0x12, 0x59]))
        self.assertNotIn("framebuffer-stolenmem", props)

    def test_comet_lake_laptop_uses_mobile_id(self):
        props = self._props(10, "laptop", "Intel UHD Graphics 620")
        self.assertEqual(props["AAPL,ig-platform-id"], bytes([0x00, 0x00, 0x9B, 0x3E]))

    def test_comet_lake_desktop_uses_coffee_lake_id(self):
        props = self._props(10, "desktop", "Intel UHD Graphics 630")
        self.assertEqual(props["AAPL,ig-platform-id"], bytes([0x07, 0x00, 0x9B, 0x3E]))


class AudioSelectionTests(unittest.TestCase):
    def test_applealc_kept_with_unknown_codec(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.audio = AudioInfo(name="Realtek High Definition Audio", codec="",
                                  pci_device=31, pci_function=3)
        self.assertIn("AppleALC", [e.name for e in select_kexts(profile)])

    def test_no_applealc_without_audio_hardware(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        self.assertNotIn("AppleALC", [e.name for e in select_kexts(profile)])

    def test_realtek_nic_gets_driver(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="rtl8111", eth_name="Realtek PCIe GbE")
        self.assertIn("RealtekRTL8111", [e.name for e in select_kexts(profile)])

    def test_killer_nic_gets_atheros_driver(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="killer",
                              eth_name="Killer E2500 Gigabit Ethernet")
        self.assertIn("AtherosE2200Ethernet",
                      [e.name for e in select_kexts(profile)])

    def test_i350_gets_appleigb(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="i350", eth_name="Intel I350 Gigabit")
        self.assertIn("AppleIGB", [e.name for e in select_kexts(profile)])

    def test_intel_10gbe_gets_intellucy(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="intel-10g",
                              eth_name="Intel X520 10GbE")
        self.assertIn("IntelLucy", [e.name for e in select_kexts(profile)])

    def test_rtl8100_gets_rtl8100_driver(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="rtl8100",
                              eth_name="Realtek PCIe FE Family Controller")
        self.assertIn("RealtekRTL8100", [e.name for e in select_kexts(profile)])


class WifiNoneModeTests(unittest.TestCase):
    def test_none_mode_drops_wifi_and_bt(self):
        names = [e.name for e in select_kexts(laptop_intel(), "none", target_macos="Sonoma")]
        self.assertNotIn("itlwm", names)
        self.assertNotIn("AirportItlwm", names)
        self.assertNotIn("IntelBluetoothFirmware", names)


class HeliPortTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        patcher = mock.patch.object(dl_mod, "cache_dir", return_value=self.tmp / "cache")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_heliport_uses_cached_dmg_without_network(self):
        cache = self.tmp / "cache" / "heliport" / "HeliPort.dmg"
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(b"x" * 1_100_000)
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag",
                               side_effect=AssertionError("сеть не нужна")), \
                mock.patch.object(dl_mod, "download_bytes",
                                  side_effect=AssertionError("сеть не нужна")):
            out = Downloader().download_heliport(self.tmp / "out")
        self.assertIsNotNone(out)
        self.assertTrue(out.is_file())

    _HELIPORT_HTML = (
        '<a href="/OpenIntelWireless/HeliPort/releases/download/v1.5.0/'
        'HeliPort.dmg">HeliPort.dmg</a>')

    def test_heliport_is_downloaded_and_saved(self):
        data = b"x" * 1_100_000
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag", return_value="v1.5.0"), \
                mock.patch.object(Downloader, "_fetch_release_html",
                                  return_value=self._HELIPORT_HTML), \
                mock.patch.object(dl_mod, "download_bytes", return_value=data):
            out = Downloader().download_heliport(self.tmp)
        assert out is not None
        self.assertEqual(out.name, "HeliPort.dmg")
        self.assertEqual(out.stat().st_size, len(data))

    def test_heliport_rejects_truncated_file(self):
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag", return_value="v1.5.0"), \
                mock.patch.object(Downloader, "_fetch_release_html",
                                  return_value=self._HELIPORT_HTML), \
                mock.patch.object(dl_mod, "download_bytes", return_value=b"<html>"):
            self.assertIsNone(Downloader().download_heliport(self.tmp))

    def test_heliport_missing_asset(self):
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag", return_value="v1.5.0"), \
                mock.patch.object(Downloader, "_fetch_release_html",
                                  return_value="<html>no dmg</html>"):
            self.assertIsNone(Downloader().download_heliport(self.tmp))


class SmbiosDefaultTargetTests(unittest.TestCase):
    def test_empty_target_matches_built_model(self):
        """Карточка без выбранной macOS должна обещать ту же модель, что сборка."""
        from hackiclab.knowledge.kexts import smbios_model_for
        from hackiclab.scanner.models import CPUInfo, HardwareProfile, NetInfo
        p = HardwareProfile(cpu=CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10))
        p.net = NetInfo(eth_chipset="i211", wifi_chipset="broadcom")
        self.assertEqual(
            smbios_model_for(p, ""),
            smbios_model_for(p, "macOS Tahoe"),
        )


def _amd_profile(nvme: bool = True, wifi: str = "broadcom", bt_native: bool = True):
    """Профиль этой машины: Ryzen 5 3600, RX 580, ALC1220, I211, NVMe."""
    from hackiclab.scanner.models import StorageInfo

    p = HardwareProfile(platform="desktop")
    p.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10, codename="Zen 2")
    p.audio = AudioInfo(codec="ALC1220")
    p.net = NetInfo(eth_chipset="i211", wifi_chipset=wifi, bt_native_apple=bt_native)
    p.storage = StorageInfo(nvme_present=nvme)
    p.dgpu = GPUInfo(name="AMD Radeon RX 580 2048SP", vendor="amd")
    return p


class AmdAndLegacyWifiTests(unittest.TestCase):
    def test_amd_gets_mce_disabler(self):
        names = [k.name for k in select_kexts(_amd_profile(), target_macos="Sonoma")]
        self.assertIn("AppleMCEReporterDisabler", names)

    def test_nvme_fix_follows_storage(self):
        with_nvme = [k.name for k in select_kexts(_amd_profile(nvme=True),
                                                  target_macos="Sonoma")]
        without = [k.name for k in select_kexts(_amd_profile(nvme=False),
                                                target_macos="Sonoma")]
        self.assertIn("NVMeFix", with_nvme)
        self.assertNotIn("NVMeFix", without)

    def test_broadcom_legacy_set_from_sonoma_to_sequoia(self):
        """Apple вырезала Broadcom в macOS 14; Ventura ещё работает нативно.

        В macOS 26 (Tahoe) набор OCLP перестал возвращать драйвер, поэтому
        кексты не кладём: нужен отдельный root-патч (SimpleBCM/OCLP-CustoMac).
        """
        for target in ("Sonoma", "Sequoia"):
            names = [k.name for k in select_kexts(_amd_profile(), target_macos=target)]
            for kext in ("AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"):
                self.assertIn(kext, names, target)
        tahoe = [k.name for k in select_kexts(_amd_profile(), target_macos="Tahoe")]
        for kext in ("AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"):
            self.assertNotIn(kext, tahoe, "Tahoe")

    def test_broadcom_on_ventura_needs_no_legacy_set(self):
        names = [k.name for k in select_kexts(_amd_profile(), target_macos="Ventura")]
        self.assertNotIn("IOSkywalkFamily", names)
        self.assertNotIn("IO80211FamilyLegacy", names)

    def test_broadcom_empty_target_uses_recommended_tahoe(self):
        """«Авто» без цели — это рекомендованная Tahoe: OCLP-набор не кладём."""
        names = [k.name for k in select_kexts(_amd_profile())]
        for kext in ("AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"):
            self.assertNotIn(kext, names, "auto=Tahoe")

    def test_non_native_broadcom_also_gets_fixup(self):
        names = [k.name for k in select_kexts(_amd_profile(bt_native=False),
                                              target_macos="Ventura")]
        self.assertIn("AirportBrcmFixup", names)
        # Набор OCLP — про версию macOS, а не про «нативность» карты: на
        # Ventura штатный драйвер работает, лишние кексты только мешают.
        for kext in ("AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"):
            self.assertNotIn(kext, names, "Ventura")

    def test_config_blocks_stock_ioskywalk_on_sonoma_plus(self):
        cfg = plistlib.loads(generate_config_plist(_amd_profile(),
                                                   BuildOptions(target_macos="Sonoma")))
        blocks = cfg["Kernel"]["Block"]
        self.assertIn("com.apple.iokit.IOSkywalkFamily",
                      [b["Identifier"] for b in blocks])
        self.assertEqual(blocks[0]["Strategy"], "Exclude")

    def test_config_keeps_block_empty_on_monterey(self):
        cfg = plistlib.loads(generate_config_plist(_amd_profile(),
                                                   BuildOptions(target_macos="Monterey")))
        self.assertEqual(cfg["Kernel"]["Block"], [])

    def test_direct_url_skips_release_lookup(self):
        entry = KEXT_DB["IO80211FamilyLegacy"]
        self.assertTrue(entry.url.startswith("https://"))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with mock.patch.object(dl_mod, "cache_dir", return_value=Path(tmp.name) / "cache"), \
                mock.patch.object(dl_mod.GitHubFetcher, "latest_tag",
                                  side_effect=AssertionError("тег не нужен")), \
                mock.patch.object(dl_mod, "download_bytes", return_value=b"<html>"):
            self.assertIsNone(Downloader().download_kext(entry, Path(tmp.name)))

    def test_i211_uses_legacy_kext_before_monterey(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        profile.net = NetInfo(eth_chipset="i211")

        old = [e.name for e in select_kexts(profile, target_macos="Big Sur")]
        self.assertIn("AppleIntelI210Ethernet", old)
        self.assertNotIn("AppleIGB", old)

        new = [e.name for e in select_kexts(profile, target_macos="Sonoma")]
        self.assertIn("AppleIGB", new)
        self.assertNotIn("AppleIntelI210Ethernet", new)

class OclpPayloadEntriesTests(unittest.TestCase):
    """Кексты без GitHub-релизов берутся прямой ссылкой из payloads OCLP.

    У этих проектов нет страницы releases/latest: тег не резолвится, и до
    правки кекст молча выпадал из сборки (Warn «не скачались» появился позже).
    """

    NAMES = ("AMFIPass", "IOSkywalkFamily", "AppleMCEReporterDisabler",
             "AppleIntelI210Ethernet")

    def test_entries_have_direct_payload_url(self):
        for name in self.NAMES:
            entry = KEXT_DB[name]
            with self.subTest(name=name):
                self.assertTrue(
                    entry.url.startswith(
                        "https://github.com/dortania/OpenCore-Legacy-Patcher/raw/"),
                    f"{name}: {entry.url}")


class AmdApuKextTests(unittest.TestCase):
    """NootedRed нужен AMD APU без дискретки, но не при наличии dGPU."""

    def test_apu_laptop_gets_nootedred(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 5 4500U", vendor="amd",
                              generation=2, codename="Renoir")
        profile.igpu = GPUInfo(name="Radeon Vega 6", vendor="amd",
                               device_id="1636", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Ventura")]
        self.assertIn("NootedRed", names)
        self.assertIn("ECEnabler", names)

    def test_desktop_with_dgpu_skips_nootedred(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="AMD Ryzen 7 2700", vendor="amd", generation=2)
        profile.igpu = GPUInfo(name="Radeon Vega", vendor="amd", is_integrated=True)
        profile.dgpu = GPUInfo(name="Radeon RX 580", vendor="amd", device_id="67DF")
        names = [e.name for e in select_kexts(profile, target_macos="Sonoma")]
        self.assertNotIn("NootedRed", names)

    def test_laptop_apu_with_nvidia_dgpu_gets_nootedred(self):
        """IdeaPad Gaming 3: NVIDIA dGPU не поддерживается, iGPU Vega должен работать."""
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 7 4800H with Radeon Graphics",
                              vendor="amd", generation=10, codename="Zen 2")
        profile.igpu = GPUInfo(name="AMD Radeon(TM) Graphics", vendor="amd",
                               device_id="1636", is_integrated=True)
        profile.dgpu = GPUInfo(name="NVIDIA GeForce GTX 1650 Ti", vendor="nvidia",
                               device_id="1f95")
        names = [e.name for e in select_kexts(profile, target_macos="Sequoia")]
        self.assertIn("NootedRed", names)
        self.assertNotIn("WhateverGreen", names)

    def test_apu_skips_whatevergreen(self):
        """NootedRed конфликтует с WhateverGreen — на APU остаётся только он."""
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 5 4500U", vendor="amd",
                              generation=2, codename="Renoir")
        profile.igpu = GPUInfo(name="Radeon Vega 6", vendor="amd",
                               device_id="1636", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Ventura")]
        self.assertIn("NootedRed", names)
        self.assertNotIn("WhateverGreen", names)


class AmdNaviKextTests(unittest.TestCase):
    """Navi 2x: NootRX вместо WhateverGreen — вместе они конфликтуют."""

    def _profile(self, name: str, device_id: str) -> HardwareProfile:
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="AMD Ryzen 5 5600X", vendor="amd", generation=10)
        profile.dgpu = GPUInfo(name=name, vendor="amd", device_id=device_id)
        return profile

    def test_navi21_takes_whatevergreen_not_nootrx(self):
        # Navi 21 (RX 6800/6900) нативная: NootRX нужен только Navi 22
        names = [e.name for e in select_kexts(
            self._profile("AMD Radeon RX 6800 XT", "73BF"), target_macos="Sonoma")]
        self.assertIn("WhateverGreen", names)
        self.assertNotIn("NootRX", names)

    def test_navi23_takes_nootrx_on_tahoe(self):
        names = [e.name for e in select_kexts(
            self._profile("AMD Radeon RX 6600", "73FF"), target_macos="Tahoe")]
        self.assertIn("NootRX", names)
        self.assertNotIn("WhateverGreen", names)

    def test_navi23_uses_whatevergreen_before_tahoe(self):
        """Navi 23 (RX 6600/6650) нативна до Sequoia: NootRX не требуется."""
        for target in ("Monterey", "Ventura", "Sonoma", "Sequoia"):
            with self.subTest(target=target):
                names = [e.name for e in select_kexts(
                    self._profile("AMD Radeon RX 6600", "73FF"),
                    target_macos=target)]
                self.assertIn("WhateverGreen", names, target)
                self.assertNotIn("NootRX", names, target)

    def test_navi22_still_takes_nootrx_before_tahoe(self):
        names = [e.name for e in select_kexts(
            self._profile("AMD Radeon RX 6750 XT", "73DF"),
            target_macos="Sequoia")]
        self.assertIn("NootRX", names)
        self.assertNotIn("WhateverGreen", names)

    def test_polaris_still_takes_whatevergreen(self):
        names = [e.name for e in select_kexts(
            self._profile("AMD Radeon RX 580", "67DF"), target_macos="Sonoma")]
        self.assertIn("WhateverGreen", names)
        self.assertNotIn("NootRX", names)

    def test_navi_2x_never_pairs_both_plugins(self):
        for target in ("Ventura", "Sonoma", "Sequoia", "Tahoe"):
            with self.subTest(target=target):
                names = [e.name for e in select_kexts(
                    self._profile("AMD Radeon RX 6750 XT", "73DF"), target_macos=target)]
                self.assertFalse({"NootRX", "WhateverGreen"} <= set(names), target)


    def test_intel_igpu_with_navi_dgpu_skips_whatevergreen(self):
        # Intel iGPU в связке с Navi 22/23: WhateverGreen не ставим, он
        # конфликтует с NootRX.
        profile = self._profile("AMD Radeon RX 6600", "73FF")
        profile.igpu = GPUInfo(name="Intel UHD Graphics 630", vendor="intel",
                               device_id="3E92")
        names = [e.name for e in select_kexts(profile, target_macos="Tahoe")]
        self.assertIn("NootRX", names)
        self.assertNotIn("WhateverGreen", names)



class HwdbKextTests(unittest.TestCase):
    def test_rdna2_apu_gets_radeonized(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 7 7735HS", vendor="amd",
                              generation=12, codename="Zen 4")
        profile.igpu = GPUInfo(name="AMD Radeon 680M", vendor="amd", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Tahoe")]
        self.assertNotIn("NootedRed", names)
        self.assertIn("Radeonized", names)
        self.assertNotIn("WhateverGreen", names)

    def test_rdna3_apu_gets_nullarc(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="AMD Ryzen 7 7840HS", vendor="amd",
                              generation=14, codename="Zen 4")
        profile.igpu = GPUInfo(name="AMD Radeon 780M", vendor="amd",
                               device_id="15BF", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Tahoe")]
        self.assertIn("NullArc", names)
        self.assertNotIn("WhateverGreen", names)
        self.assertNotIn("NootedRed", names)

    def test_ryzen_7035_is_rdna2(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 5 7535U", vendor="amd",
                              generation=12, codename="Rembrandt-R")
        profile.igpu = GPUInfo(name="AMD Radeon 660M", vendor="amd", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Sequoia")]
        self.assertIn("Radeonized", names)
        self.assertNotIn("NootedRed", names)

    def test_ryzen_7030_stays_vega(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="AMD Ryzen 7 7730U", vendor="amd",
                              generation=11, codename="Barcelo-R")
        profile.igpu = GPUInfo(name="AMD Radeon Vega 8", vendor="amd", is_integrated=True)
        names = [e.name for e in select_kexts(profile, target_macos="Ventura")]
        self.assertIn("NootedRed", names)
        self.assertNotIn("Radeonized", names)

    def test_meteor_lake_skips_cpu_topology_rebuild(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="Intel(R) Core(TM) Ultra 7 155H", vendor="intel",
                              generation=12, codename="Meteor Lake")
        names = [e.name for e in select_kexts(profile, target_macos="Sequoia")]
        self.assertNotIn("CpuTopologyRebuild", names)

    def test_alder_lake_keeps_cpu_topology_rebuild(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i5-13500", vendor="intel",
                              generation=13, codename="Raptor Lake")
        names = [e.name for e in select_kexts(profile, target_macos="Sequoia")]
        self.assertIn("CpuTopologyRebuild", names)


class DownloadCacheTests(unittest.TestCase):
    """Повторная сборка не тянет те же архивы из сети каждый раз."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root / "cache"
        patcher = mock.patch.object(dl_mod, "cache_dir", return_value=self.cache)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _kext_zip(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("Lilu.kext/Contents/Info.plist",
                       "<plist><dict><key>CFBundleIdentifier</key>"
                       "<string>as.vit9696.Lilu</string></dict></plist>")

    def test_kext_uses_cached_archive_without_network(self):
        work = self.cache / "kexts" / "Lilu"
        zpath = work / "Lilu-1.7.2-RELEASE.zip"
        self._kext_zip(zpath)
        dest = self.root / "EFI" / "OC" / "Kexts"
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag",
                               side_effect=AssertionError("сеть не нужна")), \
                mock.patch.object(dl_mod, "download_bytes",
                                  side_effect=AssertionError("сеть не нужна")):
            out = Downloader().download_kext(KEXT_DB["Lilu"], dest,
                                             target_macos="Sequoia")
        self.assertIsNotNone(out)
        self.assertTrue((dest / "Lilu.kext" / "Contents" / "Info.plist").is_file())

    def test_open_core_uses_cached_archive_without_network(self):
        cache = self.cache / "opencore"
        cache.mkdir(parents=True, exist_ok=True)
        archive = cache / "OpenCore-1.0.8-RELEASE.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_STORED) as z:
            z.writestr("X64/EFI/OC/OpenCore.efi", b"x" * 1_100_000)
        dest = self.root / "downloads"
        with mock.patch.object(dl_mod.GitHubFetcher, "latest_tag",
                               side_effect=AssertionError("сеть не нужна")), \
                mock.patch.object(dl_mod, "download_bytes",
                                  side_effect=AssertionError("сеть не нужна")):
            out = Downloader().download_open_core(dest)
        self.assertIsNotNone(out)
        self.assertTrue(out.is_file())
        self.assertGreater(out.stat().st_size, 1_000_000)


class KextAuditFactsTests(unittest.TestCase):
    """Факты из аудита: диапазон SimpleBCM и лицензии ключевых кекстов."""

    def test_simplebcm_starts_at_sonoma(self):
        entry = KEXT_DB["SimpleBCM"]
        self.assertEqual(entry.os_min, "sonoma")
        self.assertTrue(macos_in_range(entry, "Sonoma"))
        self.assertTrue(macos_in_range(entry, "Tahoe"))

    def test_license_metadata_for_manual_and_offline_kexts(self):
        for name in ("Radeonized", "NullArc", "NootRX", "RealtekRTL8100",
                     "WhateverXe", "FakePCIID", "ACPIBatteryManager"):
            with self.subTest(name=name):
                entry = KEXT_DB[name]
                self.assertTrue(entry.license_spdx)
                self.assertTrue(entry.license_url)
                self.assertIn(entry.redistribution,
                              ("allowed", "conditional", "blocked", "unverified"))

    def test_redistribution_statuses(self):
        self.assertEqual(KEXT_DB["Radeonized"].redistribution, "allowed")
        self.assertEqual(KEXT_DB["NootRX"].redistribution, "conditional")
        self.assertEqual(KEXT_DB["NootedRed"].redistribution, "blocked")
        self.assertEqual(KEXT_DB["FakePCIID"].redistribution, "conditional")
        self.assertEqual(KEXT_DB["AppleIntelE1000e"].redistribution,
                         "conditional")
        self.assertEqual(KEXT_DB["Sinetek-rtsx"].redistribution, "allowed")


if __name__ == "__main__":
    unittest.main()

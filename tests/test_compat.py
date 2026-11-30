"""Тесты предупреждений совместимости (по итогам тем сообщество)."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge.compat import warnings_for
from hackiclab.scanner.models import AudioInfo, CPUInfo, GPUInfo, HardwareProfile


def _profile(gen: int = 9, vendor: str = "intel"):
    p = HardwareProfile(platform="desktop")
    p.cpu = CPUInfo(name="Intel Core", vendor=vendor, generation=gen)
    return p


class CompatWarningsTests(unittest.TestCase):
    def test_old_cpu_on_monterey_needs_patch(self):
        ru = [r for r, _ in warnings_for(_profile(2), "Monterey")]
        self.assertTrue(any("CryptexFixup" in r for r in ru))

    def test_turing_needs_no_web_driver(self):
        p = _profile()
        p.dgpu = GPUInfo(name="NVIDIA GeForce RTX 2060", vendor="nvidia",
                         device_id="1F08")
        ru = [r for r, _ in warnings_for(p, "Sonoma")]
        self.assertTrue(any("Web Driver" in r for r in ru))

    def test_audio_without_layout(self):
        p = _profile()
        p.audio = AudioInfo(codec="ALC892", layout_id=0)
        ru = [r for r, _ in warnings_for(p, "Ventura")]
        self.assertTrue(any("alcid" in r for r in ru))

    def test_clean_profile_has_no_extra_warnings(self):
        p = _profile(9)
        p.dgpu = GPUInfo(name="RX 580", vendor="amd", device_id="67DF")
        self.assertEqual(warnings_for(p, "Sonoma"), [])



class HwdbCompatTests(unittest.TestCase):
    """Случаи из hackmate-hwdb: APU, Zen 5, RDNA, нет GPU, Wi-Fi."""

    def test_meteor_lake_is_experimental(self):
        p = _profile(12)
        p.cpu.name = "Intel(R) Core(TM) Ultra 7 155H"
        p.cpu.codename = "Meteor Lake"
        p.igpu = GPUInfo(name="Intel Arc Graphics", vendor="intel", is_integrated=True)
        ru = [r for r, _ in warnings_for(p, "Sequoia")]
        self.assertTrue(any("Meteor" in r for r in ru))

    def test_zen5_has_no_vanilla_patches(self):
        p = _profile(12, "amd")
        p.cpu.name = "AMD Ryzen 7 9800X3D"
        p.cpu.codename = "Zen 5"
        p.dgpu = GPUInfo(name="AMD Radeon RX 9060 XT", vendor="amd")
        ru = [r for r, _ in warnings_for(p, "Tahoe")]
        self.assertTrue(any("Zen 5" in r for r in ru))
        self.assertTrue(any("RDNA3" in r for r in ru))

    def test_rdna2_apu_has_no_acceleration(self):
        p = _profile(12, "amd")
        p.platform = "laptop"
        p.cpu.name = "AMD Ryzen 7 7735HS with Radeon Graphics"
        p.cpu.codename = "Zen 4"
        p.igpu = GPUInfo(name="AMD Radeon 680M", vendor="amd", is_integrated=True)
        ru = [r for r, _ in warnings_for(p, "Tahoe")]
        self.assertTrue(any("NootedRed" in r for r in ru))

    def test_no_gpu_warns_about_no_acceleration(self):
        p = _profile(10)
        p.cpu.name = "Intel(R) Core(TM) i3-10100F"
        ru = [r for r, _ in warnings_for(p, "Tahoe")]
        self.assertTrue(any("Нет GPU" in r for r in ru))

    def test_unsupported_wifi_warns(self):
        p = _profile(8)
        p.igpu = GPUInfo(name="Intel UHD 620", vendor="intel", is_integrated=True)
        p.net.wifi_chipset = "realtek"
        p.net.wifi_name = "Realtek RTL8822CE"
        ru = [r for r, _ in warnings_for(p, "Sequoia")]
        self.assertTrue(any("Wi-Fi" in r for r in ru))


if __name__ == "__main__":
    unittest.main()

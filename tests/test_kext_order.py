"""Тесты v2: порядок загрузки по load_after, подтягивание зависимостей и MinKernel/MaxKernel."""

from __future__ import annotations

import plistlib
import tempfile
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab.builder.efi_layout import EFILayout
from hackiclab.knowledge.kexts import (
    KEXT_DB,
    _load_after_order,
    _resolve_dependencies,
    select_kexts,
)
from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile, NetInfo


class LoadOrderTests(unittest.TestCase):
    def _entry(self, name: str):
        return KEXT_DB[name]

    def test_lilu_first_and_dependents_after(self):
        items = [self._entry("AppleALC"), self._entry("Lilu"),
                 self._entry("VirtualSMC")]
        ordered = _load_after_order(items)
        names = [x.name for x in ordered]
        self.assertEqual(names[0], "Lilu")
        self.assertLess(names.index("Lilu"), names.index("AppleALC"))
        self.assertLess(names.index("Lilu"), names.index("VirtualSMC"))

    def test_order_is_stable_for_unrelated(self):
        items = [self._entry("NVMeFix"), self._entry("AppleALC"),
                 self._entry("WhateverGreen")]
        names = [x.name for x in _load_after_order(items)]
        self.assertEqual(len(names), 3)
        self.assertEqual(set(names), {"NVMeFix", "AppleALC", "WhateverGreen"})

    def test_cycle_does_not_hang(self):
        from hackiclab.knowledge.kexts import KextEntry

        a = KextEntry("A", "x/a", load_after=("B",))
        b = KextEntry("B", "x/b", load_after=("A",))
        names = [x.name for x in _load_after_order([a, b])]
        self.assertEqual(sorted(names), ["A", "B"])

    def test_resolve_adds_missing_dependency(self):
        result = _resolve_dependencies([self._entry("AppleALC")])
        names = [x.name for x in result]
        self.assertIn("Lilu", names)
        self.assertLess(names.index("Lilu"), names.index("AppleALC"))


class KernelAddTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.layout = EFILayout(self.root)
        self.layout.create()

    def _entry(self, bundle: str, min_k: str = "", max_k: str = ""):
        kext = self.layout.oc / "Kexts" / bundle
        (kext / "Contents" / "MacOS").mkdir(parents=True, exist_ok=True)
        (kext / "Contents" / "Info.plist").write_bytes(b"x")
        (kext / "Contents" / "MacOS" / bundle[:-len(".kext")]).write_bytes(b"\x00" * 2048)

    def test_darwin_range_becomes_min_max_kernel(self):
        self._entry("NullArc.kext")
        entries = self.layout._kext_entries(["NullArc.kext"])
        self.assertEqual(entries[0]["MinKernel"], "25.0.0")
        self.assertEqual(entries[0]["MaxKernel"], "")

    def test_entry_without_range_has_empty_kernels(self):
        self._entry("Lilu.kext")
        entries = self.layout._kext_entries(["Lilu.kext"])
        self.assertEqual(entries[0]["MinKernel"], "")
        self.assertEqual(entries[0]["MaxKernel"], "")

    def test_write_plist_keeps_kernel_range(self):
        self._entry("Radeonized.kext")
        cfg = {"Kernel": {"Add": [], "Patch": []}, "UEFI": {"Drivers": []},
               "ACPI": {"Add": []}}
        data = plistlib.dumps(cfg)
        self.layout.write_plist_with_kexts(data, ["Radeonized.kext"])
        out = plistlib.loads((self.layout.oc / "config.plist").read_bytes())
        entry = out["Kernel"]["Add"][0]
        self.assertEqual(entry["BundlePath"], "Radeonized.kext")
        self.assertEqual(entry["MinKernel"], "24.0.0")


class SelectOrderTests(unittest.TestCase):
    def test_select_kexts_starts_with_lilu_and_keeps_order(self):
        profile = HardwareProfile(platform="laptop")
        profile.cpu = CPUInfo(name="Intel Core i5-8250U", vendor="intel", generation=8)
        profile.igpu = GPUInfo(name="UHD 620", vendor="intel", device_id="5916")
        profile.net = NetInfo(wifi_chipset="intel", has_bt=True)
        names = [e.name for e in select_kexts(profile, target_macos="Sonoma")]
        self.assertEqual(names[0], "Lilu")
        if "AppleALC" in names:
            self.assertLess(names.index("Lilu"), names.index("AppleALC"))
        if "WhateverGreen" in names:
            self.assertLess(names.index("Lilu"), names.index("WhateverGreen"))


if __name__ == "__main__":
    unittest.main()

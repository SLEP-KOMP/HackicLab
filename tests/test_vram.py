"""VRAM: реестр важнее 32-битного AdapterRAM."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.scanner.windows_scanner import _effective_vram, _pnp_keys

PNP = r"PCI\VEN_1002&DEV_6FDF&SUBSYS_0B311002&REV_EF\4&1FC990D7&0&0019"


class VramTests(unittest.TestCase):
    def test_pnp_keys_drop_instance_and_subsys(self):
        full, dev = _pnp_keys(PNP)
        self.assertIn("subsys_0b311002", full)
        self.assertEqual(dev, "ven_1002&dev_6fdf")

    def test_registry_beats_adapter_ram_cap(self):
        reg = {"ven_1002&dev_6fdf": 8 * 1024**3}
        self.assertEqual(_effective_vram(4293918720, PNP, reg), 8 * 1024**3)

    def test_smaller_registry_value_does_not_shrink_vram(self):
        reg = {"ven_1002&dev_6fdf": 512 * 1024**2}
        self.assertEqual(_effective_vram(4 * 1024**3, PNP, reg), 4 * 1024**3)

    def test_without_registry_uses_adapter_ram(self):
        self.assertEqual(_effective_vram(2 * 1024**3, PNP, {}), 2 * 1024**3)

    def test_zero_adapter_ram_gets_registry_value(self):
        reg = {"ven_1002&dev_6fdf": 4 * 1024**3}
        self.assertEqual(_effective_vram(0, PNP, reg), 4 * 1024**3)


if __name__ == "__main__":
    unittest.main()

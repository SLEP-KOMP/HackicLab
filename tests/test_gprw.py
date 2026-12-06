"""SSDT-GPRW: сон и пробуждение ноутбука (патч _PRW → XPRW)."""

from __future__ import annotations

import plistlib
import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
from hackiclab.builder.ssdt_factory import render_template
from hackiclab.knowledge.ssdt_logics import required_ssdts
from hackiclab.scanner.models import CPUInfo, HardwareProfile


def _laptop() -> HardwareProfile:
    p = HardwareProfile(platform="laptop")
    p.cpu = CPUInfo(name="Intel Core i5-8250U", vendor="intel", generation=8)
    return p


class GprwTests(unittest.TestCase):
    def test_template_compiles_to_dsl(self):
        dsl = render_template("SSDT-GPRW")
        self.assertIn("Method (GPRW, 2", dsl)
        self.assertIn("0x6D", dsl)
        self.assertNotIn("{{", dsl)

    def test_template_calls_renamed_method(self):
        """GPRW обязан вызывать XPRW — то имя, которое даёт патч _PRW→XPRW."""
        dsl = render_template("SSDT-GPRW")
        self.assertIn("External (XPRW", dsl)
        self.assertIn("Return (XPRW (Arg0, Arg1))", dsl)
        self.assertNotIn("External (XGPR", dsl)

    def test_bundled_aml_matches_config_rename(self):
        """Встроенный .aml и Replace в config.plist должны совпадать по имени.

        Раньше в .aml стоял \\XGPR, а патч делал XPRW: GPRW падал на вызове
        несуществующего метода (AE_NOT_FOUND), сон оставался сломанным.
        """
        from hackiclab.builder.ssdt_factory import SSDTFactory

        aml = SSDTFactory(_laptop())._bundled_aml_path("SSDT-GPRW")
        self.assertIsNotNone(aml)
        data = aml.read_bytes()
        cfg = plistlib.loads(generate_config_plist(_laptop(), BuildOptions()))
        replace = next(p["Replace"] for p in cfg["ACPI"]["Patch"]
                       if p.get("Find") == b"_PRW")
        self.assertIn(replace, data)
        self.assertNotIn(b"XGPR", data)

    def test_laptop_profile_gets_gprw(self):
        names = [s.name for s in required_ssdts(_laptop())]
        self.assertIn("SSDT-GPRW", names)

    def test_acpi_patch_renames_prw(self):
        cfg = plistlib.loads(generate_config_plist(_laptop(), BuildOptions()))
        patches = cfg["ACPI"]["Patch"]
        rename = [p for p in patches if p.get("Find") == b"_PRW"]
        self.assertEqual(len(rename), 1)
        self.assertEqual(rename[0]["Replace"], b"XPRW")
        self.assertEqual(rename[0]["TableSignature"], b"DSDT")
        self.assertTrue(rename[0]["Enabled"])

    def test_desktop_keeps_acpi_patches_empty(self):
        p = HardwareProfile(platform="desktop")
        p.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel", generation=8)
        cfg = plistlib.loads(generate_config_plist(p, BuildOptions()))
        self.assertEqual(cfg["ACPI"]["Patch"], [])


if __name__ == "__main__":
    unittest.main()


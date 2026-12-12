"""Тесты SSDT-USB-Reset: поиск RHUB в DSDT и сборка DSL."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.ssdt_factory import build_usb_reset, rhub_path

# Минимальный фрагмент декомпилированного DSDT: XHCI с корневым хабом.
DSDT = """
DefinitionBlock ("", "DSDT", 2, "ALASKA", "A M I", 0x01072009)
{
    Scope (_SB.PCI0)
    {
        Device (XHC1)
        {
            Name (_ADR, 0x00140000)
            Device (RHUB)
            {
                Name (_ADR, Zero)
                Device (HS01) { Name (_ADR, 0x01) }
            }
        }
    }
}
"""

FLAT = """
DefinitionBlock ("", "DSDT", 2, "TEST", "TEST", 0x00000001)
{
    Device (PCI0) { Device (XHC) { Device (RHUB) { Name (_ADR, Zero) } } }
}
"""


class RhubPathTests(unittest.TestCase):
    def test_full_path_is_built(self):
        self.assertEqual(rhub_path(DSDT), r"\_SB.PCI0.XHC1.RHUB")

    def test_flat_block_is_found(self):
        self.assertEqual(rhub_path(FLAT), r"\PCI0.XHC.RHUB")

    def test_missing_rhub_gives_empty_path(self):
        self.assertEqual(rhub_path("DefinitionBlock (\"\", \"DSDT\", 2, \"X\", \"Y\", 0) { }"), "")


class UsbResetTests(unittest.TestCase):
    def setUp(self):
        self.dsl = build_usb_reset(DSDT)

    def test_external_and_scope_point_to_rhub(self):
        self.assertIn(r"External (\_SB.PCI0.XHC1.RHUB, DeviceObj)", self.dsl)
        self.assertIn(r"Scope (\_SB.PCI0.XHC1.RHUB)", self.dsl)

    def test_sta_returns_zero(self):
        self.assertIn("Method (_STA, 0, NotSerialized)", self.dsl)
        self.assertIn("Return (Zero)", self.dsl)

    def test_table_is_ssdt(self):
        self.assertIn('"SSDT"', self.dsl)
        self.assertIn("UsbReset", self.dsl)

    def test_no_rhub_means_no_table(self):
        self.assertEqual(build_usb_reset("Scope (_SB) { }"), "")


class AwacTests(unittest.TestCase):
    def test_template_switches_clock_to_rtc(self):
        from hackiclab.builder import ssdt_factory

        dsl = ssdt_factory.render_template("SSDT-AWAC")
        self.assertIn("External (STAS, IntObj)", dsl)
        self.assertIn("STAS = One", dsl)
        self.assertNotIn("Name (RTC0", dsl)

    def test_bundled_aml_is_built(self):
        from hackiclab.builder.ssdt_factory import SSDTFactory
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i5-9400", vendor="intel", generation=9)
        path = SSDTFactory(profile)._bundled_aml_path("SSDT-AWAC")
        self.assertIsNotNone(path)
        self.assertEqual(path.read_bytes()[:4], b"SSDT")

    def test_awac_dropped_only_when_dsdt_has_none(self):
        from hackiclab.builder.ssdt_factory import SSDTFactory
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i5-9400", vendor="intel", generation=9)
        self.assertIn("SSDT-AWAC", SSDTFactory(profile)._effective_names())
        self.assertNotIn(
            "SSDT-AWAC",
            SSDTFactory(profile, dsdt_text="Scope (_SB) { }")._effective_names(),
        )


class PipelineTests(unittest.TestCase):
    def _profile(self):
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        p = HardwareProfile(platform="desktop")
        p.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=10)
        return p

    def test_reset_is_in_required_list(self):
        from hackiclab.knowledge.ssdt_logics import required_ssdts

        names = [s.name for s in required_ssdts(self._profile())]
        self.assertIn("SSDT-USB-Reset", names)

    def test_amd_gets_no_plug_table(self):
        from hackiclab.knowledge.ssdt_logics import required_ssdts

        names = [s.name for s in required_ssdts(self._profile())]
        self.assertNotIn("SSDT-PLUG", names)
        self.assertNotIn("SSDT-PLUG-AMD", names)

    def test_intel_gets_plug_table(self):
        from hackiclab.knowledge.ssdt_logics import required_ssdts
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i5-9400", vendor="intel", generation=9)
        names = [s.name for s in required_ssdts(profile)]
        self.assertIn("SSDT-PLUG", names)

    def test_alder_lake_gets_plug_alt(self):
        # На 12-м поколении CPU объявлены как Device — SSDT-PLUG их не находит.
        from hackiclab.knowledge.ssdt_logics import required_ssdts
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i5-12600K", vendor="intel", generation=12)
        names = [s.name for s in required_ssdts(profile)]
        self.assertIn("SSDT-PLUG-ALT", names)
        self.assertNotIn("SSDT-PLUG", names)

    def test_hedt_gets_unc_and_rtc_range(self):
        from hackiclab.knowledge.ssdt_logics import required_ssdts
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        for generation, expect_rtc in ((3, False), (4, True), (6, True)):
            profile = HardwareProfile(platform="workstation")
            profile.cpu = CPUInfo(name="Xeon", vendor="intel", generation=generation)
            names = [s.name for s in required_ssdts(profile)]
            self.assertIn("SSDT-UNC", names, generation)
            self.assertEqual("SSDT-RTC0-RANGE" in names, expect_rtc, generation)

    def test_bundled_aml_wins_over_template(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.ssdt_factory import SSDTFactory

        with tempfile.TemporaryDirectory() as tmp:
            results = SSDTFactory(self._profile()).generate_all(Path(tmp))
            ec = next(r for r in results if r["name"] == "SSDT-EC")
            self.assertEqual(ec["status"], "bundled")
            self.assertTrue(Path(ec["path"]).is_file())
            # Готовый .aml весит больше заглушки из шаблона.
            self.assertGreater(Path(ec["path"]).stat().st_size, 54)

    def test_templates_render_without_double_braces(self):
        from hackiclab.builder import ssdt_factory

        for name in ssdt_factory._TEMPLATES:
            dsl = ssdt_factory.render_template(name)
            if not dsl:
                continue
            self.assertNotIn("{{", dsl, name)
            self.assertNotIn("}}", dsl, name)

    def test_factory_without_dsdt_leaves_table_unbuilt(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.ssdt_factory import SSDTFactory

        with tempfile.TemporaryDirectory() as tmp:
            results = SSDTFactory(self._profile()).generate_all(Path(tmp))
        reset = next(r for r in results if r["name"] == "SSDT-USB-Reset")
        self.assertEqual(reset["path"], "")

    def test_factory_uses_dsdt_when_given(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder import ssdt_factory

        with tempfile.TemporaryDirectory() as tmp:
            factory = ssdt_factory.SSDTFactory(self._profile(), dsdt_text=DSDT)
            self.assertIn("RHUB", ssdt_factory.build_usb_reset(factory.dsdt_text))
            results = factory.generate_all(Path(tmp))
            names = [r["name"] for r in results]
            self.assertEqual(len(results), 4)
            # AMD берёт CPUR вместо Intel-ного PLUG.
            self.assertIn("SSDT-CPUR", names)
            self.assertNotIn("SSDT-PLUG-ALT", names)


if __name__ == "__main__":
    unittest.main()

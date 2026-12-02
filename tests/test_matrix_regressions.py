"""Регрессии по итогам матрицы сборок: ACPI-имена, ложная ошибка AMD-ноутбука."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab.analyzer.engine import Analyzer
from hackiclab.builder.efi_layout import EFILayout
from hackiclab.builder.ssdt_factory import SSDTFactory
from hackiclab.scanner.models import CPUInfo, HardwareProfile


def _laptop(vendor: str = "intel", gen: int = 8) -> HardwareProfile:
    p = HardwareProfile(platform="laptop")
    p.cpu = CPUInfo(name="Intel Core i5-8250U", vendor=vendor, generation=gen)
    return p


class AcpiNamingTests(unittest.TestCase):
    def test_bundled_pnlf_keeps_config_name(self):
        """Встроенный SSDT-PNLF с UID-суффиксом должен лечь как SSDT-PNLF.aml.

        Иначе config.plist ссылается на несуществующий файл и macOS остаётся
        без управления яркостью.
        """
        with tempfile.TemporaryDirectory() as tmp:
            written = SSDTFactory(_laptop())._bundled("SSDT-PNLF", Path(tmp))
            self.assertIsNotNone(written)
            self.assertEqual(written.name, "SSDT-PNLF.aml")
            self.assertEqual(written.read_bytes()[:4], b"SSDT")

    def test_layout_points_to_existing_bundled_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            layout = EFILayout(root)
            layout.create()
            acpi = layout.oc / "ACPI"
            written = SSDTFactory(_laptop())._bundled("SSDT-PNLF", acpi)
            entries = layout._acpi_entries([written.name])
            self.assertEqual(entries[0]["Path"], "SSDT-PNLF.aml")
            self.assertTrue((acpi / entries[0]["Path"]).is_file())

    def test_order_groups_uid_variants(self):
        layout = EFILayout(Path("."))
        names = ["SSDT-XOSI.aml", "SSDT-EC-USBX.aml", "SSDT-PLUG.aml"]
        ordered = [e["Path"] for e in layout._acpi_entries(names)]
        self.assertEqual(ordered, ["SSDT-PLUG.aml", "SSDT-EC-USBX.aml",
                                   "SSDT-XOSI.aml"])


class AmdLaptopSeverityTests(unittest.TestCase):
    def test_amd_laptop_is_warning_not_error(self):
        """EFI для мобильного AMD валиден — это ограничение, а не ошибка."""
        with tempfile.TemporaryDirectory() as tmp:
            issues = Analyzer(_laptop("amd", 9), "Sequoia").analyze_folder(Path(tmp))
        hits = [i for i in issues if getattr(i, "code", "") == "amd_laptop"]
        self.assertTrue(hits)
        self.assertEqual(int(hits[0].severity), 1)


if __name__ == "__main__":
    unittest.main()

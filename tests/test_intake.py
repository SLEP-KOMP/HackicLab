"""Тесты приёма чужого конфига/отчёта (`tools/intake.py`).

Проверяем без сети и без реальной сборки: разбор отчёта, сопоставление с
каталогом, разбор config.plist без утечки серийников и CLI-запись отчётов.
"""

from __future__ import annotations

import importlib.util
import json
import plistlib
import tempfile
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab.knowledge.configs import CONFIGS
from hackiclab.scanner.models import (
    AudioInfo,
    CPUInfo,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)
from hackiclab.telemetry import collect

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


intake = _load("intake", ROOT / "tools" / "intake.py")
matrix_lib = _load("matrix_lib", ROOT / "tools" / "matrix_lib.py")


def _sample_profile() -> HardwareProfile:
    p = HardwareProfile(platform="laptop", board_vendor="LENOVO",
                        board_name="20L5S0AB00", chipset="Kaby Lake",
                        host_os="windows")
    p.cpu = CPUInfo(name="Intel(R) Core(TM) i5-8350U CPU @ 1.70GHz",
                    vendor="intel", generation=8, codename="Kaby Lake-R",
                    family="laptop", core_count=4, thread_count=8,
                    brand="Core", model_number="i5-8350U")
    p.igpu = GPUInfo(name="Intel UHD Graphics 620", vendor="intel",
                     device_id="5917", is_integrated=True, vram_mb=1024)
    p.audio = AudioInfo(name="Realtek High Definition Audio", codec="ALC257",
                        layout_id=11)
    p.net = NetInfo(eth_name="Intel I219-V", eth_chipset="i219",
                    wifi_name="Intel Dual Band Wireless-AC 8265",
                    wifi_chipset="intel")
    p.storage = StorageInfo(nvme_present=True, sata_present=False)
    p.has_touchpad = True
    p.touchpad_type = "i2c"
    p.smbios_model = "MacBookPro15,2"
    return p


class ReportIntakeTests(unittest.TestCase):
    def test_report_profile_roundtrip(self):
        source = _sample_profile()
        report = collect(source, feature="scan")
        self.assertEqual(intake.schema.validate(report), [])
        profile = intake.profile_from_report(report)
        self.assertEqual(profile.platform, "laptop")
        self.assertEqual(profile.cpu.vendor, "intel")
        self.assertEqual(profile.cpu.generation, 8)
        self.assertEqual(profile.igpu.device_id, "5917")
        self.assertEqual(profile.audio.codec, "ALC257")
        self.assertEqual(profile.net.eth_chipset, "i219")
        self.assertTrue(profile.has_touchpad)
        self.assertEqual(profile.smbios_model, "MacBookPro15,2")

    def test_known_card_is_found(self):
        cfg = CONFIGS[0]
        profile = matrix_lib.profile_from_config(cfg)
        report = collect(profile, feature="scan")
        restored = intake.profile_from_report(report)
        result = intake.triage(restored)
        self.assertEqual(result["verdict"], "card_found")
        self.assertIn(cfg.key, [row["key"] for row in result["exact"]])
        self.assertIn(cfg.key, [row["key"] for row in result["similar"]])
        self.assertTrue(result["target"])
        self.assertTrue(result["macos_max"])

    def test_unknown_vendor_is_unknown_not_similar(self):
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Kestrel RV64", vendor="riscv", generation=0)
        result = intake.triage(profile)
        self.assertEqual(result["verdict"], "unknown")
        self.assertEqual(result["similar"], [])

    def test_empty_profile_is_insufficient(self):
        result = intake.triage(HardwareProfile())
        self.assertIn(result["verdict"], ("insufficient", "similar"))
        self.assertEqual(result["verdict"], "insufficient")

    def test_requested_target_above_ceiling_is_clamped(self):
        cfg = CONFIGS[0]
        profile = matrix_lib.profile_from_config(cfg)
        result = intake.triage(profile, target="Tahoe")
        self.assertEqual(result["requested_target"], "Tahoe")
        self.assertEqual(result["target"], result["macos_max"])


class ConfigIntakeTests(unittest.TestCase):
    def _write_efi(self, root: Path) -> Path:
        oc = root / "EFI" / "OC"
        oc.mkdir(parents=True)
        plist = {
            "PlatformInfo": {"Generic": {
                "SystemProductName": "iMac19,1",
                "SystemSerialNumber": "C02SECRET123",
                "MLB": "C02SECRETMLB",
            }},
            "Kernel": {"Add": [
                {"BundlePath": "Lilu.kext", "Enabled": True},
                {"BundlePath": "Disabled.kext", "Enabled": False},
            ]},
            "UEFI": {"Drivers": [{"Path": "OpenRuntime.efi"}]},
            "NVRAM": {"Add": {"7C436110-AB2A-4BBB-A880-FE41995C9F82": {
                "boot-args": "-v keepsyms=1"}}},
            "Misc": {"Boot": {"PickerMode": "External"}},
        }
        (oc / "config.plist").write_bytes(plistlib.dumps(plist))
        return root

    def test_detect_kind_and_read_config_without_serials(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._write_efi(Path(tmp))
            self.assertEqual(intake.detect_kind(root), "efi")
            meta = intake.read_config(root)
            self.assertEqual(meta["smbios"], "iMac19,1")
            self.assertEqual(meta["kext_count"], 1)
            self.assertEqual(meta["picker_mode"], "External")
            self.assertEqual(meta["boot_args"], "-v keepsyms=1")
            dumped = json.dumps(meta, ensure_ascii=False)
            self.assertNotIn("SECRET", dumped)
            self.assertNotIn("MLB", dumped)

    def test_audit_folder_returns_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._write_efi(Path(tmp))
            audit = intake.audit_folder(root)
            self.assertIn("counts", audit)
            self.assertGreaterEqual(audit["counts"]["errors"], 0)


class CliTests(unittest.TestCase):
    def test_cli_report_writes_outputs(self):
        report = collect(_sample_profile(), feature="scan")
        report["target"]["macos"] = "Sequoia"
        with tempfile.TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "HackicLab-report-test.json"
            report_path.write_text(json.dumps(report, ensure_ascii=False),
                                   encoding="utf-8")
            out_dir = Path(tmp) / "out"
            code = intake.main([str(report_path), "--out-dir", str(out_dir)])
            self.assertEqual(code, 0)
            data = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(data["input"]["kind"], "report")
            self.assertIsNotNone(data["triage"])
            self.assertTrue((out_dir / "summary.md").is_file())
            summary = (out_dir / "summary.md").read_text(encoding="utf-8")
            self.assertIn("Вердикт", summary)

    def test_cli_build_requires_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = ConfigIntakeTests()._write_efi(Path(tmp))
            out_dir = Path(tmp) / "out"
            code = intake.main([str(root), "--build", "--out-dir", str(out_dir)])
            self.assertEqual(code, 2)

    def test_cli_missing_path_returns_2(self):
        self.assertEqual(intake.main(["no-such-file.json"]), 2)


if __name__ == "__main__":
    unittest.main()

"""Блок-тест совместимости по реальным конфигурациям из hackmate-hwdb.

Фикстура ``tests/fixtures/hwdb_configs.json`` — 45 уникальных конфигураций
из 64 логов базы. Для каждой строим профиль и генерируем config.plist,
проверяя, что иметь такое железо — но не отвалиться и не дать очевидно
неверный квирк/платформу.
"""

from __future__ import annotations

import json
import plistlib
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
from hackiclab.knowledge.kexts import select_kexts, smbios_model_for
from hackiclab.knowledge.oc_platforms import max_macos_for
from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile, NetInfo

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "hwdb_configs.json"


def _profile(entry: dict) -> HardwareProfile:
    p = HardwareProfile(platform=entry["platform"])
    p.cpu = CPUInfo(name=entry["cpu"], vendor=entry["vendor"],
                    generation=entry["generation"], codename=entry["codename"])

    def gpu(g) -> GPUInfo | None:
        if not g:
            return None
        return GPUInfo(name=g["name"], vendor=g["vendor"])
    p.igpu = gpu(entry.get("igpu"))
    p.dgpu = gpu(entry.get("dgpu"))
    p.net = NetInfo(eth_chipset=entry.get("eth", ""),
                    wifi_chipset=entry.get("wifi", ""))
    return p


def _configs() -> list[dict]:
    if not FIXTURE.exists():
        raise unittest.SkipTest("фикстура hwdb_configs.json не найдена")
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class HwdbConfigsTest(unittest.TestCase):
    """45 реальных конфигураций базы: сборка config.plist должна проходить."""

    def test_all_configs_generate_config(self):
        configs = _configs()
        self.assertEqual(len(configs), 45)
        for entry in configs:
            with self.subTest(cpu=entry["cpu"]):
                p = _profile(entry)
                target = max_macos_for(p)
                cfg = plistlib.loads(generate_config_plist(
                    p, BuildOptions(target_macos=target)))
                for section in ("ACPI", "Booter", "Kernel", "Misc", "NVRAM",
                                "PlatformInfo", "UEFI"):
                    self.assertIn(section, cfg)
                model = cfg["PlatformInfo"]["Generic"]["SystemProductName"]
                self.assertTrue(model, f"пустой SMBIOS для {entry['cpu']}")
                self.assertEqual(smbios_model_for(p, target), model)

    def test_kernel_add_is_list_and_quirks(self):
        for entry in _configs():
            with self.subTest(cpu=entry["cpu"]):
                p = _profile(entry)
                cfg = plistlib.loads(generate_config_plist(p, BuildOptions()))
                kernel = cfg["Kernel"]
                self.assertIsInstance(kernel["Add"], list)
                gen = entry["generation"]
                if entry["vendor"] == "intel" and gen >= 12:
                    self.assertTrue(
                        kernel["Quirks"]["ProvideCurrentCpuInfo"],
                        f"Alder Lake+ без ProvideCurrentCpuInfo: {entry['cpu']}")

    def test_kext_selection_never_crashes(self):
        for entry in _configs():
            with self.subTest(cpu=entry["cpu"]):
                p = _profile(entry)
                target = max_macos_for(p)
                names = [k.name for k in select_kexts(p, target_macos=target)]
                self.assertIsInstance(names, list)
                # у гибрида 12+ всегда уходим от пустого набора
                self.assertIn("Lilu", names)


if __name__ == "__main__":
    unittest.main()

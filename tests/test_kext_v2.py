"""Тесты KEXT_DB v2: компоненты, конфликты, Darwin-диапазоны."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge.kexts import (
    KEXT_DB,
    darwin_for_macos,
    darwin_in_range,
    efi_component_names,
    find_kext_conflicts,
)


class KextV2Tests(unittest.TestCase):
    def test_fields_present(self):
        entry = KEXT_DB["Lilu"]
        for field in ("source_type", "selection_mode", "install_target",
                      "stability", "dependencies", "conflicts", "load_after",
                      "components", "verification_status"):
            self.assertTrue(hasattr(entry, field), field)
        self.assertEqual(entry.source_type, "github_release")
        self.assertEqual(entry.install_target, "efi")
        self.assertIn("Lilu", KEXT_DB["AppleALC"].dependencies)
        self.assertIn("Lilu", KEXT_DB["AppleALC"].load_after)

    def test_generated_kext_source(self):
        entry = KEXT_DB["CPUFriendDataProvider"]
        self.assertEqual(entry.source_type, "generated")
        self.assertTrue(entry.internal)

    def test_radeonized_component_targets(self):
        entry = KEXT_DB["Radeonized"]
        targets = {c.name: c.install_target for c in entry.components}
        self.assertEqual(targets, {
            "RembrandtGPU.kext": "efi",
            "RBAMDFramebuffer.kext": "library_extensions",
        })
        self.assertEqual(efi_component_names(entry), ["RembrandtGPU.kext"])
        self.assertEqual(entry.verified_version, "0.1.1")

    def test_nullarc_and_virtualsmc_components(self):
        self.assertEqual(efi_component_names(KEXT_DB["NullArc"]),
                         ["PhxBringup.kext"])
        self.assertEqual(KEXT_DB["NullArc"].verified_version, "0.4.0-alpha")
        self.assertEqual(efi_component_names(KEXT_DB["VirtualSMC"]),
                         ["VirtualSMC.kext"])
        names = {c.name for c in KEXT_DB["VirtualSMC"].components}
        self.assertIn("SMCBatteryManager.kext", names)

    def test_conflicts_detected(self):
        cases = [
            ("NootRX", "WhateverGreen"),
            ("FakeSMC", "VirtualSMC"),
            ("AppleALC", "VoodooHDA"),
            ("AirportItlwm", "itlwm"),
            ("SimpleBCM", "IOSkywalkFamily"),
            ("USBInjectAll", "USBToolBox"),
            ("CpuTscSync", "AmdTscSync"),
        ]
        for a, b in cases:
            with self.subTest(pair=(a, b)):
                self.assertIn(tuple(sorted((a, b))),
                              find_kext_conflicts([a, b]))

    def test_compatible_set_has_no_conflicts(self):
        self.assertEqual(
            find_kext_conflicts(["Lilu", "VirtualSMC", "WhateverGreen",
                                 "AppleALC", "RestrictEvents"]),
            [],
        )

    def test_darwin_ranges(self):
        self.assertEqual(darwin_for_macos("Tahoe"), "25.0.0")
        self.assertEqual(darwin_for_macos("Sonoma"), "23.0.0")
        self.assertTrue(darwin_in_range(KEXT_DB["SimpleBCM"], "Sonoma"))
        self.assertFalse(darwin_in_range(KEXT_DB["SimpleBCM"], "Ventura"))
        self.assertTrue(darwin_in_range(KEXT_DB["Radeonized"], "Sequoia"))
        self.assertEqual(KEXT_DB["NullArc"].darwin_min, "25.0.0")
        self.assertEqual(KEXT_DB["NullArc"].darwin_max, "")

    def test_license_model_fields(self):
        allowed = ("allowed_with_notices", "source_required", "verbatim_only",
                   "manual_only", "blocked", "unknown")
        rad = KEXT_DB["Radeonized"]
        self.assertEqual(rad.license_id, "MIT")
        self.assertEqual(rad.redistribution_policy, "allowed_with_notices")
        self.assertEqual(rad.third_party_licenses, ("AMD-amdgpu-microcode",))
        self.assertEqual(rad.license_files, ("Radeonized-LICENSE.txt",))
        # Смешанный пакет: лицензия хранится и на уровне компонента.
        comp = KEXT_DB["NullArc"].components[0]
        self.assertEqual(comp.name, "PhxBringup.kext")
        self.assertEqual(comp.license_id, "MIT-or-GPL-2.0-only")
        self.assertEqual(comp.redistribution_policy, "allowed_with_notices")
        self.assertEqual(KEXT_DB["NootRX"].redistribution_policy, "verbatim_only")
        self.assertEqual(KEXT_DB["NootRX"].license_id,
                         "ChefKiss-Open-Knowledge-License")
        self.assertEqual(KEXT_DB["FakePCIID"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["AppleIntelE1000e"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["RealtekRTL8100"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["VoodooTSCSync"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["ACPIBatteryManager"].redistribution_policy,
                         "allowed_with_notices")
        self.assertEqual(KEXT_DB["SATA-unsupported"].redistribution_policy,
                         "allowed_with_notices")
        self.assertEqual(KEXT_DB["Sinetek-rtsx"].redistribution_policy,
                         "allowed_with_notices")
        self.assertEqual(KEXT_DB["SATA-unsupported"].bundle_name,
                         "AMD-SATA-unsupported")
        self.assertEqual(KEXT_DB["IntelMausiEthernet"].license_spdx, "GPL-2.0")
        self.assertEqual(KEXT_DB["IntelMausiEthernet"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["VoodooI2C"].license_spdx, "GPL-3.0")
        self.assertEqual(KEXT_DB["VoodooI2C"].redistribution_policy,
                         "source_required")
        self.assertEqual(KEXT_DB["VoodooPS2Controller"].license_spdx, "APSL-2.0")
        self.assertEqual(KEXT_DB["VoodooPS2Controller"].redistribution_policy,
                         "allowed_with_notices")
        self.assertIn("Intel-iwlwifi-firmware",
                      KEXT_DB["itlwm"].third_party_licenses)
        self.assertIn("Intel-iwlwifi-firmware",
                      KEXT_DB["AirportItlwm"].third_party_licenses)
        self.assertEqual(KEXT_DB["USBToolBox"].redistribution_policy, "unknown")
        for name, entry in KEXT_DB.items():
            with self.subTest(name=name):
                self.assertIn(entry.redistribution_policy, allowed)


if __name__ == "__main__":
    unittest.main()

"""Смоук-тесты контура матричной проверки: кейсы строятся без сети."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


matrix = _load("matrix_check", ROOT / "tools" / "matrix_check.py")


class MatrixSuiteTests(unittest.TestCase):
    def test_catalog_quick_is_small_and_covers_categories(self):
        cases = matrix.make_catalog_cases(quick=True)
        self.assertGreaterEqual(len(cases), 5)
        kinds = {case["kind"] for case in cases}
        self.assertEqual(kinds, {"catalog"})
        names = [case["name"] for case in cases]
        self.assertEqual(len(names), len(set(names)))

    def test_catalog_quick_includes_newest_card_per_group(self):
        from hackiclab.knowledge.configs import CONFIGS

        entries = [cfg for cfg in CONFIGS if cfg.macos_max]
        last_by_group = {}
        for cfg in entries:
            last_by_group[(cfg.category, cfg.vendor)] = cfg.key
        names = {case["name"] for case in matrix.make_catalog_cases(quick=True)}
        for key in last_by_group.values():
            self.assertIn(f"catalog_{key}_auto", names)

    def test_full_catalog_has_auto_and_manual(self):
        cases = matrix.make_catalog_cases(quick=False)
        names = [case["name"] for case in cases]
        self.assertTrue(any(name.endswith("_auto") for name in names))
        self.assertTrue(any(name.endswith("_manual") for name in names))
        # База выросла до ~800 записей: полный прогон должен видеть всё.
        self.assertGreater(len(cases), 1000)

    def test_manual_cases_cover_cpu_gpu_wifi_eth_touchpad(self):
        cases = matrix.make_manual_cases(quick=True)
        kinds = {case["kind"] for case in cases}
        for kind in ("manual_cpu", "manual_gpu", "manual_wifi",
                     "manual_eth", "manual_touchpad"):
            self.assertIn(kind, kinds)
        for case in cases:
            self.assertTrue(case.get("target"), case["name"])

    def test_mixes_are_deterministic(self):
        first = [c["name"] for c in matrix.make_mix_cases(quick=True)]
        second = [c["name"] for c in matrix.make_mix_cases(quick=True)]
        self.assertEqual(first, second)
        self.assertTrue(any(n.startswith("mix_gpu_") for n in first))
        self.assertTrue(any(n.startswith("mix_wifi_") for n in first))
        self.assertTrue(any(n.startswith("mix_jumble_") for n in first))

    def test_manual_quick_is_stratified_by_family(self):
        from hackiclab.knowledge.manual_hw import (
            CPU_OPTIONS,
            GPU_OPTIONS,
            WIFI_MODELS,
            wifi_group_of,
        )

        cases = matrix.make_manual_cases(quick=True)
        cpu_names = {c["name"] for c in cases if c["kind"] == "manual_cpu"}
        # В срез входят первая и последняя запись каждого семейства CPU.
        for option in CPU_OPTIONS:
            group = [o for o in CPU_OPTIONS if o.group == option.group]
            for edge in (group[0], group[-1]):
                self.assertIn(f"manual_cpu_{edge.key}", cpu_names)
        wifi_names = {c["name"] for c in cases if c["kind"] == "manual_wifi"}
        for group in {wifi_group_of(o) for o in WIFI_MODELS}:
            members = [o for o in WIFI_MODELS if wifi_group_of(o) == group]
            for edge in (members[0], members[-1]):
                self.assertIn(f"manual_wifi_{edge.key or 'none'}", wifi_names)
        eth_names = {c["name"] for c in cases if c["kind"] == "manual_eth"}
        self.assertIn("manual_eth_rtl8111", eth_names)
        self.assertIn("manual_eth_rtl8100", eth_names)
        self.assertIn("manual_eth_i219", eth_names)
        self.assertIn("manual_eth_intel-10g", eth_names)
        gpu_names = {c["name"] for c in cases if c["kind"] == "manual_gpu"}
        visible = [o for o in GPU_OPTIONS if o.key and not o.hidden]
        for vendor in {o.vendor for o in visible}:
            members = [o for o in visible if o.vendor == vendor]
            self.assertTrue(any(f"manual_gpu_{o.key}" in gpu_names for o in members))
        self.assertEqual(len(cases), len({c["name"] for c in cases}))

    def test_extras_cover_menu_audio_themes_and_recovery(self):
        cases = {case["name"]: case for case in matrix.make_extra_cases()}
        for name in ("extra_text_picker", "extra_theme_goldengate",
                     "extra_audio_dxe", "extra_no_audio_dxe",
                     "extra_theme_all_variants", "extra_menu_font",
                     "extra_boot_args", "extra_disable_dgpu",
                     "extra_no_usb_toolbox", "extra_admin_netboot_http",
                     "extra_admin_netboot_pxe"):
            self.assertIn(name, cases)

    def test_summary_counts_and_failures(self):
        rows = [
            {"name": "a", "kind": "catalog", "ok": True},
            {"name": "b", "kind": "catalog", "ok": False,
             "hard_failures": ["menu", "audio"]},
        ]
        summary = matrix._summary(rows, "all", 12.5)
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["ok"], 1)
        self.assertEqual(summary["failed"], 1)
        self.assertEqual(summary["hard_failures"], {"menu": 1, "audio": 1})
        self.assertEqual(summary["by_kind"]["catalog"],
                         {"total": 2, "ok": 1, "failed": 1})


if __name__ == "__main__":
    unittest.main()

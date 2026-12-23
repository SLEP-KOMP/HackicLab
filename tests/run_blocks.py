"""Запуск тестов блоками: каждый модуль в отдельном процессе.

Полный прогон долгий, а падение одного модуля не должно скрывать остальные.
По умолчанию запускается быстрый smoke-блок; для релиза — ``--block all``.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"

BLOCKS: dict[str, list[str]] = {
    "smoke": [
        "test_version_info.py",
        "test_configs.py",
        "test_support.py",
        "test_manual_hw.py",
        "test_ocboot_hw.py",
        "test_config_gen.py",
        "test_ssdt_reset.py",
        "test_ocvalidate.py",
        "test_validate_ui.py",
        "test_telemetry.py",
    ],
    "knowledge": [
        "test_audio_suggest.py",
        "test_configs.py",
        "test_support.py",
        "test_hwdb_configs.py",
        "test_compat.py",
        "test_chipsets.py",
        "test_pci_db.py",
        "test_oc_quirks.py",
        "test_mac_range.py",
        "test_manual_hw.py",
        "test_tahoe.py",
        "test_vram.py",
        "test_smbios.py",
        "test_mac_models.py",
        "test_smbios_support.py",
        "test_storage_support.py",
        "test_wifi_bt.py",
        "test_wifi_pick.py",
        "test_wifi_profiles.py",
        "test_thunderbolt.py",
        "test_motherboards.py",
        "test_audio_layouts.py",
        "test_audio_pci.py",
        "test_board_spoof.py",
        "test_classify.py",
        "test_pci_paths.py",
        "test_pci_paths_mac.py",
        "test_ocboot_hw.py",
    ],
    "builder": [
        "test_amd_patches.py",
        "test_amd_tahoe.py",
        "test_analyzer.py",
        "test_boot_args.py",
        "test_build_report.py",
        "test_canopy.py",
        "test_config_gen.py",
        "test_efi_health.py",
        "test_fetcher_tags.py",
        "test_gprw.py",
        "test_integrity.py",
        "test_integrity_kext_updates.py",
        "test_installers.py",
        "test_irq_conflicts.py",
        "test_kext_assets.py",
        "test_kext_manual.py",
        "test_kext_offline.py",
        "test_kext_order.py",
        "test_kext_v2.py",
        "test_kexts.py",
        "test_matrix_regressions.py",
        "test_netboot.py",
        "test_oclp.py",
        "test_ocvalidate.py",
        "test_options_panel.py",
        "test_patch_check.py",
        "test_patches.py",
        "test_ssdt_reset.py",
    ],
    "ui": [
        "test_components.py",
        "test_bg_adapt.py",
        "test_donate_page.py",
        "test_drivers_picker.py",
        "test_i18n.py",
        "test_installers_ui.py",
        "test_nav_theme.py",
        "test_responsive.py",
        "test_themes.py",
        "test_ui_ports_storage.py",
        "test_validate_ui.py",
        "test_wizard.py",
    ],
    "usb": [
        "test_usb_picker.py",
        "test_usb_ports.py",
        "test_usb_writer.py",
        "test_usbdump.py",
    ],
    "platform": [
        "test_admin.py",
        "test_elevate.py",
        "test_proc.py",
        "test_recovery.py",
        "test_registry.py",
        "test_scanner.py",
        "test_vm_boot.py",
    ],
    "misc": [
        "test_community.py",
        "test_license.py",
        "test_release_packaging.py",
        "test_tg_pull.py",
        "test_updater.py",
    ],
    "matrix": [
        "test_matrix_suite.py",
        "test_intake.py",
    ],
}


def discovered() -> list[str]:
    return sorted(p.name for p in TESTS.glob("test_*.py"))


def block_files(name: str) -> list[str]:
    if name == "all":
        return discovered()
    return list(BLOCKS[name])


def validate_blocks() -> None:
    known = set(discovered())
    assigned = {name for names in BLOCKS.values() for name in names}
    missing = sorted(known - assigned)
    extra = sorted(assigned - known)
    if missing:
        raise SystemExit("не распределены по блокам: " + ", ".join(missing))
    if extra:
        raise SystemExit("в блоках указаны отсутствующие файлы: " + ", ".join(extra))


def run_module(name: str) -> int:
    print(f"\n=== {name} ===", flush=True)
    started = time.perf_counter()
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover",
         "-s", "tests", "-t", "tests", "-p", name],
        cwd=ROOT,
    )
    elapsed = time.perf_counter() - started
    print(f"=== {name}: {'OK' if result.returncode == 0 else 'FAILED'} "
          f"({elapsed:.1f} с) ===", flush=True)
    return result.returncode


def main() -> int:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--block", default="smoke",
                        choices=[*BLOCKS, "all"], help="какой блок запускать")
    parser.add_argument("--list", action="store_true", help="показать блоки")
    parser.add_argument("--fail-fast", action="store_true",
                        help="остановиться на первом упавшем модуле")
    args = parser.parse_args()

    validate_blocks()
    if args.list:
        for name in [*BLOCKS, "all"]:
            print(f"{name:10} {len(block_files(name)):2} модулей")
        return 0

    modules = block_files(args.block)
    print(f"Блок {args.block}: {len(modules)} модулей", flush=True)
    failed: list[str] = []
    started = time.perf_counter()
    for name in modules:
        code = run_module(name)
        if code != 0:
            failed.append(name)
            if args.fail_fast:
                break
    elapsed = time.perf_counter() - started
    print(f"\nИтог: {len(modules) - len(failed)} OK, {len(failed)} FAILED, "
          f"{elapsed:.1f} с", flush=True)
    if failed:
        print("Упали: " + ", ".join(failed), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


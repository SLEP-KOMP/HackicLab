"""Приём чужого config.plist или диагностического отчёта HackicLab.

Разбирает вход, находит ближайшие карточки каталога, проверяет поддержку
целевой macOS, а по флагу ``--build`` собирает и валидирует EFI для профиля,
даже если такого железа нет в базе и матрице.

Запуск::

    python tools/intake.py HackicLab-report-2026-12-23.json
    python tools/intake.py path/to/EFI                 # config.plist + аудит EFI
    python tools/intake.py config.plist --report report.json
    python tools/intake.py report.json --macos Sequoia --build

Результат — ``<out-dir>/report.json`` и ``<out-dir>/summary.md``
(по умолчанию ``build/intake``). Код возврата: 0 — разбор выполнен,
1 — сборка/проверка не прошла, 2 — ошибка входа.
"""

from __future__ import annotations

import argparse
import json
import plistlib
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
for _path in (ROOT, TOOLS):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import matrix_lib as M  # noqa: E402

from hackiclab.analyzer.efi_health import audit as audit_efi  # noqa: E402
from hackiclab.knowledge.configs import CONFIGS, similar_configs  # noqa: E402
from hackiclab.knowledge.manual_hw import check_macos  # noqa: E402
from hackiclab.knowledge.oc_platforms import max_macos_for  # noqa: E402
from hackiclab.scanner.models import (  # noqa: E402
    AudioInfo,
    CPUInfo,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)
from hackiclab.telemetry import schema  # noqa: E402

_BOOT_ARGS_GUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"

_VERDICTS = {
    "card_found": "есть в базе (точное совпадение с карточкой)",
    "similar": "точного совпадения нет, есть похожие карточки",
    "unknown": "железа нет в базе",
    "insufficient": "недостаточно данных о железе",
}


def _int(value: Any) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _gpu(data: Any, integrated: bool) -> GPUInfo | None:
    if not isinstance(data, dict):
        return None
    if not any(str(data.get(key) or "") for key in ("name", "vendor", "device_id")):
        return None
    return GPUInfo(
        name=str(data.get("name") or ""),
        vendor=str(data.get("vendor") or ""),
        device_id=str(data.get("device_id") or ""),
        is_integrated=integrated,
        vram_mb=_int(data.get("vram_mb")),
    )


def profile_from_report(report: dict) -> HardwareProfile:
    """Восстанавливает профиль железа из обезличенного отчёта HackicLab."""
    hw = report.get("hardware") or {}
    target = report.get("target") or {}
    p = HardwareProfile(
        host_os=str((report.get("app") or {}).get("host_os") or "windows"),
        platform=str(hw.get("platform") or "desktop"),
        board_vendor=str(hw.get("board_vendor") or ""),
        board_name=str(hw.get("board_name") or ""),
        chipset=str(hw.get("chipset") or ""),
        smbios_model=str(target.get("smbios") or ""),
        has_touchpad=bool(hw.get("has_touchpad")),
        touchpad_type=str(hw.get("touchpad_type") or "none"),
        has_thunderbolt=bool(hw.get("has_thunderbolt")),
        resizable_bar=bool(hw.get("resizable_bar")),
        virtual_machine=str(hw.get("virtual_machine") or ""),
    )
    cpu = hw.get("cpu") or {}
    p.cpu = CPUInfo(
        name=str(cpu.get("name") or ""),
        vendor=str(cpu.get("vendor") or ""),
        generation=_int(cpu.get("generation")),
        codename=str(cpu.get("codename") or ""),
        family=str(cpu.get("family") or ""),
        core_count=_int(cpu.get("core_count")),
        thread_count=_int(cpu.get("thread_count")),
        brand=str(cpu.get("brand") or ""),
        model_number=str(cpu.get("model_number") or ""),
    )
    p.igpu = _gpu(hw.get("igpu"), True)
    p.dgpu = _gpu(hw.get("dgpu"), False)
    audio = hw.get("audio") or {}
    p.audio = AudioInfo(
        name=str(audio.get("name") or ""),
        codec=str(audio.get("codec") or ""),
        layout_id=_int(audio.get("layout_id")),
    )
    net = hw.get("net") or {}
    p.net = NetInfo(
        eth_name=str(net.get("eth_name") or ""),
        eth_chipset=str(net.get("eth_chipset") or ""),
        wifi_name=str(net.get("wifi_name") or ""),
        wifi_chipset=str(net.get("wifi_chipset") or ""),
        bt_chipset=str(net.get("bt_chipset") or ""),
        has_bt=bool(net.get("has_bt")),
    )
    storage = hw.get("storage") or {}
    p.storage = StorageInfo(
        nvme_present=bool(storage.get("nvme_present")),
        sata_present=bool(storage.get("sata_present")),
    )
    return p


def find_config(path: Path) -> Path | None:
    """Находит config.plist в файле или папке EFI."""
    if path.is_file():
        return path if path.suffix.lower() == ".plist" else None
    for rel in ("EFI/OC/config.plist", "OC/config.plist", "config.plist"):
        candidate = path / rel
        if candidate.is_file():
            return candidate
    return None


def detect_kind(path: Path) -> str:
    if path.is_dir():
        return "efi" if find_config(path) is not None else "unknown"
    if path.suffix.lower() == ".json":
        return "report"
    if path.suffix.lower() == ".plist":
        return "config"
    return "unknown"


def read_config(path: Path) -> dict:
    """Краткая выжимка из config.plist без серийников и личных данных."""
    cfg_path = find_config(path)
    if cfg_path is None:
        raise ValueError(f"config.plist не найден: {path}")
    cfg = plistlib.loads(cfg_path.read_bytes())
    generic = (cfg.get("PlatformInfo") or {}).get("Generic") or {}
    kexts: list[dict] = []
    for entry in ((cfg.get("Kernel") or {}).get("Add") or []):
        if isinstance(entry, dict) and entry.get("BundlePath"):
            kexts.append({"name": str(entry.get("BundlePath")),
                          "enabled": bool(entry.get("Enabled", True))})
    drivers: list[str] = []
    for entry in ((cfg.get("UEFI") or {}).get("Drivers") or []):
        drivers.append(str(entry.get("Path") if isinstance(entry, dict) else entry))
    nvram = ((cfg.get("NVRAM") or {}).get("Add") or {}).get(_BOOT_ARGS_GUID) or {}
    boot = (cfg.get("Misc") or {}).get("Boot") or {}
    return {
        "config_path": str(cfg_path),
        "smbios": str(generic.get("SystemProductName") or ""),
        "secure_boot_model": str(generic.get("SecureBootModel") or ""),
        "picker_mode": str(boot.get("PickerMode") or ""),
        "boot_args": str(nvram.get("boot-args") or ""),
        "kexts": kexts,
        "kext_count": len([k for k in kexts if k["enabled"]]),
        "drivers": drivers,
    }


def audit_folder(path: Path) -> dict:
    """Структурный аудит EFI (те же правила, что на вкладке «Валидация»)."""
    issues = audit_efi(path)

    def labels(severity: int) -> list[str]:
        return [f"{issue.code}: {issue.title}" for issue in issues
                if int(issue.severity) == severity]

    errors, warnings, info = labels(2), labels(1), labels(0)
    return {
        "counts": {"errors": len(errors), "warnings": len(warnings), "info": len(info)},
        "errors": errors[:40],
        "warnings": warnings[:40],
        "info": info[:40],
    }


def _dgpu_id(profile: HardwareProfile) -> str:
    gpu = getattr(profile, "dgpu", None)
    return (gpu.device_id or "").lower().replace("0x", "") if gpu else ""


def matches_card(cfg, profile: HardwareProfile) -> bool:
    """Совпадает ли профиль с карточкой каталога по ключевым полям."""
    cpu = getattr(profile, "cpu", None)
    if cpu is None:
        return False
    if (cpu.vendor or "").lower() != (cfg.vendor or "").lower():
        return False
    if int(cpu.generation or 0) != int(cfg.generation or 0):
        return False
    if (profile.platform or "") != (cfg.platform or ""):
        return False
    if _dgpu_id(profile) != (cfg.dgpu or "").lower().replace("0x", ""):
        return False
    igpu = getattr(profile, "igpu", None)
    ig = (igpu.device_id or "").lower().replace("0x", "") if igpu else ""
    card_ig = (cfg.igpu or "").lower().replace("0x", "")
    return not (ig and card_ig and ig != card_ig)


def _card_row(cfg) -> dict:
    return {
        "key": cfg.key,
        "title": cfg.title,
        "category": cfg.category,
        "vendor": cfg.vendor,
        "platform": cfg.platform,
        "macos": cfg.macos,
        "macos_max": cfg.macos_max,
        "cpu": cfg.cpu,
        "gpu": cfg.gpu,
    }


def triage(profile: HardwareProfile, target: str = "", limit: int = 3) -> dict:
    """Сопоставляет профиль с каталогом и проверяет целевую macOS."""
    cpu = getattr(profile, "cpu", None)
    vendor = (cpu.vendor or "").lower() if cpu else ""
    exact = [cfg for cfg in CONFIGS if matches_card(cfg, profile)]
    similar = similar_configs(profile, limit=limit)
    # Чужой вендор (не Intel/AMD) не должен считаться «похожим» только из-за
    # совпадения платформы — это неизвестное железо, а не соседняя карточка.
    if vendor and vendor not in ("intel", "amd"):
        similar = []
    ceiling = max_macos_for(profile)
    want = (target or "").strip()
    requested_supported = None
    if want:
        supported, _ = check_macos(profile, want)
        requested_supported = bool(supported)
    chosen = M.clamp_target(profile, want)
    has_cpu = bool(cpu and (vendor or cpu.generation or cpu.name))
    if exact:
        verdict = "card_found"
    elif has_cpu and similar:
        verdict = "similar"
    elif has_cpu:
        verdict = "unknown"
    else:
        verdict = "insufficient"
    return {
        "verdict": verdict,
        "hardware": profile.to_dict(),
        "requested_target": want,
        "requested_supported": requested_supported,
        "target": chosen,
        "macos_max": ceiling,
        "exact": [_card_row(c) for c in exact[:8]],
        "similar": [_card_row(c) for c in similar],
    }


def build_profile(profile: HardwareProfile, target: str, *, keep: bool = False,
                  out_dir: Path | None = None) -> dict:
    """Собирает и валидирует EFI для произвольного профиля (вне каталога)."""
    if keep and out_dir is not None:
        base = out_dir / "efi"
        base.mkdir(parents=True, exist_ok=True)
    else:
        base = Path(tempfile.mkdtemp(prefix="hackiclab-intake-"))
    case = {"name": "intake", "kind": "intake", "mode": "custom",
            "profile": profile, "target": target}
    try:
        return M.run_case(case, base, keep=keep)
    finally:
        if not keep:
            shutil.rmtree(base, ignore_errors=True)


def _load_report_file(path: Path) -> tuple[dict, list[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("отчёт должен быть JSON-объектом")
    try:
        problems = list(schema.validate(data))
    except Exception as exc:
        problems = [f"схема: {type(exc).__name__}: {exc}"]
    return data, problems


def _write_markdown(result: dict, path: Path) -> None:
    lines = ["# Разбор конфига/отчёта HackicLab", ""]
    info = result.get("input") or {}
    kind = {"report": "диагностический отчёт", "config": "config.plist",
            "efi": "папка EFI"}.get(str(info.get("kind")), str(info.get("kind")))
    lines += [f"- Вход: `{info.get('path')}`", f"- Вид: {kind}"]
    triage_data = result.get("triage")
    if triage_data:
        hw = triage_data.get("hardware") or {}
        cpu = hw.get("cpu") or {}
        lines += [
            f"- Вердикт: **{_VERDICTS.get(triage_data.get('verdict'), triage_data.get('verdict'))}**",
            f"- Железо: {cpu.get('name') or '—'} "
            f"({cpu.get('vendor') or '?'}, поколение {cpu.get('generation')}), "
            f"платформа {hw.get('platform') or '—'}",
            f"- Целевая macOS: **{triage_data.get('target')}** "
            f"(потолок {triage_data.get('macos_max')})",
        ]
        if triage_data.get("requested_target"):
            status = "поддерживается" if triage_data.get("requested_supported") else "не поддерживается"
            lines.append(f"- Запрошенная macOS {triage_data['requested_target']}: {status}")
        if triage_data.get("exact"):
            lines += ["", "## Точные совпадения", ""]
            for row in triage_data["exact"]:
                lines.append(f"- `{row['key']}` — {row['title']} ({row['macos']})")
        if triage_data.get("similar"):
            lines += ["", "## Похожие карточки", ""]
            for row in triage_data["similar"]:
                lines.append(f"- `{row['key']}` — {row['title']} ({row['macos']})")
        if not triage_data.get("exact"):
            lines += ["", "Карточки для этого железа нет: можно передать `--build` "
                          "для проверки сборки или добавить запись в "
                          "`hackiclab/knowledge/configs.py`."]
    config = result.get("config")
    if config:
        lines += ["", "## config.plist", "",
                  f"- SMBIOS: {config.get('smbios') or '—'}",
                  f"- Кекстов включено: {config.get('kext_count')}",
                  f"- PickerMode: {config.get('picker_mode') or '—'}",
                  f"- boot-args: `{config.get('boot_args') or ''}`"]
    audit = result.get("efi_audit")
    if audit:
        counts = audit.get("counts") or {}
        lines += ["", "## Аудит EFI", "",
                  f"- Ошибок: {counts.get('errors', 0)}, "
                  f"предупреждений: {counts.get('warnings', 0)}, "
                  f"информации: {counts.get('info', 0)}"]
        for item in (audit.get("errors") or [])[:20]:
            lines.append(f"- ОШИБКА: {item}")
        for item in (audit.get("warnings") or [])[:10]:
            lines.append(f"- предупреждение: {item}")
    build = result.get("build")
    if build:
        lines += ["", "## Сборка и проверка", "",
                  f"- Итог: **{'OK' if build.get('ok') else 'FAIL'}**",
                  f"- Цель: {build.get('target')}"]
        if build.get("hard_failures"):
            lines.append("- Провалы: " + ", ".join(build["hard_failures"]))
        for key in ("build_errors", "kexts_missing", "gui_problems",
                    "menu_problems", "audio_problems", "recovery_problems",
                    "config_problems", "usbmap_problems", "ocvalidate_errors",
                    "audit_errors", "analyzer_errors"):
            values = build.get(key) or []
            if values:
                lines.append(f"- {key}: " + "; ".join(str(v) for v in values[:8]))
    if result.get("report_problems"):
        lines += ["", "## Замечания к схеме отчёта", ""]
        for item in result["report_problems"][:20]:
            lines.append(f"- {item}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _print_summary(result: dict) -> None:
    info = result.get("input") or {}
    print(f"Вход: {info.get('path')} ({info.get('kind')})", flush=True)
    triage_data = result.get("triage")
    if triage_data:
        hw = triage_data.get("hardware") or {}
        cpu = hw.get("cpu") or {}
        print(f"Железо: {cpu.get('name') or '—'} ({cpu.get('vendor') or '?'}, "
              f"поколение {cpu.get('generation')}), платформа {hw.get('platform')}", flush=True)
        print("Вердикт: " + _VERDICTS.get(triage_data.get("verdict"), str(triage_data.get("verdict"))),
              flush=True)
        for row in triage_data.get("exact", [])[:5]:
            print(f"  точно: {row['key']} — {row['title']}", flush=True)
        for row in triage_data.get("similar", [])[:3]:
            print(f"  похоже: {row['key']} — {row['title']}", flush=True)
        print(f"Целевая macOS: {triage_data.get('target')} "
              f"(потолок {triage_data.get('macos_max')})", flush=True)
    config = result.get("config")
    if config:
        print(f"config.plist: SMBIOS {config.get('smbios') or '—'}, "
              f"кекстов {config.get('kext_count')}, "
              f"PickerMode {config.get('picker_mode') or '—'}", flush=True)
    audit = result.get("efi_audit")
    if audit:
        counts = audit.get("counts") or {}
        print(f"Аудит EFI: ошибок {counts.get('errors', 0)}, "
              f"предупреждений {counts.get('warnings', 0)}", flush=True)
    build = result.get("build")
    if build:
        print(f"Сборка/проверка: {'OK' if build.get('ok') else 'FAIL'} "
              f"(провалы: {', '.join(build.get('hard_failures', [])) or 'нет'})", flush=True)
    if result.get("report_problems"):
        print("Замечания к схеме отчёта: " + "; ".join(result["report_problems"][:5]),
              flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", help="отчёт HackicLab (*.json), config.plist или папка EFI")
    parser.add_argument("--report", default="",
                        help="отчёт HackicLab с железом (для config.plist/EFI)")
    parser.add_argument("--macos", default="", help="целевая macOS")
    parser.add_argument("--build", action="store_true",
                        help="собрать и проверить EFI для профиля из отчёта")
    parser.add_argument("--keep", action="store_true",
                        help="не удалять собранный EFI (лежит в <out-dir>/efi)")
    parser.add_argument("--out-dir", default=str(ROOT / "build" / "intake"))
    parser.add_argument("--json", action="store_true",
                        help="вывести полный JSON в stdout")
    args = parser.parse_args(argv)

    path = Path(args.path)
    if not path.exists():
        print(f"Файл или папка не найдены: {path}", file=sys.stderr)
        return 2
    kind = detect_kind(path)
    if kind == "unknown":
        print("Не понял формат входа: ожидается отчёт HackicLab (*.json), "
              "config.plist или папка EFI.", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir)
    result: dict[str, Any] = {
        "input": {"path": str(path.resolve()), "kind": kind},
        "report_problems": [],
        "config": None,
        "efi_audit": None,
        "triage": None,
        "build": None,
    }
    report: dict | None = None
    target = args.macos

    try:
        if kind == "report":
            report, problems = _load_report_file(path)
            result["report_problems"] = problems
        else:
            result["config"] = read_config(path)
            if kind == "efi":
                result["efi_audit"] = audit_folder(path)
        if args.report:
            extra_path = Path(args.report)
            if not extra_path.exists():
                print(f"Отчёт не найден: {extra_path}", file=sys.stderr)
                return 2
            report, problems = _load_report_file(extra_path)
            result["report_problems"] = problems
    except Exception as exc:
        print(f"Не удалось разобрать {path}: {exc}", file=sys.stderr)
        return 2

    if report is not None:
        profile = profile_from_report(report)
        if not target:
            target = str((report.get("target") or {}).get("macos") or "")
        triage_data = triage(profile, target)
        result["triage"] = triage_data
        if args.build:
            hw = triage_data["hardware"]
            cpu = hw.get("cpu") or {}
            if not (cpu.get("vendor") or cpu.get("name") or cpu.get("generation")):
                print("В отчёте нет данных о процессоре — собирать нечего.",
                      file=sys.stderr)
                return 2
            result["build"] = build_profile(
                profile, triage_data["target"], keep=args.keep, out_dir=out_dir)
    elif args.build:
        print("Для сборки нужен отчёт с железом: передайте отчёт или --report.",
              file=sys.stderr)
        return 2

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    _write_markdown(result, out_dir / "summary.md")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1), flush=True)
    else:
        _print_summary(result)
    print(f"Отчёт: {out_dir / 'report.json'}", flush=True)
    build = result.get("build")
    if build is not None and not build.get("ok"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

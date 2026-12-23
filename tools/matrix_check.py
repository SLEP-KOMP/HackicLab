"""Единый контур проверки HackicLab перед изменениями и релизом.

Скрипт собирает EFI для всей базы (каталог CONFIGS), ручных наборов и миксов,
проверяет каждый результат: ocvalidate, аудит EFI, анализ, манифест,
графическое меню OpenCanopy, звук загрузчика AudioDxe, recovery-версию,
USB-карту, целостность GUI-тем и доступность кнопок.

Запуск::

    python tools/matrix_check.py --quick              # быстрый срез базы
    python tools/matrix_check.py --full               # вся база, миксы и extras
    python tools/matrix_check.py --stage base         # каталог + ручные
    python tools/matrix_check.py --stage mixes
    python tools/matrix_check.py --stage extras
    python tools/matrix_check.py --case <имя>         # один кейс
    python tools/matrix_check.py --full --offline    # без сети (нужен кэш)
    python tools/matrix_check.py --full --workers 4 --out-dir build/matrix-check

Отчёт лежит в ``<out-dir>/report.json``, сводка — в ``<out-dir>/summary.md``.
Код возврата 0 — все кейсы прошли, 1 — есть провалы, 2 — ошибка запуска.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import plistlib
import random
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import matrix_lib as M  # noqa: E402

from hackiclab.knowledge import netboot  # noqa: E402
from hackiclab.knowledge.configs import CONFIGS  # noqa: E402
from hackiclab.knowledge.manual_hw import (  # noqa: E402
    CPU_BY_KEY,
    CPU_OPTIONS,
    ETHERNET_OPTIONS,
    GPU_OPTIONS,
    TOUCHPAD_OPTIONS,
    WIFI_MODEL_BY_KEY,
    WIFI_MODELS,
    ManualSelection,
    build_profile,
    wifi_group_of,
)
from hackiclab.knowledge.oc_platforms import max_macos_for  # noqa: E402

MIX_GPUS = ["6fdf", "73ff", "73bf", "687f", "67df", "731f", "744c", "7480",
            "66af", "73df", "7340", "nvidia", "vega-apu", "rdna2-apu"]
MIX_WIFI = [k for k in WIFI_MODEL_BY_KEY if k]
MIX_CPU = ["intel-8d", "intel-10d", "intel-12d", "intel-8kr", "intel-10cm",
           "amd-zen2d", "amd-zen3d", "amd-zen4d", "amd-zen3m"]


def _selection_for_cpu(option) -> ManualSelection:
    laptop = option.platform == "laptop"
    key = option.key
    if option.vendor == "intel":
        gpu = "73ff" if option.generation >= 11 else ""
        audio = "ALC285" if laptop else "ALC1220"
        eth = "i219"
        wifi = "intel-ax200"
        touch = "ps2" if laptop else "none"
    else:
        if laptop:
            if key in ("amd-zen3pm", "amd-zen4m", "amd-zen5m"):
                gpu = "rdna2-apu" if key == "amd-zen3pm" else "rdna3-apu"
            else:
                gpu = "vega-apu"
            audio = "ALC257"
            eth = "rtl8111"
            wifi = "intel-ax200"
            touch = "ps2"
        else:
            gpu = "67df"
            audio = "ALC1220"
            eth = "intel-10g" if "tr" in key or "pro" in key else "rtl8111"
            wifi = "intel-ax200"
            touch = "none"
    return ManualSelection(cpu=key, laptop=laptop, gpu=gpu, audio_codec=audio,
                           ethernet=eth, wifi=wifi, touchpad=touch)


def _selection_for_gpu(option) -> ManualSelection:
    key = option.key
    if option.vendor == "intel":
        gen_map = {"0166": "intel-3", "0416": "intel-4", "1916": "intel-6d",
                   "5916": "intel-7d", "5917": "intel-8kr", "591b": "intel-7d",
                   "3ea0": "intel-8d", "3e98": "intel-9d",
                   "9bca": "intel-10d", "9bc4": "intel-10d"}
        cpu = gen_map.get(key, "intel-8d")
        laptop = cpu.endswith(("m", "kr"))
        return ManualSelection(cpu=cpu, laptop=laptop, gpu=key,
                               audio_codec="ALC285" if laptop else "ALC1220",
                               ethernet="i219", wifi="intel-ax200",
                               touchpad="ps2" if laptop else "none")
    if option.integrated:
        if key == "vega-apu":
            return ManualSelection(cpu="amd-zen3d", gpu=key, audio_codec="ALC1220",
                                   ethernet="rtl8111", wifi="intel-ax200",
                                   touchpad="none")
        if key == "rdna2-apu":
            return ManualSelection(cpu="amd-zen3m", laptop=True, gpu=key,
                                   audio_codec="ALC257", ethernet="rtl8111",
                                   wifi="intel-ax200", touchpad="ps2")
        if key == "rdna3-apu":
            return ManualSelection(cpu="amd-zen4d", gpu=key, audio_codec="ALC1220",
                                   ethernet="rtl8111", wifi="intel-ax200",
                                   touchpad="none")
    if option.vendor == "nvidia":
        return ManualSelection(cpu="intel-8d", gpu=key, audio_codec="ALC1220",
                               ethernet="i219", wifi="intel-ax200", touchpad="none")
    return ManualSelection(cpu="amd-zen3d", gpu=key, audio_codec="ALC1220",
                           ethernet="rtl8111", wifi="intel-ax200", touchpad="none")


def _evenly(items: list, limit: int) -> list:
    """Детерминированная выборка: первая, последняя и равномерные середины."""
    if limit <= 0 or not items:
        return []
    if len(items) <= limit:
        return list(items)
    if limit == 1:
        return [items[0]]
    step = (len(items) - 1) / (limit - 1)
    out: list = []
    for pos in range(limit):
        item = items[round(pos * step)]
        if item not in out:
            out.append(item)
    return out


def _stratified(options, keyfn, limit: int = 2) -> list:
    """По ``limit`` записей из каждой группы: при 2 — первая и последняя.

    Нужно, чтобы быстрый срез при росте базы видел не только старые записи
    в начале списка, но и свежие/крайние представители каждого семейства.
    """
    groups: dict[str, list] = {}
    for option in options:
        groups.setdefault(str(keyfn(option)), []).append(option)
    out: list = []
    for name in sorted(groups):
        out.extend(_evenly(groups[name], limit))
    return out


def _eth_group(key: str) -> str:
    low = str(key or "").lower()
    if low.startswith("rtl"):
        return "realtek"
    if low.startswith(("i2", "i3", "intel")):
        return "intel"
    return "other"


def make_catalog_cases(quick: bool = False) -> list[dict]:
    cases: list[dict] = []
    entries = [cfg for cfg in CONFIGS if cfg.macos_max]
    if quick:
        # Репрезентативный срез: по две записи (первая и последняя) на
        # категорию/вендора — так в срез попадают и новые карточки в конце
        # списка, а не только самые старые.
        groups: dict[tuple[str, str], list] = {}
        for cfg in entries:
            groups.setdefault((cfg.category, cfg.vendor), []).append(cfg)
        entries = []
        for key in sorted(groups):
            entries.extend(_evenly(groups[key], 2))
    for i, cfg in enumerate(entries):
        prof = M.profile_from_config(cfg, i)
        target = M.clamp_target(prof, cfg.macos_max)
        cases.append({"name": f"catalog_{cfg.key}_auto", "kind": "catalog",
                      "mode": "auto", "profile": prof, "target": target})
        if not quick:
            sel = M.selection_from_profile(prof)
            mprof = build_profile(sel)
            mtarget = M.clamp_target(mprof, target)
            cases.append({"name": f"catalog_{cfg.key}_manual", "kind": "catalog",
                          "mode": "manual", "selection": sel, "target": mtarget})
    return cases


def make_manual_cases(quick: bool = False) -> list[dict]:
    cases: list[dict] = []
    if quick:
        # Стратифицированный срез: первая и последняя запись каждого
        # семейства (Intel/AMD, настольные/ноутбучные, вендоры Wi-Fi и сети).
        cpu_options = _stratified(CPU_OPTIONS, lambda o: o.group, 2)
        gpu_options = [o for o in GPU_OPTIONS if not o.key]
        gpu_options += _stratified(
            [o for o in GPU_OPTIONS if o.key and not o.hidden],
            lambda o: f"{o.vendor}:{int(o.integrated)}", 2)
        wifi_models = _stratified(WIFI_MODELS, wifi_group_of, 2)
        ethernet = _stratified(ETHERNET_OPTIONS, lambda o: _eth_group(o[0]), 2)
        touchpads = TOUCHPAD_OPTIONS
    else:
        cpu_options = CPU_OPTIONS
        gpu_options = GPU_OPTIONS
        wifi_models = WIFI_MODELS
        ethernet = ETHERNET_OPTIONS
        touchpads = TOUCHPAD_OPTIONS
    for opt in cpu_options:
        sel = _selection_for_cpu(opt)
        prof = build_profile(sel)
        target = M.clamp_target(prof, max_macos_for(prof))
        cases.append({"name": f"manual_cpu_{opt.key}", "kind": "manual_cpu",
                      "mode": "manual", "selection": sel, "target": target})
    for opt in gpu_options:
        if not opt.key:
            sel = ManualSelection(cpu="intel-8d", gpu="", audio_codec="ALC1220",
                                  ethernet="i219", wifi="intel-ax200", touchpad="none")
        else:
            sel = _selection_for_gpu(opt)
        prof = build_profile(sel)
        target = M.clamp_target(prof, max_macos_for(prof))
        cases.append({"name": f"manual_gpu_{opt.key or 'auto'}", "kind": "manual_gpu",
                      "mode": "manual", "selection": sel, "target": target})
    for opt in wifi_models:
        key = opt.key or "none"
        sel = ManualSelection(cpu="intel-8d", gpu="3e98", audio_codec="ALC1220",
                              ethernet="i219", wifi=opt.key, touchpad="none")
        prof = build_profile(sel)
        preferred = opt.max_macos or max_macos_for(prof)
        target = M.clamp_target(prof, preferred)
        cases.append({"name": f"manual_wifi_{key}", "kind": "manual_wifi",
                      "mode": "manual", "selection": sel, "target": target})
    for key, _label in ethernet:
        sel = ManualSelection(cpu="intel-8d", gpu="3e98", audio_codec="ALC1220",
                              ethernet=key, wifi="intel-ax200", touchpad="none")
        prof = build_profile(sel)
        target = M.clamp_target(prof, max_macos_for(prof))
        cases.append({"name": f"manual_eth_{key or 'none'}", "kind": "manual_eth",
                      "mode": "manual", "selection": sel, "target": target})
    for key, _label in touchpads:
        sel = ManualSelection(cpu="intel-8kr", laptop=True, gpu="5917",
                              audio_codec="ALC285", ethernet="i219",
                              wifi="intel-ax200", touchpad=key)
        prof = build_profile(sel)
        target = M.clamp_target(prof, max_macos_for(prof))
        cases.append({"name": f"manual_touchpad_{key}", "kind": "manual_touchpad",
                      "mode": "manual", "selection": sel, "target": target})
    return cases


def make_mix_cases(quick: bool = False) -> list[dict]:
    cases: list[dict] = []
    entries = [cfg for cfg in CONFIGS if cfg.macos_max]
    if quick:
        # 1% выборка каталога (но не меньше 8) для быстрой проверки миксов.
        step = max(1, len(entries) // 12)
        entries = entries[::step][:12]
    for i, cfg in enumerate(entries):
        prof = M.profile_from_config(cfg, i)
        base_sel = M.selection_from_profile(prof)

        sel_gpu = ManualSelection(**base_sel.__dict__)
        pool = [g for g in MIX_GPUS if g != sel_gpu.gpu]
        sel_gpu.gpu = pool[i % len(pool)]
        mp = build_profile(sel_gpu)
        target = M.clamp_target(mp, max_macos_for(mp))
        cases.append({"name": f"mix_gpu_{cfg.key}", "kind": "mix_gpu",
                      "mode": "manual", "selection": sel_gpu, "target": target})

        sel_wifi = ManualSelection(**base_sel.__dict__)
        sel_wifi.wifi = MIX_WIFI[i % len(MIX_WIFI)]
        mp = build_profile(sel_wifi)
        pref = WIFI_MODEL_BY_KEY.get(sel_wifi.wifi)
        target = M.clamp_target(
            mp, pref.max_macos if pref and pref.max_macos else max_macos_for(mp))
        cases.append({"name": f"mix_wifi_{cfg.key}", "kind": "mix_wifi",
                      "mode": "manual", "selection": sel_wifi, "target": target})

        if i % 2 == 0:
            rnd = random.Random(i + 20261220)
            cpu_key = MIX_CPU[i % len(MIX_CPU)]
            copt = CPU_BY_KEY[cpu_key]
            laptop = copt.platform == "laptop"
            sel = ManualSelection(
                cpu=cpu_key, laptop=laptop, gpu=rnd.choice(MIX_GPUS),
                audio_codec=rnd.choice(["ALC1220", "ALC285", "ALC897", "ALC257"]),
                ethernet=rnd.choice([k for k, _ in ETHERNET_OPTIONS if k]),
                wifi=rnd.choice(MIX_WIFI),
                touchpad=rnd.choice(["ps2", "i2c", "none"]) if laptop else "none",
                thunderbolt=(i % 10 == 0),
                tb_model="titan-ridge" if i % 10 == 0 else "",
            )
            mp = build_profile(sel)
            target = M.clamp_target(mp, max_macos_for(mp))
            cases.append({"name": f"mix_jumble_{i:03d}_{cfg.key}", "kind": "mix_jumble",
                          "mode": "manual", "selection": sel, "target": target})
    return cases


def make_extra_cases() -> list[dict]:
    """Проверка функциональных опций, не зависящих от конкретного железа."""
    profile = build_profile(ManualSelection(
        cpu="intel-8d", gpu="3e98", audio_codec="ALC1220",
        ethernet="i219", wifi="intel-ax200", touchpad="none"))
    dgpu_profile = build_profile(ManualSelection(
        cpu="intel-8d", gpu="67df", audio_codec="ALC1220",
        ethernet="i219", wifi="intel-ax200", touchpad="none"))
    cases: list[dict] = [
        {"name": "extra_text_picker", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Sequoia", "gui_picker": False},
        {"name": "extra_theme_goldengate", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Sequoia",
         "themes": {"Acidanthera\\GoldenGate"},
         "picker_variant": "Acidanthera\\GoldenGate"},
        {"name": "extra_disable_dgpu", "kind": "extra", "mode": "auto",
         "profile": dgpu_profile, "target": "Ventura", "disable_dgpu": True},
        {"name": "extra_dual_boot_linux", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "dual_boot": "linux"},
        {"name": "extra_dual_boot_windows", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "dual_boot": "windows"},
        {"name": "extra_thunderbolt", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "thunderbolt": True},
        {"name": "extra_smbios_override", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Sequoia", "smbios_model": "MacPro7,1"},
        {"name": "extra_no_usb_toolbox", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "usb_toolbox": False},
        {"name": "extra_audio_dxe", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "audio_dxe": True},
        {"name": "extra_no_audio_dxe", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "audio_dxe": False},
        {"name": "extra_theme_all_variants", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Sequoia",
         "themes": {"Acidanthera\\GoldenGate", "Acidanthera\\Chardonnay",
                    "Acidanthera\\Syrah"},
         "picker_variant": "Acidanthera\\Syrah"},
        {"name": "extra_menu_font", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Sequoia", "menu_font": "Terminus"},
        {"name": "extra_boot_args", "kind": "extra", "mode": "auto",
         "profile": profile, "target": "Ventura", "boot_args": "npci=0x2000"},
    ]
    cfg_http = netboot.NetbootConfig(
        enabled=True, protocol="http", https_only=False,
        uri="https://pxe.lan/recovery.dmg", aux=True)
    cfg_pxe = netboot.NetbootConfig(enabled=True, protocol="pxe", ipv6=True)
    cases.extend([
        {"name": "extra_admin_netboot_http", "kind": "admin", "mode": "auto",
         "profile": profile, "target": "Ventura", "netboot": cfg_http},
        {"name": "extra_admin_netboot_pxe", "kind": "admin", "mode": "auto",
         "profile": profile, "target": "Ventura", "netboot": cfg_pxe},
    ])
    return cases


def _use_local_manual_kexts() -> None:
    """Для офлайн-прогона подключает локальную папку ручных кекстов.

    В рабочей машине она лежит в ``build/matrix/kexts_manual`` (NootRX,
    RealtekRTL8100); в CI/на чистой машине нужно заранее положить её или
    скачать через UI. Каждый процесс матрицы вызывает эту функцию лениво.
    """
    from hackiclab.builder import kext_manual

    local = ROOT / "build" / "matrix" / "kexts_manual"
    if local.is_dir() and any(local.iterdir()) and not os.environ.get("HACKICLAB_MANUAL_DIR"):
        kext_manual.manual_root = lambda: local


def _prewarm(cases: list[dict]) -> None:
    """Прогревает кэш OpenCore/кекстов, чтобы сборки в пуле не качали одно и то же."""
    from hackiclab.builder.downloader import Downloader
    from hackiclab.knowledge.kexts import select_kexts

    _use_local_manual_kexts()
    dl = Downloader()
    tmp = Path(os.environ.get("TEMP", ".")) / "hackiclab-matrix-prewarm"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True, exist_ok=True)
    seen: set[tuple[str, str]] = set()
    try:
        dl.download_open_core(tmp)
    except Exception as exc:
        print(f"[prewarm] OpenCore: {exc}", flush=True)
    for case in cases:
        profile = case.get("profile")
        if profile is None and case.get("selection") is not None:
            profile = build_profile(case["selection"])
        if profile is None:
            continue
        target = case.get("target") or max_macos_for(profile)
        try:
            entries = select_kexts(profile, "itlwm",
                                   bool(case.get("usb_toolbox", True)), target)
        except Exception as exc:
            print(f"[prewarm] select_kexts {case.get('name')}: {exc}", flush=True)
            continue
        for entry in entries:
            if entry.internal:
                continue
            key = (entry.name, target if getattr(entry, "macos_assets", ()) else "")
            if key in seen:
                continue
            seen.add(key)
            try:
                dl.download_kext(entry, tmp, target)
            except Exception as exc:
                print(f"[prewarm] {entry.name}: {exc}", flush=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"[prewarm] уникальных кекстов: {len(seen)}", flush=True)


def _run_usb_stage(args) -> int:
    """Проверка конвейера USB-карты (usbdump/DSDT -> UTBMap.kext)."""
    import plistlib

    from hackiclab.builder import usb_map

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    problems: list[str] = []
    info: dict[str, Any] = {}
    tmp = Path(tempfile.mkdtemp(prefix="hackiclab-usbmap-"))
    try:
        plist = usb_map.generate_auto_map(tmp, log=lambda *_: None)
        if not plist:
            problems.append("generate_auto_map вернул None")
        else:
            rows = usb_map.port_rows(plist)
            counts = usb_map.count_ports(plist)
            summary = usb_map.summarise(plist)
            info = {"controllers": summary["controllers"],
                    "ports": summary["ports"],
                    "per_controller": counts}
            if summary["ports"] <= 0:
                problems.append("карта пустая: 0 портов")
            for controller, count in counts.items():
                if count > usb_map.MAX_PORTS_PER_CONTROLLER:
                    problems.append(f"{controller}: {count} портов > 15")
            kext = usb_map.write_map_kext(plist, tmp / "Kexts")
            info_path = kext / "Contents" / "Info.plist"
            if not info_path.is_file():
                problems.append("write_map_kext не создал Info.plist")
            else:
                data = plistlib.loads(info_path.read_bytes())
                if any(str(k).startswith("_") for k in data):
                    problems.append("в Info.plist попали служебные ключи _hackiclab_*")
                if not data.get("IOKitPersonalities"):
                    problems.append("Info.plist без IOKitPersonalities")
            if rows:
                first = (rows[0]["controller"], rows[0]["name"])
                filtered = usb_map.filter_ports(plist, {first})
                if not filtered or len(usb_map.port_rows(filtered)) != 1:
                    problems.append("filter_ports не оставил ровно один порт")
    except Exception as exc:
        problems.append(f"исключение USB-карты: {type(exc).__name__}: {exc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    report = {"ok": not problems, "problems": problems, "info": info}
    (out_dir / "report.json").write_text(
        json.dumps({"usb": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"USB-карта: {'OK' if report['ok'] else 'FAIL'} | "
          f"контроллеров {info.get('controllers', 0)}, портов {info.get('ports', 0)}",
          flush=True)
    for item in problems:
        print("  -", item, flush=True)
    return 0 if report["ok"] else 1


def _run_pack_stage(args) -> int:
    """Проверка программных пакетов HackicLab: диалоги, теме, флаги."""
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    checks: list[dict] = []
    problems: list[str] = []

    def check(name: str, fn) -> None:
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
        if not ok:
            problems.append(f"{name}: {detail}")

    def menu_assets() -> tuple[bool, str]:
        from hackiclab.builder import canopy
        from hackiclab.knowledge import themes
        cache = canopy_cache_dir()
        missing = canopy.missing_parts(cache, themes.short_name(themes.variant_ids()[0]))
        return not missing, "Resources: " + ", ".join(missing)

    def ui_report() -> tuple[bool, str]:
        import ui_check
        report = ui_check.run_ui_audit()
        return bool(report.get("ok")), "; ".join(report.get("problems", [])[:3])

    def audio_report() -> tuple[bool, str]:
        from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
        from hackiclab.knowledge.manual_hw import ManualSelection, build_profile
        profile = build_profile(ManualSelection(
            cpu="intel-8d", gpu="3e98", audio_codec="ALC1220",
            ethernet="i219", wifi="intel-ax200", touchpad="none"))
        cfg = plistlib.loads(generate_config_plist(
            profile, BuildOptions(gui_picker=True, audio_dxe=True)))
        aud = cfg["UEFI"]["Audio"]
        ok = bool(aud.get("AudioSupport")) and aud.get("PlayChime") == "Auto"
        return ok, f"AudioSupport={aud.get('AudioSupport')} PlayChime={aud.get('PlayChime')}"

    def theme_report() -> tuple[bool, str]:
        from hackiclab import themes
        missing = []
        for name in ("light", "dark", "hc", *themes.BUILTIN_THEMES):
            qss = themes.get_qss(name)
            if "QPushButton:disabled" not in qss or "QPushButton:hover" not in qss:
                missing.append(name)
        return not missing, "темы без QSS-состояний: " + ", ".join(missing)

    def config_refs() -> tuple[bool, str]:
        from hackiclab.builder.config_gen import BuildOptions, generate_config_plist
        from hackiclab.knowledge.manual_hw import ManualSelection, build_profile
        profile = build_profile(ManualSelection(
            cpu="intel-8d", gpu="3e98", audio_codec="ALC1220",
            ethernet="i219", wifi="intel-ax200", touchpad="none"))
        # config_gen отдаёт скелет; реальные Kernel/Add, ACPI/Add и Driver
        # раскладывает EFILayout при сборке EFI, поэтому здесь проверяем
        # сам генератор на корректный plist и наличие секций.
        cfg = plistlib.loads(generate_config_plist(
            profile, BuildOptions(gui_picker=True, usb_toolbox=True)))
        missing = [section for section in ("Kernel", "ACPI", "UEFI", "NVRAM", "PlatformInfo")
                   if section not in cfg]
        if missing:
            return False, "в config.plist нет секций: " + ", ".join(missing)
        return True, f"секции={','.join(cfg.keys())}"

    check("menu_assets", menu_assets)
    check("ui", ui_report)
    check("audio", audio_report)
    check("themes", theme_report)
    check("config_refs", config_refs)
    report = {"ok": not problems, "checks": checks, "problems": problems}
    (out_dir / "report.json").write_text(
        json.dumps({"pack": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Функциональные пакеты: {'OK' if report['ok'] else 'FAIL'} | "
          f"проверок {len(checks)}", flush=True)
    for item in checks:
        print(f"  {'OK' if item['ok'] else 'FAIL'} {item['name']}: {item['detail']}", flush=True)
    return 0 if report["ok"] else 1


def _run_qemu_stage(args) -> int:
    """Прогон собранного EFI в QEMU: доходит ли загрузчик до меню OpenCore."""
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = (args.case.split(",")[0].strip() if args.case
            else "extra_theme_goldengate")
    candidates = make_extra_cases() + make_catalog_cases(True) + make_manual_cases(True)
    case = next((c for c in candidates if c["name"] == name), None)
    if case is None:
        print(f"Кейс для QEMU не найден: {name}", flush=True)
        return 2
    _use_local_manual_kexts()
    work = out_dir / "qemu-work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    if not args.no_prewarm and not args.offline:
        _prewarm([case])
    result = M.run_case(case, work, keep=True)
    report: dict[str, Any] = {"case": name, "build_ok": result.get("ok"),
                              "build_failures": result.get("hard_failures", [])}
    efi_dir = work / name
    ok = bool(result.get("ok"))
    problems: list[str] = list(result.get("hard_failures", []))
    if ok:
        try:
            from vm_boot_test import boot_test
            shot_path = out_dir / f"{name}-screen.ppm"
            boot_ok, shot = boot_test(efi_dir, wait=args.wait, keep=args.keep,
                                      dump_path=shot_path)
            report["qemu_menu"] = bool(boot_ok)
            report["screenshot"] = str(shot) if shot else ""
            if not boot_ok:
                problems.append("QEMU: меню OpenCore не найдено")
                ok = False
        except Exception as exc:
            problems.append(f"QEMU: {type(exc).__name__}: {exc}")
            ok = False
    else:
        problems.append("сборка кейса не прошла — QEMU не запускался")
    report["ok"] = ok
    report["problems"] = problems
    (out_dir / "report.json").write_text(
        json.dumps({"qemu": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"QEMU ({name}): {'OK' if ok else 'FAIL'} | "
          f"сборка={report.get('build_ok')} меню={report.get('qemu_menu')}", flush=True)
    for item in problems:
        print("  -", item, flush=True)
    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)
    return 0 if ok else 1


def _run_ui_stage(args) -> int:
    import ui_check

    report = ui_check.run_ui_audit()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.json").write_text(
        json.dumps({"ui": report}, ensure_ascii=False, indent=1), encoding="utf-8")
    summary = {
        "stage": "ui",
        "total": 1 if report.get("ok") else 0,
        "ok": 1 if report.get("ok") else 0,
        "failed": 0 if report.get("ok") else 1,
        "elapsed": 0.0,
        "by_kind": {"ui": {"total": 1, "ok": int(bool(report.get("ok"))),
                           "failed": int(not report.get("ok"))}},
        "hard_failures": {} if report.get("ok") else {"ui": 1},
        "failed_cases": [] if report.get("ok") else [
            {"name": "ui", "kind": "ui", "hard_failures": ["ui"],
             "exception": "; ".join(report.get("problems", [])[:5])}],
    }
    _write_markdown(summary, out_dir / "summary.md")
    print(f"UI: {'OK' if report.get('ok') else 'FAIL'} | "
          f"страниц {report.get('pages')}, кнопок {report.get('buttons_total')} | "
          f"проблем {len(report.get('problems', []))}", flush=True)
    for item in report.get("problems", [])[:20]:
        print("  -", item, flush=True)
    print(f"Отчёт: {out_dir / 'report.json'}", flush=True)
    return 0 if report.get("ok") else 1


def canopy_cache_dir() -> Path:
    from hackiclab.builder.cache_manager import cache_dir
    return cache_dir() / "canopy" / "Resources"


def _summary(rows: list[dict], stage: str, elapsed: float) -> dict[str, Any]:
    failed = [r for r in rows if not r.get("ok")]
    by_kind: dict[str, dict[str, int]] = {}
    for row in rows:
        kind = str(row.get("kind") or "unknown")
        bucket = by_kind.setdefault(kind, {"total": 0, "ok": 0, "failed": 0})
        bucket["total"] += 1
        bucket["ok" if row.get("ok") else "failed"] += 1
    hard: dict[str, int] = {}
    for row in failed:
        for reason in row.get("hard_failures", []):
            hard[reason] = hard.get(reason, 0) + 1
    return {
        "stage": stage,
        "total": len(rows),
        "ok": len(rows) - len(failed),
        "failed": len(failed),
        "elapsed": round(elapsed, 1),
        "by_kind": by_kind,
        "hard_failures": hard,
        "failed_cases": [
            {"name": r.get("name"), "kind": r.get("kind"),
             "hard_failures": r.get("hard_failures", []),
             "exception": r.get("exception", ""),
             "gui_problems": r.get("gui_problems", [])[:3],
             "menu_problems": r.get("menu_problems", [])[:3],
             "audio_problems": r.get("audio_problems", [])[:3],
             "recovery_problems": r.get("recovery_problems", [])[:3]}
            for r in failed
        ],
    }


def _write_markdown(summary: dict[str, Any], path: Path) -> None:
    lines = [
        f"# Матричная проверка HackicLab — {summary['stage']}",
        "",
        f"- Всего: **{summary['total']}**",
        f"- Прошло: **{summary['ok']}**",
        f"- Провалено: **{summary['failed']}**",
        f"- Время: {summary['elapsed']} с",
        "",
        "| Вид | Всего | OK | Провалы |",
        "|---|---:|---:|---:|",
    ]
    for kind, stats in sorted(summary["by_kind"].items()):
        lines.append(f"| {kind} | {stats['total']} | {stats['ok']} | {stats['failed']} |")
    if summary["failed_cases"]:
        lines += ["", "## Провалы", ""]
        for item in summary["failed_cases"][:100]:
            reasons = ", ".join(item.get("hard_failures", []))
            extra = item.get("exception") or ""
            details = "; ".join(
                x for x in (
                    ", ".join(item.get("menu_problems", [])),
                    ", ".join(item.get("audio_problems", [])),
                    ", ".join(item.get("recovery_problems", [])),
                ) if x)
            lines.append(f"- `{item.get('name')}` — {reasons}"
                         + (f" ({extra})" if extra else "")
                         + (f": {details}" if details else ""))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _run_one(indexed: tuple[int, dict, str]) -> dict:
    index, case, work = indexed
    _use_local_manual_kexts()
    try:
        out = M.run_case(case, Path(work), keep=False)
        out["order"] = index
        return out
    except Exception as exc:
        return {
            "name": case.get("name"), "kind": case.get("kind", ""), "mode": case.get("mode", ""),
            "order": index, "ok": False, "hard_failures": ["runner_exception"],
            "exception": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc()[-2000:],
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("all", "base", "manual", "mixes", "extras", "ui", "usb", "pack", "qemu"),
                        default="all", help="что проверять")
    parser.add_argument("--quick", action="store_true",
                        help="быстрый репрезентативный срез базы")
    parser.add_argument("--full", action="store_true",
                        help="полный прогон (все карточки и миксы)")
    parser.add_argument("--case", default="", help="проверить один кейс по имени")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out-dir", default=str(ROOT / "build" / "matrix-check"))
    parser.add_argument("--offline", action="store_true",
                        help="запретить сеть (только кэш)")
    parser.add_argument("--no-prewarm", action="store_true")
    parser.add_argument("--only-failed", default="",
                        help="путь к report.json: перезапустить только упавшие кейсы")
    parser.add_argument("--keep", action="store_true", help="не удалять собранные EFI")
    parser.add_argument("--wait", type=float, default=70.0,
                        help="сколько секунд QEMU ждёт меню OpenCore")
    args = parser.parse_args(argv)

    if args.offline:
        os.environ.setdefault("HACKICLAB_NO_UPDATES", "1")
        # Блокируем внешние запросы на уровне fetcher.download_bytes.
        import hackiclab.builder.fetcher as fetcher
        original = fetcher.download_bytes

        def offline_download(*_a, **_kw):
            raise RuntimeError("сеть отключена (--offline)")

        fetcher.download_bytes = offline_download  # type: ignore[assignment]
        try:
            return _main(args)
        finally:
            fetcher.download_bytes = original  # type: ignore[assignment]
    return _main(args)


def _main(args: argparse.Namespace) -> int:
    quick = bool(args.quick and not args.full)
    cases: list[dict] = []
    if args.stage == "usb":
        return _run_usb_stage(args)
    if args.stage == "pack":
        return _run_pack_stage(args)
    if args.stage == "qemu":
        return _run_qemu_stage(args)
    if args.stage == "ui":
        return _run_ui_stage(args)
    if args.only_failed:
        prior = json.loads(Path(args.only_failed).read_text(encoding="utf-8"))
        failed_names = sorted({str(item.get("name"))
                               for item in prior.get("summary", {}).get("failed_cases", [])})
        if not failed_names:
            print("В прошлом отчёте нет упавших кейсов — перезапускать нечего.", flush=True)
            return 0
        args.case = ",".join(failed_names)
    if args.case:
        wanted = {x.strip() for x in args.case.split(",") if x.strip()}
        candidates = {"extra": make_extra_cases()}
        cases = []
        for case in candidates["extra"]:
            if case["name"] in wanted:
                cases.append(case)
                wanted.discard(case["name"])
        if wanted:
            # Ручные и каталожные кейсы строятся из полного списка; миксы
            # детерминированы и строятся аналогично.
            for case in make_catalog_cases(False) + make_manual_cases(False):
                if case["name"] in wanted:
                    cases.append(case)
                    wanted.discard(case["name"])
        if wanted:
            for case in make_mix_cases(True):
                if case["name"] in wanted:
                    cases.append(case)
                    wanted.discard(case["name"])
        if not cases:
            print("Не найдены кейсы: " + ", ".join(sorted(wanted)), flush=True)
            return 2
    else:
        if args.stage in ("all", "base"):
            cases += make_catalog_cases(quick)
        if args.stage in ("all", "manual"):
            cases += make_manual_cases(quick)
        if args.stage in ("all", "mixes"):
            cases += make_mix_cases(quick)
        if args.stage in ("all", "extras"):
            cases += make_extra_cases()
    if not cases:
        print("Нет кейсов для проверки.", flush=True)
        return 2

    out_dir = Path(args.out_dir)
    work = out_dir / "work"
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    if not args.no_prewarm and not args.offline and not args.case:
        _prewarm(cases)

    started = time.time()
    rows: list[dict] = []
    total = len(cases)
    print(f"Матрица: {total} кейсов, воркеров {args.workers}, режим "
          f"{'quick' if quick else 'full'}", flush=True)
    tasks = [(i, case, str(work)) for i, case in enumerate(cases)]
    if args.workers <= 1 or total == 1:
        for i, task in enumerate(tasks, 1):
            row = _run_one(task)
            rows.append(row)
            print(f"[{i}/{total}] {row.get('name')}: "
                  f"{'OK' if row.get('ok') else 'FAIL ' + ','.join(row.get('hard_failures', []))}",
                  flush=True)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(_run_one, task): task[1]["name"] for task in tasks}
            for i, future in enumerate(concurrent.futures.as_completed(futures), 1):
                row = future.result()
                rows.append(row)
                print(f"[{i}/{total}] {row.get('name')}: "
                      f"{'OK' if row.get('ok') else 'FAIL ' + ','.join(row.get('hard_failures', []))}",
                      flush=True)
    rows.sort(key=lambda r: r.get("order", 0))
    elapsed = time.time() - started
    summary = _summary(rows, args.stage if not args.case else "case", elapsed)
    ui_report = None
    if args.stage == "all" and not args.case:
        try:
            import ui_check

            ui_report = ui_check.run_ui_audit()
        except Exception as exc:
            ui_report = {"ok": False, "problems": [f"ui_check: {type(exc).__name__}: {exc}"]}
        if not ui_report.get("ok"):
            summary["failed"] += 1
            summary["total"] += 1
            summary["hard_failures"]["ui"] = 1
            summary["failed_cases"].append({
                "name": "ui", "kind": "ui", "hard_failures": ["ui"],
                "exception": "; ".join(ui_report.get("problems", [])[:4])})
    report = {"summary": summary, "ui": ui_report, "results": rows}
    (out_dir / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    _write_markdown(summary, out_dir / "summary.md")
    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)
    print(f"\nИтог: {summary['ok']}/{summary['total']} OK, "
          f"провалов {summary['failed']}, {elapsed:.0f} с", flush=True)
    print(f"Отчёт: {out_dir / 'report.json'}", flush=True)
    for item in summary["failed_cases"][:30]:
        print("FAIL", item["name"], "|", ",".join(item["hard_failures"]),
              "|", item.get("exception", ""), flush=True)
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

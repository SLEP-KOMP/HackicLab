"""Постоянная библиотека матричной проверки HackicLab.

Библиотека не хранит состояние в репозитории: все прогоны пишутся в
``--out-dir`` (по умолчанию ``build/matrix-suite``), а кэш загрузок —
в пользовательский кэш HackicLab. Это позволяет запускать проверку после
любых изменений в базе знаний, GUI или сборщике и сравнивать отчёты между
собой.
"""

from __future__ import annotations

# ruff: noqa: E402
import hashlib
import plistlib
import re
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hackiclab.analyzer.engine import Analyzer, audit_efi
from hackiclab.builder.builder import BuildPlan, EFIBuilder
from hackiclab.builder.canopy import missing_parts
from hackiclab.builder.config_gen import BuildOptions
from hackiclab.builder.integrity_manifest import verify_manifest
from hackiclab.builder.ocvalidate import ensure_ocvalidate, find_ocvalidate, run_ocvalidate
from hackiclab.builder.recovery import recovery_version_for_target
from hackiclab.knowledge import manual_hw
from hackiclab.knowledge.audio_layouts import LAYOUTS, canonical, layouts_for, recommended
from hackiclab.knowledge.configs import CONFIGS  # noqa: F401  # публичный API
from hackiclab.knowledge.manual_hw import (
    GPU_BY_KEY,
    WIFI_MODEL_BY_KEY,
    ManualSelection,
    build_profile,
)
from hackiclab.knowledge.oc_platforms import max_macos_for
from hackiclab.scanner.models import (
    AudioInfo,
    CPUInfo,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)

AUDIO_DESKTOP = ("ALC1220", "ALC897", "ALC892", "ALC1200")
AUDIO_LAPTOP = ("ALC285", "ALC257", "ALC255", "ALC295")
AUDIO_MINI = ("ALC255", "ALC256", "ALC235", "ALC269")
ETH_FALLBACK = ("i219", "rtl8111", "i211", "i210", "rtl8125")
WIFI_FALLBACK = ("intel-ax200", "bcm94360cd", "intel-8265", "intel-ax210",
                 "intel-9560", "bcm94352")

_WIFI_PCI = {
    "bcm4360": "14e4-43a0",
    "bcm94360cd": "14e4-43a0",
    "bcm943602cdp": "14e4-43a0",
    "bcm94360cs2": "14e4-43a0",
    "bcm943602cs": "14e4-43a0",
    "bcm94360cs": "14e4-43a0",
    "bcm94360csax": "14e4-43a0",
    "bcm94360ng": "14e4-43a0",
    "fenvi-t919": "14e4-43a0",
    "bcm94352": "14e4-43a0",
    "bcm94350": "14e4-43a0",
    "intel-ax200": "8086-2723",
    "intel-ax210": "8086-2725",
    "intel-ax201": "8086-02f0",
    "intel-ax211": "8086-51f0",
    "intel-9560": "8086-9df0",
    "intel-9260": "8086-2526",
    "intel-8265": "8086-24fd",
    "intel-7260": "8086-08b1",
    "intel-3165": "8086-3166",
}

_AUDIO_RE = re.compile(r"\b(ALCS\d{4}|ALC\d{3,4}|CX\d{4,5}|IDT[0-9A-Z]{3,})\b")
_MACOS_ORDER = ("High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
                "Ventura", "Sonoma", "Sequoia", "Tahoe")


def _wifi_net_fields(key: str) -> dict:
    option = WIFI_MODEL_BY_KEY.get((key or "").lower())
    if option is None or not option.family:
        return {}
    bt = option.bt
    bt_chipset = ("broadcom" if bt in ("native", "broadcom")
                  else ("intel" if bt == "intel" else ""))
    return {
        "wifi_chipset": option.family,
        "wifi_name": option.adapter or option.title,
        "wifi_pci_id": _WIFI_PCI.get(option.key, ""),
        "bt_chipset": bt_chipset,
        "has_bt": bool(bt),
        "bt_native_apple": bt == "native",
    }


def _audio_from_text(text: str, idx: int, platform: str) -> str:
    upper = text.upper()
    for match in _AUDIO_RE.finditer(upper):
        codec = canonical(match.group(1))
        if codec in LAYOUTS:
            return codec
    pool = AUDIO_LAPTOP if platform == "laptop" else (
        AUDIO_MINI if platform == "mini" else AUDIO_DESKTOP)
    return pool[idx % len(pool)]


def _eth_from_text(text: str, idx: int) -> str:
    low = text.lower()
    if "i226" in low:
        return "i226"
    if "i225" in low:
        return "i225"
    if "i211" in low:
        return "i211"
    if "i210" in low:
        return "i210"
    if "i219" in low:
        return "i219"
    if "i350" in low:
        return "i350"
    if "10gbe" in low or "x550" in low or "x520" in low:
        return "intel-10g"
    if "killer" in low or "e2500" in low or "e2400" in low or "atheros e2" in low:
        return "killer"
    if "rtl8125" in low or "2.5g" in low or "realtek 2.5" in low:
        return "rtl8125"
    if "rtl8100" in low:
        return "rtl8100"
    if "rtl8111" in low or "rtl8168" in low or "gbe" in low or "gigabit" in low:
        return "rtl8111"
    return ETH_FALLBACK[idx % len(ETH_FALLBACK)]


def _wifi_from_text(text: str, idx: int) -> str:
    low = text.lower()
    if "mediatek" in low or "mt7921" in low or "mt7925" in low:
        return ""
    if "realtek" in low and "wi-fi" in low:
        return ""
    for token, key in (
        ("bcm94360cd", "bcm94360cd"),
        ("bcm943602cdp", "bcm943602cdp"),
        ("bcm94360cs2", "bcm94360cs2"),
        ("bcm943602cs", "bcm943602cs"),
        ("bcm94360csax", "bcm94360csax"),
        ("bcm94360cs", "bcm94360cs"),
        ("bcm94360ng", "bcm94360ng"),
        ("bcm94360z3", "bcm94360cd"),
        ("bcm94360z4", "bcm94360cd"),
        ("bcm94360", "bcm94360cd"),
        ("bcm94352", "bcm94352"),
        ("dw1560", "bcm94352"),
        ("dw1820a", "bcm94350"),
        ("bcm94350", "bcm94350"),
        ("fenvi", "fenvi-t919"),
        ("ax210", "intel-ax210"),
        ("ax200", "intel-ax200"),
        ("ax201", "intel-ax201"),
        ("ax211", "intel-ax211"),
        ("ax411", "intel-ax411"),
        ("9560", "intel-9560"),
        ("9260", "intel-9260"),
        ("8265", "intel-8265"),
        ("7260", "intel-7260"),
        ("3165", "intel-3165"),
    ):
        if token in low:
            return key
    if "broadcom" in low:
        return "bcm94360cd"
    if "intel" in low:
        return "intel-ax200"
    return WIFI_FALLBACK[idx % len(WIFI_FALLBACK)]


def profile_from_config(cfg, idx: int = 0) -> HardwareProfile:
    """Полный синтетический профиль из записи каталога (авто-путь)."""
    platform = cfg.platform
    p = HardwareProfile(platform=platform)
    p.cpu = CPUInfo(
        name=cfg.cpu, vendor=cfg.vendor, generation=cfg.generation,
        codename="", oc_platform="",
        family="laptop" if platform == "laptop" else "desktop",
        core_count=4, thread_count=8,
    )
    if cfg.igpu:
        vendor = "amd" if (cfg.vendor == "amd" and cfg.igpu.upper() in
                           ("1638", "1681", "15BF")) else "intel"
        p.igpu = GPUInfo(name=f"iGPU {cfg.igpu}", vendor=vendor,
                         device_id=cfg.igpu, is_integrated=True)
    if cfg.dgpu:
        p.dgpu = GPUInfo(name=f"dGPU {cfg.dgpu}", vendor="amd",
                         device_id=cfg.dgpu)
    text = f"{cfg.title} {cfg.gpu} {cfg.cpu} {cfg.note} {cfg.note_en}"
    codec = _audio_from_text(text, idx, platform)
    p.audio = AudioInfo(name=codec, codec=codec, layout_id=recommended(codec),
                        layout_candidates=list(layouts_for(codec)))
    wifi_key = _wifi_from_text(text, idx)
    wx = _wifi_net_fields(wifi_key)
    eth = _eth_from_text(text, idx)
    p.net = NetInfo(eth_chipset=eth, eth_name=eth.upper(), **wx)
    p.storage = StorageInfo(nvme_present=True, sata_present=True)
    p.has_touchpad = platform == "laptop"
    p.touchpad_type = "i2c" if (platform == "laptop" and "i2c" in text.lower()) else (
        "ps2" if platform == "laptop" else "none")
    p.has_thunderbolt = "thunderbolt" in text.lower() or "tb3" in text.lower() or "tb4" in text.lower()
    p.board_vendor = cfg.title.split(" ")[0] if cfg.title else ""
    p.board_name = cfg.title.split("·")[0].strip() if "·" in cfg.title else ""
    return p


def _cpu_key_for(profile: HardwareProfile) -> str:
    cpu = profile.cpu
    vendor = (cpu.vendor or "").lower()
    gen = int(cpu.generation or 0)
    laptop = profile.platform == "laptop"
    name = (cpu.name or "").lower()
    if vendor == "intel":
        if laptop:
            table = {2: "intel-2m", 3: "intel-3m", 4: "intel-4m", 5: "intel-5m",
                     6: "intel-6m", 7: "intel-7m", 8: "intel-8kr", 9: "intel-9m",
                     10: "intel-10cm", 11: "intel-11tl", 12: "intel-12m",
                     13: "intel-13m", 14: "intel-14m", 15: "intel-15m"}
        else:
            table = {0: "intel-2", 1: "intel-2", 2: "intel-2", 3: "intel-3",
                     4: "intel-4", 5: "intel-5d", 6: "intel-6d", 7: "intel-7d",
                     8: "intel-8d", 9: "intel-9d", 10: "intel-10d",
                     11: "intel-11d", 12: "intel-12d", 13: "intel-13d",
                     14: "intel-14d", 15: "intel-15d"}
            if profile.platform == "workstation" and gen in (3, 4):
                table[gen] = "intel-4" if gen == 4 else "intel-3"
        return table.get(gen, table[8])
    if "threadripper" in name:
        if "5000" in name or "pro 3000" in name or "pro 5000" in name:
            return "amd-trpro" if "pro" in name else "amd-tr5"
        if gen >= 10:
            return "amd-tr3"
        return "amd-tr1" if gen <= 8 and "2000" not in name else "amd-tr2"
    if laptop:
        table = {8: "amd-zen1m", 9: "amd-zenpm", 10: "amd-zen2m",
                 11: "amd-zen3m", 12: "amd-zen4m", 13: "amd-zen5m"}
        if profile.platform == "laptop" and gen == 11 and "6" in name:
            return "amd-zen3pm"
        return table.get(gen, "amd-zen3m")
    table = {8: "amd-zen1d", 9: "amd-zenpd", 10: "amd-zen2d",
             11: "amd-zen3d", 12: "amd-zen4d", 13: "amd-zen5d"}
    if gen == 12 and "9" in name and ("ryzen 9" in name or "9950" in name or "9600" in name):
        return "amd-zen5d"
    return table.get(gen, "amd-zen3d")


def _gpu_key_for(profile: HardwareProfile) -> str:
    dgpu = profile.dgpu
    igpu = profile.igpu
    if dgpu is not None:
        did = (dgpu.device_id or "").lower().replace("0x", "")
        if did in GPU_BY_KEY:
            return did
        v = (dgpu.vendor or "").lower()
        return "nvidia" if v == "nvidia" else "amd"
    if igpu is not None:
        did = (igpu.device_id or "").lower().replace("0x", "")
        if (igpu.vendor or "").lower() == "amd":
            if did == "1681":
                return "rdna2-apu"
            if did == "15bf":
                return "rdna3-apu"
            return "vega-apu"
        return did if did in GPU_BY_KEY else ""
    return ""


def selection_from_profile(profile: HardwareProfile) -> ManualSelection:
    wifi_opt = manual_hw.wifi_option_for_profile(profile.net)
    wifi_key = wifi_opt.key if wifi_opt is not None else (profile.net.wifi_chipset or "")
    eth = profile.net.eth_chipset or ""
    if eth not in {e[0] for e in manual_hw.ETHERNET_OPTIONS}:
        eth = ""
    codec = canonical(profile.audio.codec) if profile.audio and profile.audio.codec else ""
    if codec not in LAYOUTS:
        codec = ""
    return ManualSelection(
        cpu=_cpu_key_for(profile),
        laptop=profile.platform == "laptop",
        cores=0,
        gpu=_gpu_key_for(profile),
        audio_codec=codec,
        ethernet=eth,
        wifi=wifi_key,
        nvme=True,
        thunderbolt=bool(profile.has_thunderbolt),
        tb_model=str(profile.tb_model or ""),
        touchpad=profile.touchpad_type if profile.has_touchpad else "none",
    )


def _macos_idx(name: str) -> int:
    low = (name or "").replace("macOS", "").strip().lower()
    if not low:
        return -1
    for i, item in enumerate(_MACOS_ORDER):
        it = item.lower()
        if low == it or low.startswith(it) or it in low:
            return i
    nums = re.findall(r"\d+(?:\.\d+)?", low)
    num_map = {"10.13": 0, "10.14": 1, "10.15": 2, "11": 3, "12": 4,
               "13": 5, "14": 6, "15": 7, "26": 8}
    if nums:
        return num_map.get(nums[0], -1)
    return -1


def clamp_target(profile: HardwareProfile, preferred: str = "") -> str:
    """Целевая macOS для сборки: не выше потолка платформы."""
    ceiling = max_macos_for(profile) or "Sequoia"
    cand = preferred or ceiling
    ci, li = _macos_idx(cand), _macos_idx(ceiling)
    if li >= 0 and ci > li:
        cand = ceiling
    if _macos_idx(cand) < 0:
        cand = ceiling
    return cand


def target_for(profile: HardwareProfile, preferred: str = "") -> str:
    return clamp_target(profile, preferred)


def _count_usb_ports(kext_dir: Path) -> int:
    total = 0
    for name in ("UTBMap", "USBMap", "USBPorts"):
        for bundle in kext_dir.glob(f"{name}*.kext"):
            info = bundle / "Contents" / "Info.plist"
            if not info.is_file():
                continue
            try:
                data = plistlib.loads(info.read_bytes())
            except Exception:
                continue
            for pers in (data.get("IOKitPersonalities") or {}).values():
                if not isinstance(pers, dict):
                    continue
                merge = pers.get("IOProviderMergeProperties") or {}
                if isinstance(merge, dict):
                    total += len(merge.get("ports") or {})
                total += len(pers.get("ports") or {})
    return total


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _check_boot_assets(target_dir: Path, profile: HardwareProfile, target: str,
                       cfg: dict, opts: BuildOptions) -> dict[str, Any]:
    """Проверка графического меню, звука загрузчика и recovery-слоя."""
    oc = target_dir / "EFI" / "OC"
    resources = oc / "Resources"
    result: dict[str, Any] = {
        "menu_ok": True,
        "menu_problems": [],
        "audio_ok": True,
        "audio_problems": [],
        "recovery_ok": True,
        "recovery_problems": [],
        "recovery_version": "",
    }
    boot = (cfg.get("Misc") or {}).get("Boot") or {}
    drivers_list = (cfg.get("UEFI") or {}).get("Drivers") or []
    drivers = {str(d.get("Path")) for d in drivers_list if isinstance(d, dict)}
    if not opts.gui_picker:
        if "OpenCanopy.efi" in drivers:
            result["menu_problems"].append("OpenCanopy.efi при текстовом меню")
    else:
        if "OpenCanopy.efi" not in drivers:
            result["menu_problems"].append("OpenCanopy.efi не в UEFI/Drivers")
        if not (oc / "Drivers" / "OpenCanopy.efi").is_file():
            result["menu_problems"].append("OpenCanopy.efi отсутствует в Drivers")
        if str(boot.get("PickerMode") or "") != "External":
            result["menu_problems"].append("PickerMode != External")
        variant = str(boot.get("PickerVariant") or "Acidanthera\\GoldenGate")
        short = variant.split("\\")[-1]
        missing = missing_parts(resources, short)
        if missing:
            result["menu_problems"].append("Resources: " + ", ".join(missing))
        for required in ("Font/Font_1x.bin", "Font/Font_2x.bin", "Label"):
            path = resources / required
            if not path.exists():
                result["menu_problems"].append(f"нет {required}")
        if opts.themes:
            wanted = {str(t).replace("/", "\\").split("\\")[-1].lower() for t in opts.themes}
            theme_root = resources / "Image" / "Acidanthera"
            present = {p.name.lower() for p in theme_root.iterdir()
                       if p.is_dir()} if theme_root.is_dir() else set()
            extra = present - wanted
            if extra:
                result["menu_problems"].append(
                    "лишние темы Resources: " + ", ".join(sorted(extra)))
    result["menu_ok"] = not result["menu_problems"]

    audio_enabled = bool(opts.audio_dxe) if opts.audio_dxe is not None else False
    aud = (cfg.get("UEFI") or {}).get("Audio") or {}
    if opts.audio_dxe is None and (getattr(profile.audio, "codec", "") or getattr(profile.audio, "name", "")):
        audio_enabled = True
    if audio_enabled:
        if "AudioDxe.efi" not in drivers:
            result["audio_problems"].append("AudioDxe.efi не подключён")
        if not (oc / "Drivers" / "AudioDxe.efi").is_file():
            result["audio_problems"].append("AudioDxe.efi отсутствует в Drivers")
        if not aud.get("AudioSupport"):
            result["audio_problems"].append("UEFI/Audio/AudioSupport не включён")
        if not (resources / "Audio").is_dir():
            result["audio_problems"].append("в Resources нет папки Audio")
        else:
            audio_files = list((resources / "Audio").glob("*"))
            if not audio_files:
                result["audio_problems"].append("папка Resources/Audio пуста")
    result["audio_ok"] = not result["audio_problems"]

    rv = recovery_version_for_target(target)
    result["recovery_version"] = rv.name if rv else ""
    if rv is None:
        result["recovery_problems"].append(f"нет recovery-версии для {target}")
    else:
        if not rv.board_id or not rv.mlb or not rv.version:
            result["recovery_problems"].append("у recovery-версии пустые параметры")
    result["recovery_ok"] = not result["recovery_problems"]
    return result


def _check_config_references(cfg: dict, oc: Path) -> list[str]:
    """Все ли файлы, на которые ссылается config.plist, реально лежат в EFI."""
    problems: list[str] = []
    kernel = (cfg.get("Kernel") or {}).get("Add") or []
    for entry in kernel:
        if not isinstance(entry, dict) or not entry.get("Enabled", True):
            continue
        bundle = str(entry.get("BundlePath") or "")
        if not bundle:
            problems.append("Kernel/Add: пустой BundlePath")
            continue
        base = oc / "Kexts" / bundle
        if not base.exists():
            problems.append(f"Kernel/Add: нет бандла {bundle}")
            continue
        executable = str(entry.get("ExecutablePath") or "")
        plist = str(entry.get("PlistPath") or "")
        if executable and not (base / executable).is_file():
            problems.append(f"{bundle}: нет {executable}")
        if plist and not (base / plist).is_file():
            problems.append(f"{bundle}: нет {plist}")
    acpi = (cfg.get("ACPI") or {}).get("Add") or []
    for entry in acpi:
        if not isinstance(entry, dict) or not entry.get("Enabled", True):
            continue
        path = str(entry.get("Path") or "")
        if path and not (oc / "ACPI" / path).is_file():
            problems.append(f"ACPI/Add: нет файла {path}")
    drivers = (cfg.get("UEFI") or {}).get("Drivers") or []
    for entry in drivers:
        if not isinstance(entry, dict) or not entry.get("Enabled", True):
            continue
        path = str(entry.get("Path") or "")
        if path and not (oc / "Drivers" / path).is_file():
            problems.append(f"UEFI/Drivers: нет файла {path}")
    return problems


def _check_usb_map(cfg: dict, oc: Path) -> tuple[list[str], int]:
    """Проверяет UTBMap.kext: валидный plist, порты <= 15, ссылка в config."""
    problems: list[str] = []
    total = 0
    map_info = oc / "Kexts" / "UTBMap.kext" / "Contents" / "Info.plist"
    if not map_info.is_file():
        return ["нет UTBMap.kext/Contents/Info.plist"], 0
    try:
        data = plistlib.loads(map_info.read_bytes())
    except Exception as exc:
        return [f"UTBMap.kext/Info.plist не читается: {exc}"], 0
    personalities = data.get("IOKitPersonalities") or {}
    if not isinstance(personalities, dict) or not personalities:
        problems.append("UTBMap.kext: пустой IOKitPersonalities")
    for name, pers in personalities.items():
        ports = (((pers or {}).get("IOProviderMergeProperties") or {}).get("ports") or {})
        count = len(ports) if isinstance(ports, dict) else 0
        total += count
        if count > 15:
            problems.append(f"{name}: {count} портов > 15 (macOS не увидит лишние)")
        for port_name, port_data in (ports or {}).items():
            if not isinstance(port_data, dict) or "port" not in port_data:
                problems.append(f"{name}/{port_name}: нет port")
    if total <= 0:
        problems.append("UTBMap.kext: 0 портов")
    enabled = {str(e.get("BundlePath")) for e in
               ((cfg.get("Kernel") or {}).get("Add") or [])
               if isinstance(e, dict) and e.get("Enabled", True)}
    if "UTBMap.kext" not in enabled:
        problems.append("UTBMap.kext не добавлен в Kernel/Add")
    if (oc / "Kexts" / "USBToolBox.kext").is_dir() and "USBToolBox.kext" not in enabled:
        problems.append("USBToolBox.kext лежит в EFI, но не включён в config")
    return problems, total


def validate_build(profile: HardwareProfile, target: str, target_dir: Path,
                   res, opts: BuildOptions, extra: dict | None = None) -> dict:
    """Проверка собранного EFI теми же механизмами, что на вкладке «Валидация»."""
    out: dict[str, Any] = {
        "build_ok": bool(getattr(res, "ok", False)),
        "build_errors": list(getattr(res, "errors", []) or []),
        "build_warnings": list(getattr(res, "warnings", []) or []),
        "kexts_missing": list((getattr(res, "stats", {}) or {}).get("kexts_missing", []) or []),
        "ocvalidate_ok": bool((getattr(res, "stats", {}) or {}).get("ocvalidate_ok")),
        "ocvalidate_errors": list((getattr(res, "stats", {}) or {}).get("ocvalidate_errors", []) or []),
        "ocvalidate_warnings": list((getattr(res, "stats", {}) or {}).get("ocvalidate_warnings", []) or []),
        "gui_ok": False, "gui_problems": [],
        "usbmap_ok": False, "usbmap_ports": 0,
        "manifest_ok": False,
        "audit_errors": [], "audit_warnings": [],
        "analyzer_errors": [], "analyzer_warnings": [],
        "smbios": "", "kext_count": 0, "target": target,
        "menu_ok": True, "menu_problems": [],
        "audio_ok": True, "audio_problems": [],
        "recovery_ok": True, "recovery_problems": [],
        "recovery_version": "",
        "config_problems": [], "usbmap_problems": [],
    }
    if extra:
        out.update(extra)
    efi = target_dir / "EFI"
    oc = efi / "OC"
    cfg_path = oc / "config.plist"
    if not cfg_path.is_file():
        out["fatal"] = "no config.plist"
        out.update({"gui_ok": False, "menu_ok": False, "audio_ok": False,
                    "recovery_ok": False, "ok": False,
                    "hard_failures": ["fatal"]})
        return out
    try:
        cfg = plistlib.loads(cfg_path.read_bytes())
    except Exception as exc:
        out["fatal"] = f"config unreadable: {exc}"
        out.update({"gui_ok": False, "menu_ok": False, "audio_ok": False,
                    "recovery_ok": False, "ok": False,
                    "hard_failures": ["fatal"]})
        return out
    out["smbios"] = str(((cfg.get("PlatformInfo") or {}).get("Generic") or {}).get("SystemProductName") or "")
    out["kext_count"] = len([k for k in (cfg.get("Kernel") or {}).get("Add", []) or []
                             if isinstance(k, dict) and k.get("Enabled", True)])
    out["config_problems"] = _check_config_references(cfg, oc)

    drivers = {(d.get("Path") if isinstance(d, dict) else str(d)) for d in
               ((cfg.get("UEFI") or {}).get("Drivers") or [])}
    boot = (cfg.get("Misc") or {}).get("Boot") or {}
    problems: list[str] = []
    if opts.gui_picker:
        if "OpenCanopy.efi" not in {str(x) for x in drivers}:
            problems.append("OpenCanopy.efi не в UEFI/Drivers")
        if not (oc / "Drivers" / "OpenCanopy.efi").is_file():
            problems.append("OpenCanopy.efi отсутствует в OC/Drivers")
        if str(boot.get("PickerMode") or "") != "External":
            problems.append("PickerMode != External")
        variant = str(boot.get("PickerVariant") or "")
        if not variant:
            problems.append("PickerVariant пуст")
        missing = missing_parts(oc / "Resources", variant.split("\\")[-1] or "GoldenGate")
        if missing:
            problems.append("Resources: " + ", ".join(missing))
        if opts.themes:
            wanted = {str(t).split("\\")[-1].lower() for t in opts.themes}
            img_root = oc / "Resources" / "Image" / "Acidanthera"
            present = {p.name.lower() for p in img_root.iterdir() if p.is_dir()} if img_root.is_dir() else set()
            extra_themes = present - wanted
            if extra_themes:
                problems.append("лишние темы Resources: " + ", ".join(sorted(extra_themes)))
    else:
        if "OpenCanopy.efi" in {str(x) for x in drivers}:
            problems.append("OpenCanopy.efi при текстовом меню")
        if str(boot.get("PickerMode") or "") == "External":
            problems.append("PickerMode External при текстовом меню")
    if opts.netboot is not None and getattr(opts.netboot, "enabled", False):
        from hackiclab.knowledge import netboot as nb
        needed = set(nb.drivers(opts.netboot))
        missing_drivers = sorted(needed - {str(x) for x in drivers})
        if missing_drivers:
            problems.append("нет сетевых драйверов: " + ", ".join(missing_drivers))
        for drv in needed:
            if not (oc / "Drivers" / drv).is_file():
                problems.append(f"файл драйвера отсутствует: {drv}")
        if "OpenNetworkBoot.efi" not in {str(x) for x in drivers}:
            problems.append("OpenNetworkBoot.efi не в UEFI/Drivers")
        expected_args = nb.driver_arguments(opts.netboot)
        plugin_entry = next((d for d in ((cfg.get("UEFI") or {}).get("Drivers") or [])
                             if isinstance(d, dict) and d.get("Path") == "OpenNetworkBoot.efi"), None)
        if plugin_entry is None:
            problems.append("нет записи OpenNetworkBoot.efi в UEFI/Drivers")
        elif str(plugin_entry.get("Arguments") or "") != expected_args:
            problems.append(f"Arguments OpenNetworkBoot: {plugin_entry.get('Arguments')!r} != {expected_args!r}")
    if str(opts.dual_boot or "") in ("linux", "both") and "OpenLinuxBoot.efi" not in {str(x) for x in drivers}:
        problems.append("OpenLinuxBoot.efi не добавлен при dual_boot=linux")
    if (getattr(opts, "thunderbolt", False)
            and ((cfg.get("Kernel") or {}).get("Quirks") or {}).get("DisableIoMapper", True) is not False):
        problems.append("thunderbolt: DisableIoMapper не сброшен в false")
    args = str(((cfg.get("NVRAM") or {}).get("Add") or {}).get(
        "7C436110-AB2A-4BBB-A880-FE41995C9F82", {}).get("boot-args") or "")
    if opts.disable_dgpu and profile.dgpu and "-wegnoegpu" not in args:
        problems.append("нет -wegnoegpu при disable_dgpu")
    if opts.smbios_model:
        actual = str(((cfg.get("PlatformInfo") or {}).get("Generic") or {}).get("SystemProductName") or "")
        if actual != opts.smbios_model:
            problems.append(f"SMBIOS {actual} != {opts.smbios_model}")
    out["gui_problems"] = problems
    out["gui_ok"] = not problems

    # графика меню, звук загрузчика и recovery
    boot_assets = _check_boot_assets(target_dir, profile, target, cfg, opts)
    out.update(boot_assets)

    # USB-карта
    if opts.usb_toolbox:
        usb_problems, ports = _check_usb_map(cfg, oc)
        out["usbmap_problems"] = usb_problems
        out["usbmap_ports"] = ports
        cache = oc / "Kexts" / "UTBMap.kext" / "Contents" / "Info.plist"
        out["usbmap_cache"] = _file_sha256(cache) if cache.is_file() else ""
        out["usbmap_ok"] = ports > 0 and not usb_problems
    else:
        out["usbmap_ok"] = True
        out["usbmap_cache"] = ""

    # манифест
    report = verify_manifest(target_dir)
    out["manifest_ok"] = bool(report and report.ok)

    # ocvalidate
    ocv_tool = find_ocvalidate() or ensure_ocvalidate()
    if ocv_tool is None:
        out["ocvalidate_tool_missing"] = True
    ocv = run_ocvalidate(cfg_path, ocvalidate=ocv_tool)
    # Missing key — предупреждение схемы, а не блокирующая ошибка (см. ocvalidate.py).
    blocking = [e for e in ocv.errors
                if not e.lower().startswith(("missing key", "osbs:"))]
    out["ocvalidate_missing"] = [e for e in ocv.errors
                                 if e.lower().startswith(("missing key", "osbs:"))]
    if ocv.tool_missing:
        out["ocvalidate_tool_missing"] = True
    out["ocvalidate_ok"] = bool(ocv.ok and not blocking)
    out["ocvalidate_errors"] = list(blocking)
    out["ocvalidate_warnings"] = list(ocv.warnings)
    out["ocvalidate_schema"] = [e for e in ocv.schema_errors if e not in out["ocvalidate_missing"]]

    # структурный аудит
    issues = audit_efi(target_dir)
    out["audit_errors"] = [f"{i.code}: {i.title}" for i in issues if int(i.severity) == 2]
    out["audit_warnings"] = [f"{i.code}: {i.title}" for i in issues if int(i.severity) == 1]
    out["audit_info"] = [f"{i.code}: {i.title}" for i in issues if int(i.severity) == 0]

    # анализатор
    aissues = Analyzer(profile, target).analyze_folder(target_dir)
    out["analyzer_errors"] = [f"{i.code}: {i.title}" for i in aissues if int(i.severity) == 2]
    out["analyzer_warnings"] = [f"{i.code}: {i.title}" for i in aissues if int(i.severity) == 1]
    out["analyzer_info"] = [f"{i.code}: {i.title}" for i in aissues if int(i.severity) == 0]

    # итог
    hard: list[str] = []
    if not out["build_ok"]:
        hard.append("build_failed")
    if out["kexts_missing"]:
        hard.append("kexts_missing")
    if not out["gui_ok"]:
        hard.append("gui")
    if out["config_problems"]:
        hard.append("config_refs")
    if out["usbmap_problems"]:
        hard.append("usbmap_problems")
    if not out["menu_ok"]:
        hard.append("menu")
    if not out["audio_ok"]:
        hard.append("audio")
    if not out["recovery_ok"]:
        hard.append("recovery")
    if out["config_problems"]:
        hard.append("config_refs")
    if not out["usbmap_ok"]:
        hard.append("usbmap")
    if not out["manifest_ok"]:
        hard.append("manifest")
    if not out["ocvalidate_ok"]:
        hard.append("ocvalidate")
    if out["audit_errors"]:
        hard.append("audit_errors")
    if out["analyzer_errors"]:
        hard.append("analyzer_errors")
    if out["recovery_version"] == "":
        hard.append("recovery_version")
    out["hard_failures"] = hard
    out["ok"] = not hard
    return out


def run_case(case: dict, base_dir: Path, keep: bool = False) -> dict:
    name = case["name"]
    target_dir = base_dir / name
    if target_dir.exists():
        shutil.rmtree(target_dir, ignore_errors=True)
    target_dir.mkdir(parents=True, exist_ok=True)
    profile = case.get("profile")
    selection = case.get("selection")
    target = case["target"]
    started = time.time()
    res = None
    try:
        if profile is None:
            profile = build_profile(selection)
        opts = BuildOptions(
            usb_toolbox=bool(case.get("usb_toolbox", True)),
            gui_picker=bool(case.get("gui_picker", True)),
            target_macos=target,
            disable_sip=bool(case.get("disable_sip", True)),
            wifi_kext_mode=str(case.get("wifi_kext_mode", "itlwm")),
            themes=case.get("themes"),
            picker_variant=str(case.get("picker_variant", "")),
            netboot=case.get("netboot"),
            dual_boot=str(case.get("dual_boot", "")),
            thunderbolt=bool(case.get("thunderbolt", getattr(profile, "has_thunderbolt", False))),
            disable_dgpu=bool(case.get("disable_dgpu", False)),
            smbios_model=str(case.get("smbios_model", "")),
            audio_dxe=case.get("audio_dxe"),
            menu_font=str(case.get("menu_font", "")),
            boot_args=str(case.get("boot_args", "")),
            usb_ports=case.get("usb_ports"),
        )
        plan = BuildPlan(profile=profile, options=opts)
        res = EFIBuilder(plan).build(target_dir)
        out = validate_build(profile, target, target_dir, res, opts,
                             extra={"name": name, "kind": case.get("kind", ""),
                                    "mode": case.get("mode", ""),
                                    "elapsed": round(time.time() - started, 1)})
    except Exception as exc:
        out = {
            "name": name, "kind": case.get("kind", ""),
            "mode": case.get("mode", ""), "ok": False,
            "hard_failures": ["exception"],
            "exception": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc()[-2000:],
            "elapsed": round(time.time() - started, 1),
        }
    if not keep:
        shutil.rmtree(target_dir, ignore_errors=True)
    return out


def temp_base() -> Path:
    return Path(tempfile.mkdtemp(prefix="hackiclab-matrix-"))

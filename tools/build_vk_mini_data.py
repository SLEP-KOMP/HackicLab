"""Сборка data.js для VK Mini App из базы знаний HackicLab.

Запуск из корня репозитория:
    python tools/build_vk_mini_data.py

Файл ``vk-mini-app/data.js`` генерируется автоматически; правки в нём
перезаписываются при следующем запуске.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hackiclab.knowledge import (  # noqa: E402
    audio_layouts,
    chipsets,
    configs,
    manual_hw,
    motherboards,
    oc_platforms,
    smbios_support,
    thunderbolt,
)

OUT = ROOT / "vk-mini-app" / "data.js"


def cpu_groups() -> list[dict]:
    labels = {
        "intel_desktop": "Intel · настольные",
        "intel_laptop": "Intel · ноутбуки",
        "amd_desktop": "AMD · настольные",
        "amd_hedt": "AMD · HEDT / Threadripper",
        "amd_laptop": "AMD · APU / ноутбуки",
    }
    groups: list[dict] = []
    by_group: dict[str, list[dict]] = {}
    for option in manual_hw.CPU_OPTIONS:
        if option.vendor == "amd":
            maximum = oc_platforms.MAX_MACOS_AMD
        else:
            maximum = oc_platforms.MAX_MACOS_BY_GEN.get(option.generation, "Sequoia")
        by_group.setdefault(option.group, []).append({
            "id": option.key,
            "label": option.title,
            "vendor": option.vendor,
            "gen": option.generation,
            "platform": option.platform,
            "family": option.family,
            "codename": option.codename,
            "note": option.note,
            "max": maximum,
        })
    for key, label in labels.items():
        if by_group.get(key):
            groups.append({"label": label, "items": by_group[key]})
    return groups


INTEL_IGPU_KEYS = {
    "5916", "591b", "5917", "3ea0", "3e98", "9bca", "9bc4", "0166",
    "0416", "1916",
}
NAVI2_KEYS = {"73df", "73ff", "73ef", "73e3"}
APU_SPECS = {
    "vega-apu": {"kext": "NootedRed", "minMac": "Big Sur", "experimental": False},
    "rdna2-apu": {"kext": "Radeonized", "minMac": "Sequoia", "experimental": True},
    "rdna3-apu": {"kext": "NullArc", "minMac": "Tahoe", "experimental": True},
}


def gpu_groups() -> list[dict]:
    groups: dict[str, list[dict]] = {
        "auto": [],
        "intel": [],
        "apu": [],
        "amd": [],
        "unsupported": [],
    }
    for option in manual_hw.GPU_OPTIONS:
        item = {
            "id": option.key or "auto",
            "label": option.title,
            "vendor": option.vendor,
            "deviceId": option.device_id,
            "integrated": option.integrated,
            "note": option.note,
            "platform": option.platform,
            "status": "native",
            "kext": "",
            "minMac": "",
            "max": "Tahoe",
            "experimental": False,
            "hidden": bool(option.hidden),
        }
        if option.key == "":
            item["status"] = "auto"
            groups["auto"].append(item)
            continue
        if option.vendor == "intel":
            item["status"] = "igpu"
            groups["intel"].append(item)
            continue
        if option.key in APU_SPECS:
            spec = APU_SPECS[option.key]
            item.update(spec)
            item["status"] = "kext"
            groups["apu"].append(item)
            continue
        if option.vendor == "nvidia":
            item["status"] = "unsupported"
            item["max"] = "none"
            item["note"] = (
                "Драйверов для macOS нет; карту нужно отключить в BIOS или "
                "заменить на AMD."
            )
            groups["unsupported"].append(item)
            continue
        if option.hidden and option.vendor == "amd":
            item["status"] = "unsupported"
            item["max"] = "none"
            groups["unsupported"].append(item)
            continue
        if option.key == "6fdf":
            item["status"] = "patch"
            groups["amd"].append(item)
            continue
        if option.key in NAVI2_KEYS:
            item["status"] = "kext"
            item["kext"] = "NootRX"
            groups["amd"].append(item)
            continue
        groups["amd"].append(item)
    return [
        {"key": "auto", "label": "Без отдельной видеокарты (iGPU процессора)", "items": groups["auto"]},
        {"key": "intel", "label": "Встроенная графика Intel", "items": groups["intel"]},
        {"key": "apu", "label": "AMD APU (встроенная графика)", "items": groups["apu"]},
        {"key": "amd", "label": "AMD · дискретные", "items": groups["amd"]},
        {"key": "unsupported", "label": "Без драйвера macOS (для предупреждения)", "items": groups["unsupported"]},
    ]


def wifi_models() -> list[dict]:
    items: list[dict] = []
    for option in manual_hw.WIFI_MODELS:
        item = {
            "id": option.key or "none",
            "label": option.title,
            "family": option.family or "none",
            "max": option.max_macos or "",
            "bt": option.bt,
            "status": "kext",
            "kexts": [],
            "oclp": False,
            "cnvio": bool(option.family == "intel"
                           and option.key in ("intel-ax201", "intel-ax211", "intel-ax411")),
            "note": "",
        }
        if not option.family:
            item["status"] = "none"
        elif option.family == "intel":
            item["status"] = "kext"
            item["kexts"] = ["itlwm"]
            if option.bt == "intel":
                item["kexts"] += ["IntelBluetoothFirmware", "IntelBTPatcher", "BlueToolFixup"]
            item["note"] = (
                "itlwm + HeliPort работает на всех версиях; AirportItlwm "
                "доступен только до Sonoma 14.4."
            )
            if item["cnvio"]:
                item["note"] += " AX201/AX211/AX411 (CNVio2) требуют Intel PCH."
        elif option.family == "broadcom":
            if option.key in ("bcm94331cd", "bcm943224"):
                item["status"] = "legacy"
                item["note"] = "Нативно до Catalina; на новых macOS не заведётся."
                if option.bt == "broadcom":
                    item["kexts"] = ["AirportBrcmFixup", "BlueToolFixup",
                                     "BrcmPatchRAM3", "BrcmFirmwareData"]
            elif option.bt == "native":
                item["status"] = "native"
                item["oclp"] = True
                item["note"] = (
                    "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и "
                    "Sequoia — root patch OCLP Modern Wireless; на Tahoe — "
                    "отдельный root-патч."
                )
            else:
                item["status"] = "kext"
                item["oclp"] = True
                item["kexts"] = ["AirportBrcmFixup"]
                if option.bt == "broadcom":
                    item["kexts"] += ["BlueToolFixup", "BrcmPatchRAM3", "BrcmFirmwareData"]
                item["note"] = (
                    "Wi-Fi через AirportBrcmFixup; с Sonoma 14+ нужен root patch OCLP."
                )
        elif option.family == "atheros":
            item["status"] = "legacy"
            if option.max_macos == "Mojave":
                item["kexts"] = ["ATH9KFixup"]
                item["note"] = "До Mojave через ATH9KFixup; на новых macOS нужна замена."
            else:
                item["note"] = "Нативно до High Sierra; на новых macOS нужна замена."
        items.append(item)
    items += [
        {"id": "mediatek", "label": "MediaTek MT7921 / MT7922 / MT7925", "family": "unsupported",
         "max": "none", "bt": "", "status": "unsupported", "kexts": [], "oclp": False,
         "cnvio": False, "note": "Драйвера нет; нужна замена модуля или USB-адаптер."},
        {"id": "realtek", "label": "Realtek RTL8821 / 8822 / 8852", "family": "unsupported",
         "max": "none", "bt": "", "status": "unsupported", "kexts": [], "oclp": False,
         "cnvio": False, "note": "PCIe-карты не заводятся; только USB-пакет chris1111."},
        {"id": "qualcomm", "label": "Qualcomm Atheros QCA6174 / QCA9377", "family": "unsupported",
         "max": "none", "bt": "", "status": "unsupported", "kexts": [], "oclp": False,
         "cnvio": False, "note": "Штатного драйвера нет; только экспериментальный Ath10kMac."},
    ]
    return items


def ethernet_options() -> list[dict]:
    kext_by_key = {
        "rtl8111": "RealtekRTL8111",
        "rtl8125": "LucyRTL8125Ethernet",
        "rtl8100": "RealtekRTL8100",
        "i219": "IntelMausiEthernet",
        "i225": "AppleIGC",
        "i226": "AppleIGC",
        "i350": "AppleIGB",
        "intel-10g": "IntelLucy",
        "killer": "AtherosE2200Ethernet",
    }
    items: list[dict] = []
    for key, label in manual_hw.ETHERNET_OPTIONS:
        item = {
            "id": key or "none",
            "label": label,
            "kext": kext_by_key.get(key, ""),
            "note": "",
        }
        if key in ("i210", "i211"):
            item["kext"] = "AppleIGB"
            item["legacyKext"] = "AppleIntelI210Ethernet"
            item["note"] = "До Monterey — AppleIntelI210Ethernet, с Monterey — AppleIGB."
        elif key == "i350":
            item["note"] = "AppleIGB рассчитан на Monterey и новее."
        elif key == "i225" or key == "i226":
            item["note"] = "Часто требует отключения энергосбережения в BIOS."
        elif key == "rtl8125":
            item["note"] = "Для 2.5GbE используется LucyRTL8125Ethernet."
        items.append(item)
    return items


def touchpad_options() -> list[dict]:
    return [{"id": key, "label": label} for key, label in manual_hw.TOUCHPAD_OPTIONS]


def audio_options() -> list[dict]:
    items = [{"id": "", "label": "Не знаю / не проверял", "layout": None, "layouts": []}]
    for codec in sorted(audio_layouts.LAYOUTS):
        try:
            layout = audio_layouts.recommended(codec)
            layouts = list(audio_layouts.layouts_for(codec))
        except Exception:
            layout, layouts = None, []
        items.append({"id": codec, "label": codec, "layout": layout, "layouts": layouts})
    return items


def chipset_options() -> list[dict]:
    group_by_platform = {
        "intel": {
            "desktop": "Intel · настольные",
            "hedt": "Intel · HEDT и рабочие станции",
            "workstation": "Intel · HEDT и рабочие станции",
            "laptop": "Intel · ноутбуки",
        },
        "amd": {
            "desktop": "AMD · настольные",
            "hedt": "AMD · HEDT и рабочие станции",
            "workstation": "AMD · HEDT и рабочие станции",
            "laptop": "AMD · ноутбуки",
        },
    }
    items: list[dict] = []
    for chip in chipsets.CHIPSETS:
        items.append({
            "id": chip.key,
            "label": chip.name,
            "vendor": chip.vendor,
            "socket": chip.socket,
            "platform": chip.platform,
            "group": group_by_platform.get(chip.vendor, {}).get(chip.platform, chip.vendor),
            "cpu": chip.cpu,
            "note": chip.macos,
            "quirks": list(chip.quirks),
        })
    return items


def thunderbolt_data() -> dict:
    controllers = [{
        "id": "ctrl:" + model.key,
        "key": model.key,
        "label": model.name,
        "name": model.name,
        "status": model.status,
        "ids": list(model.ids),
        "ru": model.ru,
    } for model in thunderbolt.CONTROLLERS]
    cards = [{
        "id": "card:" + card.key,
        "key": card.key,
        "label": f"{card.vendor} {card.name}",
        "vendor": card.vendor,
        "name": card.name,
        "controller": card.controller,
        "generation": card.generation,
        "status": card.status,
        "ru": card.ru,
    } for card in thunderbolt.CARDS]
    boards = [{
        "id": "board:" + board.key,
        "key": board.key,
        "label": f"{board.vendor} {board.name}",
        "vendor": board.vendor,
        "name": board.name,
        "chipset": board.chipset_key,
        "socket": board.socket,
        "thunderbolt": board.thunderbolt,
        "controller": board.tb_controller,
        "status": board.tb_status,
        "ssdt": board.ssdt,
        "ru": board.ru,
    } for board in motherboards.BOARDS]
    requirements = [{"key": item.key, "text": item.ru}
                    for item in thunderbolt.REQUIREMENTS]
    return {
        "controllers": controllers,
        "cards": cards,
        "boards": boards,
        "requirements": requirements,
    }


def smbios_ranges() -> dict[str, dict[str, int]]:
    """Диапазоны моделей Mac в шкале VK Mini App: 0 — High Sierra, 8 — Tahoe."""
    order = ["High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
             "Ventura", "Sonoma", "Sequoia", "Tahoe"]
    def rank(name: str) -> int:
        bare = (name or "").replace("macOS ", "").strip()
        if bare in order:
            return order.index(bare)
        if bare in smbios_support.ORDER:
            return max(0, min(8, smbios_support.ORDER.index(bare) - smbios_support.ORDER.index("High Sierra")))
        return 0
    return {
        model: {"low": rank(low), "high": rank(high)}
        for model, (low, high) in smbios_support.SUPPORT.items()
    }


def build() -> dict:
    return {
        "meta": {
            "cpuCount": len(manual_hw.CPU_OPTIONS),
            "gpuCount": len(manual_hw.GPU_OPTIONS),
            "wifiCount": len(manual_hw.WIFI_MODELS),
            "ethernetCount": len(manual_hw.ETHERNET_OPTIONS),
            "chipsetCount": len(chipsets.CHIPSETS),
            "configCount": len(configs.CONFIGS),
            "buildCount": 718,
            "boardCount": len(motherboards.BOARDS),
            "tbControllerCount": len(thunderbolt.CONTROLLERS),
            "tbCardCount": len(thunderbolt.CARDS),
        },
        "cpuGroups": cpu_groups(),
        "gpuGroups": gpu_groups(),
        "wifiModels": wifi_models(),
        "ethernet": ethernet_options(),
        "touchpad": touchpad_options(),
        "audio": audio_options(),
        "chipsets": chipset_options(),
        "smbiosSupport": smbios_ranges(),
        "thunderbolt": thunderbolt_data(),
    }


def main() -> None:
    data = build()
    text = (
        "/* Файл собран автоматически: python tools/build_vk_mini_data.py.\n"
        "   Источник: hackiclab/knowledge (ручной выбор, чипсеты, платы, Thunderbolt). */\n"
        "var HACKICLAB_DATA = "
        + json.dumps(data, ensure_ascii=False, indent=2)
        + ";\n"
    )
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size} bytes, "
          f"CPU={data['meta']['cpuCount']} GPU={data['meta']['gpuCount']} "
          f"WiFi={data['meta']['wifiCount']} chipsets={data['meta']['chipsetCount']} "
          f"configs={data['meta']['configCount']}")


if __name__ == "__main__":
    main()

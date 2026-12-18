"""Проверка паритета VK Mini App с базой знаний HackicLab.

Запуск из корня репозитория:
    python tools/check_vk_mini.py

Сверяет сгенерированный ``vk-mini-app/data.js`` с hackiclab/knowledge:
списки CPU, GPU, Wi-Fi, Ethernet, чипсетов, Thunderbolt, SMBIOS-диапазоны.
Логика ``app.js`` проверяется в браузере/вручную; здесь — только данные.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hackiclab.knowledge import (  # noqa: E402
    chipsets,
    manual_hw,
    motherboards,
    smbios_support,
    thunderbolt,
)

DATA_JS = ROOT / "vk-mini-app" / "data.js"


def load_data() -> dict:
    text = DATA_JS.read_text(encoding="utf-8")
    prefix = "var HACKICLAB_DATA = "
    if prefix not in text:
        raise ValueError("data.js: не найдена переменная HACKICLAB_DATA")
    return json.loads(text.split(prefix, 1)[1].rstrip(";\n"))


def main() -> int:
    data = load_data()
    errors: list[str] = []

    def check(cond: bool, message: str) -> None:
        if not cond:
            errors.append(message)

    meta = data["meta"]
    check(meta["cpuCount"] == len(manual_hw.CPU_OPTIONS), "cpuCount")
    check(meta["gpuCount"] == len(manual_hw.GPU_OPTIONS), "gpuCount")
    check(meta["wifiCount"] == len(manual_hw.WIFI_MODELS), "wifiCount")
    check(meta["ethernetCount"] == len(manual_hw.ETHERNET_OPTIONS), "ethernetCount")
    check(meta["chipsetCount"] == len(chipsets.CHIPSETS), "chipsetCount")
    check(meta["boardCount"] == len(motherboards.BOARDS), "boardCount")
    check(meta["tbControllerCount"] == len(thunderbolt.CONTROLLERS), "tbControllerCount")
    check(meta["tbCardCount"] == len(thunderbolt.CARDS), "tbCardCount")

    cpu_ids = {item["id"] for group in data["cpuGroups"] for item in group["items"]}
    check(cpu_ids == {o.key for o in manual_hw.CPU_OPTIONS}, "cpu ids mismatch")
    gpu_ids = {item["id"] for group in data["gpuGroups"] for item in group["items"]}
    check(gpu_ids == {o.key or "auto" for o in manual_hw.GPU_OPTIONS}, "gpu ids mismatch")
    wifi_ids = {item["id"] for item in data["wifiModels"]}
    check(wifi_ids == {o.key or "none" for o in manual_hw.WIFI_MODELS}
          | {"mediatek", "realtek", "qualcomm"}, "wifi ids mismatch")
    eth_ids = {item["id"] for item in data["ethernet"]}
    check(eth_ids == {key or "none" for key, _ in manual_hw.ETHERNET_OPTIONS}, "ethernet ids mismatch")
    chip_ids = {item["id"] for item in data["chipsets"]}
    check(chip_ids == {c.key for c in chipsets.CHIPSETS}, "chipset ids mismatch")
    tb = data["thunderbolt"]
    check({x["key"] for x in tb["controllers"]} == {m.key for m in thunderbolt.CONTROLLERS}, "tb controllers")
    check({x["key"] for x in tb["cards"]} == {c.key for c in thunderbolt.CARDS}, "tb cards")
    check({x["key"] for x in tb["boards"]} == {b.key for b in motherboards.BOARDS}, "tb boards")

    order = ["High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
             "Ventura", "Sonoma", "Sequoia", "Tahoe"]

    def rank(name: str) -> int:
        bare = name.replace("macOS ", "").strip()
        if bare in order:
            return order.index(bare)
        if bare in smbios_support.ORDER:
            return max(0, min(8, smbios_support.ORDER.index(bare)
                              - smbios_support.ORDER.index("High Sierra")))
        return 0

    for model, (low, high) in smbios_support.SUPPORT.items():
        item = data["smbiosSupport"].get(model)
        check(item is not None, f"smbios range missing {model}")
        if item:
            check(item["low"] == rank(low) and item["high"] == rank(high),
                  f"smbios range {model}")

    # ключевые свежие данные 1.7.0.0 / 1.6.0.0
    wifi_by_id = {item["id"]: item for item in data["wifiModels"]}
    check(wifi_by_id["bcm4360"]["status"] == "native", "bcm4360 status")
    check(wifi_by_id["intel-ax201"]["cnvio"] is True, "ax201 cnvio")
    eth_by_id = {item["id"]: item for item in data["ethernet"]}
    check(eth_by_id["i350"]["kext"] == "AppleIGB", "i350 kext")
    check(eth_by_id["intel-10g"]["kext"] == "IntelLucy", "10g kext")
    check(eth_by_id["rtl8100"]["kext"] == "RealtekRTL8100", "rtl8100 kext")
    chip_by_id = {item["id"]: item for item in data["chipsets"]}
    for key in ("amd_b850", "amd_b840", "intel_b860", "intel_h810",
                "intel_x79", "amd_sp5", "amd_wrx90"):
        check(key in chip_by_id, f"chipset {key} missing")
    gpu_by_id = {item["id"]: item for group in data["gpuGroups"] for item in group["items"]}
    check(gpu_by_id["rdna2-apu"]["kext"] == "Radeonized", "rdna2 apu kext")
    check(gpu_by_id["rdna3-apu"]["kext"] == "NullArc", "rdna3 apu kext")
    check(gpu_by_id["73df"]["kext"] == "NootRX", "navi22 kext")

    if errors:
        print("ERRORS:")
        for message in errors:
            print(" -", message)
        return 1
    print(f"OK: CPU={meta['cpuCount']} GPU={meta['gpuCount']} WiFi={meta['wifiCount']} "
          f"Ethernet={meta['ethernetCount']} chipsets={meta['chipsetCount']} "
          f"TB={meta['tbControllerCount']}/{meta['tbCardCount']}/{meta['boardCount']} "
          f"configs={meta['configCount']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

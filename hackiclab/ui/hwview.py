"""Готовые строки карточки железа для интерфейса.

Отдельный модуль, потому что одинаковые строки нужны и на вкладке
«Сканирование», и в мастере быстрой сборки: подпись, значение и пояснение.
"""

from __future__ import annotations

import re
from typing import Optional

from ..i18n import tr
from ..scanner.models import HardwareProfile

_PLATFORM = {"laptop": "hw.platform.laptop", "desktop": "hw.platform.desktop",
             "mini": "hw.platform.mini", "workstation": "hw.platform.workstation"}

_VENDOR = {"intel": "Intel", "broadcom": "Broadcom", "atheros": "Atheros/Qualcomm",
           "realtek": "Realtek", "mediatek": "MediaTek", "amd": "AMD", "nvidia": "NVIDIA"}


def wifi_model(name: str, chipset: str = "") -> str:
    """Модель Wi-Fi из имени устройства: «MT7925» вместо общего «mediatek».

    Windows отдаёт полное имя адаптера («MediaTek Wi-Fi 7 MT7925 Wireless LAN
    Card»), поэтому модель вытаскиваем регуляркой, а вендора — из имени.
    """
    text = (name or "").strip()
    match = re.search(r"\b(MT\d{3,4}|AX\d{3,4}|AC\d{3,4}|BE\d{3,4}|BCM\d{4,5}|"
                      r"QCA\d{4}|RTL\d{4,5}|AR\d{4})\b", text, re.I)
    if match:
        return match.group(1).upper()
    low = text.lower()
    vendor = ""
    for key, label in _VENDOR.items():
        if key in low:
            vendor = label
            break
    if not vendor and chipset:
        vendor = _VENDOR.get(chipset.lower(), chipset.capitalize())
    return vendor


def _cpu_line(profile: HardwareProfile) -> tuple[str, str]:
    cpu = profile.cpu
    if not cpu or not cpu.name:
        return "—", ""
    bits = []
    if cpu.core_count:
        bits.append(f"{cpu.core_count}C/{cpu.thread_count or cpu.core_count}T")
    if cpu.generation:
        bits.append(f"gen {cpu.generation}")
    return cpu.name, " · ".join([b for b in bits if b])


def _gpu_line(profile: HardwareProfile) -> tuple[str, str]:
    parts = []
    for gpu in (profile.igpu, profile.dgpu):
        if gpu and gpu.name:
            label = gpu.name
            if gpu.device_id:
                label += f" [{gpu.device_id.upper()}]"
            parts.append(label)
    return ", ".join(parts) or "—", ""


def _audio_line(profile: HardwareProfile) -> tuple[str, str]:
    audio = profile.audio
    if not audio or not (audio.name or audio.codec):
        return "—", ""
    name = audio.name or audio.codec
    note = ""
    if audio.codec and audio.codec.lower() not in name.lower():
        note = audio.codec
    if audio.layout_id:
        note = (note + " · " if note else "") + f"layout {audio.layout_id}"
    return name, note


def _ethernet_line(profile: HardwareProfile) -> tuple[str, str]:
    net = profile.net
    name = net.eth_name or (net.eth_chipset.upper() if net.eth_chipset else "")
    if not name:
        return "—", ""
    note = net.eth_chipset if net.eth_name and net.eth_chipset else ""
    return name, note


def _supported_disabled(net) -> str:
    """Первый отключённый адаптер, для которого в macOS есть драйвер."""
    from ..knowledge.wifi_bt import is_unsupported
    for item in (getattr(net, "ignored_wifi", None) or []):
        name = (item or "").strip()
        if not name:
            continue
        if is_unsupported(_chipset_of(name), name):
            continue
        return name
    return ""


def _chipset_of(name: str) -> str:
    low = (name or "").lower()
    if "intel" in low:
        return "intel"
    if "broadcom" in low or "bcm" in low:
        return "broadcom"
    if "atheros" in low or "qualcomm" in low:
        return "atheros"
    if "realtek" in low:
        return "realtek"
    if "mediatek" in low:
        return "mediatek"
    return ""


def _wifi_line(profile: HardwareProfile) -> tuple[str, str]:
    net = profile.net
    model = wifi_model(net.wifi_name, net.wifi_chipset)
    if model in ("Broadcom", "Intel", "Atheros", "Realtek", "MediaTek"):
        # Общее имя вида «Broadcom 802.11ac Network Adapter»: точный чип
        # берём из PCI-ID (14e4:43a0 → BCM4360).
        pci = getattr(net, "wifi_pci_id", "") or ""
        if pci:
            from ..knowledge.pci_names import device_name
            chip = device_name(pci).split(" ")[0]
            if chip:
                model = chip
    name = net.wifi_name or model
    if not name:
        return "—", ""
    vendor = _VENDOR.get(net.wifi_chipset.lower(), net.wifi_chipset) if net.wifi_chipset else ""
    note = ""
    if vendor and vendor.lower() not in (net.wifi_name or "").lower():
        note = vendor
    if model and model.lower() not in (net.wifi_name or "").lower():
        note = f"{model} · {note}" if note else model
    try:
        from ..knowledge.wifi_bt import support as wifi_support
        info = wifi_support(net.wifi_name, net.wifi_chipset,
                            getattr(net, "wifi_pci_id", "") or "")
        if not info.get("supported", True):
            note = (note + " · " if note else "") + tr.t("hw.wifi.unsupported")
            alt = _supported_disabled(net)
            if alt:
                hint = tr.t("hw.wifi.enable_supported").format(name=alt)
                note = f"{note} · {hint}"
            else:
                # Windows помнит вынутую карту: подсказываем, но не выдаём её
                # за установленную.
                missing = [str(n).strip() for n in
                           (getattr(net, "missing_wifi", None) or []) if str(n).strip()]
                if missing:
                    note = f"{note} · " + tr.t("hw.wifi.missing").format(
                        name=missing[0])
        else:
            macos = str(info.get("macos") or "")
            if macos and info.get("key") not in (
                    "intel-iwx", "intel-iwm", "intel-iwn"):
                note = (note + " · " if note else "") + macos
        # Адаптер выбран для сборки, но сейчас выключен в Windows: сборка уже
        # рассчитана под него, пользователю остаётся включить карту.
        if getattr(net, "wifi_inactive", False):
            note = (note + " · " if note else "") + tr.t("hw.wifi.inactive")
        # Intel CNVio2 (AX201/AX211/AX411) работает только с Intel PCH:
        # на AMD-платформе карта не заведётся, даже через переходник.
        from ..knowledge.wifi_bt import needs_intel_cnvi
        cpu = getattr(profile, "cpu", None)
        vendor = (getattr(cpu, "vendor", "") or "").lower() if cpu is not None else ""
        if vendor and vendor != "intel" and needs_intel_cnvi(net.wifi_name):
            note = (note + " · " if note else "") + tr.t("hw.wifi.cnvio2")
    except Exception:
        pass
    return name, note


def _bt_line(profile: HardwareProfile) -> tuple[str, str]:
    net = profile.net
    if not net.has_bt and not net.bt_chipset:
        return "—", ""
    chip = (net.bt_chipset or "").lower()
    value = _VENDOR.get(chip, net.bt_chipset or ("Apple" if net.bt_native_apple else "—"))
    if net.bt_native_apple:
        return value, "hw.bt.native"
    try:
        from ..knowledge.wifi_bt import is_unsupported
        if is_unsupported(chip):
            return value, tr.t("hw.wifi.unsupported")
    except Exception:
        pass
    return value, ""


def _storage_line(profile: HardwareProfile) -> tuple[str, str]:
    storage = profile.storage
    kinds = []
    if storage.nvme_present:
        kinds.append("NVMe")
    if storage.sata_present:
        kinds.append("SATA")
    return " + ".join(kinds) or "—", ""


def hardware_rows(profile: Optional[HardwareProfile],
                  macos_target: str = "") -> list[dict]:
    """Строки карточки: ключ подписи, значение и пояснение."""
    if profile is None:
        return []
    rows: list[dict] = []

    def add(key: str, value: str, note: str = ""):
        if value:
            rows.append({"key": key, "value": value, "note": note})

    cpu_value, cpu_note = _cpu_line(profile)
    add("hw.cpu", cpu_value, cpu_note)
    gpu_value, gpu_note = _gpu_line(profile)
    add("hw.gpu", gpu_value, gpu_note)
    audio_value, audio_note = _audio_line(profile)
    add("hw.audio", audio_value, audio_note)
    eth_value, eth_note = _ethernet_line(profile)
    add("hw.ethernet", eth_value, eth_note)
    wifi_value, wifi_note = _wifi_line(profile)
    add("hw.wifi", wifi_value, wifi_note)
    bt_value, bt_note = _bt_line(profile)
    add("hw.bluetooth", bt_value, bt_note)
    storage_value, storage_note = _storage_line(profile)
    add("hw.storage", storage_value, storage_note)
    platform_key = _PLATFORM.get((profile.platform or "").lower(), "")
    if platform_key:
        add("hw.platform", tr_key(platform_key))
    board = f"{profile.board_vendor} {profile.board_name}".strip()
    if getattr(profile, "board_spoofed", False):
        add("hw.board", tr_key("hw.board.unknown"), tr_key("hw.board.spoofed"))
    else:
        board_note = ""
        try:
            from ..i18n import tr
            from ..knowledge import motherboards

            mb = motherboards.find_board(
                getattr(profile, "board_vendor", "") or "",
                getattr(profile, "board_name", "") or "")
            if mb is not None:
                board_note = motherboards.board_note(mb, tr.current)
        except Exception:
            board_note = ""
        add("hw.board", board or "—", board_note)
    try:
        from ..knowledge import chipsets

        chip = chipsets.for_profile(profile)
    except Exception:
        chip = None
    if chip is not None:
        # Пояснение к чипсету есть только на русском: в EN-интерфейсе
        # показываем само имя, чтобы не смешивать языки.
        note = ""
        try:
            from ..i18n import tr

            if tr.current == "ru":
                note = chipsets.note_for(profile)
        except Exception:
            note = ""
        add("hw.chipset", chip.name, note)
    if getattr(profile, "has_thunderbolt", False):
        try:
            from ..i18n import tr
            from ..knowledge import thunderbolt as tb

            raw = str(getattr(profile, "tb_model", "") or "")
            model = tb.find_model(raw)
            if model is not None:
                tb_value = model.name
                tb_note = model.en if tr.current == "en" else model.ru
            else:
                tb_value = raw or tr.t("build.thunderbolt_unknown")
                tb_note = ""
        except Exception:
            tb_value, tb_note = "", ""
        add("hw.thunderbolt", tb_value, tb_note)
    try:
        from ..knowledge.kexts import smbios_model_for
        model = smbios_model_for(profile, macos_target)
    except Exception:
        model = ""
    if model:
        # Подсказка «что это за модель и до какой macOS живёт»: SMBIOS —
        # самая частая причина непонятного поведения после сборки, поэтому
        # рядом с идентификатором сразу видно потолок системы.
        note = ""
        try:
            from ..i18n import tr
            from ..knowledge import mac_models

            note = mac_models.summary(model, english=tr.current != "ru")
        except Exception:
            note = ""
        add("hw.smbios", model, note)
    return rows


def tr_key(key: str) -> str:
    """Перевод ключа интерфейса (ленивый импорт, чтобы модуль был лёгким)."""
    from ..i18n import tr
    return tr.t(key)

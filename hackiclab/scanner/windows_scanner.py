"""Сканирование железа на Windows через WMI, PnP и PowerShell.

Данные берутся из CIM-классов, Win32_PnPEntity, реестра и вывода PowerShell;
затем разрозненные устройства сводятся в один HardwareProfile. Модуль
только читает систему и ничего не меняет.
"""

from __future__ import annotations

import re

from . import pci_paths
from .classify import (
    ALC_LAYOUTS,
    INTEL_IGPU_GENERATIONS,
    cpu_brand,
    detect_amd_gen,
    eth_chipset_from_name,
    infer_intel_gen,
    parse_intel_model,
)
from .models import (
    GPUInfo,
    HardwareProfile,
)
from .powershell import ps

# ALC codec по HD audio device-id (subsystem)
_ALC_BY_ID: dict[str, str] = {
    "10ec:0295": "ALC295",
    "10ec:0256": "ALC256",
    "10ec:0255": "ALC255",
    "10ec:0289": "ALC289",
    "10ec:0294": "ALC294",
    "10ec:0298": "ALC298",
    "10ec:0269": "ALC269",
    "10ec:0282": "ALC282",
    "10ec:0283": "ALC283",
    "10ec:1220": "ALC1220",
    "10ec:1200": "ALC1200",
    "10ec:0887": "ALC887",
    "10ec:0892": "ALC892",
    "10ec:0897": "ALC897",
}

_VIRTUAL_GPU = ("microsoft", "virtual", "remote", "parsec", "displaylink",
                "spacedesk", "vmware", "virtualbox", "citrix", "teamviewer",
                "idd", "meta")

#: Признаки виртуальной машины в Manufacturer/Model компьютера.
_VM_MARKERS = ("vmware", "virtualbox", "innotek", "qemu", "kvm", "xen",
               "hyper-v", "virtual machine", "bochs", "parallels")

#: Вендоры в SMBIOS, которые выставляют загрузчики хакинтоша.
_SPOOF_VENDORS = ("acidanthera", "opencore", "clover")

#: Product у подменённой платы — Apple board-id вида Mac-27AD2F918AE68F61.
_SPOOF_BOARD_ID = re.compile(r"mac-[0-9a-f]{8,}", re.IGNORECASE)


def is_spoofed_smbios(vendor: str, product: str) -> bool:
    """Windows, загруженный через OpenCore/Clover, показывает чужой SMBIOS.

    Загрузчик подменяет SMBIOS для любой системы, поэтому в Windows плата
    числится как «Acidanthera Mac-27AD2F918AE68F61» или «MacPro7,1» —
    реальную модель так не узнать.
    """
    v = (vendor or "").strip().lower()
    p = (product or "").strip()
    if any(marker in v for marker in _SPOOF_VENDORS):
        return True
    return bool(_SPOOF_BOARD_ID.fullmatch(p))


#: Wi-Fi-чипсеты, для которых в macOS нет драйвера ни в каком виде.
_WIFI_UNSUPPORTED = ("mediatek", "realtek")


def wifi_chipset_of(name: str) -> str:
    """Вендор Wi-Fi по имени адаптера Windows (с учётом базы моделей).

    База знает конкретные карты, поэтому «Killer 1650i» становится Intel,
    а «MT7925» — MediaTek, даже если в имени нет слова «Intel».
    """
    from ..knowledge.wifi_bt import find_adapter
    adapter = find_adapter(name)
    family = (adapter.family if adapter is not None else "").strip().lower()
    family_map = {
        "broadcom": "broadcom",
        "intel": "intel",
        "atheros": "atheros",
        "qualcomm atheros": "atheros",
        "mediatek": "mediatek",
        "realtek": "realtek",
    }
    if family in family_map:
        return family_map[family]
    low = (name or "").lower()
    if "killer" in low:
        return "intel"
    if "intel" in low:
        return "intel"
    if "broadcom" in low or "bcm" in low:
        return "broadcom"
    if "atheros" in low or "qualcomm" in low:
        return "atheros"
    if "realtek" in low:
        return "realtek"
    if "mediatek" in low or "mt79" in low:
        return "mediatek"
    return ""


def pick_wifi(enabled: list[str]) -> str:
    """Адаптер для сборки: поддерживаемый важнее первого в списке.

    Если включены два адаптера (например MediaTek и Broadcom), для macOS
    годится только Broadcom, и брать надо его, а не тот, что первым отдал
    Windows. Поддержка проверяется по базе wifi_bt: Intel BE200, QCA6174,
    Realtek и прочие без штатного драйвера пропускаются.
    """
    from ..knowledge.wifi_bt import is_unsupported
    names = [n.strip() for n in (enabled or []) if n and n.strip()]
    if not names:
        return ""
    for name in names:
        if not is_unsupported(wifi_chipset_of(name), name):
            return name
    return names[0]


def pick_wifi_with_inactive(enabled: list[str],
                            inactive: list[str]) -> tuple[str, bool]:
    """Адаптер для сборки и флаг «сейчас отключён в Windows».

    Сначала ищем поддерживаемый среди включённых. Если включённый адаптер без
    драйвера macOS (MediaTek/Realtek/Qualcomm), а среди отключённых есть
    поддерживаемый (Intel/Broadcom/Atheros) — берём его: пользователь включит
    карту, и сборка должна быть уже под неё. Поддерживаемый включённый важнее
    отключённых. Возвращает ``(имя, отключён_ли)``.
    """
    from ..knowledge.wifi_bt import is_unsupported
    w = pick_wifi(enabled)
    if w and not is_unsupported(wifi_chipset_of(w), w):
        return w, False
    for name in inactive or []:
        name = (name or "").strip()
        if not name or name == w:
            continue
        if not is_unsupported(wifi_chipset_of(name), name):
            return name, True
    return w, False


def _pnp_keys(value) -> tuple[str, str]:
    """Полный PNP id без экземпляра и укороченный VEN&DEV для сверки."""
    low = str(value or "").strip().lower()
    full = "\\".join(low.split("\\")[:2])
    m = re.search(r"ven_[0-9a-f]{4}&dev_[0-9a-f]{4}", low)
    return full, (m.group(0) if m else full)


def pci_id_from_pnp(value) -> str:
    """PNP-идентификатор -> «ven-dev»; пустая строка, если его нет."""
    from ..knowledge.pci_db import normalize

    m = re.search(r"ven_([0-9a-f]{4})&dev_([0-9a-f]{4})",
                  str(value or "").lower())
    return normalize(m.group(1), m.group(2)) if m else ""


def pci_family(pci_id: str) -> str:
    """Семейство Wi-Fi или Ethernet по «ven-dev»; пусто, если неизвестно."""
    from ..knowledge.pci_db import ethernet_family, wifi_family

    return wifi_family(pci_id) or ethernet_family(pci_id)


def _effective_vram(adapter_ram, pnp: str,
                    reg_vram: dict[str, int]) -> int:
    """Реальный объём VRAM: реестр важнее WMI, если он больше AdapterRAM."""
    vram = int(adapter_ram or 0)
    full, dev = _pnp_keys(pnp)
    real = reg_vram.get(full) or reg_vram.get(dev)
    return real if real and real > vram else vram


def _registry_vram_bytes() -> dict[str, int]:
    """Объём VRAM из реестра драйвера: PNP device id -> байты.

    WMI ``Win32_VideoController.AdapterRAM`` — 32-битное поле, поэтому карты
    на 6/8/16 ГБ показывают 4096 МБ или 0. Драйвер пишет реальный объём в
    ``HardwareInformation.qwMemorySize`` (REG_QWORD, Windows 10+), а старые
    драйверы — в ``HardwareInformation.MemorySize`` (REG_BINARY, 4/8 байт).
    Ключи сопоставляем по ``MatchingDeviceId`` (VEN/DEV/SUBSYS).
    """
    try:
        import winreg
    except Exception:
        return {}
    base = (r"SYSTEM\CurrentControlSet\Control\Class"
            r"\{4d36e968-e325-11ce-bfc1-08002be10318}")
    out: dict[str, int] = {}
    try:
        root = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base)
    except OSError:
        return out

    index = 0
    while True:
        try:
            sub = winreg.EnumKey(root, index)
        except OSError:
            break
        index += 1
        if not re.fullmatch(r"\d{4}", sub):
            continue
        try:
            key = winreg.OpenKey(root, sub)
        except OSError:
            continue
        with key:
            try:
                match = winreg.QueryValueEx(key, "MatchingDeviceId")[0]
            except OSError:
                continue
            size = 0
            for value in ("HardwareInformation.qwMemorySize",
                          "HardwareInformation.MemorySize"):
                try:
                    data = winreg.QueryValueEx(key, value)[0]
                except OSError:
                    continue
                if isinstance(data, int) and data > 0:
                    size = data
                elif isinstance(data, (bytes, bytearray)) and len(data) in (4, 8):
                    size = int.from_bytes(data, "little")
                if size > 0:
                    break
            if size > 0:
                full, dev = _pnp_keys(match)
                out[full] = size
                out[dev] = size
    return out


class WindowsScanner:
    """Собирает HardwareProfile текущего Windows-хоста."""

    def scan(self) -> HardwareProfile:
        p = HardwareProfile(host_os="windows")
        self._detect_system(p)
        # GPU идёт первым: в _detect_cpu есть уточнение поколения по device-id
        # iGPU, а p.igpu до _detect_gpus всегда пуст.
        self._detect_gpus(p)
        self._detect_cpu(p)
        self._detect_audio(p)
        self._detect_network(p)
        self._detect_storage(p)
        self._detect_peripherals(p)
        self._disable_gpu_for_vm(p)
        self._attach_pci_paths(p)
        return p

    # --- UEFI-пути устройств ---
    def _attach_pci_paths(self, p: HardwareProfile):
        """Дописывает PciRoot-пути аудио, Ethernet и Wi-Fi.

        Нужны для DeviceProperties: layout-id аудио и built-in для сетевых
        контроллеров (iMessage/App Store видят их как встроенные).
        """
        try:
            rows = pci_paths.collect()
        except Exception:
            return
        if not rows:
            return
        lookup = pci_paths.table(rows)

        def pick(*needles: str, prefer: tuple = ()):
            """Первый путь по подсказке; prefer — уточняющие слова для выбора."""
            for needle in needles:
                candidates = [row for row in rows
                              if needle and needle in str(row.get("name") or "").lower()]
                if not candidates:
                    continue
                for token in prefer:
                    for row in candidates:
                        if token in str(row.get("name") or "").lower():
                            return pci_paths.compose_path(str(row.get("id")), lookup)
                return pci_paths.compose_path(str(candidates[0].get("id")), lookup)
            return ""

        # Именно контроллер: «High Definition Audio Bus» — это HDMI-аудио
        # видеокарты, ему layout-id не нужен.
        audio_path = pick("high definition audio controller", "audio",
                          prefer=("controller",))
        if audio_path:
            p.audio.pci_path = audio_path

        eth_hint = (p.net.eth_name or "").lower()
        eth_needle = ""
        for token in ("i211", "i210", "i219", "i218", "i217", "i225", "i226",
                      "rtl8125", "rtl8111", "realtek", "gigabit", "ethernet"):
            if token in eth_hint:
                eth_needle = token
                break
        eth_path = pick(eth_needle, "gigabit", "ethernet") if eth_hint else ""
        if eth_path:
            p.net.eth_pci_path = eth_path

        wifi_path = pick("wireless", "802.11", "wi-fi", "wifi")
        if wifi_path:
            p.net.wifi_pci_path = wifi_path

        # Путь видеокарты нужен для инжекта device-id (RX 580 2048SP → 67DF).
        for gpu in (getattr(p, "dgpu", None), getattr(p, "igpu", None)):
            if gpu is None or getattr(gpu, "pci_path", ""):
                continue
            low = (gpu.name or "").lower()
            for token in ("radeon", "geforce", "intel(r) hd", "intel(r) uhd",
                          "intel(r) graphics", "graphics"):
                if token in low:
                    gpu.pci_path = pick(token)
                    break

    # --- system ---
    def _detect_system(self, p: HardwareProfile):
        env = ps.run(
            '(Get-CimInstance Win32_SystemEnclosure).ChassisTypes | ForEach-Object { $_.ToString() }'
        )
        laptop = {"8", "9", "10", "11", "12", "14"}
        desktop = {"3", "4", "5", "6", "7", "13", "15", "16", "17", "23"}
        chassis = re.findall(r"\d+", env)
        if any(t in laptop for t in chassis):
            p.platform = "laptop"
        elif any(t in desktop for t in chassis):
            p.platform = "desktop"
        else:
            # фолбэк по батарее (с фильтром UPS)
            batt = ps.run("(Get-CimInstance Win32_Battery).Name")
            p.platform = "laptop" if batt.strip() and "ups" not in batt.lower() else "desktop"

        board = ps.run_json(
            '(Get-CimInstance Win32_BaseBoard | Select-Object Manufacturer,Product | Select-Object -First 1) '
            '| ConvertTo-Json -Compress'
        )
        if isinstance(board, dict):
            vendor = str(board.get("Manufacturer") or "")
            name = str(board.get("Product") or "")
            if is_spoofed_smbios(vendor, name):
                # Плату не показываем: это SMBIOS от загрузчика, а не железо.
                p.board_vendor = ""
                p.board_name = ""
                p.board_spoofed = True
            else:
                p.board_vendor = vendor
                p.board_name = name
        bios = ps.run_json(
            '(Get-CimInstance Win32_BIOS | Select-Object SMBIOSBIOSVersion | Select-Object -First 1) '
            '| ConvertTo-Json -Compress'
        )
        if isinstance(bios, dict):
            p.bios_version = str(bios.get("SMBIOSBIOSVersion") or "")

        comp = ps.run_json(
            '(Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model) '
            '| ConvertTo-Json -Compress'
        )
        if isinstance(comp, dict):
            # HypervisorPresent = True бывает и на живом ПК с включённой
            # VBS/Hyper-V, поэтому ВМ определяем по вендору и модели.
            desc = f"{comp.get('Manufacturer') or ''} {comp.get('Model') or ''}".lower()
            for marker in _VM_MARKERS:
                if marker in desc:
                    p.virtual_machine = marker
                    break

    # --- CPU ---
    def _detect_cpu(self, p: HardwareProfile):
        raw = ps.run_json(
            '(Get-CimInstance Win32_Processor | Select-Object -First 1 '
            '-Property Name,NumberOfCores,NumberOfLogicalProcessors,VirtualizationFirmwareEnabled) '
            '| ConvertTo-Json -Compress'
        )
        if not isinstance(raw, dict):
            return
        name = str(raw.get("Name") or "").strip()
        p.cpu.name = name
        low = name.lower()
        p.cpu.vendor = "intel" if "intel" in low else ("amd" if "amd" in low else "")
        try:
            p.cpu.core_count = int(raw.get("NumberOfCores") or 0)
            p.cpu.thread_count = int(raw.get("NumberOfLogicalProcessors") or 0)
        except (TypeError, ValueError):
            pass
        p.cpu.brand = cpu_brand(name)

        mnum = re.search(r"(?:ryzen|core |xeon |athlon )[\w\s\-]*?(\d{3,5}[a-z]*|ultra\s+?\d+[a-z]*)", name, re.I)
        if mnum:
            p.cpu.model_number = mnum.group(1).strip()

        if p.cpu.vendor == "intel":
            gen, codename = parse_intel_model(name)
            p.cpu.generation, p.cpu.codename = gen, codename
            # GPU dev-id — иногда точнее, чем название
            if p.igpu and p.igpu.device_id.lower() in INTEL_IGPU_GENERATIONS:
                g, c, oc = INTEL_IGPU_GENERATIONS[p.igpu.device_id.lower()]
                p.cpu.generation, p.cpu.codename, p.cpu.oc_platform = g, c, oc
            if not p.cpu.generation:
                g, c, oc = infer_intel_gen(name)
                if g:
                    p.cpu.generation, p.cpu.codename, p.cpu.oc_platform = g, c, oc
            if not p.cpu.oc_platform:
                p.cpu.oc_platform = p.cpu.codename
        elif p.cpu.vendor == "amd":
            fam, cn, oc = detect_amd_gen(name)
            p.cpu.generation, p.cpu.codename, p.cpu.oc_platform = fam, cn, oc

    # --- GPU ---
    def _detect_gpus(self, p: HardwareProfile):
        raw = ps.run_json(
            '(Get-CimInstance Win32_VideoController | '
            'Select-Object Name,PNPDeviceID,AdapterRAM) | ConvertTo-Json -Compress'
        )
        controllers = []
        if isinstance(raw, dict):
            controllers = [raw]
        elif isinstance(raw, list):
            controllers = raw

        entries = []
        reg_vram = _registry_vram_bytes()
        for c in controllers:
            if not isinstance(c, dict):
                continue
            name = str(c.get("Name") or "").strip()
            pnp = str(c.get("PNPDeviceID") or "")
            if not name and pnp:
                m = re.search(r"VEN_([0-9A-Fa-f]{4})&DEV_([0-9A-Fa-f]{4})", pnp)
                if m:
                    name = f"PCI Device {m.group(1)}:{m.group(2)}"
            vram = _effective_vram(c.get("AdapterRAM") or 0, pnp, reg_vram)
            entries.append({
                "name": name,
                "pnp": pnp,
                "vram": vram,
            })

        igpu, dgpu = self._classify_gpus(entries)
        p.igpu, p.dgpu = igpu, dgpu

    def _classify_gpus(self, entries: list[dict]):
        igpu = dgpu = None
        for e in entries:
            name = e["name"]
            dev = e["pnp"]
            low = name.lower()
            if any(k in low for k in _VIRTUAL_GPU):
                continue
            ven = re.search(r"VEN_([0-9A-Fa-f]{4})", dev)
            vid = ven.group(1).lower() if ven else ""
            di = re.search(r"DEV_([0-9A-Fa-f]{4})", dev)
            did = di.group(1).lower() if di else ""
            try:
                vram = int(e["vram"] // (1024 * 1024)) if e["vram"] else 0
            except Exception:
                vram = 0

            if "intel" in low or vid == "8086":
                if igpu is None:
                    igpu = GPUInfo(name=name, vendor="intel", device_id=did,
                                   is_integrated=True, vram_mb=vram)
            elif vid == "1002" or "radeon" in low or "amd" in low:
                if dgpu is None and ("x" in low or "radeon" in low or "vega" in low or re.search(r"\brx\b", low)):
                    dgpu = GPUInfo(name=name, vendor="amd", device_id=did,
                                   is_integrated=False, vram_mb=vram)
                elif igpu is None and ("amd" in low or "radeon" in low):
                    igpu = GPUInfo(name=name, vendor="amd", device_id=did,
                                   is_integrated=True, vram_mb=vram)
            elif (vid in ("10de", "10b4") or "nvidia" in low or "geforce" in low) and dgpu is None:
                dgpu = GPUInfo(name=name, vendor="nvidia", device_id=did,
                               is_integrated=False, vram_mb=vram)
        return igpu, dgpu

    # --- audio ---
    def _detect_audio(self, p: HardwareProfile):
        raw = ps.run(
            "(Get-CimInstance Win32_SoundDevice | ForEach-Object { $_.Name }) -join '||'"
        )
        devices = [d.strip() for d in raw.split("||") if d.strip()]
        if not devices:
            return
        _NOT = ("nvidia", "steam", "virtual", "usb", "bluetooth", "hdmi",
                "displayport", "display audio", "streaming", "focusrite",
                "webcam", "camera", "monitor", "dp audio", "smart sound")
        best = next((d for d in devices if re.search(r"ALC\d{3,4}", d, re.I)), "")
        if not best:
            best = next((d for d in devices if "realtek" in d.lower()), "")
        if not best:
            best = next((d for d in devices if not any(k in d.lower() for k in _NOT)), "")
        if not best:
            best = devices[0]

        p.audio.name = best
        m = re.search(r"ALC(\d{3,4})", best.upper())
        codec = f"ALC{m.group(1)}" if m else ""
        if not codec:
            codec = self._hda_codec_windows()
        if not codec and "realtek" in best.lower():
            codec = "Realtek"
        p.audio.codec = codec
        if codec in ALC_LAYOUTS:
            from ..knowledge.audio_layouts import recommended
            p.audio.layout_candidates = list(ALC_LAYOUTS[codec])
            p.audio.layout_id = recommended(codec)

    def _hda_codec_windows(self) -> str:
        raw = ps.run(
            "(Get-PnpDevice | Where-Object { $_.InstanceId -match 'HDAUDIO.*VEN_10EC' } | "
            "Select-Object -ExpandProperty InstanceId) -join '||'"
        )
        for iid in raw.split("||"):
            m = re.search(r"VEN_10EC&DEV_([0-9A-Fa-f]{4})", iid)
            if m:
                model = m.group(1).lstrip("0") or "0"
                return f"ALC{model}"
        return ""

    # --- network ---
    def _detect_network(self, p: HardwareProfile):
        raw = ps.run("""
            $nic = Get-NetAdapter -Physical -ErrorAction SilentlyContinue | Where-Object {
                $_.InterfaceDescription -notmatch 'Wi-Fi|Wireless|WiFi|802.11|Bluetooth'
            } | Select-Object -First 1
            "$($nic.PnPDeviceID)|$($nic.InterfaceDescription)"
        """)
        eth_pnp, _, eth_name = raw.strip().partition("|")
        eth = eth_name.strip()
        p.net.eth_name = eth
        p.net.eth_chipset = eth_chipset_from_name(eth)
        p.net.eth_pci_id = pci_id_from_pnp(eth_pnp)
        if not p.net.eth_chipset and p.net.eth_pci_id:
            p.net.eth_chipset = pci_family(p.net.eth_pci_id)
        if not p.net.eth_name and p.net.eth_pci_id:
            from ..knowledge.pci_names import device_name

            p.net.eth_name = device_name(p.net.eth_pci_id)

        # Wi-Fi: среди включённых физических адаптеров берём поддерживаемый
        # (Intel/Broadcom/Atheros), даже если рядом включён MediaTek/Realtek:
        # для них в macOS драйвера нет, и сборка должна опираться на рабочий.
        wifi = ps.run("""
            Get-CimInstance Win32_NetworkAdapter | Where-Object {
                $_.NetEnabled -eq $true -and $_.PhysicalAdapter -eq $true -and
                $_.Name -match 'Wi-Fi|Wireless|WiFi|802.11|WLAN|ac' -and
                $_.Name -notmatch 'Virtual|Wi-Fi Direct'
            } | ForEach-Object { "$($_.PNPDeviceID)|$($_.Name)" }
        """)
        pairs = [line.strip().partition("|")[::2] for line in wifi.splitlines()
                 if line.strip() and "|" in line]
        enabled_names = [name for _, name in pairs]
        # Отключённые, но физически установленные адаптеры: Device Manager
        # показывает их как Disabled/Error, а Win32_NetworkAdapter — как
        # NetEnabled=False. Такую карту пользователь может включить, поэтому
        # она годится для сборки. PnP отдаёт InstanceId даже без драйвера.
        disabled_raw = ps.run("""
            Get-PnpDevice -PresentOnly -Class Net -ErrorAction SilentlyContinue | Where-Object {
                $_.FriendlyName -match 'Wi-Fi|Wireless|WiFi|802.11|WLAN|ac' -and
                $_.FriendlyName -notmatch 'Virtual|Wi-Fi Direct' -and
                $_.Status -ne 'OK'
            } | ForEach-Object { "$($_.InstanceId)|$($_.FriendlyName)" }
        """)
        inactive_pairs = [line.strip().partition("|")[::2]
                          for line in disabled_raw.splitlines()
                          if line.strip() and "|" in line]
        inactive_names = [name for _, name in inactive_pairs]

        # Вынутые карты Windows помнит как «невидимые» узлы (Present=False):
        # запись есть, железа нет. Для сборки они не годятся, но знание о них
        # полезно — пользователь мог забыть, что карта вытащена.
        ghost_raw = ps.run("""
            Get-PnpDevice -Class Net -ErrorAction SilentlyContinue | Where-Object {
                (-not $_.Present) -and $_.InstanceId -match '^PCI\\\\' -and
                $_.FriendlyName -match 'Wi-Fi|Wireless|WiFi|802.11|WLAN|ac' -and
                $_.FriendlyName -notmatch 'Virtual|Wi-Fi Direct'
            } | ForEach-Object { "$($_.InstanceId)|$($_.FriendlyName)" }
        """)
        from ..knowledge.pci_names import device_name

        for line in ghost_raw.splitlines():
            pnp, _, name = line.strip().partition("|")
            name = name.strip()
            if not name:
                continue
            model = device_name(pci_id_from_pnp(pnp))
            label = f"{name} ({model.split()[0]})" if model else name
            if label not in p.net.missing_wifi:
                p.net.missing_wifi.append(label)

        # Сборка должна опираться на поддерживаемый адаптер, даже если сейчас
        # он отключён в Windows: пользователь включит его, а включённый
        # MediaTek/Realtek всё равно без драйвера macOS. Если активный адаптер
        # уже поддерживается, его не трогаем.
        w, inactive = pick_wifi_with_inactive(enabled_names, inactive_names)
        p.net.wifi_inactive = inactive
        p.net.wifi_name = w
        p.net.wifi_pci_id = ""
        for pnp, name in (inactive_pairs if inactive else pairs):
            if name == w:
                p.net.wifi_pci_id = pci_id_from_pnp(pnp)
                break
        p.net.ignored_wifi = list(dict.fromkeys([
            *[n for n in enabled_names if n != w],
            *[n for n in inactive_names if n != w],
        ]))
        p.net.wifi_chipset = wifi_chipset_of(w) or pci_family(p.net.wifi_pci_id)
        if not p.net.wifi_name and p.net.wifi_pci_id:
            from ..knowledge.pci_names import device_name

            p.net.wifi_name = device_name(p.net.wifi_pci_id)
        if not p.net.wifi_chipset:
            # fallback: intel wifi по известным DEV-вентам (только активные)
            ids = "0070|0074|4070|2723|2725|0094"
            fallback = ps.run(
                f"(Get-PnpDevice -PresentOnly -Status OK | Where-Object {{ $_.InstanceId -match 'PCI\\\\VEN_8086&DEV_({ids})' }} | Select-Object -First 1).InstanceId"
            )
            if fallback.strip():
                p.net.wifi_chipset = "intel"
                p.net.wifi_pci_id = pci_id_from_pnp(fallback)
                p.net.wifi_name = p.net.wifi_name or "Intel WiFi (без драйвера)"

        # Bluetooth: активный физический адаптер + детект нативного Apple BT
        bt_native = ps.run("""
            $c = Get-PnpDevice -ErrorAction SilentlyContinue | Where-Object {
                $_.Class -eq 'Bluetooth' -and $_.Status -eq 'OK' -and
                $_.InstanceId -match 'VID_05AC'
            } | Select-Object -First 1
            if ($c) { 'yes' } else { 'no' }
        """)
        try:
            p.net.bt_native_apple = bt_native.strip().lower() == "yes"
        except Exception:
            p.net.bt_native_apple = False
        bt = ps.run("""
            $c = Get-PnpDevice -ErrorAction SilentlyContinue | Where-Object {
                $_.Class -eq 'Bluetooth' -and $_.Status -eq 'OK'
            } | Measure-Object
            $c.Count
        """)
        try:
            p.net.has_bt = int(bt.strip() or 0) > 0
        except Exception:
            p.net.has_bt = False
        # Вендор BT-модуля: строка обзора раньше оставалась пустой, хотя
        # адаптер есть. Берём физическое устройство (USB/PCI), а не
        # служебные перечислители Microsoft.
        bt_name = ps.run("""
            $c = Get-PnpDevice -ErrorAction SilentlyContinue | Where-Object {
                $_.Class -eq 'Bluetooth' -and $_.Status -eq 'OK' -and
                $_.InstanceId -match '^(USB|PCI)\\\\'
            } | Select-Object -First 1
            $c.FriendlyName
        """)
        bt_low = (bt_name or "").strip().lower()
        if p.net.bt_native_apple or "apple" in bt_low or "broadcom" in bt_low:
            p.net.bt_chipset = "broadcom"
        elif "intel" in bt_low:
            p.net.bt_chipset = "intel"
        elif "mediatek" in bt_low:
            p.net.bt_chipset = "mediatek"
        elif "realtek" in bt_low:
            p.net.bt_chipset = "realtek"
        elif "atheros" in bt_low or "qualcomm" in bt_low:
            p.net.bt_chipset = "atheros"

    # --- storage ---
    def _detect_storage(self, p: HardwareProfile):
        raw = ps.run(
            "$d = Get-PhysicalDisk; "
            "$n = ($d | Where-Object { $_.BusType -eq 'NVMe' } | Measure-Object).Count; "
            "$s = ($d | Where-Object { $_.BusType -eq 'SATA' } | Measure-Object).Count; "
            "\"$n|$s\""
        )
        parts = [part.strip() for part in str(raw or "").split("|")]
        try:
            p.storage.nvme_present = int(parts[0] or 0) > 0
        except (IndexError, ValueError):
            p.storage.nvme_present = False
        try:
            p.storage.sata_present = int(parts[1] or 0) > 0
        except (IndexError, ValueError):
            p.storage.sata_present = False
        self._detect_controllers(p)

    def _detect_controllers(self, p: HardwareProfile):
        """SATA/USB-контроллеры без драйвера macOS (база knowledge/pci_db)."""
        from ..knowledge.pci_db import is_unsupported_sata, is_unsupported_usb

        sata = ps.run("""
            Get-PnpDevice -PresentOnly -Status OK -Class SCSIAdapter |
            ForEach-Object { "$($_.InstanceId)|$($_.FriendlyName)" }
        """)
        usb = ps.run("""
            Get-PnpDevice -PresentOnly -Status OK -Class USB |
            ForEach-Object { "$($_.InstanceId)|$($_.FriendlyName)" }
        """)
        p.sata_unsupported = self._unsupported(sata, is_unsupported_sata)
        p.usb_unsupported = self._unsupported(usb, is_unsupported_usb)

    @staticmethod
    def _unsupported(raw: str, check) -> list[str]:
        """Строки «ven-dev (имя)» для устройств, которых нет в драйверах macOS."""
        out: list[str] = []
        for line in str(raw or "").splitlines():
            pnp, _, name = line.strip().partition("|")
            dev = pci_id_from_pnp(pnp)
            if not dev or not check(dev):
                continue
            item = f"{dev} ({name.strip()})" if name.strip() else dev
            if item not in out:
                out.append(item)
        return out

    # --- peripherals (touchpad, thunderbolt) ---
    def _detect_peripherals(self, p: HardwareProfile):
        # Thunderbolt бывает и на десктопе (карты GC-Titan Ridge и т.п.),
        # поэтому ищем его до ветки про ноутбук.
        self._detect_thunderbolt(p)
        if p.platform == "desktop":
            p.has_touchpad = False
            p.touchpad_type = "none"
        else:
            i2c = ps.run(
                "(Get-PnpDevice -PresentOnly -Status OK | Where-Object { "
                "$_.Class -eq 'HIDClass' -and ($_.InstanceId -match 'I2C' -or "
                "$_.FriendlyName -match 'I2C HID') } | Measure-Object).Count")
            # I2C HID (Precision TouchPad) в Windows виден на ACPI-устройстве
            # с _CID PNP0C50, даже если в InstanceId нет слова I2C.
            pnp0c50 = ps.run(
                "(Get-ChildItem 'HKLM:\\SYSTEM\\CurrentControlSet\\Enum\\ACPI' "
                "-ErrorAction SilentlyContinue | Where-Object { "
                "(Get-ItemProperty $_.PSPath -ErrorAction SilentlyContinue).CompatibleIDs "
                "-contains 'PNP0C50' } | Measure-Object).Count")
            try:
                has_i2c = (int(i2c.strip() or 0) > 0
                           or int(pnp0c50.strip() or 0) > 0)
            except Exception:
                has_i2c = False
            if has_i2c:
                p.has_touchpad = True
                p.touchpad_type = "i2c"
            elif p.platform == "laptop":
                # Тачпад ноутбука обычно есть, даже если Windows не показал
                # его как I2C HID; без него не подберётся VoodooPS2Controller.
                p.has_touchpad = True
                p.touchpad_type = "ps2"
            else:
                p.has_touchpad = False
                p.touchpad_type = "none"

    def _detect_thunderbolt(self, p: HardwareProfile):
        """Контроллер Thunderbolt и его модель по PCI ID (база knowledge)."""
        ids = ps.run("""
            Get-PnpDevice -PresentOnly -Status OK | Where-Object {
                $_.InstanceId -match 'VEN_8086&DEV_(15EA|15EB|15EF|15F0|15D2|15D3|15D4|15D9|1136|1137|1138|15C0|15C1)'
            } | ForEach-Object { $_.InstanceId }
        """)
        found = [line.strip() for line in (ids or "").splitlines() if line.strip()]
        # Устройство Thunderbolt может быть скрыто до авторизации — тогда
        # смотрим хотя бы наличие одноимённого устройства.
        if not found:
            presence = ps.run(
                "(Get-PnpDevice -PresentOnly | Where-Object { "
                "$_.FriendlyName -match 'Thunderbolt' } | Measure-Object).Count")
            try:
                p.has_thunderbolt = int(presence.strip() or 0) > 0
            except Exception:
                p.has_thunderbolt = False
            return
        p.has_thunderbolt = True
        try:
            from ..knowledge.thunderbolt import find_controller, model_name
            model = find_controller(found)
            p.tb_model = model_name(model)
        except Exception:
            p.tb_model = ""

    def _disable_gpu_for_vm(self, p: HardwareProfile):
        if p.virtual_machine:
            p.igpu = None
            p.dgpu = None


def scan_hardware() -> HardwareProfile:
    """Главная точка входа: сканирует текущий хост и возвращает профиль."""
    return WindowsScanner().scan()

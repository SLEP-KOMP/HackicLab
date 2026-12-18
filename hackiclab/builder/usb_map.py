"""Автоматическое построение карты USB-портов (UTBMap.kext).

Порты берутся из двух независимых источников (по порядку):
  1) usbdump.exe из USBToolBox (Windows) — живая топология корневых хабов:
     индексы портов, скорость, поддерживаемые протоколы, Type-C и companion.
  2) DSDT из прошивки — каждый физический порт объявлен в ACPI устройствами
     с _ADR (индекс порта) и _UPC (подключаемость + тип коннектора).
     Разбираем декомпилированный через iasl DSL: запасной путь, когда
     usbdump недоступен (нет сети или exe).

Результат — Info.plist карты (plist-only бандл UTBMap.kext), который кладётся
в EFI/OC/Kexts. usbdump даёт реальную топологию и типы портов, DSDT —
статическое описание портов, если usbdump не запустился.
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Optional

from .. import USER_AGENT
from ..proc import run as hidden_run

MAP_BUNDLE_IDENTIFIER = "com.dhinakg.USBToolBox.map"
DRIVER_BUNDLE_IDENTIFIER = "com.dhinakg.USBToolBox.kext"
MAX_PORTS_PER_CONTROLLER = 15  # размер таблицы персон AppleUSBXHCI

TYPE_USB_A = 0
TYPE_INTERNAL = 255

_INFO_PLIST_TEMPLATE = {
    "CFBundleDevelopmentRegion": "English",
    "CFBundleGetInfoString": "v1.1",
    "CFBundleIdentifier": MAP_BUNDLE_IDENTIFIER,
    "CFBundleInfoDictionaryVersion": "6.0",
    "CFBundleName": "UTBMap",
    "CFBundlePackageType": "KEXT",
    "CFBundleShortVersionString": "1.1",
    "CFBundleSignature": "????",
    "CFBundleVersion": "1.1",
    "IOKitPersonalities": {},
    "OSBundleRequired": "Root",
}

_DEVICE_OPEN_RE = re.compile(r"Device\s*\(([A-Za-z0-9_^\\.]{1,10})\)\s*\{")
_ADR_NAME_RE = re.compile(r"Name\s*\(_ADR,\s*([^,\)]+)\)")
_ADR_METHOD_RETURN_RE = re.compile(r"Method\s*\(_ADR\b.*?Return\s*\(([^)]+)\)", re.DOTALL)
_UPC_PRESENT_RE = re.compile(r"(?:Name|Method)\s*\(_UPC\b")
# iasl ставит комментарий между Package (...) и «{»: без него регулярка не
# находила ни одного _UPC, и все порты из DSDT получали тип USB-A по умолчанию.
_UPC_NAME_PKG_RE = re.compile(
    r"Name\s*\(_UPC,\s*Package\s*\([^)]*\)(?:\s*//[^\n]*)?\s*\{(.*?)\}",
    re.DOTALL,
)

#: Байт PortConnectorType из ACPI _UPC -> UsbConnector USBToolBox.
#: В прошивках AMD 0x03 часто означает обычный USB-A, 0x0A — Type-C.
_ACPI_UPC_CONNECTOR = {
    0x00: TYPE_USB_A,
    0x03: TYPE_USB_A,
    0x04: 3,       # USB 3.0 Type-A
    0x08: 9,       # Type-C
    0x09: 9,       # USB 3.0 Type-C
    0x0A: 9,       # Type-C (AMD DSDT)
    0xFF: TYPE_INTERNAL,
}

_HUB_WRAPPER_NAMES = {"RHUB", "RHB", "HUBN", "HUB0", "HUB1", "HUBP"}


# ---------------------------------------------------------------------------
# Разбор ACPI
# ---------------------------------------------------------------------------

def _acpi_int(raw: str) -> Optional[int]:
    raw = raw.strip().rstrip(",").strip()
    low = raw.lower()
    if low == "zero":
        return 0
    if low == "one":
        return 1
    try:
        return int(raw, 0)
    except ValueError:
        return None


def _iter_device_blocks(text: str) -> list:
    """Все блоки `Device (NAME) { ... }` в декомпилированном ASL.

    Возвращает dict-и с путём устройства (кортеж предков) и телом блока.
    """
    device_starts = {m.end() - 1: m.group(1) for m in _DEVICE_OPEN_RE.finditer(text)}
    open_stack = []  # (индекс открывающей скобки, имя устройства или None)
    path_stack = []
    blocks = []
    for i, ch in enumerate(text):
        if ch == "{":
            name = device_starts.get(i)
            open_stack.append((i, name))
            if name:
                path_stack.append(name)
        elif ch == "}":
            if not open_stack:
                continue
            start_i, name = open_stack.pop()
            if name:
                blocks.append({"name": name, "path": tuple(path_stack),
                               "body": text[start_i + 1:i]})
                path_stack.pop()
    return blocks


def _leaf_port_blocks(blocks: list) -> list:
    """Листовые блоки (без вложенных Device), объявляющие _UPC.

    Так отсекаются контроллеры/хабы, у которых _ADR — это PCI-адрес, а не
    индекс порта, и посторонние устройства с _ADR (слоты, GPIO).
    """
    container_paths = {b["path"][:-1] for b in blocks if len(b["path"]) > 1}
    return [b for b in blocks
            if b["path"] not in container_paths and _UPC_PRESENT_RE.search(b["body"])]


def _port_index(body: str) -> Optional[int]:
    m = _ADR_NAME_RE.search(body)
    if m:
        return _acpi_int(m.group(1))
    m = _ADR_METHOD_RETURN_RE.search(body)
    if m:
        return _acpi_int(m.group(1))
    return None


def _port_connector_type(body: str) -> Optional[int]:
    """Тип коннектора из статического `Name (_UPC, Package {...})`.

    `Method (_UPC, ...)` может считать значение в рантайме — такие порты
    всё равно попадут в карту, но с типом USB-A по умолчанию.
    Возвращается значение UsbConnector для USBToolBox, а не сырой байт ACPI.
    """
    m = _UPC_NAME_PKG_RE.search(body)
    if not m:
        return None
    raw_body = re.sub(r"//[^\n]*", "", m.group(1))
    parts = [p.strip() for p in raw_body.split(",") if p.strip()]
    if len(parts) < 2:
        return None
    code = _acpi_int(parts[1])
    if code is None:
        return None
    return _ACPI_UPC_CONNECTOR.get(code)


def parse_dsdt_ports(dsl_text: str) -> dict:
    """Текст DSL -> {имя контроллера: [описание портов]}."""
    blocks = _iter_device_blocks(dsl_text)
    ports_by_parent: dict = {}

    for block in _leaf_port_blocks(blocks):
        index = _port_index(block["body"])
        if index is None or index <= 0:
            continue
        parent_path = block["path"][:-1]
        if not parent_path:
            continue
        controller_name = parent_path[-1]
        if controller_name in _HUB_WRAPPER_NAMES and len(parent_path) > 1:
            controller_name = parent_path[-2]
        ports_by_parent.setdefault(controller_name, []).append({
            "index": index,
            "class": "Unknown",
            "type": _port_connector_type(block["body"]),
            "guessed": None,
        })

    return ports_by_parent


# ---------------------------------------------------------------------------
# Дамп и декомпиляция DSDT
# ---------------------------------------------------------------------------

def _dump_dsdt_api(tmp_dir: Path) -> Optional[Path]:
    """DSDT через GetSystemFirmwareTable (без прав администратора)."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes

        provider = int.from_bytes(b"ACPI", "big")
        table_id = int.from_bytes(b"DSDT", "big")
        k32 = ctypes.windll.kernel32
        k32.GetSystemFirmwareTable.restype = ctypes.c_uint32
        k32.GetSystemFirmwareTable.argtypes = [
            ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,
        ]
        size = k32.GetSystemFirmwareTable(provider, table_id, None, 0)
        if not size:
            return None
        buf = ctypes.create_string_buffer(size)
        read = k32.GetSystemFirmwareTable(provider, table_id, buf, size)
        if not read:
            return None
        dst = Path(tmp_dir) / "DSDT.aml"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(bytes(buf[:read]))
        return dst
    except Exception:
        return None


def _dump_dsdt_registry(tmp_dir: Path) -> Optional[Path]:
    """Фолбэк: Windows кэширует DSDT в HKLM\\HARDWARE\\ACPI\\DSDT."""
    if sys.platform != "win32":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\ACPI\DSDT") as dsdt_key:
            vendor = winreg.EnumKey(dsdt_key, 0)
            with winreg.OpenKey(dsdt_key, vendor) as vendor_key:
                oem = winreg.EnumKey(vendor_key, 0)
                with winreg.OpenKey(vendor_key, oem) as oem_key:
                    revision = winreg.EnumKey(oem_key, 0)
                    with winreg.OpenKey(oem_key, revision) as rev_key:
                        data, _ = winreg.QueryValueEx(rev_key, "00000000")
                        dst = Path(tmp_dir) / "DSDT.aml"
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        dst.write_bytes(bytes(data))
                        return dst
    except Exception:
        return None


def dump_dsdt(tmp_dir: Path) -> Optional[Path]:
    """Сохраняет DSDT системы в ``tmp_dir/DSDT.aml`` (API, затем реестр)."""
    return _dump_dsdt_api(tmp_dir) or _dump_dsdt_registry(tmp_dir)


def decompile_dsdt(dsdt_path: Path, work_dir: Path, log=None) -> Optional[str]:
    """Декомпилирует DSDT в DSL через iasl (скачивает компилятор при нужде)."""
    def _log(msg, level="info"):
        if log:
            log(msg)

    from .ssdt_factory import find_iasl

    if not dsdt_path or not Path(dsdt_path).exists():
        return None
    iasl = find_iasl(ensure=True)
    if not iasl:
        _log("Для разбора DSDT нужен iasl — скачать не удалось", "warn")
        return None

    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    local_aml = work / "DSDT.aml"
    try:
        if Path(dsdt_path).resolve() != local_aml.resolve():
            shutil.copy2(str(dsdt_path), str(local_aml))
    except Exception:
        local_aml = Path(dsdt_path)

    try:
        hidden_run([str(iasl), "-d", str(local_aml)],
                       cwd=str(work), capture_output=True, timeout=60)
    except Exception:
        return None

    dsl = local_aml.with_suffix(".dsl")
    if not dsl.exists():
        candidates = list(work.glob("*.dsl")) + list(Path(local_aml).parent.glob("*.dsl"))
        if not candidates:
            return None
        dsl = candidates[0]
    try:
        return dsl.read_text(errors="replace")
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Сборка карты из DSDT
# ---------------------------------------------------------------------------

def _speed_prefix(ports: list) -> str:
    """Префикс имени порта (косметика: IOKit матчит по индексу, не по имени)."""
    classes = {str(p.get("class") or "") for p in ports}
    if "SuperSpeed" in classes:
        return "SS"
    if "HighSpeed" in classes or "FullSpeed" in classes:
        return "HS"
    return "PRT"


def generate_dsdt_map(tmp_dir: Path, log=None, limit: Optional[int] = MAX_PORTS_PER_CONTROLLER) -> Optional[dict]:
    """DSDT -> Info.plist карты UTBMap (или None, если портов не нашли)."""
    def _log(msg, level="info"):
        if log:
            log(msg)

    work = Path(tmp_dir)
    _log("Ищу DSDT в прошивке…")
    dsdt = dump_dsdt(work)
    if not dsdt:
        _log("DSDT недоступен — карту из ACPI не построить", "warn")
        return None

    _log("Декомпилирую DSDT (iasl)…")
    dsl_text = decompile_dsdt(dsdt, work, log=_log)
    if not dsl_text:
        _log("Не удалось декомпилировать DSDT", "warn")
        return None

    ports_by_controller = parse_dsdt_ports(dsl_text)
    if not ports_by_controller:
        _log("В DSDT не найдено USB-портов с _UPC", "warn")
        return None

    personalities = {}
    for controller_name, ports in ports_by_controller.items():
        selected = sorted(ports, key=lambda p: p["index"])
        if limit:
            selected = selected[:limit]
        prefix = _speed_prefix(selected)
        entry_ports = {}
        highest_index = 0
        for port in selected:
            highest_index = max(highest_index, port["index"])
            connector = port["type"] if port["type"] is not None else TYPE_USB_A
            port_name = f"{prefix}{str(port['index']).zfill(max(1, 4 - len(prefix)))}"
            entry_ports[port_name] = {
                "port": port["index"].to_bytes(4, byteorder="little"),
                "UsbConnector": connector,
            }
        if not entry_ports:
            continue
        personalities[controller_name] = {
            "CFBundleIdentifier": DRIVER_BUNDLE_IDENTIFIER,
            "IOClass": "USBToolBox",
            "IOProviderClass": "IOPCIDevice",
            "IOMatchCategory": "USBToolBox",
            "IONameMatch": controller_name,
            "IOProviderMergeProperties": {
                "ports": entry_ports,
                "port-count": highest_index.to_bytes(4, byteorder="little"),
            },
        }

    if not personalities:
        return None

    total_ports = sum(
        len(p["IOProviderMergeProperties"]["ports"]) for p in personalities.values())
    _log(f"Карта из DSDT: {total_ports} порт(ов) в {len(personalities)} контроллере(ах)", "ok")

    template = dict(_INFO_PLIST_TEMPLATE)
    template["IOKitPersonalities"] = personalities
    return template


# ---------------------------------------------------------------------------
# Второй источник: usbdump.exe из USBToolBox
# ---------------------------------------------------------------------------

def download_usbtoolbox_zip(dest_dir: Path, log=None) -> Optional[Path]:
    """Скачивает Windows-сборку USBToolBox и возвращает путь к zip."""
    from .fetcher import download_bytes

    def _log(msg, level="info"):
        if log:
            log(msg)

    out_dir = Path(dest_dir)
    if out_dir.is_dir():
        for existing in sorted(out_dir.glob("*.zip")):
            try:
                if (existing.is_file() and existing.stat().st_size > 0
                        and "windows" in existing.name.lower()):
                    return existing
            except OSError:
                continue
    _log("Ищу USBToolBox на GitHub…")
    try:
        raw = download_bytes(
            "https://api.github.com/repos/USBToolBox/Tool/releases?per_page=10",
            headers={"User-Agent": USER_AGENT,
                     "Accept": "application/vnd.github+json"},
            timeout=30,
        )
        releases = json.loads(raw.decode("utf-8"))
    except Exception:
        _log("Не удалось получить список релизов USBToolBox", "warn")
        return None

    asset = None
    for release in (releases or []):
        for a in release.get("assets") or []:
            name = (a.get("name") or "").lower()
            if "windows" in name and name.endswith(".zip"):
                asset = a
                break
        if asset:
            break
    if not asset:
        _log("В релизах USBToolBox нет Windows-архива", "warn")
        return None

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / (asset.get("name") or "USBToolBox-Windows.zip")
    size = asset.get("size") or 0
    if out.exists() and out.stat().st_size > 0 and (
            not size or abs(out.stat().st_size - size) <= 1024):
        return out
    try:
        _log(f"Скачиваю {out.name}…")
        data = download_bytes(asset["browser_download_url"], timeout=180)
        out.write_bytes(data)
        return out
    except Exception:
        _log("Не удалось скачать USBToolBox", "warn")
        return None


def extract_usbdump(zip_path: Path, dest_dir: Path) -> Optional[Path]:
    """Достаёт Resources/usbdump.exe из архива USBToolBox."""
    try:
        with zipfile.ZipFile(str(zip_path)) as z:
            candidates = [n for n in z.namelist()
                          if n.lower().replace("\\", "/").endswith("resources/usbdump.exe")]
            if not candidates:
                return None
            dest = Path(dest_dir)
            dest.mkdir(parents=True, exist_ok=True)
            out = dest / "usbdump.exe"
            info = z.getinfo(candidates[0])
            if (out.is_file() and info.file_size > 0
                    and out.stat().st_size == info.file_size):
                return out
            with z.open(candidates[0]) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)
            return out
    except Exception:
        return None


def _run_usbdump(usbdump_exe: Path) -> Optional[list]:
    try:
        result = hidden_run([str(usbdump_exe)], capture_output=True, timeout=30)
        text = result.stdout.decode("utf-8", errors="replace")
        return json.loads(text.lstrip("\ufeff"))
    except Exception:
        return None


def _hex_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _port_speed_class(port: dict) -> str:
    """Скорость порта: сначала ConnectionInfo.Speed, затем флаги протоколов.

    Speed: 0 Low, 1 Full, 2 High, 3 Super, 4 SuperPlus — на этой прошивке
    Usb300 в SupportedUsbProtocols не поднимается, поэтому поле Speed точнее.
    """
    speed = (port.get("ConnectionInfo") or {}).get("Speed")
    by_speed = {0: "LowSpeed", 1: "FullSpeed", 2: "HighSpeed",
                3: "SuperSpeed", 4: "SuperSpeed"}
    if isinstance(speed, int) and speed in by_speed:
        return by_speed[speed]
    v2 = port.get("ConnectionInfoV2")
    if not v2 or not v2.get("SupportedUsbProtocols"):
        return "Unknown"
    protocols = v2["SupportedUsbProtocols"]
    if protocols.get("Usb300"):
        return "SuperSpeed"
    if protocols.get("Usb200") and protocols.get("Usb110"):
        return "HighSpeed"
    if protocols.get("Usb110"):
        return "FullSpeed"
    return "Unknown"


def _serialize_hub(hub: dict) -> dict:
    """Сырые HubPorts корневого хаба -> список портов.

    Свойства коннектора (Type-C, доступность извне) и протоколы берём из
    PortConnectorProps/ConnectionInfoV2 для ВСЕХ портов, а не только занятых:
    пустой порт тоже имеет физический разъём, и тип у него виден из протоколов.
    """
    hub_info = {"ports": []}
    hub_ports = hub.get("HubPorts") or []
    for i, port in enumerate(hub_ports):
        if not port:
            continue
        conn = port.get("ConnectionInfo") or {}
        props_root = port.get("PortConnectorProps") or {}
        index = (
            props_root.get("ConnectionIndex")
            or conn.get("ConnectionIndex")
            or (port.get("ConnectionInfoV2") or {}).get("ConnectionIndex")
            or i + 1
        )
        status = conn.get("ConnectionStatus") or ""
        props = props_root.get("UsbPortProperties") or {}
        port_info = {
            "index": _hex_int(index),
            "status": status,
            "class": "Unknown",
            "type": None,
            "guessed": None,
            "type_c": bool(props.get("PortConnectorIsTypeC", False)),
            "user_connectable": bool(props.get("PortIsUserConnectable", True)),
            "companion": _hex_int(props_root.get("CompanionPortNumber")),
        }
        if str(status) == "DeviceConnected":
            port_info["class"] = _port_speed_class(port)
        hub_info["ports"].append(port_info)

    hub_info["ports"].sort(key=lambda p: p["index"])
    return hub_info


def _port_protocols(hub: dict) -> dict:
    """Индекс порта -> SupportedUsbProtocols из ConnectionInfoV2."""
    out: dict = {}
    for i, port in enumerate(hub.get("HubPorts") or []):
        if not port:
            continue
        v2 = port.get("ConnectionInfoV2") or {}
        index = (
            (port.get("PortConnectorProps") or {}).get("ConnectionIndex")
            or (port.get("ConnectionInfo") or {}).get("ConnectionIndex")
            or v2.get("ConnectionIndex")
            or i + 1
        )
        out[_hex_int(index)] = v2.get("SupportedUsbProtocols") or {}
    return out


def _merge_companions(ports: list) -> None:
    """USB 2.0 и USB 3.0 половины одного разъёма получают одинаковый тип.

    У USB 3.0-порта в карте две записи (USB 2.0 и USB 3.0) с общим физическим
    разъёмом; USBToolBox ставит обеим одну и ту же «физическую» скорость.
    CompanionPortNumber из usbdump связывает эти пары.
    """
    by_index = {p["index"]: p for p in ports}
    for port in ports:
        comp = by_index.get(port.get("companion") or -1)
        if comp is None or comp is port:
            continue
        for key in ("supports_usb3", "supports_usb2", "type_c"):
            if port.get(key) or comp.get(key):
                port[key] = True
                comp[key] = True
        if not port.get("user_connectable", True) or not comp.get("user_connectable", True):
            port["user_connectable"] = False
            comp["user_connectable"] = False


def _guess_port_type(port: dict) -> Optional[int]:
    """Тип коннектора по данным usbdump, включая пустые порты.

    usbdump отдаёт PortConnectorIsTypeC, PortIsUserConnectable и
    SupportedUsbProtocols (Usb300) для каждого физического порта, поэтому
    пустой порт тоже можно типизировать:
      - Type-C -> 9 (USB3 Type-C с переключателем);
      - не пользовательский -> 255 (внутренний);
      - поддерживает USB 3.0 -> 3 (USB3 Type-A, синий разъём);
      - только USB 2.0 -> 0 (USB-A).
    Для портов без этих данных по-прежнему сохраняется прежняя оценка по
    подключённому устройству, а если неизвестно и это — None.
    """
    if port.get("type_c"):
        return 9
    if not port.get("user_connectable", True):
        return TYPE_INTERNAL
    if port.get("supports_usb3"):
        return 3
    if port.get("supports_usb2"):
        return TYPE_USB_A
    if str(port.get("status") or "") != "DeviceConnected":
        return None
    if port.get("class") == "SuperSpeed":
        return 3  # USB3 Type-A
    return TYPE_USB_A


def dump_controllers(usbdump_exe: Path) -> list:
    """JSON usbdump.exe -> список контроллеров с реальными портами."""
    raw = _run_usbdump(usbdump_exe)
    if not raw:
        return []

    controllers = []
    for controller in raw:
        root_hub = controller.get("RootHub")
        if not root_hub:
            continue
        identifiers = {}
        if controller.get("BusDeviceFunctionValid"):
            identifiers["bdf"] = [
                _hex_int(controller.get("BusNumber")),
                _hex_int(controller.get("BusDevice")),
                _hex_int(controller.get("BusFunction")),
            ]
        hub_info = _serialize_hub(root_hub)
        protocols = _port_protocols(root_hub)
        for port in hub_info["ports"]:
            prot = protocols.get(port["index"], {})
            port["supports_usb3"] = bool(prot.get("Usb300"))
            port["supports_usb2"] = bool(prot.get("Usb200") or prot.get("Usb110"))
        _merge_companions(hub_info["ports"])
        for port in hub_info["ports"]:
            port["guessed"] = _guess_port_type(port)
        controllers.append({"identifiers": identifiers, "ports": hub_info["ports"]})
    return controllers


def _controller_match(controller: dict) -> Optional[tuple]:
    bdf = controller["identifiers"].get("bdf")
    if not bdf or len(bdf) != 3:
        return None
    name = "-".join(str(i) for i in bdf)
    return name, {"pcidebug": ":".join(str(i) for i in bdf)}


def _auto_selected_ports(ports: list, limit: Optional[int]) -> list:
    """Порты для авто-карты: сначала занятые (DeviceConnected), потом остальные.

    Если просто брать первые 15 по индексу, на платах с 20+ корневыми портами
    обрезаются реально работающие порты (клавиатура, Bluetooth, флешка), и
    macOS их не видит. Занятые порты сохраняются в приоритете.
    """
    ordered = sorted(
        ports,
        key=lambda p: (0 if str(p.get("status") or "") == "DeviceConnected" else 1,
                       p["index"]),
    )
    selected = ordered[:limit] if limit else ordered
    return sorted(selected, key=lambda p: p["index"])


def build_map_plist(controllers: list, limit: Optional[int] = MAX_PORTS_PER_CONTROLLER) -> Optional[dict]:
    """Контроллеры usbdump -> Info.plist карты UTBMap."""
    personalities = {}
    connected_map: dict = {}
    for controller in controllers:
        match = _controller_match(controller)
        ports = controller.get("ports") or []
        if match is None or not ports:
            continue
        personality_name, property_match = match
        prefix = _speed_prefix(ports)
        selected = _auto_selected_ports(ports, limit)

        entry_ports = {}
        connected_names = []
        highest_index = 0
        for port in selected:
            highest_index = max(highest_index, port["index"])
            connector = port["type"] if port["type"] is not None else port["guessed"]
            port_name = f"{prefix}{str(port['index']).zfill(max(1, 4 - len(prefix)))}"
            entry = {
                "port": port["index"].to_bytes(4, byteorder="little"),
            }
            # Тип неизвестен (порт пуст) — не врём «USB 2.0»: ключ не пишем,
            # macOS возьмёт USB-A по умолчанию, а интерфейс покажет «не определён».
            if connector is not None:
                entry["UsbConnector"] = connector
            entry_ports[port_name] = entry
            if str(port.get("status") or "") == "DeviceConnected":
                connected_names.append(port_name)
        if not entry_ports:
            continue
        if connected_names:
            # Служебное поле только для интерфейса (при записи .kext выкидывается):
            # какие порты реально заняты — их галочки включаются первыми.
            connected_map[personality_name] = connected_names
        personalities[personality_name] = {
            "CFBundleIdentifier": DRIVER_BUNDLE_IDENTIFIER,
            "IOClass": "USBToolBox",
            "IOProviderClass": "IOPCIDevice",
            "IOMatchCategory": "USBToolBox",
            "IOPropertyMatch": property_match,
            "IOProviderMergeProperties": {
                "ports": entry_ports,
                "port-count": highest_index.to_bytes(4, byteorder="little"),
            },
        }

    if not personalities:
        return None
    template = dict(_INFO_PLIST_TEMPLATE)
    template["IOKitPersonalities"] = personalities
    if connected_map:
        template["_hackiclab_connected"] = connected_map
    return template


def generate_auto_map(tmp_dir: Path, log=None, limit: Optional[int] = MAX_PORTS_PER_CONTROLLER) -> Optional[dict]:
    """Полный конвейер: usbdump.exe (живые порты и скорости) -> DSDT.

    DSDT описывает порты статически: типы разъёмов в SSDT и подключённые
    устройства ему не видны, поэтому он используется как запасной путь, когда
    usbdump недоступен (нет интернета, нет exe).
    """
    def _log(msg, level="info"):
        if log:
            log(msg)

    live = _map_from_usbdump(limit, _log)
    if live:
        return live

    dsdt_plist = generate_dsdt_map(tmp_dir, log=_log, limit=limit)
    if dsdt_plist:
        _log("Карта из DSDT: скорость устройств не видна — типы портов останутся "
             "неизвестными", "warn")
        return dsdt_plist
    return None


def _map_from_usbdump(limit: Optional[int], _log) -> Optional[dict]:
    """Карта по живой топологии USB (usbdump): контроллеры, порты, скорости."""
    from .cache_manager import cache_dir

    cache = cache_dir() / "usbmap"
    zip_path = download_usbtoolbox_zip(cache, log=_log)
    if not zip_path:
        _log("USBToolBox не скачался — остаётся DSDT", "warn")
        return None
    exe = extract_usbdump(zip_path, cache_dir() / "tools")
    if not exe:
        _log("В архиве USBToolBox нет usbdump.exe", "warn")
        return None

    _log("Снимаю топологию USB через usbdump…")
    controllers = dump_controllers(exe)
    if not controllers:
        _log("usbdump не нашёл контроллеров", "warn")
        return None

    plist = build_map_plist(controllers, limit=limit)
    if plist is None:
        _log("usbdump не дал пригодных портов", "warn")
        return None

    total_ports = sum(
        len(p["IOProviderMergeProperties"]["ports"])
        for p in plist["IOKitPersonalities"].values())
    _log(f"Карта из usbdump: {total_ports} порт(ов) в "
         f"{len(plist['IOKitPersonalities'])} контроллере(ах)", "ok")
    return plist


# ---------------------------------------------------------------------------
# Запись в EFI
# ---------------------------------------------------------------------------

def write_map_kext(plist: dict, kexts_dir: Path) -> Path:
    """Пишет карту как ``UTBMap.kext`` (только Info.plist, без бинарника)."""
    import plistlib

    kext_dir = Path(kexts_dir) / "UTBMap.kext" / "Contents"
    kext_dir.mkdir(parents=True, exist_ok=True)
    # Служебные ключи интерфейса (_hackiclab_*) в kext не пишем.
    clean = {k: v for k, v in plist.items() if not str(k).startswith("_")}
    with open(kext_dir / "Info.plist", "wb") as f:
        plistlib.dump(clean, f)
    return kext_dir.parent


def summarise(plist: Optional[dict]) -> dict:
    """Краткая сводка карты для интерфейса."""
    if not plist:
        return {"controllers": 0, "ports": 0}
    personalities = plist.get("IOKitPersonalities") or {}
    ports = sum(len((p.get("IOProviderMergeProperties") or {}).get("ports") or {})
                for p in personalities.values())
    return {"controllers": len(personalities), "ports": ports}


def port_rows(plist: Optional[dict]) -> list:
    """Все порты карты плоским списком: контроллер, имя, индекс, тип коннектора."""
    rows = []
    personalities = (plist or {}).get("IOKitPersonalities") or {}
    connected_meta = (plist or {}).get("_hackiclab_connected") or {}
    for controller, data in personalities.items():
        props = data.get("IOProviderMergeProperties") or {}
        connected = set(connected_meta.get(controller) or ())
        for name, info in (props.get("ports") or {}).items():
            raw = info.get("port")
            index = (int.from_bytes(raw, "little")
                     if isinstance(raw, (bytes, bytearray)) else int(raw or 0))
            rows.append({
                "controller": controller,
                "name": name,
                "index": index,
                "connector": int(info.get("UsbConnector") or 0),
                # Нет ключа — тип не определён (пустой порт при определении).
                "type_known": "UsbConnector" in info,
                "connected": name in connected,
            })
    rows.sort(key=lambda row: (row["controller"], row["index"]))
    return rows


def count_ports(plist: Optional[dict]) -> dict:
    """Сколько портов включено в каждом контроллере."""
    counts: dict = {}
    for row in port_rows(plist):
        counts[row["controller"]] = counts.get(row["controller"], 0) + 1
    return counts


def filter_ports(plist: Optional[dict], selected) -> Optional[dict]:
    """Копия карты только с выбранными портами (controller, name).

    ``port-count`` не меняется: это заявленное число портов контроллера.
    """
    if not plist:
        return None
    keep = set(selected or ())
    out = copy.deepcopy(plist)
    personalities = out.get("IOKitPersonalities") or {}
    for controller in list(personalities):
        props = personalities[controller].get("IOProviderMergeProperties") or {}
        ports = props.get("ports") or {}
        for name in list(ports):
            if (controller, name) not in keep:
                del ports[name]
        if not ports:
            del personalities[controller]
    out["IOKitPersonalities"] = personalities
    meta = out.get("_hackiclab_connected")
    if isinstance(meta, dict):
        pruned = {}
        for controller, names in meta.items():
            data = personalities.get(controller)
            if not data:
                continue
            ports = (data.get("IOProviderMergeProperties") or {}).get("ports") or {}
            kept = [name for name in names if name in ports]
            if kept:
                pruned[controller] = kept
        if pruned:
            out["_hackiclab_connected"] = pruned
        else:
            out.pop("_hackiclab_connected", None)
    return out if personalities else None

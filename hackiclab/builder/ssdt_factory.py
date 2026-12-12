"""Генерация SSDT-таблиц: DSL-шаблоны и компиляция в .aml через iasl.

Таблицы собираются тремя путями, по убыванию точности:
- DSL-шаблон под профиль железа, скомпилированный iasl (скачивается сам);
- готовый .aml из ``assets/acpi``, если компилятора нет;
- только исходник .dsl — когда нет ни того, ни другого.

Пути контроллеров для USB-сброса и AWAC берутся из DSDT пользователя,
поэтому таблицы не привязаны к одной материнской плате.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

from .. import USER_AGENT
from ..knowledge.ssdt_logics import required_ssdts
from ..proc import run as hidden_run
from ..scanner.models import HardwareProfile

# URL стабильной Windows-сборки iasl (ACPI spec compiler) для автозагрузки.
# Источник переместился в GitHub (open-acpica/acpica). Тег резолвится через redirect.
IASL_REPO = "open-acpica/acpica"


def _windows_iasl_zip_urls() -> list[str]:
    """Прямые ссылки на Windows-архив iasl со страницы релизов acpica.

    В релизах open-acpica/acpica Windows-сборки лежат как user-attachments,
    а не как release assets, поэтому ищем их в HTML страницы релизов.
    """
    from ..builder.fetcher import download_bytes
    try:
        html = download_bytes(
            f"https://github.com/{IASL_REPO}/releases",
            headers={"User-Agent": USER_AGENT},
            timeout=90,
        ).decode("utf-8", "replace")
    except Exception:
        return []
    urls: list[str] = []
    for url in re.findall(r'href="(https://github\.com/user-attachments/files/[^"]+)"', html):
        low = url.lower()
        if "iasl-win-" in low and low.endswith(".zip") and url not in urls:
            urls.append(url)
    return urls


# Стабильный фолбэк: Windows-сборка iasl из репозитория corpnewt.
IASL_LEGACY_ZIP = "https://raw.githubusercontent.com/corpnewt/iasl-legacy/main/iasl-legacy-windows.zip"


def _is_pe_binary(path: Path) -> bool:
    try:
        return path.exists() and path.read_bytes()[:2] == b"MZ"
    except Exception:
        return False


def _extract_iasl_from_zip(data: bytes) -> Optional[bytes]:
    """Достаёт PE-исполняемый iasl из архива (None, если нет)."""
    import io
    import zipfile
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for member in z.namelist():
                low = member.lower()
                if not low.endswith(".exe") or "iasl" not in low:
                    continue
                payload = z.read(member)
                if payload[:2] == b"MZ":
                    return payload
    except Exception:
        return None
    return None


def _download_iasl() -> Optional[Path]:
    """Скачивает iasl для Windows и кладёт в кэш-тулзы.

    Windows-сборки acpica публикуются как user-attachments на странице
    релизов; если их не нашли — берём стабильный legacy-архив corpnewt.
    Принимаем только PE (MZ): ELF в кэше «молча» ломает компиляцию.
    """
    from ..builder.cache_manager import cache_dir
    from ..builder.fetcher import download_bytes
    dest = cache_dir() / "tools"
    dest.mkdir(parents=True, exist_ok=True)
    exe = dest / "iasl.exe"
    if _is_pe_binary(exe):
        return exe
    try:
        exe.unlink(missing_ok=True)
    except Exception:
        pass

    urls = _windows_iasl_zip_urls()
    urls.append(IASL_LEGACY_ZIP)
    for url in urls:
        try:
            data = download_bytes(url, headers={"User-Agent": USER_AGENT}, timeout=120)
        except Exception:
            continue
        if data[:2] != b"PK":
            continue
        payload = _extract_iasl_from_zip(data)
        if payload:
            exe.write_bytes(payload)
            return exe
    return None

# Проверенные заголовки формата ACPI
_TEMPLATES: dict[str, str] = {}

_TEMPLATES["SSDT-PLUG"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "CpuPlug", 0x00003000)
{{
    External (PR00, ProcessorObj)
    Scope (_PR)
    {{
        Processor (PR00, 0x01, 0x00001810, 0x06)
        {{
            Name (_DSM, Buffer (0x04) {{ 0x00, 0x00, 0x00, 0x00 }})
        }}
    }}
}}
'''

_TEMPLATES["SSDT-EC"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "SsdtEc", 0x00001000)
{{
    External (EC0, DeviceObj)
    Scope (\\_SB)
    {{
        // HACKICLAB: Fake EC for desktop
    }}
}}
'''

_TEMPLATES["SSDT-EC-USBX"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "SsdtEcUsbx", 0x00001000)
{{
    External (EC0, DeviceObj)
    Scope (\\_SB.PCI0)
    {{
        Device (USBX) {{
            Name (_ADR, 0x001D0000)
        }}
    }}
}}
'''

_TEMPLATES["SSDT-CPUR"] = r'''
DefinitionBlock ("", "SSDT", 2, "DRTNIA", "CPUR", 0x00003000)
{{
    External (_SB_.PLTF.C000, DeviceObj)
    External (_SB_.PLTF.C001, DeviceObj)
    External (_SB_.PLTF.C002, DeviceObj)
    External (_SB_.PLTF.C003, DeviceObj)
    External (_SB_.PLTF.C004, DeviceObj)
    External (_SB_.PLTF.C005, DeviceObj)
    External (_SB_.PLTF.C006, DeviceObj)
    External (_SB_.PLTF.C007, DeviceObj)
    External (_SB_.PLTF.C008, DeviceObj)
    External (_SB_.PLTF.C009, DeviceObj)
    External (_SB_.PLTF.C00A, DeviceObj)
    External (_SB_.PLTF.C00B, DeviceObj)
    External (_SB_.PLTF.C00C, DeviceObj)
    External (_SB_.PLTF.C00D, DeviceObj)
    External (_SB_.PLTF.C00E, DeviceObj)
    External (_SB_.PLTF.C00F, DeviceObj)
    External (_SB_.PLTF.C010, DeviceObj)
    External (_SB_.PLTF.C011, DeviceObj)
    External (_SB_.PLTF.C012, DeviceObj)
    External (_SB_.PLTF.C013, DeviceObj)
    External (_SB_.PLTF.C014, DeviceObj)
    External (_SB_.PLTF.C015, DeviceObj)
    External (_SB_.PLTF.C016, DeviceObj)
    External (_SB_.PLTF.C017, DeviceObj)
    External (_SB_.PLTF.C018, DeviceObj)
    External (_SB_.PLTF.C019, DeviceObj)
    External (_SB_.PLTF.C01A, DeviceObj)
    External (_SB_.PLTF.C01B, DeviceObj)
    External (_SB_.PLTF.C01C, DeviceObj)
    External (_SB_.PLTF.C01D, DeviceObj)
    External (_SB_.PLTF.C01E, DeviceObj)
    External (_SB_.PLTF.C01F, DeviceObj)

    Scope (\_SB)
    {{
        Processor (PR00, 0x00, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C000)
        }}

        Processor (PR01, 0x01, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C001)
        }}

        Processor (PR02, 0x02, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C002)
        }}

        Processor (PR03, 0x03, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C003)
        }}

        Processor (PR04, 0x04, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C004)
        }}

        Processor (PR05, 0x05, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C005)
        }}

        Processor (PR06, 0x06, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C006)
        }}

        Processor (PR07, 0x07, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C007)
        }}

        Processor (PR08, 0x08, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C008)
        }}

        Processor (PR09, 0x09, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C009)
        }}

        Processor (PR10, 0x0A, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C00A)
        }}

        Processor (PR11, 0x0B, 0x00000810, 0x06)
        {{
            Return (\_SB.PLTF.C00B)
        }}

        Processor (PR12, 0x0C, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C00C))
            {{
                Return (\_SB.PLTF.C00C)
            }}
        }}

        Processor (PR13, 0x0D, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C00D))
            {{
                Return (\_SB.PLTF.C00D)
            }}
        }}

        Processor (PR14, 0x0E, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C00E))
            {{
                Return (\_SB.PLTF.C00E)
            }}
        }}

        Processor (PR15, 0x0F, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C00F))
            {{
                Return (\_SB.PLTF.C00F)
            }}
        }}

        Processor (PR16, 0x10, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C010))
            {{
                Return (\_SB.PLTF.C010)
            }}
        }}

        Processor (PR17, 0x11, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C011))
            {{
                Return (\_SB.PLTF.C011)
            }}
        }}

        Processor (PR18, 0x12, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C012))
            {{
                Return (\_SB.PLTF.C012)
            }}
        }}

        Processor (PR19, 0x13, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C013))
            {{
                Return (\_SB.PLTF.C013)
            }}
        }}

        Processor (PR20, 0x14, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C014))
            {{
                Return (\_SB.PLTF.C014)
            }}
        }}

        Processor (PR21, 0x15, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C015))
            {{
                Return (\_SB.PLTF.C015)
            }}
        }}

        Processor (PR22, 0x16, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C016))
            {{
                Return (\_SB.PLTF.C016)
            }}
        }}

        Processor (PR23, 0x17, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C017))
            {{
                Return (\_SB.PLTF.C017)
            }}
        }}

        Processor (PR24, 0x18, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C018))
            {{
                Return (\_SB.PLTF.C018)
            }}
        }}

        Processor (PR25, 0x19, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C019))
            {{
                Return (\_SB.PLTF.C019)
            }}
        }}

        Processor (PR26, 0x1A, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01A))
            {{
                Return (\_SB.PLTF.C01A)
            }}
        }}

        Processor (PR27, 0x1B, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01B))
            {{
                Return (\_SB.PLTF.C01B)
            }}
        }}

        Processor (PR28, 0x1C, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01C))
            {{
                Return (\_SB.PLTF.C01C)
            }}
        }}

        Processor (PR29, 0x1D, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01D))
            {{
                Return (\_SB.PLTF.C01D)
            }}
        }}

        Processor (PR30, 0x1E, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01E))
            {{
                Return (\_SB.PLTF.C01E)
            }}
        }}

        Processor (PR31, 0x1F, 0x00000810, 0x06)
        {{
            If (CondRefOf (\_SB.PLTF.C01F))
            {{
                Return (\_SB.PLTF.C01F)
            }}
        }}
    }}
}}


'''

_TEMPLATES["SSDT-UNC"] = r'''
/*
 * Discovered on X99-series.
 * These platforms have uncore PCI bridges for 4 CPU sockets
 * present in ACPI despite having none physically.
 *
 * Under normal conditions these are disabled depending on
 * CPU presence in the socket via Processor Bit Mask (PRBM),
 * but on X99 this code is unused or broken as such bridges
 * simply do not exist. We fix that by writing 0 to PRBM.
 *
 * Doing so is important as starting with macOS 11 IOPCIFamily
 * will crash as soon as it sees non-existent PCI bridges.
 */

DefinitionBlock ("", "SSDT", 2, "ACDT", "UNC", 0x00000000)
{{
    External (_SB.UNC0, DeviceObj)
    External (PRBM, IntObj)

    Scope (_SB.UNC0)
    {{
        Method (_INI, 0, NotSerialized)
        {{
            // In most cases this patch does benefit all operating systems,
            // yet on select pre-Windows 10 it may cause issues.
            // Remove If (_OSI ("Darwin")) in case you have none.
            If (_OSI ("Darwin")) {{
                PRBM = 0
            }}
        }}
    }}
}}

'''

_TEMPLATES["SSDT-RTC0-RANGE"] = r'''
/*
 * On certain motherboards(mainly Asus X299 boards), not all ports are
 * mapped in the RTC device. For the majority of the time, users will not notice
 * this issue though in extreme circumstances macOS may halt in early booting.
 * Most prominently seen around the PCI Configuration stage with macOS 11 Big Sur.
 *
 * To resolve this, we'll want to create a new RTC device(PNP0B00) with the correct
 * range.
 *
 * Note that due to AWAC systems having an _STA method already defined, attempting
 * to set another _STA method in your RTC device will conflict. To resolve this,
 * SSDT-AWAC should be removed and instead opt for this SSDT instead.
 */
DefinitionBlock ("", "SSDT", 2, "ACDT", "RtcRange", 0x00000000)
{{
    External (_SB_.PC00.LPC0, DeviceObj)
    External (_SB_.PC00.LPC0.RTC_, DeviceObj)

    Scope (_SB.PC00.LPC0)
    {{
       /*
        * Uncomment below if your ACPI doesn't have an AWAC device(ACPI000E)
        */
       /*
        Scope (RTC)
        {{
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {{
                If (_OSI ("Darwin"))
                {{
                    Return (Zero)
                }}
                Else
                {{
                    Return (0x0F)
                }}
            }}
        }}
        */

        Device (RTC0)
        {{
           /*
            * Change the below _CSR range to match your hardware.
            *
            * For this example, we'll use the Asus Strix X299-E Gaming's ACPI, and show how to correct it.
            * Within the original RTC device, we see that sections 0x70 through 0x77 are mapped:
            *
            *    Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
            *    {{
            *        IO (Decode16,
            *            0x0070,             // Range Minimum 1
            *            0x0070,             // Range Maximum 1
            *            0x01,               // Alignment 1
            *            0x02,               // Length 1
            *           )
            *        IO (Decode16,
            *            0x0074,             // Range Minimum 2
            *            0x0074,             // Range Maximum 2
            *            0x01,               // Alignment 2
            *            0x04,               // Length 2
            *           )
            *        IRQNoFlags ()
            *            {{8}}
            *    }})
            *
            * Though Asus seems to have forgotten to map sections 0x72 and 0x73 in the first bank, so
            * we'll want to expand the range to include them under Length 1.
            * Note that not all boards will be the same, verify with your ACPI tables for both the range and
            * missing regions.
            */

            Name (_HID, EisaId ("PNP0B00"))  // _HID: Hardware ID
            Name (_CRS, ResourceTemplate ()  // _CRS: Current Resource Settings
            {{
                IO (Decode16,
                    0x0070,             // Range Minimum 1
                    0x0070,             // Range Maximum 1
                    0x01,               // Alignment 1
                    0x04,               // Length 1      (Expanded to include 0x72 and 0x73)
                    )
                IO (Decode16,
                    0x0074,             // Range Minimum 2
                    0x0074,             // Range Maximum 2
                    0x01,               // Alignment 2
                    0x04,               // Length 2
                    )
                IRQNoFlags ()
                    {{8}}
            }})
            Method (_STA, 0, NotSerialized)  // _STA: Status
            {{
                If (_OSI ("Darwin"))
                {{
                    Return (0x0F)
                }}
                Else
                {{
                    Return (Zero)
                }}
            }}
        }}
    }}
}}


'''

_TEMPLATES["SSDT-PMC"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "SsdtPmc", 0x00001000)
{{
    External (PNP0C02, DeviceObj)
    Scope (\\_SB.PCI0)
    {{
        Device (PMCR) {{
            Name (_HID, EisaId ("PNP0C02"))
        }}
    }}
}}
'''

_TEMPLATES["SSDT-AWAC"] = '''
DefinitionBlock ("", "SSDT", 2, "DRTNIA", "AWAC", 0x00000000)
{{
    External (STAS, IntObj)
    Scope (\\_SB)
    {{
        If (_OSI ("Darwin"))
        {{
            STAS = One
        }}
    }}
}}
'''

_TEMPLATES["SSDT-PNLF"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "SsdtPnlf", 0x00001000)
{{
    External (PNLF, DeviceObj)
    Scope (\\_SB.PCI0)
    {{
        Device (PNLF) {{
            Name (_HID, EisaId ("APP0002"))
        }}
    }}
}}
'''

_TEMPLATES["SSDT-GPI0"] = '''
DefinitionBlock ("", "SSDT", 2, "CORP", "SsdtGpi0", 0x00001000)
{{
    External (GPI0, DeviceObj)
    Scope (\\_SB)
    {{
        // GPIO pinning for I2C trackpad
    }}
}}
'''

_TEMPLATES["SSDT-GPRW"] = '''
DefinitionBlock ("", "SSDT", 2, "HACK", "GPRW", 0x00000000)
{{
    // Сон/пробуждение: macOS не просыпается по _PRW со значением 0x6D.
    // Работает вместе с ACPI > Patch, который переименовывает _PRW в XPRW.
    // Имя в External и в вызове обязано совпадать с Replace в config.plist:
    // с XGPR вместо XPRW метод GPRW падал на вызове несуществующего метода.
    External (XPRW, MethodObj)    // 2 Arguments

    Method (GPRW, 2, NotSerialized)
    {{
        If ((0x6D == Arg0))
        {{
            Return (Package (0x02) {{ 0x6D, Zero }})
        }}
        If ((0x0D == Arg0))
        {{
            Return (Package (0x02) {{ 0x0D, Zero }})
        }}
        Return (XPRW (Arg0, Arg1))
    }}
}}
'''

_TEMPLATES["SSDT-HPET"] = ''
_TEMPLATES["SSDT-XOSI"] = ''


def get_template(name: str) -> str:
    return _TEMPLATES.get(name, "")


def render_template(name: str) -> str:
    """Шаблон в виде готового DSL: снимает экранирование фигурных скобок."""
    tmpl = get_template(name)
    if not tmpl:
        return ""
    return tmpl.format()


def _enclosing_scopes(dsl_text: str, index: int) -> list[str]:
    """Имена Scope/Device, внутри которых стоит позиция ``index`` (снаружи внутрь)."""
    prefix = dsl_text[:index]
    names: list[str] = []
    depth = 0
    for pos in range(len(prefix) - 1, -1, -1):
        char = prefix[pos]
        if char == "}":
            depth += 1
        elif char == "{":
            depth -= 1
            if depth < 0:
                depth = 0
                head = prefix[:pos]
                match = re.search(r"(Device|Scope|Processor)\s*\(\s*([^)]+)\)\s*$", head)
                if match:
                    names.append(match.group(2).strip())
    names.reverse()
    return names


def rhub_path(dsl_text: str) -> str:
    """Полный ACPI-путь устройства RHUB внутри XHCI (пусто, если его нет).

    USB-хаб на новых платах объявлен как ``Device (RHUB)``; SSDT-RHUB гасит его
    через ``_STA = 0``, и macOS сам поднимает порты заново.
    """
    match = re.search(r"Device\s*\(\s*RHUB\s*\)", dsl_text or "", re.IGNORECASE)
    if not match:
        return ""
    parts: list[str] = []
    for scope in _enclosing_scopes(dsl_text, match.start()):
        parts.extend(part for part in scope.split(".") if part)
    parts.append("RHUB")
    return "\\" + ".".join(parts)


_IRQ_DEVICE_RE = re.compile(r"Device\s*\(\s*([A-Za-z0-9_]+)\s*\)", re.IGNORECASE)
_IRQ_NOFLAGS_RE = re.compile(r"IRQNoFlags\s*\(\s*\)", re.IGNORECASE)
_IRQ_DEVICES = ("HPET", "RTC", "TIMR")


def irq_conflict_devices(dsdt_text: str) -> list[str]:
    """Устройства HPET/RTC/TIMR с IRQNoFlags — источник IRQ-конфликтов.

    Пока у этих устройств заняты прерывания, macOS не стартует; убирают их
    правкой DSDT через SSDTTime, универсального готового .aml нет. Функция
    нужна, чтобы честно сказать пользователю, что SSDT-HPET обязателен,
    вместо тихого пропуска таблицы.
    """
    text = dsdt_text or ""
    found: list[str] = []
    for match in _IRQ_DEVICE_RE.finditer(text):
        name = match.group(1).upper()
        if name not in _IRQ_DEVICES or name in found:
            continue
        tail = text[match.end():match.end() + 1200]
        next_device = _IRQ_DEVICE_RE.search(tail)
        if next_device:
            tail = tail[:next_device.start()]
        if _IRQ_NOFLAGS_RE.search(tail):
            found.append(name)
    return found


def _device_block(dsdt_text: str, name: str) -> tuple[str, str]:
    """Полный ACPI-путь устройства и текст его тела (пусто, если не нашли)."""
    text = dsdt_text or ""
    match = re.search(rf"Device\s*\(\s*{re.escape(name)}\s*\)", text, re.IGNORECASE)
    if not match:
        return "", ""
    start = text.find("{", match.end())
    if start < 0:
        return "", ""
    depth = 0
    for pos in range(start, len(text)):
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
            if depth == 0:
                parts = [part.strip().lstrip("\\")
                         for scope in _enclosing_scopes(text, match.start())
                         for part in scope.split(".") if part.strip("\\")]
                parts.append(name)
                return "\\" + ".".join(parts), text[start + 1:pos]
    return "", ""


def _resources_without_irq(body: str) -> Optional[str]:
    """Тело ResourceTemplate без IRQNoFlags — ровно то, что нужно SSDT-HPET.

    None — ресурсов в устройстве нет совсем; "" — ресурсы были только из IRQ,
    такой _CRS тоже допустим (устройство остаётся без ресурсов).
    """
    match = re.search(r"ResourceTemplate\s*\(\s*\)", body or "", re.IGNORECASE)
    if not match:
        return None
    start = body.find("{", match.end())
    if start < 0:
        return None
    depth = 0
    for pos in range(start, len(body)):
        if body[pos] == "{":
            depth += 1
        elif body[pos] == "}":
            depth -= 1
            if depth == 0:
                inner = body[start + 1:pos]
                inner = re.sub(r"IRQNoFlags\s*\(\s*\)\s*\{[^}]*\}", "", inner,
                               flags=re.IGNORECASE)
                return inner.strip()
    return None


def build_hpet_fix(dsdt_text: str) -> tuple[str, list]:
    """DSL для SSDT-HPET и ACPI-патчи переименования _CRS (пусто без конфликтов).

    Как в SSDTTime: у HPET/RTC/TIMR в DSDT убираются занятые IRQ. Оригинальный
    _CRS переименовывается в XCRS патчем ACPI, а SSDT даёт новый _CRS с теми же
    адресами, но без IRQNoFlags.
    """
    scopes: list[tuple[str, str]] = []
    patches: list = []
    for name in irq_conflict_devices(dsdt_text):
        path, body = _device_block(dsdt_text, name)
        if not path:
            continue
        resources = _resources_without_irq(body)
        if resources is None:
            continue
        scopes.append((path, resources))
        patches.append({
            "Base": path,
            "BaseSkip": 0,
            "Comment": f"Rename _CRS to XCRS ({name})",
            "Count": 0,
            "Enabled": True,
            "Find": b"_CRS",
            "Limit": 0,
            "Mask": b"",
            "OemTableId": b"",
            "Replace": b"XCRS",
            "ReplaceMask": b"",
            "Skip": 0,
            "TableLength": 0,
            "TableSignature": b"DSDT",
        })
    if not scopes:
        return "", []
    lines = ["", 'DefinitionBlock ("", "SSDT", 2, "HACK", "SsdtHpet", 0x00000000)', "{"]
    for path, _ in scopes:
        lines.append(f"    External ({path}, DeviceObj)")
    for path, resources in scopes:
        lines.extend([
            "",
            f"    Scope ({path})",
            "    {",
            "        Method (_CRS, 0, NotSerialized)",
            "        {",
            "            Name (RBUF, ResourceTemplate ()",
            "            {",
        ])
        for line in resources.splitlines():
            stripped = line.strip()
            if stripped:
                lines.append("                " + stripped)
        lines.extend([
            "            })",
            "            Return (RBUF)",
            "        }",
            "    }",
        ])
    lines.extend(["}", ""])
    return "\n".join(lines), patches


def build_usb_reset(dsl_text: str) -> str:
    """DSL для SSDT-USB-Reset по декомпилированному DSDT (пусто без RHUB)."""
    path = rhub_path(dsl_text)
    if not path:
        return ""
    return f'''
DefinitionBlock ("", "SSDT", 2, "Hackic", "UsbReset", 0x00000000)
{{
    External ({path}, DeviceObj)

    Scope ({path})
    {{
        Method (_STA, 0, NotSerialized)
        {{
            Return (Zero)
        }}
    }}
}}
'''


def _iasl_available() -> bool:
    try:
        r = hidden_run(["iasl", "--version"], capture_output=True, timeout=10)
        return r.returncode == 0
    except Exception:
        return False


def find_iasl(ensure: bool = False) -> Optional[Path]:
    """Ищет бинарник iasl на системе; при ensure=True пробует скачать и распаковать.

    Логика автозагрузки аналогична SSDTTime (corpnewt). Проверяет: рядом с
    приложением, в PATH и в кэш-тулзах приложения.
    """
    candidates = Path("iasl.exe"), Path("iasl")
    for c in candidates:
        if _is_pe_binary(c):
            return c
    import shutil
    p = shutil.which("iasl")
    if p:
        return Path(p)
    if os.name != "nt":
        # macOS/Linux: Windows-архив iasl не подойдёт, ищем системный компилятор
        # (на macOS ставится через `brew install acpica`).
        for folder in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin"):
            candidate = Path(folder) / "iasl"
            if candidate.is_file():
                return candidate
        return None
    # кэш-тулзы приложения: ELF из старых загрузок не годится
    try:
        from ..builder.cache_manager import cache_dir
        cached = cache_dir() / "tools" / "iasl.exe"
        if cached.exists():
            if _is_pe_binary(cached):
                return cached
            cached.unlink(missing_ok=True)
    except Exception:
        pass
    if ensure:
        return _download_iasl()
    return None


def _download_iasl_legacy_removed():
    raise RuntimeError("removed")


def build_plug_alt(count: int = 32) -> str:
    """SSDT-PLUG-ALT для AMD: объявляет CP00…CPxx с plugin-type.

    macOS видит процессорные устройства ACPI0007 и включает X86PlatformPlugin
    через _DSM("plugin-type" = 1) на первом ядре. Остальные ядра нужны только
    как заглушки: у них нет _DSM, но есть _STA, который возвращает 0x0F только
    под Darwin. Таблица соответствует SSDT-PLUG-ALT из базы OCAT.
    """
    lines = ['DefinitionBlock ("", "SSDT", 2, "ACDT", "CpuPlugA", 0x00003000)',
             "{",
             "    External (_SB_, DeviceObj)",
             "",
             "    Scope (\\_SB)",
             "    {"]
    for index in range(count):
        name = f"CP{index:02X}"
        uid = "Zero" if index == 0 else ("One" if index == 1 else f"0x{index:02X}")
        lines.extend([
            f"        Processor ({name}, 0x{index:02X}, 0x00000510, 0x06)",
            "        {",
            '            Name (_HID, "ACPI0007")',
            f"            Name (_UID, {uid})",
            "            Method (_STA, 0, NotSerialized)",
            "            {",
            '                If (_OSI ("Darwin"))',
            "                {",
            "                    Return (0x0F)",
            "                }",
            "                Else",
            "                {",
            "                    Return (Zero)",
            "                }",
            "            }",
        ])
        if index == 0:
            lines.extend([
                "            Method (_DSM, 4, NotSerialized)",
                "            {",
                "                If ((Arg2 == Zero))",
                "                {",
                "                    Return (Buffer (One) { 0x03 })",
                "                }",
                "                Return (Package (0x02)",
                "                {",
                '                    "plugin-type",',
                "                    One",
                "                })",
                "            }",
            ])
        lines.extend(["        }", ""])
    lines.extend(["    }", "}", ""])
    return "\n".join(lines)


def compile_dsl(dsl_text: str, out_dir: Path, name: str) -> Optional[Path]:
    """Компилирует DSL-текст в .aml через iasl.

    Возвращает путь к .aml или None при неудаче (нет iasl / ошибка компиляции).
    """
    iasl = find_iasl()
    if not iasl:
        return None
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dsl_path = out_dir / f"{name}.dsl"
    dsl_path.write_text(dsl_text, encoding="utf-8")
    try:
        hidden_run(
            [str(iasl), "-p", str(out_dir / name), str(dsl_path)],
            capture_output=True, timeout=30,
        )
    except Exception:
        return None
    aml = out_dir / f"{name}.aml"
    return aml if aml.exists() else None


def generate_ssdt(name: str, profile: HardwareProfile, out_dir: Path,
                  dsdt_text: str = "") -> Optional[Path]:
    """Генерирует один SSDT-файл .aml; USB-Reset и PLUG-ALT строятся кодом."""
    generated = {
        "SSDT-USB-Reset": lambda: build_usb_reset(dsdt_text),
        "SSDT-PLUG-ALT": lambda: build_plug_alt(),
    }
    if name in generated:
        dsl = generated[name]()
        return compile_dsl(dsl, out_dir, name) if dsl else None
    tmpl = render_template(name)
    if not tmpl:
        return None  # нет шаблона — фолбэк на встроенный .aml/SSDTTime
    aml = compile_dsl(tmpl, out_dir, name)
    return aml


class SSDTFactory:
    """Точка входа для генерации набора SSDT."""

    def __init__(self, profile: HardwareProfile, dsdt_text: str = ""):
        self.profile = profile
        # Декомпилированный DSDT: нужен для таблиц, которые строятся по железу
        # (сейчас — SSDT-USB-Reset по устройству RHUB).
        self.dsdt_text = dsdt_text

    def _assets_acpi_dir(self) -> Path:
        """Папка со встроенными готовыми .aml — фолбэк, если iasl недоступен."""
        return Path(__file__).resolve().parent.parent / "assets" / "acpi"

    def _bundled_aml_path(self, name: str) -> Optional[Path]:
        """Ищет подходящий встроенный .aml для SSDT (fallback по имени)."""
        d = self._assets_acpi_dir()
        # точное имя
        exact = d / f"{name}.aml"
        if exact.exists():
            return exact
        # PNLF с UID-суффиксом: берём первый попавшийся
        if name == "SSDT-PNLF":
            for p in d.glob("SSDT-PNLF*.aml"):
                return p
        return None

    def _effective_names(self) -> list[str]:
        """Список таблиц под профиль, с поправкой на содержимое DSDT.

        AWAC добавляется, только если в DSDT действительно есть эти часы:
        на старых платах таблица бессмысленна и только злит валидатор.
        """
        names = [spec.name for spec in required_ssdts(self.profile)]
        if self.dsdt_text and "AWAC" not in self.dsdt_text:
            names = [n for n in names if n != "SSDT-AWAC"]
        return names

    def _compiled(self, name: str, out_dir: Path) -> Optional[Path]:
        try:
            return generate_ssdt(name, self.profile, out_dir, dsdt_text=self.dsdt_text)
        except Exception:
            return None

    def _bundled(self, name: str, out_dir: Path) -> Optional[Path]:
        source = self._bundled_aml_path(name)
        if source is None:
            return None
        # Имя файла в EFI должно совпадать с записью в ACPI > Add. Встроенные
        # таблицы бывают с суффиксом (SSDT-PNLF-UID14.aml), а config.plist
        # ссылается на SSDT-PNLF.aml — иначе OpenCore молча не загрузит
        # таблицу, а аудит покажет «ACPI-файл не найден».
        target = out_dir / f"{name}.aml"
        if not target.exists():
            target.write_bytes(source.read_bytes())
        return target

    def generate_all(self, out_dir: Path) -> list[dict]:
        """Генерирует все SSDT для профиля.

        Сначала берётся готовый встроенный .aml: он проверен на реальных
        платах, а DSL-шаблон даёт упрощённую таблицу. Шаблон компилируется
        только когда готового .aml нет, иначе статус ``template-only``.
        """
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        results: list[dict] = []
        for name in self._effective_names():
            target = self._bundled(name, out_dir)
            status = "bundled"
            if target is None:
                target = self._compiled(name, out_dir)
                status = "compiled"
            if target is None:
                status = "template-only"
            results.append({
                "name": name,
                "status": status,
                "path": str(target) if target else "",
            })
        return results

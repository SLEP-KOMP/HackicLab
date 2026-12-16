"""Каталог материнских плат с Thunderbolt: чипсет, контроллер, SSDT, статус.

Данные сверены с репозиторием utopia-team/Thunderbolt (готовые SSDT и
прошивки NVM), спецификациями плат и отчётами сообщества. Запись — не
гарантия всех портов и режимов: даже при определённом контроллере hot-plug
и сон требуют SSDT и настроек BIOS, а для видео нужен DisplayPort IN от
видеокарты. Отдельный Thunderbolt header нужен для PCIe-карт, а не для
распаянных на плате контроллеров.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .thunderbolt import status_label


@dataclass(frozen=True)
class Motherboard:
    """Одна плата из каталога: чипсет, сокет, встроенный Thunderbolt и SSDT."""

    key: str
    vendor: str
    name: str
    chipset_key: str
    socket: str
    thunderbolt: str        # "Thunderbolt 3" / "Thunderbolt 4" / ""
    tb_controller: str      # текстом: "Intel Titan Ridge (JHL7540)" и т.п.
    tb_status: str          # verified / compatible / experimental / unsupported
    ssdt: str = ""
    ru: str = ""
    en: str = ""
    sources: tuple[str, ...] = ("thunderbolt_ssdt",)


BOARDS: tuple[Motherboard, ...] = (
    Motherboard(
        "gigabyte_z390_designare", "Gigabyte", "Z390 DESIGNARE",
        "intel_z390", "LGA1151", "Thunderbolt 3",
        "Intel Titan Ridge (JHL7540)", "verified",
        "SSDT-Z390-DESIGNARE-TB3HP-V4.aml",
        "Встроенный Thunderbolt 3 (Titan Ridge, JHL7540). Известная "
        "Hackintosh-плата: SSDT и прошивка NVM из utopia-team/Thunderbolt; "
        "замените RPxx в SSDT под свой root port, в BIOS Security Level = "
        "Disabled. Для видео — DisplayPort IN от видеокарты.",
        "Onboard Thunderbolt 3 (Titan Ridge, JHL7540). Well-known Hackintosh "
        "board: SSDT and NVM firmware from utopia-team/Thunderbolt; replace "
        "RPxx in the SSDT with your root port, BIOS Security Level = Disabled. "
        "Video needs a DisplayPort IN cable from the GPU.",
    ),
    Motherboard(
        "gigabyte_z490_vision_d", "Gigabyte", "Z490 VISION D",
        "intel_z490", "LGA1200", "Thunderbolt 3",
        "Intel Titan Ridge", "verified",
        "SSDT-Gigabyte-Z490-Vision-D-TB3.aml",
        "Встроенный Thunderbolt 3 (Titan Ridge), 2× TB3 Type-C. Есть SSDT "
        "для платы и прошивка NVM (Vision D); hot-plug требует SSDT под свой "
        "root port, в BIOS Security Level = Disabled.",
        "Onboard Thunderbolt 3 (Titan Ridge), 2× TB3 Type-C. Board SSDT and "
        "NVM firmware (Vision D) exist; hot-plug needs an SSDT for your root "
        "port, BIOS Security Level = Disabled.",
    ),
    Motherboard(
        "gigabyte_b550_vision_d", "Gigabyte", "B550 VISION D",
        "amd_b550", "AM4", "Thunderbolt 3",
        "Intel Titan Ridge", "verified",
        "SSDT-Gigabyte-B550-Vision-D-TB3.aml",
        "Встроенный Thunderbolt 3 (Titan Ridge) на AM4. Есть SSDT для платы; "
        "на AMD Thunderbolt работает через AppleVTD, поэтому VT-d должен быть "
        "включён, а DisableIoMapper — выключен.",
        "Onboard Thunderbolt 3 (Titan Ridge) on AM4. A board SSDT exists; on "
        "AMD Thunderbolt relies on AppleVTD, so VT-d must be enabled and "
        "DisableIoMapper disabled.",
    ),
    Motherboard(
        "gigabyte_x299x_designare_10g", "Gigabyte", "X299X DESIGNARE 10G",
        "intel_x299", "LGA2066", "Thunderbolt 3",
        "Intel Thunderbolt 3 (точная модель не подтверждена)", "compatible",
        "SSDT-Gigabyte-Designare-X299X-10G-TB3.aml",
        "Встроенный Thunderbolt 3 (2× Type-C, 2× DisplayPort In) на X299. "
        "Есть SSDT для платы; точный контроллер на спецификации не указан — "
        "проверьте фактический PCI ID через сканер.",
        "Onboard Thunderbolt 3 (2× Type-C, 2× DisplayPort In) on X299. A board "
        "SSDT exists; the exact controller is not listed in the spec — check "
        "the actual PCI ID with the scanner.",
    ),
    Motherboard(
        "asrock_z390_phantom_itx_ac", "ASRock", "Z390 Phantom Gaming-ITX/ac",
        "intel_z390", "LGA1151", "Thunderbolt 3",
        "Intel Thunderbolt 3 (точная модель не подтверждена)", "compatible",
        "SSDT-ASRock-Z390-Z370-ITX-ac-TB3.aml",
        "Встроенный Thunderbolt 3 (1× Type-C), Mini-ITX. Есть общий SSDT для "
        "Z390/Z370 ITX/ac (упоминается и Fatal1ty Z370 Gaming-ITX/ac); "
        "контроллер проверьте по PCI ID. Hot-plug требует SSDT.",
        "Onboard Thunderbolt 3 (1× Type-C), Mini-ITX. A shared SSDT exists for "
        "Z390/Z370 ITX/ac (Fatal1ty Z370 Gaming-ITX/ac is also mentioned); "
        "check the controller by PCI ID. Hot-plug needs an SSDT.",
    ),
    Motherboard(
        "asrock_z490_phantom_itx_tb3", "ASRock", "Z490 Phantom Gaming-ITX/TB3",
        "intel_z490", "LGA1200", "Thunderbolt 3",
        "Titan Ridge LP (15e7)", "compatible",
        "SSDT-ASRock-Z490-ITX-ac-TB3.aml",
        "Встроенный Thunderbolt 3 (1× Type-C), Mini-ITX на Z490. По README "
        "utopia-team используется Titan Ridge LP (device ID 15e7); есть SSDT "
        "для платы и прошивка NVM.",
        "Onboard Thunderbolt 3 (1× Type-C), Mini-ITX on Z490. Per the "
        "utopia-team README it uses Titan Ridge LP (device ID 15e7); a board "
        "SSDT and NVM firmware exist.",
    ),
    Motherboard(
        "asus_proart_z490_creator_10g", "ASUS", "ProArt Z490-CREATOR 10G",
        "intel_z490", "LGA1200", "Thunderbolt 3",
        "Intel Thunderbolt 3 (точная модель не подтверждена)", "compatible",
        "SSDT-ASUS-Z490-ProArt-Creator-TB3.aml",
        "Встроенный Thunderbolt 3 (2× Type-C) на Z490. Есть SSDT для платы; "
        "точный контроллер на спецификации не подтверждён — проверьте PCI ID. "
        "Hot-plug и сон требуют SSDT и настройки BIOS.",
        "Onboard Thunderbolt 3 (2× Type-C) on Z490. A board SSDT exists; the "
        "exact controller is not confirmed by the spec — check the PCI ID. "
        "Hot-plug and sleep need an SSDT and BIOS settings.",
    ),
    Motherboard(
        "gigabyte_z390_aorus_xtreme", "Gigabyte", "Z390 AORUS XTREME",
        "intel_z390", "LGA1151", "Thunderbolt 3",
        "Intel Titan Ridge", "compatible",
        "SSDT-Gigabyte-Z390-AORUS-Xtreme-TB3.aml",
        "Встроенный Thunderbolt 3 (2× Type-C) на Z390. Есть SSDT для платы и "
        "прошивка NVM (Z390 AORUS XTREME NVM33); hot-plug требует SSDT.",
        "Onboard Thunderbolt 3 (2× Type-C) on Z390. A board SSDT and NVM "
        "firmware (Z390 AORUS XTREME NVM33) exist; hot-plug needs an SSDT.",
    ),
)

_BY_KEY = {board.key: board for board in BOARDS}


def _norm(text: str) -> str:
    return " ".join((text or "").lower().replace("-", " ").replace("_", " ").split())


def board_by_key(key: str) -> Optional[Motherboard]:
    """Плата по ключу записи («gigabyte_z390_designare»)."""
    return _BY_KEY.get((key or "").strip().lower())


def find_board(vendor: str, name: str) -> Optional[Motherboard]:
    """Плата каталога по строкам DMI (производитель и модель).

    Сравнение регистронезависимое, дефисы и лишние пробелы не важны.
    Если производитель в DMI пустой или с суффиксом («Gigabyte Technology
    Co., Ltd.»), он не мешает совпадению по модели.
    """
    want_vendor = _norm(vendor)
    want_name = _norm(name)
    if not want_name:
        return None
    best: Optional[Motherboard] = None
    best_len = 0
    for board in BOARDS:
        bv = _norm(board.vendor)
        bn = _norm(board.name)
        if bv and want_vendor and bv not in want_vendor and want_vendor not in bv:
            continue
        if bn and bn in want_name and len(bn) > best_len:
            best, best_len = board, len(bn)
    return best


def boards_with_thunderbolt() -> tuple[Motherboard, ...]:
    """Все платы каталога, у которых заявлен Thunderbolt."""
    return tuple(board for board in BOARDS if board.thunderbolt)


def boards_for_chipset(chipset_key: str) -> tuple[Motherboard, ...]:
    """Платы каталога для конкретного чипсета (ключ из ``chipsets.py``)."""
    key = (chipset_key or "").strip().lower()
    return tuple(board for board in BOARDS if board.chipset_key == key)


def board_note(board: Motherboard, lang: str = "ru") -> str:
    """Короткая строка для карточки железа: Thunderbolt, статус и SSDT."""
    use_en = str(lang).startswith("en")
    label = status_label(board.tb_status, lang)
    tb = board.thunderbolt
    if board.tb_controller:
        tb = f"{tb} · {board.tb_controller}" if tb else board.tb_controller
    head = f"{tb} ({label})" if tb else label
    if board.ssdt:
        head = f"{head} · SSDT: {board.ssdt}"
    text = board.en if use_en else board.ru
    return f"{head}. {text}" if text else head

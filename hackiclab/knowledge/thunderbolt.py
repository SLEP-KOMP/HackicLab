"""Thunderbolt: контроллеры, карты, требования и что из этого работает в macOS.

PCI Device ID (Intel, vendor 8086) сверены с ядром Linux
(``drivers/thunderbolt/nhi.h``) и реестром PCI ID. Правило: «работает» —
Alpine Ridge и Titan Ridge; Maple Ridge (TB4) — только холодная загрузка;
Goshen Ridge (TB4-хаб) и Barlow Ridge (TB5) — без подтверждённой поддержки;
Thunderbolt 1/2 — только старые системы и отдельные сценарии.

Наличие USB-C не означает наличие Thunderbolt: USB-C — это разъём, а
Thunderbolt — отдельный контроллер со своим протоколом.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ThunderboltModel:
    """Один контроллер/семейство: PCI ID, поколение и статус в macOS.

    ``status``: ``native`` (работает, hot-plug через SSDT), ``cold`` (только
    холодная загрузка), ``legacy`` (старые системы), ``unknown``/``unsupported``
    (поддержка не подтверждена).
    """

    key: str
    ids: tuple[str, ...]
    name: str
    status: str
    ru: str
    en: str


CONTROLLERS: tuple[ThunderboltModel, ...] = (
    ThunderboltModel(
        "titan-ridge",
        ("15e7", "15e8", "15e9", "15ea", "15eb", "15ec", "15ef", "15f0"),
        "Titan Ridge (JHL7540 / JHL7440 / JHL7340, Thunderbolt 3)",
        "native",
        "Titan Ridge работает в macOS; для hot-plug нужен SSDT под root port. "
        "JHL7540 — хост, JHL7440/JHL7340 — мостовые/док-варианты. Для видео "
        "нужен кабель DP → «DP IN» карты; в BIOS Security Level = Disabled, "
        "GPIO Force PWR = On.",
        "Titan Ridge works in macOS; hot-plug needs an SSDT for the root port. "
        "JHL7540 is the host, JHL7440/JHL7340 are bridge/dock variants. Video "
        "requires a DP cable into the card's DP IN; BIOS: Security Level = "
        "Disabled, GPIO Force PWR = On.",
    ),
    ThunderboltModel(
        "alpine-ridge",
        ("15bf", "15c0", "15c1", "15d2", "15d3", "15d4", "15d9", "15da"),
        "Alpine Ridge (JHL6540 / JHL6340 / JHL6240, Thunderbolt 3)",
        "native",
        "Alpine Ridge работает, но Dortania предупреждает: hot-plug и сон "
        "нестабильны (возможны kernel panic и отказ USB-C после сна). Hot-plug "
        "требует SSDT; без него устройства видны только при загрузке с "
        "подключённым устройством. JHL6240 (Alpine Ridge LP) — 15bf/15c0/15c1.",
        "Alpine Ridge works, but Dortania warns: hot-plug and sleep are unstable "
        "(kernel panics and USB-C breaking after sleep are possible). Hot-plug "
        "needs an SSDT; without it devices appear only when attached at boot. "
        "JHL6240 (Alpine Ridge LP) is 15bf/15c0/15c1.",
    ),
    ThunderboltModel(
        "maple-ridge",
        ("1133", "1134", "1135", "1136", "1137", "1138"),
        "Maple Ridge (JHL8540, Thunderbolt 4)",
        "cold",
        "Thunderbolt 4 в macOS: работает холодная загрузка с подключённым "
        "устройством, hot-plug обычно нет. Дерево шины требует правки прошивки "
        "карты.",
        "Thunderbolt 4 in macOS: cold boot with the device attached works, "
        "hot-plug usually not. Full bus tree needs modified card firmware.",
    ),
    ThunderboltModel(
        "goshen-ridge",
        ("0b26",),
        "Goshen Ridge (JHL8440, Thunderbolt 4 hub)",
        "unknown",
        "Goshen Ridge — хаб/периферия Thunderbolt 4, а не хост; поддержка в "
        "macOS не подтверждена. 15c0/15c1 — это Alpine Ridge LP, не Goshen Ridge.",
        "Goshen Ridge is a Thunderbolt 4 hub/peripheral, not a host; macOS "
        "support is unconfirmed. 15c0/15c1 are Alpine Ridge LP, not Goshen Ridge.",
    ),
    ThunderboltModel(
        "light-ridge",
        ("1513",),
        "Light Ridge (Thunderbolt 1)",
        "legacy",
        "Thunderbolt 1 (Light Ridge): драйверы Apple оставались в системе, но "
        "для OpenCore это отдельный старый сценарий без подтверждённых сборок.",
        "Thunderbolt 1 (Light Ridge): Apple drivers stayed in the system, but "
        "for OpenCore this is an old, unconfirmed scenario.",
    ),
    ThunderboltModel(
        "cactus-ridge",
        ("1547", "1548"),
        "Cactus Ridge DSL3510 / DSL3310 (Thunderbolt 1)",
        "legacy",
        "Cactus Ridge (DSL3510/DSL3310, Thunderbolt 1, 2012): старые платы "
        "расширения; поддержка ограничена старыми macOS, в OpenCore не "
        "подтверждена.",
        "Cactus Ridge (DSL3510/DSL3310, Thunderbolt 1, 2012): old expansion "
        "cards; support is limited to older macOS and unconfirmed in OpenCore.",
    ),
    ThunderboltModel(
        "falcon-ridge",
        ("156c", "156d"),
        "Falcon Ridge DSL5520 (Thunderbolt 2)",
        "legacy",
        "Falcon Ridge (DSL5520, Thunderbolt 2, 2013): отдельного решения для "
        "Hackintosh не описано; считать не подтверждённым.",
        "Falcon Ridge (DSL5520, Thunderbolt 2, 2013): no described Hackintosh "
        "solution; treat as unconfirmed.",
    ),
    ThunderboltModel(
        "barlow-ridge",
        ("5781", "5784", "5786", "57a4"),
        "Barlow Ridge (JHL9580/JHL9540/JHL9480/JHL9440, Thunderbolt 5)",
        "unsupported",
        "Thunderbolt 5 (Barlow Ridge): официальных подтверждений работы в macOS "
        "и Hackintosh нет — не рассчитывайте на поддержку.",
        "Thunderbolt 5 (Barlow Ridge): no confirmed macOS or Hackintosh support — "
        "do not rely on it.",
    ),
)


@dataclass(frozen=True)
class ThunderboltCard:
    """Плата расширения PCIe Thunderbolt, её контроллер и статус."""

    key: str
    vendor: str
    name: str
    controller: str
    generation: str      # "tb3" / "tb4"
    status: str          # verified / compatible / experimental / unsupported
    ru: str
    en: str
    sources: tuple[str, ...] = ("thunderbolt_ssdt",)


CARDS: tuple[ThunderboltCard, ...] = (
    ThunderboltCard(
        "gc-titan-ridge", "Gigabyte", "GC-TITAN RIDGE (Rev. 2.0)",
        "titan-ridge", "tb3", "verified",
        "Titan Ridge (JHL7540), 2× TB3 Type-C, DP IN. Нужны слот PCIe x4, "
        "Thunderbolt header (THB_C), кабель DP IN от видеокарты, SSDT под root "
        "port (есть в utopia-team/Thunderbolt), BIOS Security Level = Disabled "
        "и GPIO Force PWR = On. Часто требуется прошивка NVM.",
        "Titan Ridge (JHL7540), 2× TB3 Type-C, DP IN. Needs a PCIe x4 slot, a "
        "Thunderbolt header (THB_C), a DP IN cable from the GPU, an SSDT for "
        "the root port (utopia-team/Thunderbolt has one), BIOS Security Level "
        "= Disabled and GPIO Force PWR = On. NVM firmware is often needed.",
    ),
    ThunderboltCard(
        "gc-alpine-ridge", "Gigabyte", "GC-ALPINE RIDGE (Rev. 2.0)",
        "alpine-ridge", "tb3", "compatible",
        "Alpine Ridge (JHL6540), TB3. Нужны THB_C (или перемычка пинов 3–5), "
        "DP IN, SSDT и часто прошивка NVM. Как и все Alpine Ridge, hot-plug и "
        "сон нестабильны.",
        "Alpine Ridge (JHL6540), TB3. Needs THB_C (or pins 3–5 jumpered), DP IN, "
        "an SSDT and often NVM firmware. Like all Alpine Ridge, hot-plug and "
        "sleep are unstable.",
    ),
    ThunderboltCard(
        "asus-thunderboltex-3", "ASUS", "ThunderboltEX 3",
        "alpine-ridge", "tb3", "compatible",
        "Alpine Ridge (JHL6540), TB3. Требует TB header ASUS (TB_HEADER) и "
        "DP IN; работает ограниченно, hot-plug через SSDT. Есть прошивки "
        "NVM18 (Rev B) и NVM26 (Rev C).",
        "Alpine Ridge (JHL6540), TB3. Requires an ASUS TB header (TB_HEADER) "
        "and DP IN; works with limits, hot-plug via SSDT. NVM18 (Rev B) and "
        "NVM26 (Rev C) firmware exist.",
    ),
    ThunderboltCard(
        "asrock-tb3-aic", "ASRock", "Thunderbolt 3 AIC R2.0",
        "alpine-ridge", "tb3", "compatible",
        "Alpine Ridge (JHL6540), 2× TB3 Type-C, DP IN + mDP IN, TBT header. "
        "Совместимость зависит от платы ASRock с Thunderbolt header; как "
        "Alpine Ridge — ограниченная стабильность сна и hot-plug.",
        "Alpine Ridge (JHL6540), 2× TB3 Type-C, DP IN + mDP IN, TBT header. "
        "Compatibility depends on an ASRock board with a Thunderbolt header; "
        "like Alpine Ridge, sleep and hot-plug stability is limited.",
    ),
    ThunderboltCard(
        "gc-maple-ridge", "Gigabyte", "GC-MAPLE RIDGE (Rev. 1.0)",
        "maple-ridge", "tb4", "experimental",
        "Maple Ridge (JHL8540), Thunderbolt 4, 2× TB4 Type-C, DP 1.4, PD до "
        "97 Вт. Нужны THB_C и DP IN; hot-plug требует SSDT. Экспериментально: "
        "macOS видит контроллер с Big Sur+, но полной гарантии нет.",
        "Maple Ridge (JHL8540), Thunderbolt 4, 2× TB4 Type-C, DP 1.4, PD up to "
        "97 W. Needs THB_C and DP IN; hot-plug requires an SSDT. Experimental: "
        "macOS sees the controller on Big Sur+, but there is no full guarantee.",
    ),
)


@dataclass(frozen=True)
class TbRequirement:
    """Что проверить, чтобы Thunderbolt вообще заработал в Hackintosh."""

    key: str
    ru: str
    en: str


REQUIREMENTS: tuple[TbRequirement, ...] = (
    TbRequirement(
        "controller",
        "Контроллер Thunderbolt на самой плате или совместимая PCIe-карта",
        "A Thunderbolt controller on the board itself or a compatible PCIe card",
    ),
    TbRequirement(
        "header",
        "Разъём Thunderbolt header (THB_C/TBT) — обязателен для карт расширения",
        "A Thunderbolt header (THB_C/TBT) is required for add-in cards",
    ),
    TbRequirement(
        "bios",
        "Поддержка контроллера в BIOS: Security Level = Disabled, GPIO Force "
        "PWR = On",
        "BIOS support: Security Level = Disabled, GPIO Force PWR = On",
    ),
    TbRequirement(
        "pcie",
        "Свободный слот PCIe x4 (не только x16/PEG) и свободные линии PCIe",
        "A free PCIe x4 slot (not just x16/PEG) and free PCIe lanes",
    ),
    TbRequirement(
        "dp_in",
        "DisplayPort IN от видеокарты — для вывода изображения через "
        "Thunderbolt-порт",
        "A DisplayPort IN cable from the GPU to output video through the "
        "Thunderbolt port",
    ),
    TbRequirement(
        "acpi",
        "ACPI/SSDT под свой root port (RPxx), например из "
        "utopia-team/Thunderbolt",
        "An ACPI/SSDT for your root port (RPxx), e.g. from "
        "utopia-team/Thunderbolt",
    ),
    TbRequirement(
        "hotplug_sleep",
        "Hot-plug и сон: Alpine Ridge проблемный, обычно нужен компромисс "
        "(SSDT, отключение TB в BIOS или загрузка с подключённым устройством)",
        "Hot-plug and sleep: Alpine Ridge is problematic and usually needs a "
        "trade-off (SSDT, disabling TB in BIOS, or booting with the device "
        "attached)",
    ),
    TbRequirement(
        "devices",
        "Внешние накопители, док-станции, аудиоинтерфейсы и мониторы — "
        "проверять отдельно после настройки шины",
        "External drives, docks, audio interfaces and monitors should be "
        "checked separately after the bus is up",
    ),
)

#: Статусы каталога плат и карт (в порядке от проверенного к неподдерживаемому).
STATUSES: tuple[str, ...] = ("verified", "compatible", "experimental", "unsupported")

_STATUS_LABELS = {
    "verified": ("Проверено", "Verified"),
    "compatible": ("Совместимо", "Compatible"),
    "experimental": ("Экспериментально", "Experimental"),
    "unsupported": ("Не поддерживается", "Unsupported"),
}

_BY_KEY = {model.key: model for model in CONTROLLERS}
_BY_ID = {pid: model for model in CONTROLLERS for pid in model.ids}
_CARD_BY_KEY = {card.key: card for card in CARDS}


def find_controller(ids) -> Optional[ThunderboltModel]:
    """Контроллер по списку PCI device id (строки вида '15ea')."""
    for raw in ids or ():
        key = str(raw).strip().lower().replace("0x", "")
        if key.startswith("dev_"):
            key = key[4:]
        model = _BY_ID.get(key)
        if model is not None:
            return model
    return None


def controller_by_key(key: str) -> Optional[ThunderboltModel]:
    """Контроллер по ключу записи базы («titan-ridge»)."""
    return _BY_KEY.get((key or "").strip().lower())


def find_model(text: str) -> Optional[ThunderboltModel]:
    """Контроллер по ключу или человекочитаемому имени («Titan Ridge ...»)."""
    value = (text or "").strip()
    if not value:
        return None
    by_key = controller_by_key(value)
    if by_key is not None:
        return by_key
    low = value.lower()
    best: Optional[ThunderboltModel] = None
    best_len = 0
    for model in CONTROLLERS:
        short = model.name.lower().split(" (")[0].strip()
        for needle in (model.name.lower(), short):
            if needle and needle in low and len(needle) > best_len:
                best, best_len = model, len(needle)
    return best


def card_by_key(key: str) -> Optional[ThunderboltCard]:
    """Плата расширения по ключу записи базы («gc-titan-ridge»)."""
    return _CARD_BY_KEY.get((key or "").strip().lower())


def cards() -> tuple[ThunderboltCard, ...]:
    return CARDS


def status_label(status: str, lang: str = "ru") -> str:
    """Подпись статуса платы/карты для двух языков."""
    pair = _STATUS_LABELS.get((status or "").strip().lower())
    if pair is None:
        return status
    return pair[1] if str(lang).startswith("en") else pair[0]


def model_name(model: Optional[ThunderboltModel]) -> str:
    return model.name if model is not None else ""


def status_for(model: Optional[ThunderboltModel]) -> str:
    return model.status if model is not None else "unknown"


def supported_models() -> tuple[ThunderboltModel, ...]:
    return tuple(m for m in CONTROLLERS if m.status in ("native", "cold"))


def requirement_lines(lang: str = "ru") -> tuple[str, ...]:
    """Требования к Thunderbolt в Hackintosh на выбранном языке."""
    use_en = str(lang).startswith("en")
    return tuple(item.en if use_en else item.ru for item in REQUIREMENTS)

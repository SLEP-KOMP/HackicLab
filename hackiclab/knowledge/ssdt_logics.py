"""Какие SSDT-таблицы нужны профилю и откуда их брать.

SSDT — таблицы ACPI: часть собирается из DSL-шаблона, часть кладётся готовым
`.aml` из `assets/ssdt`, а что-то строится SSDTTime по DSDT конкретной платы.
В EFI попадают только применимые таблицы: лишний `.aml` без записи в
`ACPI > Add` лишь мешает, а запись без файла ломает загрузку.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..scanner.models import HardwareProfile


@dataclass
class SSDTSpec:
    name: str
    label: str
    desc: str
    template: bool = True        # можно собрать из DSL-шаблона (иначе нужен SSDTTime/DSDT)
    bundled: bool = True         # есть встроенный .aml фолбэк
    conditions: str = ""         # текстовое описание условия применения


SSDT_DB: list[SSDTSpec] = [
    SSDTSpec("SSDT-PLUG", "Power management (plugin-type)",
             "Включает CPU power management — нужен почти всем Intel."),
    SSDTSpec("SSDT-GPRW", "Sleep fix (GPRW)",
             "Патч GPRW/PRW — сон и пробуждение ноутбуков.",
             template=True, bundled=False,
             conditions="Ноутбук: без него macOS просыпается сразу после сна."),
    SSDTSpec("SSDT-IMEI", "IMEI device",
             "Добавляет IMEI на платах без него (Sandy/Ivy Bridge).", template=False),
    SSDTSpec("SSDT-EC", "Fake EC (desktop)",
             "Фейковый Embedded Controller для desktop — обязателен."),
    SSDTSpec("SSDT-EC-USBX", "Fake EC + USB power (laptop)",
             "Фейковый EC + силы USB для ноутбуков."),
    SSDTSpec("SSDT-PNLF", "Backlight (laptop)",
             "Управление яркостью экрана — только для ноутбуков."),
    SSDTSpec("SSDT-AWAC", "AWAC → RTC",
             "Переключение AWAC-часов на RTC (обычно 300-серия и новее)."),
    SSDTSpec("SSDT-XOSI", "_OSI compatibility",
             "Возвращает 'Windows'-ответы для ACPI-совместимости."),
    SSDTSpec("SSDT-HPET", "Fix IRQ conflicts",
             "Убирает IRQ-конфликты HPET — часто нужен на ноутбуках."),
    SSDTSpec("SSDT-PMC", "PMCR (300-series)",
             "Добавляет устройство PMCR для нативной NVRAM на 300-серии."),
    SSDTSpec("SSDT-USBX", "USB power properties",
             "Базовые свойства питания USB."),
    SSDTSpec("SSDT-GPI0", "GPIO (laptop)",
             "Разблокирует GPIO для I2C-тачпадов."),
    SSDTSpec("SSDT-CPUR", "AMD CPU devices (Zen)",
             "Переименовывает CPU-объекты в CPUR для AMD-патчей ядра; без неё Ryzen часто не стартует.",
             template=True, bundled=True,
             conditions="AMD Ryzen/Threadripper (Zen): подставляется вместо SSDT-PLUG."),
    SSDTSpec("SSDT-PLUG-ALT", "Power management (12+ Gen, Device CPU)",
             "Объявляет CP00…CP1F как устройства ACPI0007 и ставит plugin-type=1 "
             "на первое ядро: на Alder/Raptor Lake процессоры описаны как Device, "
             "и обычный SSDT-PLUG их не находит.",
             template=True, bundled=True,
             conditions="Intel 12-е поколение и новее (OEM-таблица "
                         "OpenCorePkg SSDT-PLUG-ALT)."),
    SSDTSpec("SSDT-UNC", "Uncore bridges (HEDT)",
             "Гасит несуществующие uncore-мосты сокетов X99/X299: с macOS 11 "
             "IOPCIFamily падает, как только видит такой мост.",
             template=True, bundled=True,
             conditions="HEDT: X58/X79/X99/X299 (Sandy-E, Ivy-E, Haswell-E, "
                         "Broadwell-E, Skylake-X)."),
    SSDTSpec("SSDT-RTC0-RANGE", "RTC range (HEDT)",
             "Задаёт длину региона RTC 0x02, иначе macOS не поднимает "
             "часы на X99/X299 и Big Sur и новее не стартуют.",
             template=True, bundled=True,
             conditions="HEDT начиная с Haswell-E (X99) и новее."),
    SSDTSpec("SSDT-USB-Reset", "USB reset (RHUB)",
             "Гасит корневой хаб RHUB, чтобы macOS поднял порты заново; "
             "собирается по DSDT, готового .aml нет.",
             template=True, bundled=False,
             conditions="В DSDT есть Device (RHUB) — обычно Intel Skylake и новее."),
]

_BY_NAME = {spec.name: spec for spec in SSDT_DB}


def required_ssdts(profile: HardwareProfile) -> list[SSDTSpec]:
    """Применимые к профилю таблицы в порядке загрузки.

    Ноутбукам нужен EC-USBX вместо EC и добавляются PNLF, HPET, XOSI, GPI0;
    десктопам — EC и USBX, у Intel ещё AWAC, а на 300-серии и PMCR.
    AMD не получает PLUG: X86PlatformPlugin на нём не работает, питанием
    процессора занимаются kernel-патчи AMD, а лишняя таблица только путает.
    Вместо неё AMD берёт пару CPUR + PLUG-ALT: первая переименовывает
    процессорные объекты, вторая объявляет их как ACPI0007 с plugin-type.
    """
    amd = (profile.cpu.vendor or "").lower() == "amd"
    laptop = profile.platform == "laptop"
    generation = int(getattr(profile.cpu, "generation", 0) or 0)

    if amd:
        names = ["SSDT-CPUR"]
    elif generation >= 12:
        # На Alder/Raptor Lake процессоры объявлены как Device, а не Processor:
        # SSDT-PLUG их не находит, нужна таблица с ACPI0007.
        names = ["SSDT-PLUG-ALT"]
    else:
        names = ["SSDT-PLUG"]
    if laptop:
        names.extend(("SSDT-EC-USBX", "SSDT-PNLF", "SSDT-GPRW", "SSDT-HPET",
                      "SSDT-XOSI", "SSDT-GPI0"))
    else:
        names.extend(("SSDT-EC", "SSDT-USBX"))
        if not amd:
            names.append("SSDT-AWAC")
            if profile.platform in ("desktop", "workstation", "mini"):
                names.append("SSDT-PMC")

    # Собирается только при наличии RHUB в DSDT: без него генератор вернёт
    # пустоту, и таблица просто не попадёт в ACPI.
    names.append("SSDT-USB-Reset")

    # HEDT: несуществующие uncore-мосты роняют IOPCIFamily с macOS 11, а
    # RTC длиной не 0x02 не даёт загрузиться Big Sur и новее.
    if profile.platform == "workstation":
        names.append("SSDT-UNC")
        if generation >= 4:
            names.append("SSDT-RTC0-RANGE")

    return [_BY_NAME[name] for name in names if name in _BY_NAME]

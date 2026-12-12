"""Рекомендованные Kernel-квирки по поколениям Intel (снимок пресетов OCAT).

Источник — `Database/preset/Kernel-Quirks.txt` из OCAT (OpenCore Auxiliary
Tools): для каждого поколения там перечислен набор квирков, с которым
собираются базовые конфиги. Наборы совпадают для десктопа, мобильных и NUC,
поэтому варианты Dell/HP сведены к общему максимуму.

Зачем: квирк, который забыли выставить, обычно виден только по панике или
зависанию на старте. Таблица позволяет сверить сгенерированный config.plist
с рекомендациями до записи на флешку.
"""

from __future__ import annotations

#: Поколение Intel -> минимальный набор Kernel -> Quirks из пресетов OCAT.
RECOMMENDED: dict[int, tuple[str, ...]] = {
    0: ("DisableIoMapper", "DisableLinkeditJettison", "PanicNoKextDump"),
    1: ("AppleCpuPmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
        "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    2: ("AppleCpuPmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
        "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    4: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
        "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    6: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
        "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    8: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
        "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    10: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
         "PanicNoKextDump", "PowerTimeoutKernelPanic", "XhciPortLimit"),
    11: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
         "DisableRtcChecksum", "PanicNoKextDump", "PowerTimeoutKernelPanic",
         "XhciPortLimit"),
    12: ("AppleXcpmCfgLock", "DisableIoMapper", "DisableLinkeditJettison",
         "DisableRtcChecksum", "PanicNoKextDump", "PowerTimeoutKernelPanic",
         "ProvideCurrentCpuInfo"),
    13: ("AppleXcpmCfgLock", "DisableLinkeditJettison", "PanicNoKextDump",
         "PowerTimeoutKernelPanic", "ProvideCurrentCpuInfo"),
    14: ("AppleXcpmCfgLock", "DisableLinkeditJettison", "PanicNoKextDump",
         "PowerTimeoutKernelPanic", "ProvideCurrentCpuInfo"),
}

#: Поколения, для которых в пресетах OCAT нет отдельного набора.
_UNLISTED: dict[int, int] = {3: 2, 5: 4, 7: 6, 9: 8, 15: 14}


def recommended(generation: int, vendor: str = "intel") -> tuple[str, ...]:
    """Набор квирков для поколения: ближайшее известное, иначе пустой кортеж."""
    if (vendor or "intel").lower() != "intel":
        return ()
    gen = int(generation or 0)
    if gen in RECOMMENDED:
        return RECOMMENDED[gen]
    base = _UNLISTED.get(gen)
    if base is not None:
        return RECOMMENDED[base]
    lower = [key for key in RECOMMENDED if key <= gen]
    return RECOMMENDED[max(lower)] if lower else ()


def missing(quirks: dict, generation: int, vendor: str = "intel") -> list[str]:
    """Квирки из рекомендаций, которых нет в блоке Kernel -> Quirks."""
    have = quirks if isinstance(quirks, dict) else {}
    return [name for name in recommended(generation, vendor)
            if name not in have]

"""Драйверы EFI, которых нет в архиве OpenCorePkg.

Релиз OpenCore приходит без `HfsPlusLegacy.efi`: драйвер для BIOS-загрузки
живёт в официальном наборе Apple-бинарников acidanthera/OcBinaryData.
Качаем его по требованию (только когда сборка идёт для легаси-платформы)
и кладём в кэш, чтобы повторная сборка не ходила в сеть.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Optional

from .cache_manager import cache_dir
from .fetcher import download_bytes

_OcBINARY = "https://raw.githubusercontent.com/acidanthera/OcBinaryData/master/Drivers/"

#: Имя файла -> прямая ссылка. Все ссылки проверены запросом (200, MZ).
EXTRA_DRIVERS: dict[str, str] = {
    "HfsPlusLegacy.efi": _OcBINARY + "HfsPlusLegacy.efi",
}


def is_extra(name: str) -> bool:
    return name in EXTRA_DRIVERS


def fetch(name: str, log=None) -> Optional[Path]:
    """Скачивает драйвер в кэш и возвращает путь (None — не получилось)."""
    url = EXTRA_DRIVERS.get(name)
    if not url:
        return None
    tools = cache_dir() / "drivers"
    tools.mkdir(parents=True, exist_ok=True)
    dst = tools / name
    if dst.exists() and dst.stat().st_size >= 4096:
        return dst
    try:
        data = download_bytes(url)
    except Exception as exc:
        if log is not None:
            log(f"  {name}: не скачался ({exc})")
        return None
    if len(data) < 4096 or data[:2] != b"MZ":
        if log is not None:
            log(f"  {name}: скачался не PE-файл ({len(data)} байт)")
        return None
    dst.write_bytes(data)
    return dst


def copy_to(name: str, target_dir: Path, log=None) -> Optional[Path]:
    """Кладёт драйвер в указанную папку (например EFI/OC/Drivers)."""
    source = fetch(name, log=log)
    if source is None:
        return None
    target_dir.mkdir(parents=True, exist_ok=True)
    dst = target_dir / name
    shutil.copy2(str(source), str(dst))
    return dst

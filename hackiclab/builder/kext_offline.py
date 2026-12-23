"""Встроенный офлайн-набор кекстов (``hackiclab/assets/kexts/offline``).

Часть экспериментальных кекстов разрешено распространять вместе с
программой, но их релизы на GitHub не всегда доступны (сеть, лимиты,
блокировки). Такие кексты лежат в архивах рядом с программой, а
``manifest.json`` хранит SHA-256, версию, источник и лицензию. Сборщик
берёт их из набора раньше сети, с обязательной сверкой контрольной суммы.

В набор входят только кексты с разрешающей лицензией и реальным спросом
базы:

- Acidanthera (BSD-3-Clause): ``Lilu``, ``VirtualSMC``, ``WhateverGreen``,
  ``AppleALC``, ``NVMeFix``, ``RestrictEvents``, ``AirportBrcmFixup``,
  ``CPUFriend``, ``HibernationFixup``, ``FeatureUnlock``, ``BrightnessKeys``,
  ``RTCMemoryFixup``;
- ``IntelMausiEthernet`` — GPL-2.0, рядом лежат лицензия и исходники;
- ``VoodooI2C`` — GPL-3.0, рядом лежат лицензия и исходники;
- ``VoodooPS2Controller`` — APSL-2.0 (в PlugIns входит ``VoodooInput.kext``),
  рядом лежат лицензия и исходники;
- ``WhateverXe`` — BSD-3-Clause;
- ``Radeonized`` (RembrandtGPU.kext) — MIT + AMD microcode (LICENSE.amdgpu);
- ``NullArc`` (PhxBringup.kext) — MIT/GPL-2.0.

``NootRX`` (автор против зеркал) и ``RealtekRTL8100`` (лицензия не
указана) сюда не входят — они остаются ручной загрузкой. ``USBToolBox``
не входит: у репозитория кекста нет подтверждённой лицензии (MIT только у
утилиты ``USBToolBox/Tool``). ``itlwm`` и ``AirportItlwm`` (GPL-2.0 +
отдельная лицензия Intel iwlwifi firmware) остаются сетевыми: релизы
версионные, по архиву ~15 МБ на macOS.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Callable, Optional

MANIFEST_NAME = "manifest.json"


def pack_root(root: Optional[Path] = None) -> Path:
    """Папка офлайн-набора: в исходниках и в собранной onedir-сборке."""
    if root is not None:
        return Path(root)
    base = getattr(sys, "_MEIPASS", None)
    if base:
        candidate = Path(base) / "hackiclab" / "assets" / "kexts" / "offline"
        if candidate.is_dir():
            return candidate
    return Path(__file__).resolve().parent.parent / "assets" / "kexts" / "offline"


def load_manifest(root: Optional[Path] = None) -> dict[str, dict]:
    """Содержимое manifest.json; при любой ошибке — пустой словарь."""
    path = pack_root(root) / MANIFEST_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {str(k): v for k, v in data.items() if isinstance(v, dict)}


def info(name: str, root: Optional[Path] = None) -> Optional[dict]:
    """Описание встроенного кекста по имени записи KEXT_DB."""
    entry = load_manifest(root).get(name)
    return entry if isinstance(entry, dict) else None


def available_names(root: Optional[Path] = None) -> set[str]:
    """Имена записей KEXT_DB, для которых есть встроенный набор."""
    return set(load_manifest(root))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def archive_for(name: str, root: Optional[Path] = None) -> Optional[Path]:
    """Архив встроенного кекста, если он на месте и совпал SHA-256."""
    entry = info(name, root)
    if not entry:
        return None
    filename = str(entry.get("file") or "")
    if not filename or Path(filename).name != filename:
        return None
    path = pack_root(root) / filename
    if not path.is_file():
        return None
    expected = str(entry.get("sha256") or "").lower()
    if not expected or sha256_file(path) != expected:
        return None
    return path


def _safe_extract(archive: Path, dest: Path) -> int:
    """Распаковка zip без выхода за пределы папки. Возвращает число файлов."""
    count = 0
    with zipfile.ZipFile(str(archive)) as z:
        for member in z.namelist():
            low = member.lower()
            if "__macosx" in low or ".dsym" in low:
                continue
            target = (dest / member).resolve()
            if target != dest and dest not in target.parents:
                continue
            z.extract(member, str(dest))
            count += 1
    return count


def extract_kext(name: str, dest_dir: Path, *, root: Optional[Path] = None,
                 log: Optional[Callable[[str], None]] = None) -> Optional[Path]:
    """Кладёт .kext из встроенного набора в dest_dir после сверки SHA-256.

    Возвращает dest_dir при успехе или None, если кекста нет в наборе,
    архив повреждён/не совпал по контрольной сумме или внутри нет .kext.
    """
    from .downloader import canonical_kext_name

    def say(text: str) -> None:
        if log is not None:
            log(text)

    entry = info(name, root)
    if not entry:
        return None
    archive = archive_for(name, root)
    if archive is None:
        say(f"{name}: встроенный набор отсутствует или не сошёлся SHA-256 — пробую сеть")
        return None
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="kext-offline-") as tmp:
        tmp_dir = Path(tmp)
        try:
            if not _safe_extract(archive, tmp_dir):
                say(f"{name}: встроенный архив пуст — пробую сеть")
                return None
        except (zipfile.BadZipFile, OSError) as exc:
            say(f"{name}: встроенный архив не распаковался ({exc}) — пробую сеть")
            return None
        kext_dirs = sorted(
            (p for p in tmp_dir.rglob("*.kext") if p.is_dir()),
            key=lambda p: len(p.parts))
        copied: list[str] = []
        for kext in kext_dirs:
            dst = dest_dir / canonical_kext_name(kext.name)
            if not dst.exists():
                shutil.copytree(str(kext), str(dst))
                copied.append(dst.name)
        if not copied:
            say(f"{name}: во встроенном архиве нет .kext — пробую сеть")
            return None
    version = str(entry.get("version") or "")
    suffix = f" {version}" if version else ""
    say(f"{name}: из встроенного набора (офлайн{suffix}) → {', '.join(copied)}")
    return dest_dir

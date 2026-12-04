"""Кексты, которых нет в GitHub-релизах: импорт с диска и кэш.

Часть проектов не публикует сборки релизами GitHub. NootRX (RDNA2 dGPU)
переехал на git.chefkiss.dev, а его страница закрыта Cloudflare и из кода
не скачивается; AppleIntelE1000e вообще не выкладывает файлы. Раньше такой
кекст просто пропадал из EFI.

Здесь он попадает в кэш один раз — из архива или папки, скачанной
пользователем на официальной странице. Дальше сборка берёт его оттуда
сама и больше ничего не спрашивает.
"""

from __future__ import annotations

import io
import plistlib
import shutil
import zipfile
from pathlib import Path
from typing import Optional

from .cache_manager import cache_dir, user_home


def manual_root() -> Path:
    """Папка с импортированными кекстами (переживает очистку кэша сборок)."""
    root = cache_dir() / "kexts-manual"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _canonical(name: str) -> str:
    from .downloader import canonical_kext_name

    return canonical_kext_name(name)


def _info(kext: Path) -> dict:
    info = kext / "Contents" / "Info.plist"
    if not info.is_file():
        return {}
    try:
        return plistlib.loads(info.read_bytes())
    except Exception:
        return {}


def _check_bundle(kext: Path) -> tuple[bool, str]:
    """Проверяет, что это живой кекст, а не пустая папка или обрезок."""
    data = _info(kext)
    if not data:
        return False, "нет Contents/Info.plist"
    bundle_id = data.get("CFBundleIdentifier")
    if not isinstance(bundle_id, str) or not bundle_id.strip():
        return False, "в Info.plist нет CFBundleIdentifier"
    exe = data.get("CFBundleExecutable") or ""
    if not isinstance(exe, str) or not exe:
        return False, "в Info.plist нет CFBundleExecutable"
    exe_path = kext / "Contents" / "MacOS" / exe
    if not exe_path.is_file():
        return False, f"нет исполняемого файла {exe}"
    if exe_path.stat().st_size < 1024:
        return False, f"исполняемый файл {exe} подозрительно мал"
    return True, ""


def _pick_kext(folder: Path, name: str) -> Optional[Path]:
    """Выбирает нужный .kext из распакованного архива."""
    candidates = [p for p in folder.rglob("*.kext") if p.is_dir()]
    if not candidates:
        return None
    wanted = _canonical(name).lower()
    for cand in candidates:
        if _canonical(cand.name).lower() == wanted:
            return cand
    # версия в имени папки: NootRX-2.0.0.kext
    stem = wanted[:-5]
    for cand in candidates:
        if stem in cand.name.lower():
            return cand
    return candidates[0] if len(candidates) == 1 else None


def _extract_zip(src: Path, dest: Path) -> str:
    """Распаковывает zip без выхода за пределы папки. Возвращает текст ошибки."""
    try:
        with zipfile.ZipFile(str(src)) as z:
            for member in z.namelist():
                low = member.lower()
                if "__macosx" in low or ".dsym" in low:
                    continue
                target = (dest / member).resolve()
                if target != dest and dest not in target.parents:
                    continue
                z.extract(member, str(dest))
    except (zipfile.BadZipFile, OSError):
        return "это не zip-архив"
    return ""


def import_path(src: Path, name: str) -> tuple[Optional[Path], str]:
    """Кладёт кекст из файла в кэш. Возвращает (путь, сообщение)."""
    src = Path(src)
    if not src.exists():
        return None, f"файл не найден: {src}"
    staging = manual_root() / "_staging"
    if staging.exists():
        shutil.rmtree(str(staging), ignore_errors=True)
    staging.mkdir(parents=True, exist_ok=True)
    try:
        if src.is_dir():
            kext = src if src.name.endswith(".kext") else _pick_kext(src, name)
        elif src.suffix.lower() == ".zip":
            why = _extract_zip(src, staging)
            if why:
                return None, f"{src.name}: {why}"
            kext = _pick_kext(staging, name)
            if kext is None:
                # официальные сборки иногда упакованы дважды: Artifacts.zip
                # (NootRX) содержит NootRX-1.0.0-RELEASE.zip с самим кекстом.
                for inner in sorted(staging.rglob("*.zip")):
                    why = _extract_zip(inner, staging / inner.stem)
                    if why:
                        continue
                    kext = _pick_kext(staging, name)
                    if kext is not None:
                        break
        else:
            return None, f"{src.name}: нужен .kext или .zip"
        if kext is None:
            return None, f"{src.name}: внутри нет папки .kext"
        ok, why = _check_bundle(kext)
        if not ok:
            return None, f"{kext.name}: {why}"
        dst = manual_root() / _canonical(name)
        if dst.exists():
            shutil.rmtree(str(dst), ignore_errors=True)
        shutil.copytree(str(kext), str(dst))
        bundle = _info(dst).get("CFBundleIdentifier", "")
        return dst, f"{dst.name} импортирован ({bundle})"
    finally:
        shutil.rmtree(str(staging), ignore_errors=True)


def installed(name: str) -> Optional[Path]:
    """Уже импортированный кекст из кэша."""
    dst = manual_root() / _canonical(name)
    return dst if dst.is_dir() else None


def downloads_dir() -> Path:
    return user_home() / "Downloads"


def _zip_contains(path: Path, stem: str) -> bool:
    """Есть ли в архиве файл с именем кекста (с учётом вложенного zip)."""
    try:
        with zipfile.ZipFile(str(path)) as z:
            names = z.namelist()
            if any(stem in n.lower() for n in names):
                return True
            for member in names:
                if not member.lower().endswith(".zip"):
                    continue
                with zipfile.ZipFile(io.BytesIO(z.read(member))) as inner:
                    if any(stem in m.lower() for m in inner.namelist()):
                        return True
    except (zipfile.BadZipFile, OSError, KeyError):
        return False
    return False


def find_candidate(name: str, folder: Optional[Path] = None) -> Optional[Path]:
    """Ищет архив/папку кекста в «Загрузках» по имени (свежий — первым)."""
    folder = Path(folder) if folder else downloads_dir()
    if not folder.is_dir():
        return None
    stem = _canonical(name).lower()[:-5]
    found = [p for p in folder.iterdir()
             if stem in p.name.lower()
             and (p.suffix.lower() == ".zip" or (p.is_dir() and p.name.endswith(".kext")))]
    if not found:
        # Официальная страница отдаёт архив под общим именем (Artifacts.zip
        # у NootRX), поэтому смотрим, что лежит внутри свежих zip.
        zips = [p for p in folder.iterdir()
                if p.is_file() and p.suffix.lower() == ".zip"]
        zips.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        found = [p for p in zips[:20] if _zip_contains(p, stem)]
    if not found:
        return None
    found.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return found[0]


def ensure(name: str) -> Optional[Path]:
    """Кекст из кэша; если его нет — пробует подхватить из «Загрузок»."""
    have = installed(name)
    if have is not None:
        return have
    cand = find_candidate(name)
    if cand is None:
        return None
    path, _msg = import_path(cand, name)
    return path

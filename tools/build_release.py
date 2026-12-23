"""Сборка Windows-релиза HackicLab: портативный ZIP и установщик Setup.exe.

Оба варианта делаются из одной onedir-папки, которую собирает
``HackicLab.spec``. На выходе в ``dist/``:

* ``HackicLab_<версия>_windows_x64.zip`` — папка onedir (быстрый запуск,
  без распаковки во временный каталог);
* ``HackicLab_<версия>_windows_x64_setup.exe`` — установщик Inno Setup
  на основе той же папки (ярлыки, удаление через панель управления);
* рядом с каждым файлом — ``.sha256`` в формате ``hash  имя_файла``.

Запуск::

    python tools/build_release.py                  # ZIP и установщик
    python tools/build_release.py --variant zip
    python tools/build_release.py --variant installer
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SPEC = ROOT / "HackicLab.spec"
ISS = ROOT / "installer" / "HackicLab.iss"

sys.path.insert(0, str(ROOT))
from hackiclab import __version__  # noqa: E402

NAME = f"HackicLab_{__version__}_windows_x64"
DIR_PATH = DIST / NAME
ZIP_PATH = DIST / f"{NAME}.zip"
INSTALLER_PATH = DIST / f"{NAME}_setup.exe"


def run_pyinstaller() -> None:
    print("PyInstaller: onedir", flush=True)
    subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", str(SPEC)],
        cwd=ROOT,
        check=True,
    )


def zip_directory(folder: Path, archive: Path) -> None:
    """Упаковывает папку onedir в ZIP с сохранением имени папки внутри."""
    archive.unlink(missing_ok=True)
    base = folder.parent
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6) as bundle:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(base).as_posix())


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_sha256(path: Path) -> None:
    sidecar = path.with_name(path.name + ".sha256")
    sidecar.write_text(f"{sha256_file(path)}  {path.name}\n", encoding="utf-8")
    print(f"  {sidecar.name}", flush=True)


def ensure_onedir() -> Path:
    """Возвращает папку onedir, при необходимости собирая её."""
    exe = DIR_PATH / f"{NAME}.exe"
    if not exe.is_file():
        run_pyinstaller()
    if not DIR_PATH.is_dir():
        raise SystemExit(f"не найдена папка onedir-сборки: {DIR_PATH}")
    if not exe.is_file():
        raise SystemExit(f"в onedir-сборке нет EXE: {exe}")
    return DIR_PATH


def build_zip() -> Path:
    ensure_onedir()
    zip_directory(DIR_PATH, ZIP_PATH)
    write_sha256(ZIP_PATH)
    return ZIP_PATH


def find_iscc() -> Path:
    """Ищет компилятор Inno Setup: INNO_SETUP_ISCC, PATH или стандартные пути."""
    env = os.environ.get("INNO_SETUP_ISCC")
    candidates: list[Path] = [Path(env)] if env else []
    for name in ("ISCC", "iscc"):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))
    for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES")):
        if base:
            candidates.append(Path(base) / "Inno Setup 6" / "ISCC.exe")
            candidates.append(Path(base) / "Inno Setup 5" / "ISCC.exe")
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(Path(local) / "Programs" / "Inno Setup 6" / "ISCC.exe")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise SystemExit(
        "Не найден ISCC.exe (Inno Setup 6). Установите Inno Setup или задайте "
        "переменную INNO_SETUP_ISCC с путём к ISCC.exe."
    )


def build_installer() -> Path:
    ensure_onedir()
    if not ISS.is_file():
        raise SystemExit(f"не найден скрипт установщика: {ISS}")
    iscc = find_iscc()
    print(f"Inno Setup: {iscc}", flush=True)
    subprocess.run(
        [str(iscc), "/Qp", f"/DMyAppVersion={__version__}", str(ISS)],
        cwd=ROOT,
        check=True,
    )
    if not INSTALLER_PATH.is_file():
        raise SystemExit(f"не найден результат сборки установщика: {INSTALLER_PATH}")
    write_sha256(INSTALLER_PATH)
    return INSTALLER_PATH


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("zip", "installer", "all"),
                        default="all",
                        help="что собирать (по умолчанию ZIP и установщик)")
    args = parser.parse_args()

    produced: list[Path] = []
    if args.variant in ("zip", "all"):
        produced.append(build_zip())
    if args.variant in ("installer", "all"):
        produced.append(build_installer())

    print("\nГотово:", flush=True)
    for path in produced:
        print(f"  {path} ({path.stat().st_size / 1024 / 1024:.1f} МБ)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

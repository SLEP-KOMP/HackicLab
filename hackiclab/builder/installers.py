"""Официальные установщики macOS: каталог Apple и полный InstallAssistant.pkg.

Recovery (~1 ГБ) скачивается через macrecovery. Полный установщик Apple
публикует отдельным пакетом InstallAssistant.pkg (15–18 ГБ для Tahoe/Sequoia).
Каталог sucatalog — тот же, которым пользуется Software Update.
"""

from __future__ import annotations

import hashlib
import json
import os
import plistlib
import re
import shutil
import ssl
import time
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Optional

from .. import USER_AGENT
from .cache_manager import cache_dir

CATALOG_URL = (
    "https://swscan.apple.com/content/catalogs/others/"
    "index-27-26-15-14-13-12-10.16-10.15-10.14-10.13-10.12-10.11-"
    "10.10-10.9-mountainlion-lion-snowleopard-leopard.merged-1.sucatalog"
)
CATALOG_TTL = 6 * 3600
META_TTL = 24 * 3600


@dataclass(frozen=True)
class FullInstaller:
    product: str
    title: str
    version: str
    build: str
    post_date: str
    pkg_url: str
    pkg_size: int

    @property
    def major(self) -> int:
        try:
            return int(self.version.split(".")[0])
        except (TypeError, ValueError):
            return 0

    @property
    def size_gb(self) -> float:
        return self.pkg_size / (1024 ** 3)

    @property
    def display(self) -> str:
        return f"{self.title} {self.version} ({self.build})"


def installers_dir() -> Path:
    """Кэш каталога и метаданных Apple (не сами установщики)."""
    path = cache_dir() / "installers"
    path.mkdir(parents=True, exist_ok=True)
    return path


def default_download_dir() -> Path:
    """Куда сохранять скачанные установщики по умолчанию — папка «Загрузки»."""
    downloads = Path.home() / "Downloads"
    folder = downloads if downloads.is_dir() else Path.home()
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _read_url(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, context=_ssl_context(), timeout=timeout) as resp:
        return resp.read()


def _catalog_bytes(force: bool = False) -> bytes:
    path = installers_dir() / "sucatalog.plist"
    stamp = installers_dir() / "sucatalog.stamp"
    fresh = path.is_file() and stamp.is_file() and (
        time.time() - stamp.stat().st_mtime < CATALOG_TTL
    )
    if fresh and not force:
        return path.read_bytes()
    data = _read_url(CATALOG_URL, timeout=90)
    if not data:
        raise RuntimeError("каталог Apple пуст")
    path.write_bytes(data)
    stamp.write_text(str(int(time.time())), encoding="utf-8")
    return data


def _dist_meta(url: str) -> dict:
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    path = installers_dir() / f"dist-{key}.json"
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if time.time() - float(data.get("_ts", 0)) < META_TTL:
                return data
        except Exception:
            pass
    text = _read_url(url, timeout=45).decode("utf-8", errors="replace")
    def one(tag: str) -> str:
        match = re.search(
            rf"<key>{re.escape(tag)}</key>\s*<string>([^<]+)</string>", text
        )
        return match.group(1).strip() if match else ""
    title = re.search(r"<title>([^<]+)</title>", text)
    data = {
        "version": one("VERSION"),
        "build": one("BUILD"),
        "title": title.group(1).strip() if title else "",
        "_ts": time.time(),
    }
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def list_full_installers(force: bool = False) -> list[FullInstaller]:
    """Полные установщики из каталога, новые сверху."""
    cache = installers_dir() / "full-installers.json"
    if cache.is_file() and not force:
        try:
            raw = json.loads(cache.read_text(encoding="utf-8"))
            if time.time() - float(raw.get("_ts", 0)) < META_TTL:
                return [FullInstaller(**item) for item in raw.get("items", [])]
        except Exception:
            pass

    catalog = plistlib.loads(_catalog_bytes(force=force))
    products = catalog.get("Products", {})
    items: list[FullInstaller] = []
    for product, entry in products.items():
        identifiers = entry.get("ExtendedMetaInfo", {}).get(
            "InstallAssistantPackageIdentifiers", {}
        )
        if not (
            identifiers.get("OSInstall") == "com.apple.mpkg.OSInstall"
            or str(identifiers.get("SharedSupport", "")).startswith(
                "com.apple.pkg.InstallAssistant"
            )
        ):
            continue
        packages = entry.get("Packages", []) or []
        pkg = next(
            (p for p in packages if str(p.get("URL", "")).lower().endswith(
                "installassistant.pkg"
            )),
            None,
        )
        if not pkg or not pkg.get("URL"):
            continue
        dist_url = (entry.get("Distributions") or {}).get("English", "")
        if not dist_url:
            continue
        try:
            meta = _dist_meta(dist_url)
        except Exception:
            continue
        if not meta.get("version"):
            continue
        date = entry.get("PostDate")
        items.append(FullInstaller(
            product=str(product),
            title=meta.get("title") or "macOS",
            version=str(meta["version"]),
            build=str(meta.get("build") or ""),
            post_date=date.isoformat() if hasattr(date, "isoformat") else str(date or ""),
            pkg_url=str(pkg["URL"]),
            pkg_size=int(pkg.get("Size") or 0),
        ))
    items.sort(key=lambda item: (item.post_date, item.version), reverse=True)
    cache.write_text(json.dumps(
        {"_ts": time.time(), "items": [asdict(item) for item in items]},
        ensure_ascii=False,
    ), encoding="utf-8")
    return items


def latest_by_major(force: bool = False) -> dict[int, FullInstaller]:
    latest: dict[int, FullInstaller] = {}
    for item in list_full_installers(force=force):
        latest.setdefault(item.major, item)
    return latest


def installer_for_major(major: int, force: bool = False) -> Optional[FullInstaller]:
    return latest_by_major(force=force).get(int(major))


def major_from_name(name: str) -> Optional[int]:
    low = (name or "").lower()
    words = {
        "tahoe": 26,
        "sequoia": 15,
        "sonoma": 14,
        "ventura": 13,
        "monterey": 12,
        "big sur": 11,
        "catalina": 10,
    }
    for word, major in words.items():
        if word in low:
            return major
    match = re.search(r"\b(2[6-9]|1[0-9]|10)(?:\.\d+)?\b", low)
    return int(match.group(1)) if match else None


def package_path(installer: FullInstaller, dest_dir: Optional[Path] = None) -> Path:
    safe_version = re.sub(r"[^A-Za-z0-9._-]+", "_", installer.version)
    safe_product = re.sub(r"[^A-Za-z0-9._-]+", "_", installer.product)
    root = Path(dest_dir) if dest_dir else default_download_dir()
    root.mkdir(parents=True, exist_ok=True)
    return root / f"InstallAssistant-{safe_version}-{safe_product}.pkg"


def download_full_installer(
    installer: FullInstaller,
    progress: Optional[Callable[[int, int], None]] = None,
    cancel: Optional[Callable[[], bool]] = None,
    dest_dir: Optional[Path] = None,
) -> Path:
    """Скачивает InstallAssistant.pkg с докачкой и проверкой размера."""
    out = package_path(installer, dest_dir)
    if out.is_file() and out.stat().st_size == installer.pkg_size:
        return out
    part = out.with_suffix(out.suffix + ".part")
    have = part.stat().st_size if part.is_file() else 0
    if installer.pkg_size and have > installer.pkg_size:
        part.unlink()
        have = 0
    free = shutil.disk_usage(out.parent).free
    if installer.pkg_size and free < installer.pkg_size - have + 512 * 1024 * 1024:
        raise RuntimeError(
            f"Недостаточно места: нужно {installer.size_gb:.1f} ГБ, "
            f"свободно {free / 1024 ** 3:.1f} ГБ"
        )
    headers = {"User-Agent": USER_AGENT}
    if have:
        headers["Range"] = f"bytes={have}-"
    req = urllib.request.Request(installer.pkg_url, headers=headers)
    with urllib.request.urlopen(req, context=_ssl_context(), timeout=120) as resp:
        mode = "ab" if have and getattr(resp, "status", 200) == 206 else "wb"
        if mode == "wb":
            have = 0
        total = installer.pkg_size or int(resp.headers.get("Content-Length") or 0)
        with part.open(mode) as fh:
            done = have
            while True:
                if cancel and cancel():
                    raise RuntimeError("загрузка отменена")
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
                done += len(chunk)
                if progress:
                    progress(done, total)
            fh.flush()
            os.fsync(fh.fileno())
    if installer.pkg_size and part.stat().st_size != installer.pkg_size:
        raise RuntimeError(
            f"размер InstallAssistant.pkg не совпал: "
            f"{part.stat().st_size} вместо {installer.pkg_size}"
        )
    part.replace(out)
    out.with_suffix(out.suffix + ".json").write_text(
        json.dumps(asdict(installer), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return out


def cached_installers(dest_dir: Optional[Path] = None) -> list[Path]:
    root = Path(dest_dir) if dest_dir else default_download_dir()
    if not root.is_dir():
        return []
    return sorted(root.glob("InstallAssistant-*.pkg"))

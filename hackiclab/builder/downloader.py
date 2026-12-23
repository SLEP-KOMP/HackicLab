"""Реальные загрузки компонентов EFI по профилю железа.

- OpenCorePkg: скачивается архив по тегу (redirect, без GitHub API rate-limit).
- Кексты: скачиваются по шаблону имени с парсингом HTML-страницы релиза
  (избегая API-лимита), распаковываются и раскладываются по EFI/OC/Kexts.
"""

from __future__ import annotations

import io
import os
import re
import shutil
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Optional

from ..knowledge.kexts import KextEntry, asset_variant
from . import kext_offline
from .cache_manager import cache_dir
from .fetcher import GitHubFetcher, download_bytes
from .kext_manual import ensure as manual_ensure
from .kext_manual import installed as manual_installed

_VERSIONED_BUNDLE = re.compile(r"^(?P<base>.+?)-\d+(?:\.\d+)*$")

#: Ассеты, которые нельзя класть в EFI: отладка, символы, образы установщиков
#: и контрольные суммы (у Radeonized рядом лежит .zip.sha256 — по сортировке
#: имён он оказывался «новее» самого архива).
_UNSTABLE_MARKERS = ("debug", "dsym", "research", "symbols", ".dmg", ".pkg",
                     ".sha256", ".sha512", ".sha1", ".md5", ".sig", ".asc")


def _version_key(name: str) -> tuple:
    """Ключ сортировки по числам в имени: 0.8.10 новее 0.8.9, 356 новее 354."""
    numbers = tuple(int(part) for part in re.findall(r"\d+", name))
    # При равных числах порядок стабилен и не зависит от регистра и «v» в имени.
    return numbers, name.lower()


def pick_release_asset(names) -> str:
    """Стабильная сборка из списка ассетов релиза.

    DEBUG/dSYM/RESEARCH и образы (.dmg/.pkg) отбрасываются: раньше «самый
    длинный файл» оказывался dSYM-архивом YogaSMC или research-сборкой
    NootedRed, и кекст в EFI не попадал. Если стабильных нет — берётся
    лучший из того, что есть.
    """
    if not names:
        return ""
    stable = [n for n in names
              if not any(marker in n.lower() for marker in _UNSTABLE_MARKERS)]
    pool = stable or list(names)
    release = [n for n in pool if "release" in n.lower()]
    return max(release or pool, key=_version_key)


def canonical_kext_name(name: str) -> str:
    """Имя бандла без версии: ``AppleIGB-5.11.8.kext`` → ``AppleIGB.kext``.

    В архивах релизов часть проектов называет папку с версией
    (AppleIGB, AirportItlwm и др.). Если оставить её как есть,
    запись в config.plist и фильтр по выбранным кекстам расходятся,
    и драйвер молча удаляется из готового EFI.
    """
    stem = name[:-5] if name.lower().endswith(".kext") else name
    match = _VERSIONED_BUNDLE.match(stem)
    return f"{match.group('base') if match else stem}.kext"


class Downloader:
    """Высокоуровневые загрузки компонентов."""

    def __init__(self, client_name: str = "HackicLab"):
        self.client = client_name
        self.log: list[str] = []

    def _log(self, msg: str):
        self.log.append(msg)

    # --- HeliPort ---
    def download_heliport(self, dest_dir: Path) -> Optional[Path]:
        """Скачивает HeliPort.dmg — приложение Wi-Fi для режима itlwm.

        Без HeliPort у пользователя нет меню Wi-Fi в macOS, хотя интернет
        работает. Кладём dmg рядом с EFI, чтобы его можно было поставить
        уже на первой загрузке.
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        cached = cache_dir() / "heliport" / "HeliPort.dmg"
        try:
            if (cached.is_file() and cached.stat().st_size >= 1_000_000
                    and time.time() - cached.stat().st_mtime < 7 * 86400):
                out = dest_dir / "HeliPort.dmg"
                if not out.exists():
                    shutil.copy2(str(cached), str(out))
                self._log("HeliPort из кэша")
                return out
        except OSError:
            pass
        repo = "OpenIntelWireless/HeliPort"
        try:
            tag = GitHubFetcher.latest_tag(repo)
        except Exception as exc:
            self._log(f"HeliPort: релиз не получен ({exc})")
            return None
        if not tag:
            self._log("HeliPort: релиз не получен")
            return None
        # Имя ассета берём со страницы релиза: GitHub API без токена часто
        # упирается в лимит, и сборка ждала таймаут на каждом Intel Wi-Fi.
        html = self._fetch_release_html(repo, tag)
        names = self._extract_assets(html, "HeliPort")
        dmgs = [n for n in names if n.lower().endswith(".dmg")]
        if not dmgs:
            self._log("HeliPort: в релизе нет HeliPort.dmg")
            return None
        url = (f"https://github.com/{repo}/releases/download/"
               f"{tag}/{dmgs[0]}")
        try:
            data = download_bytes(url, headers={"User-Agent": self.client},
                                  timeout=180)
        except Exception as exc:
            self._log(f"HeliPort: не скачалось ({exc})")
            return None
        # dmg весит ~8 МБ: обрезанный файл или страница ошибки сюда не пройдут
        if len(data) < 1_000_000:
            self._log(f"HeliPort: подозрительно маленький файл ({len(data)} байт)")
            return None
        out = dest_dir / "HeliPort.dmg"
        out.write_bytes(data)
        try:
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_bytes(data)
        except OSError:
            pass
        return out

    # --- OpenCore ---
    @staticmethod
    def _cached_open_core() -> Optional[Path]:
        """Готовый архив OpenCore из кэша (не старше недели)."""
        folder = cache_dir() / "opencore"
        if not folder.is_dir():
            return None
        now = time.time()
        for path in sorted(folder.glob("OpenCore-*-RELEASE.zip"),
                           key=lambda p: p.stat().st_mtime, reverse=True):
            try:
                if now - path.stat().st_mtime > 7 * 86400:
                    continue
                if path.stat().st_size < 1_000_000:
                    continue
                if zipfile.is_zipfile(str(path)):
                    return path
            except OSError:
                continue
        return None

    def download_open_core(self, dest_dir: Path) -> Optional[Path]:
        """Скачивает бинарный релиз OpenCorePkg (OpenCore-<tag>-RELEASE.zip).

        В релизе лежит готовый OpenCore.efi + EFI-структура. Возвращает путь к zip.
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        cached = self._cached_open_core()
        if cached is not None:
            # Возвращаем сам файл кэша: сборщик только читает архив,
            # лишняя копия 10 МБ на каждую сборку не нужна.
            self._log(f"OpenCore из кэша: {cached.name}")
            return cached
        tag = GitHubFetcher.latest_tag("acidanthera/OpenCorePkg")
        if not tag:
            self._log("Не удалось определить версию OpenCore")
            return None
        # имя бинарного ассета: OpenCore-<tag>-RELEASE.zip (берём со страницы тега)
        html = self._fetch_release_html("acidanthera/OpenCorePkg", tag)
        asset = ""
        if html:
            names = self._extract_assets(html, "OpenCore-")
            rel = [n for n in names if n.lower().startswith("opencore-") and "release" in n.lower() and n.endswith(".zip")]
            rel.sort(key=len, reverse=True)
            if rel:
                asset = rel[0]
        if not asset:
            asset = f"OpenCore-{tag}-RELEASE.zip"
        url = f"https://github.com/acidanthera/OpenCorePkg/releases/download/{tag}/{asset}"
        out = dest_dir / asset
        self._log(f"Скачиваю OpenCore {tag} ({asset}) …")
        data = download_bytes(url, headers={"User-Agent": self.client}, timeout=180)
        if len(data) < 512 or not zipfile.is_zipfile(io.BytesIO(data)):
            self._log(f"OpenCore: {asset} повреждён или это не архив ({len(data)} байт)")
            return None
        out.write_bytes(data)
        try:
            cfolder = cache_dir() / "opencore"
            cfolder.mkdir(parents=True, exist_ok=True)
            (cfolder / asset).write_bytes(data)
        except OSError:
            pass
        self._log(f"OpenCore сохранён: {out.name} ({len(data)//1024} КБ)")
        return out

    # --- Keхts ---
    def kext_release_file(self, entry: KextEntry, tag: str, fallback_asset: str = "",
                          target_macos: str = "") -> str:
        """Находит реальное имя файла-релиза для kext.

        Достаёт имена assets со страницы /releases/tag/<tag> (стабильный HTML,
        не зависит от JS binaries-page). Если у кекста есть версии-специфичные
        сборки (AirportItlwm), берётся файл под целевую macOS — иначе в EFI
        попадала сборка под другую систему.
        """
        if fallback_asset:
            return fallback_asset
        if not entry.repo:
            return entry.name
        variant = asset_variant(entry, target_macos)
        # 1) со страницы тега
        html = self._fetch_release_html(entry.repo, tag)
        if html:
            names = self._extract_assets(html, entry.asset_pattern)
            if variant and names:
                matching = [n for n in names if variant.lower() in n.lower()]
                if matching:
                    names = matching
                else:
                    self._log(f"{entry.name}: сборки под {target_macos} нет — беру общую")
            if names:
                picked = pick_release_asset(names)
                if picked:
                    return picked
        # 2) стандартные формы имён acidanthera/большинства kext
        for cand in (f"{entry.asset_pattern.strip('-')}-{tag}-RELEASE.zip",
                     f"{entry.asset_pattern}{tag}-RELEASE.zip",
                     f"{entry.asset_pattern}-{tag}.zip",
                     f"{entry.asset_pattern}.zip",
                     f"{entry.asset_pattern}RELEASE.zip"):
            if cand.endswith(".zip"):
                return cand
        return f"{entry.asset_pattern}.zip" if entry.asset_pattern else entry.name

    def _fetch_release_html(self, repo: str, tag: str) -> str:
        """Возвращает список имён ассетов релиза.

        Использует fragment /releases/expanded_assets/<tag> — GitHub отдаёт его
        как HTML без JS и без API rate-limit. При неудаче фолбэк на страницу тега.
        """
        urls = [
            f"https://github.com/{repo}/releases/expanded_assets/{tag}",
            f"https://github.com/{repo}/releases/tag/{tag}",
        ]
        for url in urls:
            try:
                return download_bytes(url, headers={"User-Agent": self.client}, timeout=40).decode("utf-8", errors="replace")
            except Exception:
                continue
        return ""

    def _extract_assets(self, html: str, pattern: str) -> list[str]:
        """Имена файлов assets со страницы релиза (из ссылок /releases/download/)."""
        pat = re.compile(r'/releases/download/[^"/\s>]+/([^"<>&\s]+)')
        names = {m.group(1) for m in pat.finditer(html)}
        if pattern:
            # Регистр не важен: у ATH9KFixup ассет называется 1.2.6.RELEASE.zip,
            # и шаблон «release» раньше не совпадал — кекст молча пропускался.
            low = pattern.lower()
            matched = {n for n in names if low in n.lower()}
            # Совпадение с начала имени важнее совпадения внутри: шаблон itlwm_
            # иначе ловит AirportItlwm_* и вместо itlwm в EFI ехала сборка
            # AirportItlwm под другую macOS.
            prefixed = {n for n in matched if n.lower().startswith(low)}
            names = prefixed or matched
        return sorted(names)

    def _use_manual(self, entry: KextEntry, dest_dir: Path) -> Optional[Path]:
        """Берёт кекст из кэша импортированных или подхватывает из «Загрузок».

        Нужно для проектов без сборок в GitHub-релизах (NootRX, E1000e):
        пользователь скачивает файл один раз, дальше сборка находит его сама.
        """
        path = manual_installed(entry.name)
        if path is None and entry.manual_url:
            path = manual_ensure(entry.name)
        if path is None:
            return None
        dest_dir.mkdir(parents=True, exist_ok=True)
        dst = dest_dir / canonical_kext_name(path.name)
        if not dst.exists():
            shutil.copytree(str(path), str(dst))
            self._log(f"{entry.name}: взят импортированный {path.name}")
        return dst

    def _use_offline(self, entry: KextEntry, dest_dir: Path) -> Optional[Path]:
        """Кекст из встроенного офлайн-набора (со сверкой SHA-256).

        Набор лежит рядом с программой (assets/kexts/offline) и нужен для
        кекстов, чьи релизы на GitHub недоступны или нестабильны. Явно
        импортированный пользователем кекст по-прежнему важнее набора.
        """
        if kext_offline.info(entry.name) is None:
            return None
        return kext_offline.extract_kext(entry.name, dest_dir, log=self._log)

    def _cached_kext_zip(self, entry: KextEntry, work: Path,
                         target_macos: str) -> Optional[Path]:
        """Подходящий архив кекста из кэша (без обращения к сети)."""
        try:
            zips = [p for p in work.glob("*.zip")
                    if p.is_file() and p.stat().st_size > 0
                    and zipfile.is_zipfile(str(p))]
        except OSError:
            zips = []
        if not zips:
            return None
        zips.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        if entry.url:
            name = entry.url.rstrip("/").split("/")[-1] or f"{entry.name}.zip"
            for path in zips:
                if path.name == name:
                    return path
            return None
        variant = asset_variant(entry, target_macos)
        if variant:
            matching = [p for p in zips if variant.lower() in p.name.lower()]
            if matching:
                return matching[0]
            # Для версионных сборок (AirportItlwm) чужая сборка хуже,
            # чем повторная загрузка под нужную macOS.
            return None
        pattern = (entry.asset_pattern or "").strip("-").lower()
        if pattern:
            matching = [p for p in zips if pattern in p.name.lower()]
            if matching:
                return matching[0]
        matching = [p for p in zips if entry.name.lower() in p.name.lower()]
        return matching[0] if matching else zips[0]

    def download_kext(self, entry: KextEntry, dest_dir: Path,
                      target_macos: str = "") -> Optional[Path]:
        """Скачивает архив kext и распаковывает его в dest_dir (папка Kexts).

        Возвращает путь к распакованной папке kext (если она .kext),
        или корень распаковки, если архив содержит несколько kext.
        """
        local = self._use_manual(entry, dest_dir)
        if local is not None:
            return local
        offline = self._use_offline(entry, dest_dir)
        if offline is not None:
            return offline
        dest_dir.mkdir(parents=True, exist_ok=True)
        # архив и распаковка — в кэше; в EFI/OC/Kexts попадают только .kext
        work = cache_dir() / "kexts" / entry.name
        work.mkdir(parents=True, exist_ok=True)
        cached_zip = self._cached_kext_zip(entry, work, target_macos)
        if cached_zip is not None:
            zpath = cached_zip
            asset_name = zpath.name
            self._log(f"{entry.name}: из кэша {asset_name}")
        else:
            if entry.url:
                # Прямая ссылка (payloads OCLP): тег и имя ассета не нужны.
                asset_name = entry.url.rstrip("/").split("/")[-1] or f"{entry.name}.zip"
                url = entry.url
            else:
                tag = GitHubFetcher.latest_tag(entry.repo)
                # Если тег резолвится в страницу /releases (нереведённый проект),
                # пропускаем с предупреждением — не блокируем сборку.
                if not tag or tag.lower() == "releases":
                    hint = (f"; скачайте на {entry.manual_url} и положите архив "
                            f"в «Загрузки» — сборка подхватит его сама"
                            if entry.manual_url else "")
                    self._log(f"{entry.name}: в github.com/{entry.repo} нет релиза "
                              f"с файлами — кекст нужно положить в EFI вручную{hint}")
                    return None
                base = f"https://github.com/{entry.repo}/releases/download/{tag}/"
                asset_name = self.kext_release_file(entry, tag, target_macos=target_macos)
                url = base + asset_name
            try:
                data = download_bytes(url, headers={"User-Agent": self.client}, timeout=120)
            except Exception as e:
                self._log(f"{entry.name}: не скачалось ({e})")
                return None
            # Проверяем архив до записи: страница ошибки вместо zip и обрезанный
            # файл не должны попадать в кэш как «скачанный кекст».
            if len(data) < 512 or not zipfile.is_zipfile(io.BytesIO(data)):
                self._log(f"{entry.name}: {asset_name} повреждён или это не архив "
                          f"({len(data)} байт) — пропуск")
                return None
            zpath = work / asset_name
            zpath.write_bytes(data)
            self._log(f"{entry.name}: скачано {asset_name}")

        # распаковка: кэш распакованного архива с атомарной публикацией,
        # чтобы несколько сборок не мешали друг другу в общей папке
        extract_dir = work / f"extracted-{zpath.stem}"
        marker = extract_dir / ".complete"
        if not marker.is_file():
            tmp_dir = Path(tempfile.mkdtemp(prefix=".tmp-", dir=str(work)))
            try:
                with zipfile.ZipFile(str(zpath)) as z:
                    for member in z.namelist():
                        low = member.lower()
                        if "__macosx" in low or ".dsym" in low:
                            continue
                        target = (tmp_dir / member).resolve()
                        if target != tmp_dir and tmp_dir not in target.parents:
                            continue
                        z.extract(member, str(tmp_dir))
                (tmp_dir / ".complete").write_text("1", encoding="utf-8")
                if extract_dir.exists() and not marker.is_file():
                    shutil.rmtree(str(extract_dir), ignore_errors=True)
                if extract_dir.exists():
                    shutil.rmtree(str(tmp_dir), ignore_errors=True)
                else:
                    try:
                        os.rename(str(tmp_dir), str(extract_dir))
                    except OSError:
                        if marker.is_file():
                            shutil.rmtree(str(tmp_dir), ignore_errors=True)
                        else:
                            shutil.rmtree(str(extract_dir), ignore_errors=True)
                            os.rename(str(tmp_dir), str(extract_dir))
            except Exception as e:
                shutil.rmtree(str(tmp_dir), ignore_errors=True)
                self._log(f"{entry.name}: распаковка не удалась ({e})")
                return None
        try:
            kext_dirs = sorted(
                (p for p in extract_dir.rglob("*.kext") if p.is_dir()),
                key=lambda p: len(p.parts))
            for kd in kext_dirs:
                dst = dest_dir / canonical_kext_name(kd.name)
                if not dst.exists():
                    shutil.copytree(str(kd), str(dst))
                    self._log(f"  → {dst.name}")
            return extract_dir
        except Exception as e:
            self._log(f"{entry.name}: распаковка не удалась ({e})")
            return None

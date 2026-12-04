"""Реальные загрузки компонентов EFI по профилю железа.

- OpenCorePkg: скачивается архив по тегу (redirect, без GitHub API rate-limit).
- Кексты: скачиваются по шаблону имени с парсингом HTML-страницы релиза
  (избегая API-лимита), распаковываются и раскладываются по EFI/OC/Kexts.
"""

from __future__ import annotations

import hashlib
import io
import re
import shutil
import zipfile
from pathlib import Path
from typing import Optional

from ..knowledge.kexts import KextEntry, asset_variant
from .cache_manager import cache_dir
from .fetcher import GitHubFetcher, download_bytes
from .kext_manual import ensure as manual_ensure
from .kext_manual import installed as manual_installed

_VERSIONED_BUNDLE = re.compile(r"^(?P<base>.+?)-\d+(?:\.\d+)*$")

#: Ассеты, которые нельзя класть в EFI: отладка, символы, образы установщиков.
_UNSTABLE_MARKERS = ("debug", "dsym", "research", "symbols", ".dmg", ".pkg")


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
        try:
            release = GitHubFetcher.latest_release("OpenIntelWireless/HeliPort")
        except Exception as exc:
            self._log(f"HeliPort: релиз не получен ({exc})")
            return None
        if not release:
            return None
        asset = GitHubFetcher.find_asset(release, "HeliPort.dmg")
        if not asset or not asset.get("browser_download_url"):
            self._log("HeliPort: в релизе нет HeliPort.dmg")
            return None
        try:
            data = download_bytes(str(asset["browser_download_url"]), timeout=180)
        except Exception as exc:
            self._log(f"HeliPort: не скачалось ({exc})")
            return None
        # dmg весит ~8 МБ: обрезанный файл или страница ошибки сюда не пройдут
        if len(data) < 1_000_000:
            self._log(f"HeliPort: подозрительно маленький файл ({len(data)} байт)")
            return None
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = dest_dir / "HeliPort.dmg"
        out.write_bytes(data)
        return out

    # --- OpenCore ---
    def download_open_core(self, dest_dir: Path) -> Optional[Path]:
        """Скачивает бинарный релиз OpenCorePkg (OpenCore-<tag>-RELEASE.zip).

        В релизе лежит готовый OpenCore.efi + EFI-структура. Возвращает путь к zip.
        """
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
        dest_dir.mkdir(parents=True, exist_ok=True)
        out = dest_dir / asset
        self._log(f"Скачиваю OpenCore {tag} ({asset}) …")
        data = download_bytes(url, headers={"User-Agent": self.client}, timeout=180)
        out.write_bytes(data)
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

    def download_kext(self, entry: KextEntry, dest_dir: Path,
                      target_macos: str = "") -> Optional[Path]:
        """Скачивает архив kext и распаковывает его в dest_dir (папка Kexts).

        Возвращает путь к распакованной папке kext (если она .kext),
        или корень распаковки, если архив содержит несколько kext.
        """
        local = self._use_manual(entry, dest_dir)
        if local is not None:
            return local
        if entry.mirror_url and not entry.url:
            # Зеркало: неизменённый архив официального релиза. Нужно, когда
            # GitHub-релизов нет (NootRX), а сайт закрыт для автоматики.
            asset_name = entry.mirror_url.rstrip("/").split("/")[-1] or f"{entry.name}.zip"
            url = entry.mirror_url
            self._log(f"{entry.name}: беру с зеркала HackicLab")
        elif entry.url:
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
        dest_dir.mkdir(parents=True, exist_ok=True)
        # архив и распаковка — в кэше; в EFI/OC/Kexts попадают только .kext
        work = cache_dir() / "kexts" / entry.name
        work.mkdir(parents=True, exist_ok=True)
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
        if entry.mirror_sha256 and url == entry.mirror_url:
            digest = hashlib.sha256(data).hexdigest()
            if digest.lower() != entry.mirror_sha256.lower():
                self._log(f"{entry.name}: хеш зеркала не совпал "
                          f"({digest[:16]}…) — пропуск")
                return None
        zpath = work / asset_name
        zpath.write_bytes(data)
        self._log(f"{entry.name}: скачано {asset_name}")

        # распаковка
        extract_dir = work / "unzip"
        if extract_dir.exists():
            shutil.rmtree(str(extract_dir), ignore_errors=True)
        extract_dir.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(str(zpath)) as z:
                for member in z.namelist():
                    low = member.lower()
                    if "__macosx" in low or ".dsym" in low:
                        continue
                    target = (extract_dir / member).resolve()
                    if target != extract_dir and extract_dir not in target.parents:
                        continue
                    z.extract(member, str(extract_dir))
            kext_dirs = [p for p in extract_dir.rglob("*.kext") if p.is_dir()]
            for kd in kext_dirs:
                dst = dest_dir / canonical_kext_name(kd.name)
                if not dst.exists():
                    shutil.copytree(str(kd), str(dst))
                    self._log(f"  → {dst.name}")
            return extract_dir
        except Exception as e:
            self._log(f"{entry.name}: распаковка не удалась ({e})")
            return None

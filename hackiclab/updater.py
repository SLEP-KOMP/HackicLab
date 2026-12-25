"""Проверка и установка обновлений через GitHub Releases.

В релизе два варианта, оба умеют обновляться с GitHub:

* ``HackicLab_<версия>_windows_x64_setup.exe`` — установщик Inno Setup;
* ``HackicLab_<версия>_windows_x64.zip`` — портативная onedir-папка.

Установленная копия (её каталог записан установщиком в
``HKLM\\Software\\HackicLab\\InstallDir``) обновляется тихим запуском
``Setup.exe``, портативная — распаковкой ZIP и заменой своей папки.
Скачанный файл сверяется по sha256 (digest вложений GitHub или ``*.sha256``
рядом с ассетом). Установку выполняет маленький PowerShell-помощник: он ждёт
выхода текущего процесса, ставит/заменяет файлы и запускает новую версию;
при ошибке возвращает старую копию.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from . import __version__
from .builder.fetcher import _ssl_contexts, download_bytes

REPO = "slep-komp-labs/HackicLab"
LATEST_API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
RELEASES_ATOM = f"https://github.com/{REPO}/releases.atom"
SETUP_NAME_TEMPLATE = "HackicLab_{version}_windows_x64_setup.exe"
ZIP_NAME_TEMPLATE = "HackicLab_{version}_windows_x64.zip"
ASSET_URL_TEMPLATE = (
    "https://github.com/{repo}/releases/download/{tag}/{name}"
)
SETUP_PATTERN = re.compile(
    r"^HackicLab_(?P<version>[^/]+)_windows_x64_setup\.exe$", re.I)
ZIP_PATTERN = re.compile(r"^HackicLab_(?P<version>[^/]+)_windows_x64\.zip$", re.I)
#: Рядом с каждым вложением публикуется файл с sha256: он не тратит лимит API
#: и позволяет проверить файл, когда GitHub API недоступен.
DIGEST_SUFFIX = ".sha256"
INSTALL_REG_KEY = r"Software\HackicLab"


class UpdateError(RuntimeError):
    """Ошибка обновления с текстом, который можно показать пользователю."""

    def __init__(self, message: str, *, page_url: str = RELEASES_PAGE,
                 already_installed: bool = False):
        super().__init__(message)
        self.page_url = page_url
        self.already_installed = already_installed


class _RateLimited(Exception):
    """GitHub ответил 403/429 — исчерпан лимит запросов с этого IP."""

    def __init__(self, reset: str = ""):
        super().__init__("rate limited")
        self.reset = reset


@dataclass(frozen=True)
class UpdateAsset:
    """Файл обновления конкретного варианта поставки."""

    url: str = ""
    size: int = 0
    digest: str = ""  # sha256:<hex> по данным GitHub или *.sha256


@dataclass(frozen=True)
class UpdateInfo:
    version: str          # "1.0.2.0"
    tag: str              # "v1.0.2.0"
    notes: str            # текст релиза
    page_url: str         # страница релиза
    setup: UpdateAsset | None = None     # установщик для установленной копии
    portable: UpdateAsset | None = None  # ZIP для портативной копии
    is_rebuild: bool = False

    @property
    def has_asset(self) -> bool:
        return bool((self.setup and self.setup.url)
                    or (self.portable and self.portable.url))

    def asset_for(self, mode: str) -> UpdateAsset | None:
        """Файл под нужный режим: installed → Setup.exe, portable → ZIP."""
        if mode == "installed":
            return self.setup if self.setup and self.setup.url else None
        if mode == "portable":
            return self.portable if self.portable and self.portable.url else None
        return None


def _cache_path() -> Path:
    return update_dir().parent / "release.json"


def _read_cache() -> dict:
    """Последний удачный ответ GitHub: нужен при лимите и без сети."""
    try:
        data = json.loads(_cache_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_cache(payload: dict) -> None:
    try:
        path = _cache_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
    except Exception:
        pass


def _http(url: str, headers: Optional[dict] = None, timeout: int = 25,
          method: str = "GET") -> tuple[int, dict, bytes]:
    """HTTP-запрос с проверкой TLS; 403/429 превращает в _RateLimited."""
    request_headers = {"User-Agent": f"HackicLab/{__version__}"}
    request_headers.update(headers or {})
    last: Exception | None = None
    for ctx in _ssl_contexts():
        request = urllib.request.Request(url, headers=request_headers, method=method)
        try:
            with urllib.request.urlopen(request, context=ctx, timeout=timeout) as response:
                return int(response.status), dict(response.headers), response.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                reset = ""
                try:
                    reset = str((exc.headers or {}).get("X-RateLimit-Reset") or "")
                except Exception:
                    reset = ""
                raise _RateLimited(reset) from exc
            if exc.code == 304:
                return 304, dict(exc.headers or {}), b""
            last = exc
            break
        except Exception as exc:  # сеть, DNS, сертификаты
            last = exc
    raise UpdateError(
        "Не удалось связаться с GitHub. Проверьте интернет или повторите позже.",
        page_url=RELEASES_PAGE,
    ) from last


def is_onedir() -> bool:
    """Запущена ли сборка-папка (onedir)."""
    if not getattr(sys, "frozen", False):
        return False
    meipass = getattr(sys, "_MEIPASS", None)
    if not meipass:
        return False
    try:
        base = Path(meipass).resolve()
        exe_dir = Path(sys.executable).resolve().parent
    except OSError:
        return False
    return base == exe_dir or base.parent == exe_dir


def installed_dir() -> Optional[Path]:
    """Каталог установки из реестра (ставится установщиком Inno Setup)."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
    except ImportError:
        return None
    for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(root, INSTALL_REG_KEY) as key:
                value, _ = winreg.QueryValueEx(key, "InstallDir")
        except OSError:
            continue
        if value:
            return Path(str(value))
    return None


def is_installed() -> bool:
    """Запущена ли копия, установленная через Setup.exe, а не распакованная из ZIP."""
    if not getattr(sys, "frozen", False):
        return False
    base = installed_dir()
    if base is None:
        return False
    try:
        exe_dir = Path(sys.executable).resolve().parent
        return os.path.normcase(str(base.resolve())) == os.path.normcase(str(exe_dir))
    except OSError:
        return False


def install_mode() -> str:
    """Режим текущей копии: installed, portable или source."""
    if not _is_windows() or not getattr(sys, "frozen", False):
        return "source"
    if is_onedir() and is_installed():
        return "installed"
    return "portable"


def _remote_size(url: str) -> int:
    try:
        _, headers, _ = _http(url, method="HEAD", timeout=20)
        for key, value in headers.items():
            if str(key).lower() == "content-length":
                return int(value)
    except Exception:
        pass
    return 0


def parse_version(text: str) -> tuple[int, ...]:
    """«v1.0.2.0» / «1.0.2.0-beta» → (1, 0, 2, 0). Нечисловые хвосты отбрасываются."""
    raw = (text or "").strip().lstrip("vV")
    parts: list[int] = []
    for chunk in raw.replace("-", ".").replace("_", ".").split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        if not digits:
            break
        parts.append(int(digits))
    return tuple(parts) or (0,)


def is_newer(latest: str, current: str = __version__) -> bool:
    """Сравнивает версии по числовым сегментам, дополняя нулями."""
    a, b = parse_version(latest), parse_version(current)
    width = max(len(a), len(b))
    a += (0,) * (width - len(a))
    b += (0,) * (width - len(b))
    return a > b


def _asset_from_release(asset: dict) -> UpdateAsset:
    return UpdateAsset(
        url=str(asset.get("browser_download_url") or ""),
        size=int(asset.get("size") or 0),
        digest=str(asset.get("digest") or "").lower(),
    )


def _find_assets(release: dict) -> tuple[Optional[UpdateAsset], Optional[UpdateAsset]]:
    """Вложения релиза: установщик и портативный ZIP."""
    setup: Optional[UpdateAsset] = None
    portable: Optional[UpdateAsset] = None
    for asset in release.get("assets") or []:
        name = str(asset.get("name") or "")
        if setup is None and SETUP_PATTERN.match(name):
            setup = _asset_from_release(asset)
        elif portable is None and ZIP_PATTERN.match(name):
            portable = _asset_from_release(asset)
    return setup, portable


def _is_windows() -> bool:
    """Обновление с заменой файлов возможно только на Windows."""
    return sys.platform == "win32"


def file_digest(path: Path) -> str:
    """sha256 файла в формате «sha256:<hex>»; пустая строка при ошибке."""
    try:
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return "sha256:" + digest.hexdigest()
    except OSError:
        return ""


def parse_release(release: dict) -> Optional[UpdateInfo]:
    """Разбирает ответ GitHub API; возвращает None, если версия не новее."""
    tag = str(release.get("tag_name") or "").strip()
    if not tag:
        return None
    version = tag.lstrip("vV")
    if not is_newer(version):
        return None
    setup, portable = _find_assets(release)
    return UpdateInfo(
        version=version,
        tag=tag,
        notes=str(release.get("body") or ""),
        page_url=str(release.get("html_url") or RELEASES_PAGE),
        setup=setup,
        portable=portable,
    )


def _asset_to_dict(asset: Optional[UpdateAsset]) -> Optional[dict]:
    if asset is None or not asset.url:
        return None
    return {"url": asset.url, "size": asset.size, "digest": asset.digest}


def _asset_from_dict(data: object) -> Optional[UpdateAsset]:
    if not isinstance(data, dict):
        return None
    url = str(data.get("url") or "")
    if not url:
        return None
    return UpdateAsset(
        url=url,
        size=int(data.get("size") or 0),
        digest=str(data.get("digest") or "").lower(),
    )


def _info_from_dict(data: dict) -> Optional[UpdateInfo]:
    """Собирает UpdateInfo из кэша (без обращения к сети)."""
    tag = str(data.get("tag") or "").strip()
    if not tag:
        return None
    version = str(data.get("version") or tag.lstrip("vV"))
    return UpdateInfo(
        version=version,
        tag=tag,
        notes=str(data.get("notes") or ""),
        page_url=str(data.get("page_url") or RELEASES_PAGE),
        setup=_asset_from_dict(data.get("setup")),
        portable=_asset_from_dict(data.get("portable")),
        is_rebuild=bool(data.get("is_rebuild")),
    )


def _cache_payload(release: dict, etag: str = "") -> dict:
    release_tag = str(release.get("tag_name") or "")
    setup, portable = _find_assets(release)
    return {
        "tag": release_tag,
        "version": release_tag.lstrip("vV"),
        "notes": str(release.get("body") or ""),
        "page_url": str(release.get("html_url") or RELEASES_PAGE),
        "setup": _asset_to_dict(setup),
        "portable": _asset_to_dict(portable),
        "etag": etag,
        "ts": time.time(),
    }


def remote_asset_digest(tag: str, name: str) -> str:
    """sha256 вложения из файла ``<имя>.sha256`` рядом с релизом."""
    if not tag or not name:
        return ""
    url = ASSET_URL_TEMPLATE.format(repo=REPO, tag=tag, name=name + DIGEST_SUFFIX)
    try:
        _, _, body = _http(url, timeout=20)
    except Exception:
        return ""
    text = body.decode("utf-8", "replace").strip()
    match = re.search(r"([0-9a-fA-F]{64})", text)
    return f"sha256:{match.group(1).lower()}" if match else ""


def _cached_update(cache: dict) -> Optional[UpdateInfo]:
    """Из кэша отдаём только более новую версию, иначе — заглушка без сети."""
    info = _info_from_dict(cache)
    if info is None:
        return None
    if is_newer(info.version):
        return info
    return None


def _info_from_tag(tag: str) -> Optional[UpdateInfo]:
    """Fallback без API: тег из ленты releases.atom и прямые URL вложений."""
    tag = (tag or "").strip()
    if not tag:
        return None
    version = tag.lstrip("vV")
    if not is_newer(version):
        return None
    setup_name = SETUP_NAME_TEMPLATE.format(version=version)
    zip_name = ZIP_NAME_TEMPLATE.format(version=version)
    setup_url = ASSET_URL_TEMPLATE.format(repo=REPO, tag=tag, name=setup_name)
    zip_url = ASSET_URL_TEMPLATE.format(repo=REPO, tag=tag, name=zip_name)
    page_url = f"https://github.com/{REPO}/releases/tag/{tag}"
    return UpdateInfo(
        version=version,
        tag=tag,
        notes="",
        page_url=page_url,
        setup=UpdateAsset(
            url=setup_url,
            size=_remote_size(setup_url),
            digest=remote_asset_digest(tag, setup_name),
        ),
        portable=UpdateAsset(
            url=zip_url,
            size=_remote_size(zip_url),
            digest=remote_asset_digest(tag, zip_name),
        ),
    )


_ATOM_LINK = re.compile(r'<link[^>]*rel="alternate"[^>]*href="([^"]+)"', re.I)
#: Тег релиза в записи ленты: единственное надёжное место — <id> вида
#: ``tag:github.com,2008:Repository/123/v1.4.0.4``.
_ATOM_ID = re.compile(
    r"<id>tag:github\.com,2008:Repository/\d+/([^<]+)</id>", re.I)


def _atom_tag_from_entry(entry: str) -> str:
    """Тег из одной записи <entry>."""
    match = _ATOM_ID.search(entry)
    if match:
        return match.group(1).strip()
    link = _ATOM_LINK.search(entry)
    if link:
        return link.group(1).rstrip("/").split("/")[-1]
    return ""


def _fetch_atom_tag() -> str:
    """Тег последнего релиза из Atom-ленты: лимит API не расходуется."""
    _, _, body = _http(RELEASES_ATOM, timeout=20)
    text = body.decode("utf-8", "replace")
    for entry in re.findall(r"<entry>(.*?)</entry>", text, re.S | re.I):
        tag = _atom_tag_from_entry(entry)
        if tag and tag.lower() != "releases":
            return tag
    return ""


def check_for_update(timeout: int = 25, force: bool = False) -> Optional[UpdateInfo]:
    """Ищет новый релиз: API → лента releases.atom → кэш.

    Всегда спрашиваем сервер; кэш — только запасной источник при недоступной
    сети или исчерпанном лимите GitHub.
    """
    cache = _read_cache()
    cached = _cached_update(cache)

    rate_limited = False
    try:
        headers = {"Accept": "application/vnd.github+json"}
        etag = str(cache.get("etag") or "")
        if etag:
            headers["If-None-Match"] = etag
        status, response_headers, body = _http(LATEST_API, headers=headers, timeout=timeout)
        if status == 304:
            _write_cache({**cache, "ts": time.time()})
            return cached
        release = json.loads(body.decode("utf-8"))
        if isinstance(release, dict) and release.get("tag_name"):
            new_etag = ""
            for key, value in response_headers.items():
                if str(key).lower() == "etag":
                    new_etag = str(value)
            payload = _cache_payload(release, new_etag)
            if payload["tag"]:
                _write_cache(payload)
            return parse_release(release)
    except _RateLimited:
        rate_limited = True
    except UpdateError:
        pass
    except Exception:
        pass

    try:
        tag = _fetch_atom_tag()
        if tag:
            info = _info_from_tag(tag)
            if info is not None:
                _write_cache({
                    "tag": info.tag, "version": info.version, "notes": info.notes,
                    "page_url": info.page_url,
                    "setup": _asset_to_dict(info.setup),
                    "portable": _asset_to_dict(info.portable),
                    "is_rebuild": False, "ts": time.time(),
                })
            return info
    except Exception:
        pass

    if cached is not None:
        return cached
    if rate_limited:
        raise UpdateError(
            "GitHub временно ограничил частоту запросов с вашего адреса. "
            "Обновление можно скачать вручную со страницы релиза.",
        )
    raise UpdateError(
        "Не удалось проверить обновления: GitHub недоступен. "
        "Проверьте интернет и повторите попытку.",
    )


def can_self_update() -> bool:
    """Автообновление доступно у собранной onedir-копии на Windows.

    Установленная копия обновляется через Setup.exe, портативная — заменой
    папки. Из исходников и на других ОС обновление только через страницу релиза.
    """
    return _is_windows() and bool(getattr(sys, "frozen", False)) and is_onedir()


def update_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "HackicLab" / "update"


def download_update(info: UpdateInfo, progress: Optional[Callable[[int], None]] = None) -> Path:
    """Скачивает файл обновления под текущий режим и проверяет sha256."""
    mode = install_mode()
    asset = info.asset_for(mode)
    if asset is None or not asset.url:
        raise UpdateError(
            "В релизе нет файла обновления для этого варианта HackicLab. "
            "Скачайте новую версию со страницы релиза.",
            page_url=info.page_url,
        )
    target_dir = update_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    suffix = "-setup.exe" if mode == "installed" else ".zip"
    target = target_dir / f"HackicLab-{info.version}{suffix}"
    if target.exists() and asset.size and target.stat().st_size == asset.size:
        if not asset.digest or file_digest(target) == asset.digest.lower():
            if progress:
                progress(100)
            return target
        try:
            target.unlink()
        except OSError:
            pass

    data = download_bytes(
        asset.url,
        headers={"User-Agent": f"HackicLab/{__version__}"},
        timeout=300,
    )
    if asset.size and abs(len(data) - asset.size) > 1024:
        raise UpdateError(
            f"Размер обновления не совпал: ожидалось {asset.size}, получено {len(data)}"
        )
    digest = "sha256:" + hashlib.sha256(data).hexdigest()
    if asset.digest and asset.digest.lower() != digest:
        raise UpdateError(
            "Скачанный файл не совпал с ожидаемым: обновление отменено. "
            "Попробуйте позже или скачайте файл со страницы релиза.",
            page_url=info.page_url,
        )
    tmp = target.with_name(target.name + ".part")
    tmp.write_bytes(data)
    tmp.replace(target)
    if progress:
        progress(100)
    return target


def _update_helper_script() -> str:
    """PowerShell-помощник: ждёт выход приложения, ставит обновление, запускает его."""
    return r"""
$ErrorActionPreference = 'Stop'
function Write-Log([string]$msg) {
  if ($env:HACKICLAB_UPDATE_KIND -ne 'portable') { return }
  try {
    $dir = Join-Path $env:LOCALAPPDATA 'HackicLab'
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    Add-Content -Path (Join-Path $dir 'update.log') -Value ("{0} {1}" -f (Get-Date -Format o), $msg)
  } catch { }
}
try {
  $pidToWait = [int]$env:HACKICLAB_UPDATE_PID
  $deadline = (Get-Date).AddSeconds(180)
  while ((Get-Process -Id $pidToWait -ErrorAction SilentlyContinue) -and ((Get-Date) -lt $deadline)) {
    Start-Sleep -Milliseconds 250
  }
  # Установленная копия: если таймаут вышел, а приложение всё ещё работает,
  # тихий установщик не должен падать из-за занятых файлов — тихо выходим.
  if (($env:HACKICLAB_UPDATE_KIND -eq 'installed') -and (Get-Process -Id $pidToWait -ErrorAction SilentlyContinue)) {
    Write-Log 'update cancelled: application still running'
    exit 1
  }
  if ($env:HACKICLAB_UPDATE_KIND -eq 'installed') {
    $p = Start-Process -FilePath $env:HACKICLAB_UPDATE_FILE `
      -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/CLOSEAPPLICATIONS','/FORCECLOSEAPPLICATIONS' `
      -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw ('installer exit code ' + $p.ExitCode) }
  } else {
    $work = Join-Path $env:TEMP ('HackicLabUpdate-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Force -Path $work | Out-Null
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($env:HACKICLAB_UPDATE_FILE, $work)
    $newExeName = Split-Path $env:HACKICLAB_UPDATE_EXE -Leaf
    $newExe = Get-ChildItem -Path $work -Recurse -Filter $newExeName | Select-Object -First 1
    if (-not $newExe) { throw ('new EXE not found in archive: ' + $newExeName) }
    $newDir = $newExe.Directory.FullName
    $appDir = $env:HACKICLAB_UPDATE_DIR
    $backup = $appDir + '.old-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
    Move-Item -LiteralPath $appDir -Destination $backup
    try {
      Move-Item -LiteralPath $newDir -Destination $appDir
    } catch {
      if (Test-Path -LiteralPath $appDir) {
        Remove-Item -LiteralPath $appDir -Recurse -Force -ErrorAction SilentlyContinue
      }
      Move-Item -LiteralPath $backup -Destination $appDir
      throw
    }
    Remove-Item -LiteralPath $backup -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $work -Recurse -Force -ErrorAction SilentlyContinue
  }
  Remove-Item -LiteralPath $env:HACKICLAB_UPDATE_FILE -Force -ErrorAction SilentlyContinue
  if (-not (Test-Path -LiteralPath $env:HACKICLAB_UPDATE_EXE)) {
    throw ('updated EXE not found: ' + $env:HACKICLAB_UPDATE_EXE)
  }
  Write-Log 'update complete'
  Start-Process -FilePath $env:HACKICLAB_UPDATE_EXE
} catch {
  Write-Log ('update failed: ' + $_)
  if (Test-Path -LiteralPath $env:HACKICLAB_OLD_EXE) {
    Start-Process -FilePath $env:HACKICLAB_OLD_EXE
  }
}
""".strip()


def _spawn_helper(mode: str, update_file: Path, version: str) -> bool:
    """Запускает отсоединённый PowerShell-помощник обновления."""
    app_dir = Path(sys.executable).resolve().parent
    old_exe = Path(sys.executable).resolve()
    new_exe = app_dir / f"HackicLab_{version}_windows_x64.exe"
    env = os.environ.copy()
    env.update({
        "HACKICLAB_UPDATE_KIND": mode,
        "HACKICLAB_UPDATE_FILE": str(Path(update_file).resolve()),
        "HACKICLAB_UPDATE_PID": str(os.getpid()),
        "HACKICLAB_UPDATE_DIR": str(app_dir),
        "HACKICLAB_UPDATE_EXE": str(new_exe),
        "HACKICLAB_OLD_EXE": str(old_exe),
    })
    encoded = base64.b64encode(
        _update_helper_script().encode("utf-16-le")).decode("ascii")
    powershell = shutil.which("powershell") or shutil.which("powershell.exe") or "powershell.exe"
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        subprocess.Popen(
            [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-WindowStyle", "Hidden", "-EncodedCommand", encoded],
            cwd=tempfile.gettempdir(),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            creationflags=flags,
        )
    except OSError:
        return False
    return True


def start_update(update_file: Path, version: str) -> bool:
    """Запускает установку скачанного обновления и перезапуск приложения.

    Установленная копия: тихий запуск Setup.exe из помощника.
    Портативная: замена папки содержимым ZIP.
    Возвращает True, если помощник запущен; вызывающему остаётся выйти.
    """
    if not can_self_update():
        return False
    source = Path(update_file).resolve()
    if not source.is_file():
        return False
    version = (version or "").strip()
    if not version:
        return False
    mode = install_mode()
    if mode not in ("installed", "portable"):
        return False
    return _spawn_helper(mode, source, version)


def relaunch_self() -> bool:
    """Запускает текущий EXE отдельным процессом (запасной вариант)."""
    exe = str(Path(sys.executable).resolve())
    flags = 0
    if hasattr(subprocess, "DETACHED_PROCESS"):
        flags = subprocess.DETACHED_PROCESS
    try:
        subprocess.Popen([exe], close_fds=True, creationflags=flags)
    except OSError:
        return False
    return True


def cleanup_old_binaries() -> None:
    """Удаляет «<имя>.old», оставшийся от старых onefile-обновлений."""
    if not getattr(sys, "frozen", False):
        return
    exe = Path(sys.executable)
    try:
        (exe.with_name(exe.name + ".old")).unlink()
    except OSError:
        pass


def open_release_page(url: str = RELEASES_PAGE) -> bool:
    try:
        return bool(webbrowser.open(url))
    except Exception:
        return False

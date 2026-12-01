"""Запись собранной EFI на USB-флешку.

Этапы:
  1) разметка носителя и FAT32 через diskpart (GPT, для SSD — GPT+ESP);
  2) раскладываем готовую папку EFI на целевой носитель;
  3) монтируем диск (Windows монтирует сам), отдаём путь.
"""

from __future__ import annotations

import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..proc import run as hidden_run


@dataclass
class USBDevice:
    device: str          # "E:" или "DISK<n>"
    size: str            # "15GB"
    label: str
    disk_number: str = ""
    model: str = ""
    letter: str = ""
    raw: bool = False
    partition_style: str = ""

    def __post_init__(self):
        dev = (self.device or "").upper()
        if not self.letter and len(dev) == 2 and dev.endswith(":"):
            self.letter = dev
        if not self.letter:
            self.raw = True


@dataclass
class USBWriteResult:
    ok: bool
    error: str = ""
    target_letter: str = ""
    backup_path: str = ""
    log: list = field(default_factory=list)


def _powershell(script: str, timeout: int = 15) -> str:
    try:
        r = hidden_run(
            ["powershell", "-NoProfile", "-Command", script],
            capture_output=True, text=True, timeout=timeout,
        )
        return (r.stdout or "").strip()
    except Exception:
        return ""


def get_usb_devices() -> list[USBDevice]:
    """Список USB-накопителей (device, size, label). RAWDISK<n> — без разметки."""
    devices: list[USBDevice] = []

    out_disk = _powershell(
        "Get-Disk | Where-Object {$_.BusType -eq 'USB'} | "
        "Select-Object Number, FriendlyName, Size, PartitionStyle, IsSystem, IsBoot | ConvertTo-Json",
        timeout=20,
    )
    if not out_disk:
        return devices

    import json
    try:
        disks = json.loads(out_disk)
    except Exception:
        return devices
    if isinstance(disks, dict):
        disks = [disks]

    # номер диска => размер, модель, стиль разметки
    usb: dict[str, dict] = {}
    for d in disks:
        num = str(d.get("Number") or "").strip()
        if not num or d.get("IsSystem") or d.get("IsBoot"):
            continue
        usb[num] = {
            "size": int(d.get("Size") or 0),
            "friendly": str(d.get("FriendlyName") or "").strip(),
            "style": str(d.get("PartitionStyle") or "").strip().upper(),
        }

    if not usb:
        return devices

    nums = ",".join(usb.keys())
    out_part = _powershell(
        f"Get-Partition | Where-Object {{ $_.DriveLetter -and $_.DiskNumber -in @({nums}) }} | "
        "Select-Object DiskNumber, DriveLetter | ConvertTo-Json",
        timeout=20,
    )
    parts: list = []
    if out_part:
        try:
            import json as _j
            parts = _j.loads(out_part)
            if isinstance(parts, dict):
                parts = [parts]
        except Exception:
            parts = []

    out_vol = _powershell(
        "Get-Volume | Where-Object {$_.DriveLetter} | "
        "Select-Object DriveLetter, FileSystemLabel, Size | ConvertTo-Json",
        timeout=20,
    )
    vol_map: dict = {}
    if out_vol:
        try:
            import json as _j
            vols = _j.loads(out_vol)
            if isinstance(vols, dict):
                vols = [vols]
            for v in vols:
                letter = str(v.get("DriveLetter") or "").strip().upper()
                if letter:
                    vol_map[letter] = {
                        "label": str(v.get("FileSystemLabel") or "").strip(),
                        "size": v.get("Size") or 0,
                    }
        except Exception:
            pass

    letters_by_disk: dict[str, list] = {}
    for p in parts:
        disk_num = str(p.get("DiskNumber") or "").strip()
        letter = str(p.get("DriveLetter") or "").strip().upper()
        if disk_num in usb and letter:
            letters_by_disk.setdefault(disk_num, []).append(letter)

    for disk_num, meta in usb.items():
        letters = sorted(set(letters_by_disk.get(disk_num, [])))
        letter = f"{letters[0]}:" if letters else ""
        vol = vol_map.get(letters[0], {}) if letters else {}
        label = vol.get("label") or meta.get("friendly") or ""
        size_b = meta.get("size") or vol.get("size") or 0
        size_gb = f"{int(size_b) // 1024 // 1024 // 1024}GB" if size_b else "?"
        raw = (not letters) or meta.get("style") == "RAW"
        device = letter if letter else f"DISK{disk_num}"
        devices.append(USBDevice(
            device, size_gb, label, disk_num,
            model=meta.get("friendly", ""), letter=letter, raw=raw,
            partition_style=meta.get("style", "")))
    devices.sort(key=lambda d: int(d.disk_number) if d.disk_number.isdigit() else 999)
    return devices


def resolve_drive_letter(device: str, disk_number: str = "") -> str:
    """Реальная буква выбранного накопителя: "F:" либо "" (буквы нет)."""
    dev = (device or "").strip().upper()
    if len(dev) == 2 and dev.endswith(":"):
        used = _powershell(
            "[System.IO.DriveInfo]::GetDrives() | ForEach-Object { $_.Name.Substring(0,1).ToUpper() }"
        )
        return dev if dev[0] in set(used.split()) else ""

    num = str(disk_number or "").strip()
    if not num and dev.startswith("DISK"):
        num = dev[4:]
    if not num and dev.startswith("RAWDISK"):
        num = dev[7:]
    if not num:
        return ""

    letter = _read_disk_letter(num)
    if letter:
        return letter
    # последняя попытка: назначить букву разделу и перечитать
    _powershell(
        f"Get-Partition -DiskNumber {num} | Where-Object {{ -not $_.DriveLetter }} | "
        f"Add-PartitionAccessPath -AssignDriveLetter -ErrorAction SilentlyContinue",
        timeout=20,
    )
    return _read_disk_letter(num)


def _read_disk_letter(disk_number: str) -> str:
    out = _powershell(
        f"Get-Partition -DiskNumber {disk_number} | Where-Object {{ $_.DriveLetter }} | "
        f"Select-Object -First 1 -ExpandProperty DriveLetter",
        timeout=20,
    )
    letter = (out or "").strip().upper()
    return f"{letter[0]}:" if letter and letter[0].isalpha() else ""


def _find_free_drive_letter() -> str:
    used_raw = _powershell(
        "[System.IO.DriveInfo]::GetDrives() | ForEach-Object { $_.Name.Substring(0,1).ToUpper() }"
    )
    used = set(used_raw.split())
    for letter in "ZYXWVUTSRQPONMLKJIHGFED":
        if letter not in used:
            return f"{letter}:"
    raise RuntimeError("Нет свободной буквы диска — освободите одну и повторите.")


def _resolve_disk_number(device: str) -> str:
    letter = device.rstrip(":\\").upper()
    if letter.startswith("DISK"):
        return letter[4:]
    if letter.startswith("RAWDISK"):
        return letter[7:]
    num = _powershell(
        f"(Get-Partition -DriveLetter {letter} | Get-Disk).Number"
    )
    if num.isdigit():
        return num
    num = _powershell(
        f"(Get-Volume -DriveLetter {letter} -ErrorAction SilentlyContinue | "
        f"Get-Partition -ErrorAction SilentlyContinue | Get-Disk).Number"
    )
    if num.isdigit():
        return num
    # единственная USB → берём её
    usb = _powershell("(Get-Disk | Where-Object {$_.BusType -eq 'USB'}).Number")
    nums = usb.split()
    if len(nums) == 1 and nums[0].isdigit():
        return nums[0]
    raise RuntimeError(
        f"Не удалось определить номер диска для {device}: флешка может быть RAW "
        f"(без файловой системы). Откройте Управление дисками, отформатируйте в FAT32 "
        f"и попробуйте режим «Уже отформатирована»."
    )


def _disk_info(disk_number: str) -> dict:
    """Параметры диска по номеру (BusType, IsSystem, IsBoot, PartitionStyle)."""
    import json

    out = _powershell(
        f"Get-Disk -Number {disk_number} | Select-Object Number, BusType, IsSystem, "
        f"IsBoot, PartitionStyle, MediaType, Size | ConvertTo-Json",
        timeout=20,
    )
    if not out:
        return {}
    try:
        info = json.loads(out)
    except Exception:
        return {}
    return info if isinstance(info, dict) else {}


def _assert_usb_target(device: str, disk_number: str) -> None:
    """Проверка прямо перед ``clean``: стирать можно только USB-флешку.

    Список устройств строится заранее, а между выбором и записью номера дисков
    и буквы могут сместиться (подключили/отключили накопитель). Поэтому
    параметры диска перечитываются непосредственно перед очисткой.
    """
    info = _disk_info(disk_number)
    if not info:
        raise RuntimeError(
            f"Не удалось прочитать параметры диска {disk_number}. Запись отменена — "
            f"обновите список флешек и выберите её заново."
        )
    if info.get("IsSystem") or info.get("IsBoot"):
        raise RuntimeError(
            f"Диск {disk_number} — системный или загрузочный. Запись отменена, "
            f"чтобы не потерять данные."
        )
    bus = str(info.get("BusType") or "").strip()
    if bus.upper() != "USB":
        raise RuntimeError(
            f"Диск {disk_number} подключён как «{bus or 'неизвестно'}», а не USB. "
            f"Запись отменена."
        )
    dev = (device or "").strip().rstrip(":\\").upper()
    if len(dev) == 1 and dev.isalpha():
        try:
            actual = _resolve_disk_number(dev)
        except Exception:
            actual = ""
        if actual and actual != str(disk_number):
            raise RuntimeError(
                f"Буква {dev}: теперь принадлежит диску {actual}, а не {disk_number}. "
                f"Обновите список флешек и повторите запись."
            )


def _run_diskpart(script_text: str) -> tuple[int, str]:
    fd, tmp_name = tempfile.mkstemp(suffix=".txt")
    os.close(fd)
    p = Path(tmp_name)
    p.write_text(script_text, encoding="utf-8")
    try:
        r = hidden_run(
            ["diskpart", "/s", str(p)],
            capture_output=True, timeout=120,
        )
        out = (r.stdout.decode("oem", errors="replace") +
               r.stderr.decode("oem", errors="replace"))
        return r.returncode, out.strip()[-500:]
    finally:
        try:
            p.unlink(missing_ok=True)
        except Exception:
            pass


def is_admin() -> bool:
    """Запущен ли процесс с правами администратора (Windows)."""
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _is_removable(disk_number: str) -> bool:
    """Съёмный носитель? На таких Windows не умеет создавать EFI-раздел.

    ``create partition efi`` на флешке заканчивается ошибкой «Эта операция
    не поддерживается на съёмных носителях», поэтому для них используется
    обычная MBR-разметка с активным основным разделом FAT32.
    """
    info = _disk_info(disk_number)
    media = str(info.get("MediaType") or "").strip().lower()
    if media:
        return media == "removable"
    return str(info.get("BusType") or "").strip().upper() == "USB"


def _diskpart_reason(detail: str) -> str:
    """Вытаскивает из вывода diskpart строку с причиной отказа."""
    lines = [ln.strip() for ln in (detail or "").splitlines() if ln.strip()]
    for line in lines:
        low = line.lower()
        if ("ошибка" in low or "error" in low
                or "не поддерживается" in low or "not supported" in low):
            return line
    return lines[-1] if lines else "diskpart завершился с ошибкой"


def format_usb(device: str, drive_letter: str = "") -> str:
    """Форматирует носитель как GPT + FAT32, возвращает букву диска.

    Флешка: GPT с обычным FAT32-разделом — ESP на съёмных носителях diskpart
    не создаёт, а UEFI грузит \\EFI\\BOOT\\BOOTX64.EFI с любого FAT-раздела.
    SSD/жёсткий диск: GPT + ESP.
    Опция drive_letter — занять конкретную букву (если задана); иначе найдёт свободную.
    """
    if not is_admin():
        raise RuntimeError(
            "Для форматирования флешки нужны права администратора. "
            "Перезапустите HackicLab от имени администратора."
        )
    import time as _time
    letter = device.rstrip(":\\").upper()
    disk_num = _resolve_disk_number(letter)

    # страховка: диск всё ещё USB и не системный — иначе диалог подтверждения
    # мог относиться к другому диску (номера смещаются при переподключении)
    _assert_usb_target(device, disk_num)

    if not drive_letter:
        drive_letter = _find_free_drive_letter()
    target = drive_letter.rstrip(":\\").upper()

    # проверим, что буква не занята
    busy = _powershell(f"Test-Path {target}:\\").lower()
    if busy == "true":
        # буква может принадлежать этому же диску (форматируем его же)
        owner = _powershell(
            f"(Get-Partition -DriveLetter {target} | Get-Disk).Number").strip()
        if owner and owner != disk_num:
            raise RuntimeError(
                f"Буква {target}: уже занята другим накопителем. Освободите её и повторите."
            )

    # размер раздела: 4 ГБ хватает для EFI, но не больше, чем диск
    size_mb_raw = _powershell(f"[math]::Floor((Get-Disk -Number {disk_num}).Size / 1MB)")
    partition_mb = 4096
    if size_mb_raw.isdigit():
        partition_mb = min(4096, max(1, int(size_mb_raw) - 8))

    create_script = (
        f"select disk {disk_num}\n"
        "clean\n"
        "convert gpt\n"
        f"create partition efi size={partition_mb}\n"
        "exit\n"
    )
    format_script = (
        f"select disk {disk_num}\n"
        "select partition 1\n"
        "format fs=fat32 quick label=HACKINTOSH\n"
        f"assign letter={target}\n"
        "exit\n"
    )

    # Съёмная флешка: diskpart не умеет ESP на removable-носителях, поэтому
    # размечаем её как GPT с обычным FAT32-разделом — UEFI грузит \EFI\BOOT
    # с любого FAT-раздела, тип ESP для загрузки не требуется.
    if _is_removable(disk_num):
        create_script = (
            f"select disk {disk_num}\n"
            "clean\n"
            "convert gpt\n"
            "create partition primary\n"
            "select partition 1\n"
            "exit\n"
        )
        format_script = (
            f"select disk {disk_num}\n"
            "select partition 1\n"
            "format fs=fat32 quick label=HACKINTOSH\n"
            f"assign letter={target}\n"
            "exit\n"
        )

    last_detail = ""
    for _attempt in range(3):
        code, detail = _run_diskpart(create_script)
        if code != 0:
            last_detail = detail
            _time.sleep(3)
            continue
        _time.sleep(2)
        code, detail = _run_diskpart(format_script)
        if code == 0:
            last_detail = ""
            break
        last_detail = detail
        _time.sleep(3)

    if not last_detail == "":
        raise RuntimeError(
            "diskpart не смог отформатировать флешку: "
            f"{_diskpart_reason(last_detail)}\n"
            "Закройте программы, которые держат файлы на флешке, и повторите. "
            "Если не помогает — отформатируйте её в FAT32 в Проводнике и "
            "выберите режим «Уже отформатирована»."
        )

    mounted = _powershell(f"Test-Path {target}:\\").lower()
    if mounted != "true":
        raise RuntimeError(
            f"Флешка отформатирована, но {target}: не появилась. "
            f"Переподключите флешку и используйте «Уже отформатирована»."
        )
    return f"{target}:"


def _backup_root() -> Path:
    """Каталог резервных копий EFI (в профиле пользователя)."""
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "HackicLab" / "backups"


def backup_efi(efi_dir: Path, backup_root: Optional[Path] = None) -> Path:
    """Копирует существующую EFI в резервную папку и возвращает путь копии.

    Вызывается перед перезаписью EFI на флешке: старая структура сохраняется
    целиком, чтобы неудачный ремонт можно было откатить.
    """
    import shutil
    from datetime import datetime

    src = Path(efi_dir)
    if not src.is_dir():
        raise RuntimeError(f"Резервировать нечего: {src} — не папка")

    root = Path(backup_root) if backup_root else _backup_root()
    root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = root / f"{src.name}-{stamp}"
    suffix = 1
    while dst.exists():
        dst = root / f"{src.name}-{stamp}-{suffix}"
        suffix += 1
    shutil.copytree(str(src), str(dst))
    return dst


def copy_efi(source_efi: Path, target_letter: str, log=None,
             backup: bool = True, backup_root: Optional[Path] = None) -> Optional[Path]:
    """Копирует содержимое собранной папки (EFI/) на флешку.

    Если на флешке уже есть EFI, она сначала копируется в резервную папку
    (``backup=True``), и только после успешного бэкапа удаляется. При ошибке
    бэкапа старая EFI остаётся нетронутой.
    """
    def _log(msg):
        if log:
            log(msg)

    src_efi = Path(source_efi)
    if not src_efi.exists():
        raise RuntimeError(f"Папка EFI не найдена: {src_efi}")

    letter = target_letter.rstrip(":\\")

    # EFI/ на флешку (корень флешки = буква) — папка EFI кладётся в корень
    dst_root = Path(f"{letter}:\\")
    if not dst_root.exists():
        raise RuntimeError(f"Флешка {letter}: недоступна.")

    # источник может быть сама папка EFI или её родитель
    candidate = src_efi
    if (src_efi / "EFI").exists():
        candidate = src_efi / "EFI"
    elif (src_efi / "OC").exists():
        candidate = src_efi
    else:
        # если в целевой папке лежит EFI/OC — возьмём всё
        candidate = src_efi

    if (candidate / "EFI").exists():
        src_efi_core = candidate / "EFI"
    elif (candidate / "OC").exists():
        src_efi_core = candidate
    else:
        raise RuntimeError(
            "В указанной папке не найдена структура EFI (EFI/OC). Выберите папку "
            "с собранной EFI (обычно содержит подпапку OC)."
        )

    # удаляем старый EFI на флешке
    old = Path(f"{letter}:\\EFI")
    backup_path: Optional[Path] = None
    if old.exists():
        import shutil
        if backup:
            backup_path = backup_efi(old, backup_root)
            _log(f"Резервная копия старой EFI: {backup_path}")
        else:
            _log("Старая EFI будет удалена без резервной копии")
        shutil.rmtree(str(old))
        _log(f"Удалена старая EFI на {letter}:\\EFI")

    # копируем содержимое EFI в <буква>:\EFI (стандартная структура ESP)
    import shutil
    old.mkdir(parents=True, exist_ok=True)
    for item in src_efi_core.iterdir():
        dst = old / item.name
        if item.is_dir():
            shutil.copytree(str(item), str(dst), dirs_exist_ok=True)
        else:
            shutil.copy2(str(item), str(dst))
        _log(f"  {item.name} → {letter}:\\EFI\\")

    _log("EFI записана на флешку.")
    return backup_path


def _ensure_usbtoolbox(target_letter: str, log=None) -> bool:
    """Кладёт USBToolBox.kext на флешку и регистрирует его в config.plist."""
    import plistlib

    from ..knowledge.kexts import KEXT_DB

    def _log(msg: str):
        if log:
            log(msg)

    letter = target_letter.rstrip(":\\")
    oc = Path(f"{letter}:\\EFI\\OC")
    cfg_path = oc / "config.plist"
    kexts = oc / "Kexts"
    dst = kexts / "USBToolBox.kext"

    if not dst.exists():
        try:
            from .downloader import Downloader
            tmp = Path(tempfile.mkdtemp(prefix="hackiclab_utb_"))
            try:
                Downloader().download_kext(KEXT_DB["USBToolBox"], tmp)
                src = next((p for p in tmp.rglob("USBToolBox.kext")
                            if p.is_dir()), None)
                if not src:
                    _log("USBToolBox: кекст не найден в архиве")
                    return False
                shutil.copytree(str(src), str(dst), dirs_exist_ok=True)
                _log("USBToolBox.kext → EFI/OC/Kexts")
            finally:
                shutil.rmtree(str(tmp), ignore_errors=True)
        except Exception as e:
            _log(f"USBToolBox: не удалось скачать ({e})")
            return False

    if not cfg_path.is_file():
        return False
    try:
        with open(cfg_path, "rb") as f:
            cfg = plistlib.load(f)
        adds = cfg.setdefault("Kernel", {}).setdefault("Add", [])
        entry = next((e for e in adds
                      if (e.get("BundlePath") or "").lower() == "usbtoolbox.kext"), None)
        changed = False
        if entry is None:
            adds.append({
                "Arch": "x86_64",
                "BundlePath": "USBToolBox.kext",
                "Comment": "USBToolBox",
                "Enabled": True,
                "ExecutablePath": "",
                "MaxKernel": "",
                "MinKernel": "",
                "PlistPath": "Contents/Info.plist",
            })
            changed = True
        elif entry.get("ExecutablePath"):
            entry["ExecutablePath"] = ""
            changed = True
        if changed:
            shutil.copy2(str(cfg_path), str(cfg_path.with_suffix(".plist.bak")))
            with open(cfg_path, "wb") as f:
                plistlib.dump(cfg, f, fmt=plistlib.FMT_XML, sort_keys=False)
        return True
    except Exception as e:
        _log(f"USBToolBox: config.plist не обновлён ({e})")
        return False


def inject_usb_map(target_letter: str, log=None) -> bool:
    """Создаёт UTBMap.kext на флешке и регистрирует его в config.plist."""
    import plistlib

    from .usb_map import generate_auto_map, summarise, write_map_kext

    def _log(msg: str):
        if log:
            log(msg)

    letter = target_letter.rstrip(":\\")
    oc = Path(f"{letter}:\\EFI\\OC")
    cfg_path = oc / "config.plist"
    if not cfg_path.is_file():
        _log("USB map: config.plist не найден — пропускаю")
        return False

    work = Path(tempfile.mkdtemp(prefix="hackiclab_usbmap_"))
    try:
        if not _ensure_usbtoolbox(target_letter, log=_log):
            _log("USB map: USBToolBox.kext недоступен — карта может не загрузиться")
        _log("USB map: определяю порты…")
        plist = generate_auto_map(work, log=_log)
        if not plist:
            _log("USB map: порты не найдены — пропускаю")
            return False
        write_map_kext(plist, oc / "Kexts")
        with open(cfg_path, "rb") as f:
            cfg = plistlib.load(f)
        adds = cfg.setdefault("Kernel", {}).setdefault("Add", [])
        entry = next((e for e in adds
                      if (e.get("BundlePath") or "").lower() == "utbmap.kext"), None)
        changed = False
        if entry is None:
            adds.append({
                "Arch": "x86_64",
                "BundlePath": "UTBMap.kext",
                "Comment": "USB port map",
                "Enabled": True,
                "ExecutablePath": "",
                "MaxKernel": "",
                "MinKernel": "",
                "PlistPath": "Contents/Info.plist",
            })
            changed = True
        elif not entry.get("Enabled"):
            entry["Enabled"] = True
            changed = True
        if changed:
            shutil.copy2(str(cfg_path), str(cfg_path.with_suffix(".plist.bak")))
            with open(cfg_path, "wb") as f:
                plistlib.dump(cfg, f, fmt=plistlib.FMT_XML, sort_keys=False)
        s = summarise(plist)
        _log(f"USB map: {s['ports']} портов в {s['controllers']} контроллере(ах) "
             f"добавлено в UTBMap.kext")
        return True
    finally:
        shutil.rmtree(str(work), ignore_errors=True)


def write_efi_to_usb(source_efi: Path, device: str, skip_format: bool = False,
                     recovery_macos: str = "", log=None,
                     backup: bool = True,
                     backup_root: Optional[Path] = None,
                     drive_letter: str = "",
                     make_usb_map: bool = False) -> USBWriteResult:
    """Полный цикл: (опц.) форматирование + запись EFI + возврат буквы.

    Если задан recovery_macos (напр. "macOS Sonoma") — дополнительно скачивает
    macOS recovery и раскладывает com.apple.recovery.boot (полноценный установщик).
    Перед перезаписью существующей EFI на флешке делается резервная копия
    (``backup=True``); путь к ней возвращается в ``USBWriteResult.backup_path``.
    """
    res = USBWriteResult(ok=False, log=[])
    if log:
        res.log = log
    try:
        if skip_format:
            letter = device.rstrip(":\\").upper()
            if letter.startswith(("RAWDISK", "DISK")):
                raise RuntimeError(
                    "У этой флешки нет файловой системы (RAW). Используйте "
                    "«Полную запись», чтобы HackicLab отформатировал её."
                )
            # проверка доступности
            if not os.path.exists(f"{letter}:\\"):
                raise RuntimeError(
                    f"{letter}: недоступна — возможно, флешка RAW. Отформатируйте её "
                    f"в FAT32 вручную или выберите «Полную запись»."
                )
            target_letter = f"{letter}:"
        else:
            if log:
                log("Форматирую флешку (GPT + FAT32)…")
            keep = drive_letter
            if not keep:
                dev = device.rstrip(":\\").upper()
                if len(dev) == 1 and dev.isalpha():
                    keep = f"{dev}:"
            target_letter = format_usb(device, drive_letter=keep)
            if log:
                log(f"Флешка отформатирована: {target_letter}")

        backup_path = copy_efi(source_efi, target_letter, log=log,
                               backup=backup, backup_root=backup_root)
        if backup_path:
            res.backup_path = str(backup_path)
            if log:
                log(f"Резервная копия старой EFI: {backup_path}")

        if make_usb_map:
            try:
                inject_usb_map(target_letter, log=log)
            except Exception as e:
                if log:
                    log(f"USB map: ошибка ({e})")

        # Манифест целостности переписываем после записи: если карту портов
        # всё же внедрили, config.plist изменился.
        try:
            from .integrity_manifest import write_manifest
            manifest = write_manifest(Path(f"{target_letter.rstrip(':')}:\\EFI"))
            if manifest and log:
                log(f"Манифест целостности записан: {manifest.name}")
        except Exception as e:
            if log:
                log(f"Манифест: не записан ({e})")

        recovery_msg = ""
        if recovery_macos:
            # Recovery — необязательный слой: EFI уже на флешке, поэтому сбой
            # загрузки с Apple CDN не должен объявлять готовую сборку ошибкой.
            try:
                recovery_msg = install_recovery_layer(target_letter, recovery_macos, log=log)
            except Exception as e:
                recovery_msg = f"recovery не установлен: {e}"
                if log:
                    log(f"Recovery пропущен: {e}")

        if log:
            log("Готово. Флешка записана — отключите её через «Безопасное извлечение».")
        res.ok = True
        res.target_letter = target_letter
        res.log = log if log else []
        if recovery_msg:
            res.target_letter += f" | {recovery_msg}"
        return res
    except Exception as e:
        res.error = str(e)
        res.ok = False
        if log:
            log(f"ОШИБКА: {e}")
        return res


def write_iso_to_usb(iso_path: Path, device: str, log=None,
                     backup: bool = True) -> USBWriteResult:
    """Пишет готовый bootable ISO raw-образом на USB.

    ISO должен уже содержать EFI/OpenCore: после raw-записи разделы не
    пересобираются и чужой EFI в образ добавить нельзя.
    """
    res = USBWriteResult(ok=False)
    iso = Path(iso_path)
    if not iso.is_file() or iso.stat().st_size < 1024 * 1024:
        raise RuntimeError(f"ISO-образ не найден или слишком мал: {iso}")
    disk = _resolve_disk_number(device)
    _assert_usb_target(device, disk)
    info = _disk_info(disk)
    disk_size = int(info.get("Size") or 0)
    if disk_size and iso.stat().st_size > disk_size:
        raise RuntimeError(
            f"ISO весит {iso.stat().st_size / 1024 ** 3:.1f} ГБ, "
            f"а флешка — {disk_size / 1024 ** 3:.1f} ГБ"
        )
    if log:
        log(f"Очищаю диск {disk}…")
    code, out = _run_diskpart(f"select disk {disk}\nclean\n")
    if code != 0:
        raise RuntimeError(f"diskpart clean: {_diskpart_reason(out)}")
    if log:
        log(f"Пишу {iso.name} ({iso.stat().st_size / 1024 ** 3:.1f} ГБ) на диск {disk}…")
    raw = rf"\\.\PhysicalDrive{disk}"
    flags = os.O_WRONLY | getattr(os, "O_BINARY", 0)
    fd = os.open(raw, flags)
    total = iso.stat().st_size
    done = 0
    last_pct = -10
    try:
        with iso.open("rb") as src:
            while True:
                chunk = src.read(4 * 1024 * 1024)
                if not chunk:
                    break
                os.write(fd, chunk)
                done += len(chunk)
                pct = int(done * 100 / total) if total else 100
                if log and pct >= last_pct + 5:
                    last_pct = pct
                    log(f"  ISO: {pct}%")
        try:
            os.fsync(fd)
        except OSError:
            pass
    finally:
        os.close(fd)
    if done != total:
        raise RuntimeError(f"записано {done} из {total} байт")
    res.ok = True
    res.target_letter = f"DISK {disk}"
    if log:
        log(f"ISO записан на диск {disk}. EFI должен быть внутри образа.")
    return res


def install_recovery_layer(target_letter: str, macos_name: str, log=None) -> str:
    """Windows-обёртка: корень флешки берётся по букве диска."""
    letter = target_letter.rstrip(":\\")
    root = Path(f"{letter}:\\")
    if not root.exists():
        raise RuntimeError(f"Флешка {letter}: недоступна.")
    return install_recovery_to(root, macos_name, log=log)


def install_recovery_to(dst_root: Path, macos_name: str, log=None) -> str:
    """Скачивает macOS recovery и раскладывает com.apple.recovery.boot на носитель.

    Не зависит от платформы: принимает корень смонтированного тома, поэтому
    подходит и для Windows-буквы, и для /Volumes/…
    """
    # macrecovery печатает строку на каждый мегабайт: в журнал отдаём только
    # каждые 10 %, иначе сотни строк забивают окно и тормозят интерфейс.
    last_pct = [-10.0]

    def _log(msg):
        if not log:
            return
        m = re.search(r"([\d.]+)% downloaded", msg)
        if m:
            pct = float(m.group(1))
            if pct < last_pct[0] + 10 and pct < 100:
                return
            last_pct[0] = pct
        log(msg)

    from .recovery import download_recovery, recovery_version_for_target

    if macos_name is None or not str(macos_name).strip():
        macos_name = "macOS Sequoia (15)"
    version = recovery_version_for_target(str(macos_name))
    if version is None:
        raise RuntimeError(
            f"Не удалось определить версию macOS для recovery по названию «{macos_name}»."
        )

    dst_root = Path(dst_root)
    if not dst_root.exists():
        raise RuntimeError(f"Носитель недоступен: {dst_root}")

    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="hackiclab_recovery_"))
    try:
        _log(f"Скачиваю macOS recovery ({version.name})… может занять время.")
        ok, msg = download_recovery(version, tmp, progress_cb=_log)
        if not ok:
            raise RuntimeError(msg)
        _log(msg)

        # кладём в com.apple.recovery.boot в корень флешки
        boot_dir = dst_root / "com.apple.recovery.boot"
        if boot_dir.exists():
            shutil.rmtree(str(boot_dir))
        boot_dir.mkdir(parents=True, exist_ok=True)
        copied = 0
        for f in tmp.iterdir():
            if f.is_file():
                shutil.copy2(str(f), str(boot_dir / f.name))
                copied += 1
                _log(f"  {f.name} → com.apple.recovery.boot/")
        _log(f"Recovery установлена на флешку: файлов {copied}.")
        return f"recovery: {version.name}, файлов {copied}"
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def list_backups(backup_root: Optional[Path] = None) -> list[Path]:
    """Резервные копии EFI, самые свежие сверху.

    Копии создаются автоматически перед перезаписью EFI на флешке — по ним
    можно откатиться, если ремонт или новая сборка что-то сломали.
    """
    root = Path(backup_root) if backup_root else _backup_root()
    if not root.is_dir():
        return []
    items = [p for p in root.iterdir() if p.is_dir()]
    items.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return items


def restore_backup(backup_dir: Path, target_letter: str, log=None,
                   backup_root: Optional[Path] = None) -> Optional[Path]:
    """Возвращает резервную копию EFI на флешку, сохраняя текущую в бэкап."""
    src = Path(backup_dir)
    if not src.is_dir():
        raise RuntimeError(f"Резервная копия не найдена: {src}")
    return copy_efi(src, target_letter, log=log, backup=True,
                    backup_root=backup_root)

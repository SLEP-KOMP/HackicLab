"""Фоновые QThread-воркеры интерфейса.

Каждая длительная операция (скан железа, сборка EFI, запись на USB, прогон
ocvalidate, анализ файлов и т.д.) выполняется в отдельном потоке, чтобы не
блокировать интерфейс. Сигналы ``done``/``failed``/``progress`` доставляют
результат в главный поток Qt.
"""

from __future__ import annotations

import atexit
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from ..analyzer import Analyzer
from ..builder import BuildPlan, EFIBuilder
from ..i18n import tr
from ..scanner import Scanner

_DETACHED_WORKERS: set = set()
_PRUNE_TIMER = None


def _prune_detached() -> None:
    for worker in list(_DETACHED_WORKERS):
        try:
            if not worker.isRunning():
                _DETACHED_WORKERS.discard(worker)
        except RuntimeError:
            _DETACHED_WORKERS.discard(worker)


def detach_worker(worker) -> None:
    """Не даёт удалить работающий QThread вместе с закрытым окном.

    Сигналы блокируются, чтобы поток не дёргал уже удалённые виджеты, а сам
    поток доживает до конца под присмотром модуля. Иначе DeferredDelete окна
    уничтожает QThread во время выполнения, и приложение зависает или падает
    при закрытии.
    """
    global _PRUNE_TIMER
    worker.blockSignals(True)
    _DETACHED_WORKERS.add(worker)
    try:
        worker.setParent(None)
    except Exception:
        pass
    _prune_detached()
    if worker in _DETACHED_WORKERS:
        try:
            from PySide6.QtCore import QTimer

            if _PRUNE_TIMER is None:
                _PRUNE_TIMER = QTimer()
                _PRUNE_TIMER.timeout.connect(_prune_detached)
            if not _PRUNE_TIMER.isActive():
                _PRUNE_TIMER.start(1000)
        except Exception:
            pass


def _shutdown_detached() -> None:
    """Дожидается завершения отсоединённых потоков при выходе процесса."""
    _prune_detached()
    for worker in list(_DETACHED_WORKERS):
        try:
            if worker.isRunning():
                worker.wait(8000)
            if worker.isRunning():
                worker.terminate()
                worker.wait(1000)
        except RuntimeError:
            pass
        _DETACHED_WORKERS.discard(worker)


atexit.register(_shutdown_detached)


class ScanWorker(QThread):
    """Сканирование железа в фоне."""
    done = Signal(object)
    failed = Signal(str)

    def run(self):
        try:
            p = Scanner().scan()
            self.done.emit(p)
        except Exception as e:
            self.failed.emit(str(e))


class BuildWorker(QThread):
    """Сборка EFI в фоне: возвращает результат и шлёт шаги прогресса."""
    done = Signal(object)
    failed = Signal(str)
    progress = Signal(int, str)

    def __init__(self, plan: BuildPlan, target: Path):
        super().__init__()
        self.plan = plan
        self.target = target

    def run(self):
        try:
            res = EFIBuilder(self.plan, on_progress=self._progress).build(self.target)
            self.done.emit(res)
        except Exception as e:
            self.failed.emit(str(e))

    def _progress(self, percent: int, message: str):
        self.progress.emit(int(percent), str(message))


class KextUpdateWorker(QThread):
    """Проверка обновлений кекстов в собранном EFI (сеть, поэтому в фоне)."""

    done = Signal(object)
    failed = Signal(str)

    def __init__(self, efi_root: Path):
        super().__init__()
        self.efi_root = efi_root

    def run(self):
        try:
            from ..builder.kext_updates import check_updates

            kexts_dir = self.efi_root / "OC" / "Kexts"
            if not kexts_dir.is_dir():
                kexts_dir = self.efi_root / "EFI" / "OC" / "Kexts"
            self.done.emit(check_updates(kexts_dir))
        except Exception as exc:  # сеть, файлы — сообщаем в интерфейс
            self.failed.emit(str(exc))


class USBWriteWorker(QThread):
    """Запись EFI на флешку в фоне."""
    done = Signal(object)
    failed = Signal(str)
    signal = Signal(str)

    def __init__(self, source_efi: Path, device: str, skip_format: bool,
                 recovery_macos: str = "", drive_letter: str = "",
                 make_usb_map: bool = False):
        super().__init__()
        self.source_efi = source_efi
        self.device = device
        self.skip_format = skip_format
        self.recovery_macos = recovery_macos
        self.drive_letter = drive_letter
        self.make_usb_map = make_usb_map

    def run(self):
        try:
            from ..builder.usb_backend import write_efi_to_usb
            res = write_efi_to_usb(self.source_efi, self.device,
                                   skip_format=self.skip_format,
                                   recovery_macos=self.recovery_macos,
                                   drive_letter=self.drive_letter,
                                   make_usb_map=self.make_usb_map,
                                   log=self._log)
            self.done.emit(res)
        except Exception as e:
            self.failed.emit(str(e))

    def _log(self, msg: str):
        self.signal.emit(msg)


class InstallerDownloadWorker(QThread):
    """Скачивание Recovery или полного InstallAssistant.pkg в фоне."""

    done = Signal(str)
    failed = Signal(str)
    progress = Signal(int, str)

    def __init__(self, kind: str, version_name: str, dest_dir: str = ""):
        super().__init__()
        self.kind = kind
        self.version_name = version_name
        self.dest_dir = dest_dir

    def run(self):
        try:
            from ..builder.installers import (
                default_download_dir,
                download_full_installer,
                installer_for_major,
                major_from_name,
            )
            from ..builder.recovery import download_recovery, recovery_version_for_target

            root = Path(self.dest_dir) if self.dest_dir else default_download_dir()
            root.mkdir(parents=True, exist_ok=True)
            version = recovery_version_for_target(self.version_name)
            if version is None:
                self.failed.emit(tr.t("installers.unknown_version").format(
                    name=self.version_name))
                return
            if self.kind == "recovery":
                dest = root / "recovery" / version.cache_key
                self.progress.emit(-1, f"Recovery {version.name}")
                ok, msg = download_recovery(
                    version, dest,
                    progress_cb=lambda line: self.progress.emit(-1, line),
                )
                if not ok:
                    self.failed.emit(msg)
                    return
                self.done.emit(str(dest))
                return

            major = major_from_name(self.version_name)
            if major is None:
                self.failed.emit(tr.t("installers.unknown_version").format(
                    name=self.version_name))
                return
            item = installer_for_major(major, force=True)
            if item is None:
                self.failed.emit(tr.t("installers.no_full").format(major=major))
                return
            self.progress.emit(0, tr.t("installers.full_size").format(
                display=item.display, size=item.size_gb))

            def _pct(done: int, total: int):
                percent = int(done * 100 / total) if total else 0
                self.progress.emit(percent, tr.t("installers.gb_progress").format(
                    done=done / 1024 ** 3, total=total / 1024 ** 3))

            path = download_full_installer(item, progress=_pct, dest_dir=root)
            self.done.emit(str(path))
        except Exception as exc:
            self.failed.emit(str(exc))


class ValidateWorker(QThread):
    """Прогон ocvalidate в фоне."""
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, config_path: Path):
        super().__init__()
        self.config_path = config_path

    def run(self):
        try:
            from ..builder.ocvalidate import find_ocvalidate, run_ocvalidate
            tool = find_ocvalidate()
            res = run_ocvalidate(self.config_path, ocvalidate=tool)
            res_dict = {
                "ok": res.ok,
                "warnings": res.warnings,
                "errors": res.errors,
                "missing_keys": res.missing_keys,
                "schema_errors": res.schema_errors,
                "version_note": res.version_note,
                "tool_version": res.tool_version,
                "tool_missing": res.tool_missing,
                "full_output": res.full_output,
            }
            self.done.emit(res_dict)
        except Exception as e:
            self.failed.emit(str(e))


class AnalyzeWorker(QThread):
    """Анализ файлов в фоне."""
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, profile, folder, target_macos: str = ""):
        super().__init__()
        self.profile = profile
        self.folder = folder
        self.target_macos = target_macos

    def run(self):
        try:
            issues = Analyzer(self.profile, self.target_macos).analyze_folder(self.folder)
            self.done.emit(issues)
        except Exception as e:
            self.failed.emit(str(e))


class AuditWorker(QThread):
    """Структурный аудит EFI в фоне (kexts, ACPI, драйверы, SIP)."""
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, efi_root: Path):
        super().__init__()
        self.efi_root = efi_root

    def run(self):
        try:
            from ..analyzer.engine import audit_efi
            self.done.emit(audit_efi(self.efi_root))
        except Exception as e:
            self.failed.emit(str(e))


class UsbMapWorker(QThread):
    """Карта USB-портов: usbdump.exe -> DSDT -> plist."""
    done = Signal(object, str)
    failed = Signal(str)

    def run(self):
        import shutil
        import tempfile
        lines: list[str] = []

        def log(msg, level="info"):
            lines.append(f"[{level}] {msg}")

        tmp = Path(tempfile.mkdtemp(prefix="hackiclab_usbmap_"))
        try:
            from ..builder.usb_map import generate_auto_map
            # limit=None: вкладка показывает все порты, лишние пользователь
            # отключает сам — иначе порты сверх 15 исчезали бы молча.
            plist = generate_auto_map(tmp, log=log, limit=None)
            self.done.emit(plist, "\n".join(lines))
        except Exception as e:
            self.failed.emit(str(e))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class DiskMapWorker(QThread):
    """Скан дисков и загрузчиков в фоне (PowerShell, только чтение)."""
    done = Signal(str, list)
    failed = Signal(str)

    def run(self):
        try:
            from ..scanner.diskmap import (
                build_disk_tree,
                check_conflicts,
                scan_all_bootloaders,
                scan_disks,
            )
            disks = scan_disks()
            bootloaders = scan_all_bootloaders(disks)
            self.done.emit(build_disk_tree(disks, bootloaders),
                           check_conflicts(disks, bootloaders))
        except Exception as e:
            self.failed.emit(str(e))


class OCLogWorker(QThread):
    """Разбор лога OpenCore в фоне."""
    done = Signal(list)
    failed = Signal(str)

    def __init__(self, path: Path):
        super().__init__()
        self.path = Path(path)

    def run(self):
        try:
            from ..analyzer.oc_log import parse_log_file
            self.done.emit(parse_log_file(self.path))
        except Exception as e:
            self.failed.emit(str(e))


class UsbListWorker(QThread):
    """Список USB-флешек в фоне: PowerShell не должен блокировать интерфейс."""
    done = Signal(list)
    failed = Signal(str)

    def run(self):
        try:
            from ..builder.usb_backend import get_usb_devices
            self.done.emit(get_usb_devices())
        except Exception as e:
            self.failed.emit(str(e))


class UpdateCheckWorker(QThread):
    """Проверка последнего релиза на GitHub в фоне."""
    found = Signal(object)
    up_to_date = Signal()
    failed = Signal(str)

    def run(self):
        try:
            from .. import updater
            info = updater.check_for_update()
            if info is None:
                self.up_to_date.emit()
            else:
                self.found.emit(info)
        except Exception as e:
            self.failed.emit(str(e))


class UpdateDownloadWorker(QThread):
    """Скачивание файла обновления (Setup.exe или ZIP) в фоне."""
    done = Signal(object)
    failed = Signal(object)

    def __init__(self, info):
        super().__init__()
        self.info = info

    def run(self):
        try:
            from .. import updater
            self.done.emit(updater.download_update(self.info))
        except Exception as e:
            self.failed.emit(e)

"""Тесты проверки цели записи на USB (без реального diskpart)."""

from __future__ import annotations

import time
import unittest
from pathlib import Path
from typing import cast
from unittest import mock

import _bootstrap  # noqa: F401  (добавляет корень проекта в sys.path)

from hackiclab.builder import usb_writer as uw


class AssertTargetTests(unittest.TestCase):
    def test_rejects_system_disk(self):
        with mock.patch.object(uw, "_disk_info", return_value={"BusType": "USB", "IsSystem": True}):
            with self.assertRaises(RuntimeError):
                uw._assert_usb_target("F:", "3")

    def test_rejects_non_usb_bus(self):
        with mock.patch.object(uw, "_disk_info", return_value={"BusType": "NVMe", "IsSystem": False}):
            with self.assertRaises(RuntimeError):
                uw._assert_usb_target("F:", "3")

    def test_accepts_usb_disk(self):
        with mock.patch.object(uw, "_disk_info", return_value={"BusType": "USB", "IsSystem": False}), \
             mock.patch.object(uw, "_resolve_disk_number", return_value="3"):
            uw._assert_usb_target("F:", "3")

    def test_rejects_shifted_drive_letter(self):
        with mock.patch.object(uw, "_disk_info", return_value={"BusType": "USB", "IsSystem": False}), \
             mock.patch.object(uw, "_resolve_disk_number", return_value="5"):
            with self.assertRaises(RuntimeError):
                uw._assert_usb_target("F:", "3")

    def test_rejects_unreadable_disk(self):
        with mock.patch.object(uw, "_disk_info", return_value={}):
            with self.assertRaises(RuntimeError):
                uw._assert_usb_target("DISK3", "3")


class FormatUsbScriptTests(unittest.TestCase):
    def test_script_creates_gpt_and_efi_partition(self):
        scripts = []

        def fake_diskpart(text):
            scripts.append(text)
            return 0, ""

        def fake_powershell(script, timeout=15):
            if "Size / 1MB" in script:
                return "30528"
            if "Test-Path" in script:
                formatted = any("format fs=fat32" in s for s in scripts)
                return "true" if formatted else "false"
            return ""

        with mock.patch.object(uw, "is_admin", return_value=True), \
             mock.patch.object(uw, "_resolve_disk_number", return_value="3"), \
             mock.patch.object(uw, "_assert_usb_target") as guard, \
             mock.patch.object(uw, "_find_free_drive_letter", return_value="H:"), \
             mock.patch.object(uw, "_powershell", side_effect=fake_powershell), \
             mock.patch.object(uw, "_run_diskpart", side_effect=fake_diskpart), \
             mock.patch.object(time, "sleep", lambda *_: None):
            result = uw.format_usb("F:")

        self.assertEqual(result, "H:")
        guard.assert_called_once()
        create = next(s for s in scripts if "clean" in s)
        self.assertIn("convert gpt", create)
        self.assertIn("create partition efi", create)
        self.assertIn("select disk 3", create)
        self.assertTrue(any("format fs=fat32" in s for s in scripts))


    def test_removable_stick_uses_gpt_primary(self):
        """На съёмной флешке Windows не создаёт ESP — GPT с обычным разделом."""

        scripts = []

        def fake_diskpart(text):
            scripts.append(text)
            return 0, ""

        def fake_powershell(script, timeout=15):
            if "Size / 1MB" in script:
                return "29000"
            if "Test-Path" in script:
                return "true" if any("format fs=fat32" in s for s in scripts) else "false"
            return ""

        with mock.patch.object(uw, "is_admin", return_value=True), \
             mock.patch.object(uw, "_resolve_disk_number", return_value="3"), \
             mock.patch.object(uw, "_assert_usb_target"), \
             mock.patch.object(uw, "_is_removable", return_value=True), \
             mock.patch.object(uw, "_find_free_drive_letter", return_value="H:"), \
             mock.patch.object(uw, "_powershell", side_effect=fake_powershell), \
             mock.patch.object(uw, "_run_diskpart", side_effect=fake_diskpart), \
             mock.patch.object(time, "sleep", lambda *_: None):
            uw.format_usb("F:")

        create = next(s for s in scripts if "clean" in s)
        self.assertIn("convert gpt", create)
        self.assertNotIn("create partition efi", create)
        # ESP на removable-носителе diskpart не создаёт, а UEFI грузит
        # \EFI\BOOT с любого FAT-раздела — поэтому обычный primary без active.
        self.assertIn("create partition primary", create)
        self.assertNotIn("active", create)

    def test_fixed_disk_keeps_gpt_efi(self):
        scripts = []

        def fake_diskpart(text):
            scripts.append(text)
            return 0, ""

        def fake_powershell(script, timeout=15):
            if "Size / 1MB" in script:
                return "29000"
            if "Test-Path" in script:
                return "true" if any("format fs=fat32" in s for s in scripts) else "false"
            return ""

        with mock.patch.object(uw, "is_admin", return_value=True), \
             mock.patch.object(uw, "_resolve_disk_number", return_value="3"), \
             mock.patch.object(uw, "_assert_usb_target"), \
             mock.patch.object(uw, "_is_removable", return_value=False), \
             mock.patch.object(uw, "_find_free_drive_letter", return_value="H:"), \
             mock.patch.object(uw, "_powershell", side_effect=fake_powershell), \
             mock.patch.object(uw, "_run_diskpart", side_effect=fake_diskpart), \
             mock.patch.object(time, "sleep", lambda *_: None):
            uw.format_usb("F:")

        create = next(s for s in scripts if "clean" in s)
        self.assertIn("convert gpt", create)
        self.assertIn("create partition efi", create)

    def test_diskpart_failure_reports_reason(self):
        detail = ("Microsoft DiskPart version 10.0\n"
                  "Ошибка: эта операция не поддерживается на съёмных носителях.")
        self.assertIn("не поддерживается", uw._diskpart_reason(detail))


class ConfirmPhraseTests(unittest.TestCase):
    def test_phrase_uses_letter_or_disk_number(self):
        try:
            from hackiclab.ui.main_window import MainWindow
        except Exception as exc:  # PySide6 отсутствует — тест не применим
            self.skipTest(f"PySide6 недоступен: {exc}")
        self.assertEqual(MainWindow._confirm_phrase(cast(MainWindow, None), "f:"), "WRITE F:")
        self.assertEqual(MainWindow._confirm_phrase(cast(MainWindow, None), "DISK12"), "WRITE DISK 12")
        self.assertEqual(MainWindow._confirm_phrase(cast(MainWindow, None), "RAWDISK7"), "WRITE DISK 7")
        self.assertEqual(MainWindow._confirm_phrase(cast(MainWindow, None), "F:", "9"), "WRITE F:")


class BackupTests(unittest.TestCase):
    def test_list_backups_sorted_by_time(self):
        import os
        import tempfile
        import time
        from pathlib import Path

        from hackiclab.builder.usb_writer import list_backups

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / "EFI-old"
            new = root / "EFI-new"
            old.mkdir()
            new.mkdir()
            os.utime(old, (time.time() - 100, time.time() - 100))
            names = [p.name for p in list_backups(root)]
        self.assertEqual(names, ["EFI-new", "EFI-old"])

    def test_restore_requires_existing_backup(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.usb_writer import restore_backup

        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                restore_backup(Path(tmp) / "missing", "Z")

    def test_export_and_clear_backups(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.usb_writer import (
            clear_backups,
            export_backups,
            list_backups,
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "backups"
            for name in ("EFI-old", "EFI-new"):
                efi = root / name / "OC"
                efi.mkdir(parents=True)
                (efi / "config.plist").write_text(name, encoding="utf-8")
            dest = Path(tmp) / "export"
            dest.mkdir()

            out = export_backups(dest, backup_root=root)
            self.assertEqual(
                (out / "EFI-old" / "OC" / "config.plist").read_text(encoding="utf-8"),
                "EFI-old")
            self.assertEqual(clear_backups(backup_root=root), 2)
            self.assertEqual(list_backups(root), [])
            self.assertTrue(out.is_dir())

    def test_export_rejects_empty_and_inside_source(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.usb_writer import export_backups

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "backups"
            root.mkdir()
            with self.assertRaises(RuntimeError):
                export_backups(Path(tmp), backup_root=root)
            (root / "EFI-1").mkdir()
            with self.assertRaises(RuntimeError):
                export_backups(root, backup_root=root)


class RecoveryBestEffortTests(unittest.TestCase):
    def test_recovery_failure_keeps_write_successful(self):
        log: list[str] = []
        with mock.patch.object(uw, "format_usb", return_value="Q:"), \
             mock.patch.object(uw, "copy_efi", return_value=None), \
             mock.patch.object(uw, "inject_usb_map", return_value=None), \
             mock.patch.object(uw, "install_recovery_layer",
                               side_effect=RuntimeError("нет сети")):
            res = uw.write_efi_to_usb(Path("efi"), "3", recovery_macos="macOS Sonoma",
                                      log=log.append)
        self.assertTrue(res.ok)
        self.assertEqual(res.target_letter.split(" | ")[0], "Q:")
        self.assertIn("recovery не установлен", res.target_letter)
        self.assertIn("нет сети", res.target_letter)

class RecoveryLogThrottleTests(unittest.TestCase):
    def test_progress_lines_are_throttled(self):
        import tempfile

        from hackiclab.builder import recovery as rec

        log: list[str] = []

        def fake_download(version, dest, progress_cb=None):
            for i in range(1, 101):
                progress_cb(f"{i}.0/916.0 MB |  | {i:.1f}% downloaded")
            (Path(dest) / "BaseSystem.dmg").write_bytes(b"x")
            return True, "ok"

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(rec, "download_recovery", side_effect=fake_download):
                uw.install_recovery_to(Path(tmp), "macOS Sonoma", log=log.append)

        progress = [m for m in log if "% downloaded" in m]
        self.assertLessEqual(len(progress), 12)
        self.assertIn("100.0% downloaded", progress[-1])


if __name__ == "__main__":
    unittest.main()

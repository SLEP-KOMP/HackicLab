"""Тесты упаковки релиза: имена файлов и ZIP с папкой onedir."""

from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


def load_build_release():
    spec = importlib.util.spec_from_file_location(
        "build_release", ROOT / "tools" / "build_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


release = load_build_release()


class ReleaseNamingTests(unittest.TestCase):
    def test_all_variants_share_versioned_name(self):
        self.assertTrue(release.ZIP_PATH.name.endswith("_windows_x64.zip"))
        self.assertTrue(release.INSTALLER_PATH.name.endswith("_windows_x64_setup.exe"))
        version = release.__version__
        self.assertIn(version, release.ZIP_PATH.name)
        self.assertIn(version, release.INSTALLER_PATH.name)
        self.assertEqual(release.DIR_PATH.name, release.ZIP_PATH.name[:-4])
        self.assertFalse(hasattr(release, "EXE_PATH"))

    def test_installer_script_has_shortcuts_and_uninstall_entry(self):
        text = release.ISS.read_text(encoding="utf-8")
        for marker in (
            "[Setup]", "AppName=HackicLab", "DefaultDirName={autopf}\\HackicLab",
            "UninstallDisplayName=HackicLab", "OutputBaseFilename=HackicLab_{#MyAppVersion}_windows_x64_setup",
            "Name: \"desktopicon\"", "{autoprograms}\\HackicLab", "{autodesktop}\\HackicLab",
            "SourceDir", "[Files]", "[Run]", "ShowLanguageDialog=yes",
            "[Registry]", "InstallDir", "uninsdeletekey",
            "[UninstallDelete]", "{%USERPROFILE}\\.hackiclab", "{localappdata}\\HackicLab",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, text)

    def test_find_iscc_honours_env_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "ISCC.exe"
            fake.write_bytes(b"")
            with mock.patch.dict(os.environ, {"INNO_SETUP_ISCC": str(fake)}):
                self.assertEqual(release.find_iscc(), fake)

    def test_zip_contains_onedir_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = base / "HackicLab_test_windows_x64"
            (folder / "_internal").mkdir(parents=True)
            (folder / "HackicLab_test_windows_x64.exe").write_bytes(b"EXE")
            (folder / "_internal" / "data.bin").write_bytes(b"DATA")
            archive = base / "HackicLab_test_windows_x64.zip"
            release.zip_directory(folder, archive)
            with zipfile.ZipFile(archive) as bundle:
                names = sorted(bundle.namelist())
            self.assertEqual(names, [
                "HackicLab_test_windows_x64/HackicLab_test_windows_x64.exe",
                "HackicLab_test_windows_x64/_internal/data.bin",
            ])

    def test_zip_replaces_existing_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            folder = base / "app"
            folder.mkdir()
            (folder / "a.exe").write_bytes(b"NEW")
            archive = base / "app.zip"
            archive.write_bytes(b"OLD ARCHIVE")
            release.zip_directory(folder, archive)
            with zipfile.ZipFile(archive) as bundle:
                self.assertEqual(bundle.read("app/a.exe"), b"NEW")


if __name__ == "__main__":
    unittest.main()

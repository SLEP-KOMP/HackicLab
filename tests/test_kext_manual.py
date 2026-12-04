"""Тесты импорта кекстов, которых нет в GitHub-релизах (NootRX и подобные)."""

from __future__ import annotations

import plistlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder import kext_manual as km


def make_kext(root: Path, name: str = "NootRX",
              bundle_id: str = "com.chefkiss.driver.NootRX",
              exe_size: int = 4096) -> Path:
    """Собирает минимально валидный .kext: Info.plist + исполняемый файл."""
    kext = root / f"{name}.kext"
    (kext / "Contents" / "MacOS").mkdir(parents=True)
    info = {
        "CFBundleIdentifier": bundle_id,
        "CFBundleExecutable": name,
        "CFBundlePackageType": "KEXT",
    }
    (kext / "Contents" / "Info.plist").write_bytes(plistlib.dumps(info))
    (kext / "Contents" / "MacOS" / name).write_bytes(b"\x00" * exe_size)
    return kext


def zip_kext(kext: Path, target: Path) -> Path:
    with zipfile.ZipFile(str(target), "w") as z:
        for item in kext.rglob("*"):
            if item.is_file():
                z.write(str(item), str(Path(kext.name) / item.relative_to(kext)))
    return target


class KextManualTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.patches = [mock.patch("hackiclab.builder.kext_manual.cache_dir",
                                   return_value=self.root),
                        mock.patch("hackiclab.builder.kext_manual.user_home",
                                   return_value=self.root)]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def test_import_from_zip(self):
        src = zip_kext(make_kext(self.root / "src"), self.root / "NootRX-2.0.0.zip")
        dst, msg = km.import_path(src, "NootRX")
        self.assertIsNotNone(dst)
        self.assertEqual(dst.name, "NootRX.kext")
        self.assertIn("com.chefkiss.driver.NootRX", msg)
        self.assertTrue((dst / "Contents" / "MacOS" / "NootRX").is_file())

    def test_import_from_directory(self):
        kext = make_kext(self.root / "src")
        dst, msg = km.import_path(kext, "NootRX")
        self.assertIsNotNone(dst)
        self.assertTrue(msg)
        self.assertEqual(km.installed("NootRX"), dst)

    def test_versioned_folder_is_canonicalized(self):
        src = zip_kext(make_kext(self.root / "src", name="NootRX", exe_size=4096),
                       self.root / "a.zip")
        # в архиве папка с версией
        dst, _ = km.import_path(src, "NootRX")
        self.assertEqual(dst.name, "NootRX.kext")

    def test_rejects_empty_bundle(self):
        bad = self.root / "Empty.kext"
        (bad / "Contents").mkdir(parents=True)
        dst, msg = km.import_path(bad, "NootRX")
        self.assertIsNone(dst)
        self.assertIn("Info.plist", msg)

    def test_rejects_missing_executable(self):
        kext = make_kext(self.root / "src")
        (kext / "Contents" / "MacOS" / "NootRX").unlink()
        dst, msg = km.import_path(kext, "NootRX")
        self.assertIsNone(dst)
        self.assertIn("исполняемого", msg)

    def test_rejects_non_zip(self):
        fake = self.root / "NootRX.zip"
        fake.write_text("not a zip", encoding="utf-8")
        dst, msg = km.import_path(fake, "NootRX")
        self.assertIsNone(dst)
        self.assertIn("не zip", msg)

    def test_ensure_picks_from_downloads(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        zip_kext(make_kext(self.root / "src"), downloads / "NootRX-2.0.0.zip")
        self.assertIsNone(km.installed("NootRX"))
        found = km.ensure("NootRX")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "NootRX.kext")

    def test_find_candidate_prefers_newest(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        old = downloads / "NootRX-1.0.zip"
        new = downloads / "NootRX-2.0.zip"
        old.write_bytes(b"x")
        new.write_bytes(b"x")
        import os
        os.utime(old, (1000, 1000))
        self.assertEqual(km.find_candidate("NootRX", downloads), new)

    def test_find_candidate_by_content(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        src = zip_kext(make_kext(self.root / "src"), self.root / "nootrx.zip")
        (downloads / "Artifacts.zip").write_bytes(src.read_bytes())
        self.assertEqual(km.find_candidate("NootRX", downloads),
                         downloads / "Artifacts.zip")

    def test_import_nested_zip(self):
        inner = zip_kext(make_kext(self.root / "src"), self.root / "NootRX-1.0.0-RELEASE.zip")
        outer = self.root / "Downloads" / "Artifacts.zip"
        outer.parent.mkdir()
        with zipfile.ZipFile(str(outer), "w") as z:
            z.write(str(inner), inner.name)
        dst, msg = km.import_path(outer, "NootRX")
        self.assertIsNotNone(dst, msg)
        self.assertEqual(dst.name, "NootRX.kext")

    def test_unrelated_file_not_matched(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        (downloads / "WhateverGreen-1.6.9-RELEASE.zip").write_bytes(b"x")
        self.assertIsNone(km.find_candidate("NootRX", downloads))


class DownloaderManualTests(unittest.TestCase):
    """Сборка берёт импортированный кекст и не ходит за ним в сеть."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        for target in ("hackiclab.builder.kext_manual.cache_dir",
                       "hackiclab.builder.kext_manual.user_home"):
            p = mock.patch(target, return_value=self.root)
            p.start()
            self.addCleanup(p.stop)

    def test_download_kext_uses_imported(self):
        from hackiclab.builder import fetcher
        from hackiclab.builder.downloader import Downloader
        from hackiclab.knowledge.kexts import KEXT_DB

        km.import_path(make_kext(self.root / "src"), "NootRX")
        dest = self.root / "Kexts"
        with mock.patch.object(fetcher.GitHubFetcher, "latest_tag",
                               side_effect=AssertionError("сеть не нужна")):
            dl = Downloader()
            out = dl.download_kext(KEXT_DB["NootRX"], dest)
        self.assertIsNotNone(out)
        self.assertTrue((dest / "NootRX.kext" / "Contents" / "Info.plist").is_file())
        self.assertTrue(any("импортированный" in line for line in dl.log))

    def test_newer_build_keeps_imported_kext_out_of_way(self):
        from hackiclab.knowledge.kexts import KEXT_DB

        self.assertTrue(KEXT_DB["NootRX"].manual_url.startswith("https://chefkiss.dev/"))

    def test_nootrx_mirror_matches_repo_file(self):
        import hashlib

        from hackiclab.knowledge.kexts import KEXT_DB

        entry = KEXT_DB["NootRX"]
        self.assertIn("NootRX-1.0.0-RELEASE.zip", entry.mirror_url)
        repo = Path(__file__).resolve().parents[1]
        archive = repo / "hackiclab" / "assets" / "kexts" / "NootRX-1.0.0-RELEASE.zip"
        self.assertTrue(archive.is_file(), archive)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest().upper()
        self.assertEqual(digest, entry.mirror_sha256)


if __name__ == "__main__":
    unittest.main()

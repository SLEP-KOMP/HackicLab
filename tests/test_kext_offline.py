"""Встроенный офлайн-набор кекстов: manifest, SHA-256, приоритет в сборке."""

from __future__ import annotations

import hashlib
import json
import plistlib
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder import kext_offline as ko


def make_kext(root: Path, name: str, bundle_id: str = "com.example.test") -> Path:
    kext = root / f"{name}.kext"
    (kext / "Contents" / "MacOS").mkdir(parents=True)
    info = {
        "CFBundleIdentifier": bundle_id,
        "CFBundleExecutable": name,
        "CFBundlePackageType": "KEXT",
    }
    (kext / "Contents" / "Info.plist").write_bytes(plistlib.dumps(info))
    (kext / "Contents" / "MacOS" / name).write_bytes(b"\x00" * 4096)
    return kext


def zip_kext(kext: Path, target: Path, arc_root: str = "") -> Path:
    prefix = Path(arc_root) if arc_root else Path("")
    with zipfile.ZipFile(str(target), "w") as z:
        for item in kext.rglob("*"):
            if item.is_file():
                z.write(str(item), str(prefix / kext.name / item.relative_to(kext)))
    return target


def make_pack(root: Path, name: str, kexts: list[str]) -> Path:
    """Собирает тестовый офлайн-набор: zip + manifest с SHA-256."""
    root.mkdir(parents=True, exist_ok=True)
    archive = root / f"{name}-0.1.zip"
    with zipfile.ZipFile(str(archive), "w") as z:
        for kext_name in kexts:
            kext = make_kext(root / "src", kext_name)
            for item in kext.rglob("*"):
                if item.is_file():
                    arc = Path(f"{name}-0.1") / kext.name / item.relative_to(kext)
                    z.write(str(item), str(arc))
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    manifest = {
        name: {
            "file": archive.name,
            "sha256": digest,
            "version": "0.1",
            "source": "https://example.invalid/release",
            "license": "MIT",
            "notices": [],
        }
    }
    (root / ko.MANIFEST_NAME).write_text(json.dumps(manifest), encoding="utf-8")
    return root


class BundledPackTests(unittest.TestCase):
    """Настоящий набор в hackiclab/assets/kexts/offline."""

    def test_manifest_files_exist_and_hashes_match(self):
        manifest = ko.load_manifest()
        self.assertTrue(manifest, "manifest.json пуст или не читается")
        root = ko.pack_root()
        for name, entry in manifest.items():
            with self.subTest(name=name):
                archive = root / entry["file"]
                self.assertTrue(archive.is_file(), f"нет архива {archive}")
                self.assertEqual(ko.sha256_file(archive), entry["sha256"])
                self.assertTrue(entry.get("source"))
                self.assertTrue(entry.get("license"))
                self.assertTrue(entry.get("version"))
                self.assertTrue(entry.get("license_id"))
                self.assertTrue(entry.get("release_tag"))
                self.assertIn(entry.get("redistribution_policy"),
                              ("allowed_with_notices", "source_required"))
                self.assertTrue(entry.get("license_files"))
                for notice in entry.get("notices", []):
                    self.assertTrue((root / notice).is_file(), f"нет {notice}")
                for lic_file in entry.get("license_files", []):
                    self.assertTrue((root / lic_file).is_file(),
                                    f"нет {lic_file}")
                if entry.get("source_archive"):
                    src = root / entry["source_archive"]
                    self.assertTrue(src.is_file(), f"нет {src}")
                    self.assertEqual(ko.sha256_file(src),
                                     entry.get("source_archive_sha256"))

    def test_bundled_entries_are_known_kexts(self):
        from hackiclab.knowledge.kexts import KEXT_DB

        for name in ko.load_manifest():
            with self.subTest(name=name):
                self.assertIn(name, KEXT_DB)

    def test_nootrx_and_rtl8100_are_not_bundled(self):
        names = ko.available_names()
        self.assertNotIn("NootRX", names)
        self.assertNotIn("RealtekRTL8100", names)

    def test_usbtoolbox_and_itlwm_are_not_bundled(self):
        names = ko.available_names()
        for name in ("USBToolBox", "itlwm", "AirportItlwm"):
            self.assertNotIn(name, names)

    def test_bundled_p2_kexts_extract(self):
        names = ko.available_names()
        cases = (("IntelMausiEthernet", "IntelMausi.kext"),
                 ("VoodooI2C", "VoodooI2C.kext"),
                 ("VoodooPS2Controller", "VoodooPS2Controller.kext"))
        for name in cases:
            self.assertIn(name[0], names)
        for name, bundle in cases:
            with self.subTest(name=name):
                with tempfile.TemporaryDirectory() as tmp:
                    dest = Path(tmp) / "Kexts"
                    out = ko.extract_kext(name, dest)
                    self.assertIsNotNone(out)
                    self.assertTrue(
                        (dest / bundle / "Contents" / "Info.plist").is_file())

    def test_bundled_radeonized_extracts_framebuffer_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Kexts"
            out = ko.extract_kext("Radeonized", dest)
            self.assertIsNotNone(out)
            self.assertTrue((dest / "RembrandtGPU.kext" / "Contents" / "Info.plist").is_file())
            self.assertTrue((dest / "RembrandtGPU.kext" / "Contents" / "Resources").is_dir())

    def test_bundled_nullarc_extracts_phxbringup(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Kexts"
            out = ko.extract_kext("NullArc", dest)
            self.assertIsNotNone(out)
            info = plistlib.loads(
                (dest / "PhxBringup.kext" / "Contents" / "Info.plist").read_bytes())
            self.assertEqual(info.get("CFBundleIdentifier"), "org.drip.PhxBringup")

    def test_bundled_whateverxe_extracts_kext_without_dsym(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Kexts"
            out = ko.extract_kext("WhateverXe", dest)
            self.assertIsNotNone(out)
            self.assertTrue((dest / "WhateverXe.kext" / "Contents" / "Info.plist").is_file())
            self.assertFalse((dest / "WhateverXe.kext.dSYM").exists())
            self.assertIn("WhateverXe", ko.available_names())


class ExtractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_extract_copies_kext(self):
        pack = make_pack(self.root / "pack", "Radeonized", ["RembrandtGPU"])
        dest = self.root / "Kexts"
        out = ko.extract_kext("Radeonized", dest, root=pack)
        self.assertIsNotNone(out)
        self.assertTrue((dest / "RembrandtGPU.kext" / "Contents" / "Info.plist").is_file())

    def test_tampered_archive_is_rejected(self):
        pack = make_pack(self.root / "pack", "Radeonized", ["RembrandtGPU"])
        archive = pack / "Radeonized-0.1.zip"
        archive.write_bytes(archive.read_bytes() + b"tamper")
        dest = self.root / "Kexts"
        lines: list[str] = []
        out = ko.extract_kext("Radeonized", dest, root=pack, log=lines.append)
        self.assertIsNone(out)
        self.assertFalse((dest / "RembrandtGPU.kext").exists())
        self.assertTrue(any("SHA-256" in line for line in lines))

    def test_unknown_kext_returns_none(self):
        pack = make_pack(self.root / "pack", "Radeonized", ["RembrandtGPU"])
        self.assertIsNone(ko.extract_kext("NootRX", self.root / "Kexts", root=pack))

    def test_missing_manifest_gives_empty_pack(self):
        empty = self.root / "empty"
        empty.mkdir()
        self.assertEqual(ko.load_manifest(empty), {})
        self.assertEqual(ko.available_names(empty), set())

    def test_manifest_path_traversal_is_ignored(self):
        pack = make_pack(self.root / "pack", "Radeonized", ["RembrandtGPU"])
        manifest = json.loads((pack / ko.MANIFEST_NAME).read_text(encoding="utf-8"))
        manifest["Radeonized"]["file"] = "../outside.zip"
        (pack / ko.MANIFEST_NAME).write_text(json.dumps(manifest), encoding="utf-8")
        self.assertIsNone(ko.archive_for("Radeonized", pack))


class DownloaderOfflinePriorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_download_kext_uses_bundled_without_network(self):
        from hackiclab.builder import downloader as dl_mod
        from hackiclab.builder import fetcher
        from hackiclab.knowledge.kexts import KEXT_DB

        pack = make_pack(self.root / "pack", "Radeonized", ["RembrandtGPU"])
        dest = self.root / "Kexts"
        with mock.patch.object(dl_mod, "manual_installed", return_value=None), \
                mock.patch.object(dl_mod, "manual_ensure", return_value=None), \
                mock.patch.object(ko, "pack_root", return_value=pack), \
                mock.patch.object(fetcher.GitHubFetcher, "latest_tag",
                                  side_effect=AssertionError("сеть не нужна")):
            dl = dl_mod.Downloader()
            out = dl.download_kext(KEXT_DB["Radeonized"], dest)
        self.assertIsNotNone(out)
        self.assertTrue((dest / "RembrandtGPU.kext" / "Contents" / "Info.plist").is_file())
        self.assertTrue(any("встроенного набора" in line for line in dl.log))

    def test_imported_kext_wins_over_bundled(self):
        from hackiclab.builder import kext_manual as km
        from hackiclab.builder.downloader import Downloader
        from hackiclab.knowledge.kexts import KEXT_DB

        for target in ("hackiclab.builder.kext_manual.cache_dir",
                       "hackiclab.builder.kext_manual.user_home"):
            p = mock.patch(target, return_value=self.root)
            p.start()
            self.addCleanup(p.stop)
        kext = make_kext(self.root / "src", "RembrandtGPU", "com.example.custom")
        km.import_path(kext, "Radeonized")
        dest = self.root / "Kexts"
        dl = Downloader()
        out = dl.download_kext(KEXT_DB["Radeonized"], dest)
        self.assertIsNotNone(out)
        self.assertTrue((dest / "Radeonized.kext" / "Contents" / "Info.plist").is_file())
        self.assertTrue(any("импортированный" in line for line in dl.log))
        self.assertFalse(any("встроенного набора" in line for line in dl.log))


if __name__ == "__main__":
    unittest.main()

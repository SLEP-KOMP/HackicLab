"""Тесты каталога полных установщиков macOS и ISO-записи."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder import installers, usb_writer


def _item(version: str, product: str, size: int = 1000) -> installers.FullInstaller:
    return installers.FullInstaller(
        product=product,
        title="macOS Test",
        version=version,
        build="TEST",
        post_date="2026-01-01",
        pkg_url=f"https://example.invalid/{product}.pkg",
        pkg_size=size,
    )


class InstallerCatalogTests(unittest.TestCase):
    def test_major_from_display_name(self):
        self.assertEqual(installers.major_from_name("macOS Tahoe (26)"), 26)
        self.assertEqual(installers.major_from_name("macOS Sequoia (15)"), 15)
        self.assertEqual(installers.major_from_name("macOS Catalina (10.15)"), 10)
        self.assertIsNone(installers.major_from_name("unknown"))

    def test_latest_by_major_keeps_first_item(self):
        new = _item("15.8.3", "new")
        old = _item("15.7.1", "old")
        with mock.patch.object(installers, "list_full_installers",
                               return_value=[new, old]):
            self.assertEqual(installers.latest_by_major()[15], new)

    def test_package_path_is_stable_and_safe(self):
        item = _item("15.8.3", "142-1/../bad")
        path = installers.package_path(item)
        self.assertEqual(path.name, "InstallAssistant-15.8.3-142-1_.._bad.pkg")
        self.assertEqual(path.parent, installers.installers_dir())


class IsoWriterTests(unittest.TestCase):
    def test_rejects_small_image_before_touching_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            iso = Path(tmp) / "bad.iso"
            iso.write_bytes(b"not an image")
            with self.assertRaises(RuntimeError):
                usb_writer.write_iso_to_usb(iso, "DISK 99")

    def test_missing_image_rejected(self):
        with self.assertRaises(RuntimeError):
            usb_writer.write_iso_to_usb(Path("no-such-file.iso"), "DISK 99")

    def test_writer_result_type(self):
        result = usb_writer.USBWriteResult(ok=True, target_letter="DISK 3")
        self.assertTrue(result.ok)
        self.assertEqual(result.target_letter, "DISK 3")


if __name__ == "__main__":
    unittest.main()

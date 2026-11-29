"""Тесты второго источника карты USB: usbdump.exe из USBToolBox."""

from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab.builder import usb_map


class UsbdumpExtractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_extracts_usbdump_from_zip(self):
        zip_path = self.root / "Windows.zip"
        with zipfile.ZipFile(str(zip_path), "w") as z:
            z.writestr("dist/Windows.exe", b"MZ")
            z.writestr("dist/Resources/usbdump.exe", b"MZ" + b"\x00" * 5000)
        exe = usb_map.extract_usbdump(zip_path, self.root / "tools")
        self.assertIsNotNone(exe)
        self.assertEqual(exe.name, "usbdump.exe")
        self.assertGreater(exe.stat().st_size, 5000)

    def test_zip_without_usbdump_returns_none(self):
        zip_path = self.root / "old.zip"
        with zipfile.ZipFile(str(zip_path), "w") as z:
            z.writestr("dist/Windows.exe", b"MZ")
        self.assertIsNone(usb_map.extract_usbdump(zip_path, self.root / "tools"))

    def test_broken_zip_returns_none(self):
        zip_path = self.root / "broken.zip"
        zip_path.write_text("nope", encoding="utf-8")
        self.assertIsNone(usb_map.extract_usbdump(zip_path, self.root / "tools"))


class UsbdumpDownloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_offline_returns_none(self):
        with mock.patch("hackiclab.builder.fetcher.download_bytes",
                        side_effect=OSError("нет сети")):
            self.assertIsNone(usb_map.download_usbtoolbox_zip(self.root))

    def test_picks_windows_asset_and_caches(self):
        releases = [{"assets": [{"name": "macOS.zip", "size": 10,
                                 "browser_download_url": "http://x/mac.zip"},
                                {"name": "Windows.zip", "size": 5,
                                 "browser_download_url": "http://x/win.zip"}]}]
        calls = []

        def fake_download(url, **kwargs):
            calls.append(url)
            if "api.github.com" in url:
                return json.dumps(releases).encode()
            return b"PK\x03\x04payload"

        with mock.patch("hackiclab.builder.fetcher.download_bytes",
                        side_effect=fake_download):
            out = usb_map.download_usbtoolbox_zip(self.root / "usbmap")
            self.assertIsNotNone(out)
            self.assertEqual(out.name, "Windows.zip")
            # второй раз тот же файл берётся из кэша без повторной загрузки
            calls.clear()
            again = usb_map.download_usbtoolbox_zip(self.root / "usbmap")
        self.assertEqual(again, out)
        self.assertFalse([c for c in calls if "win.zip" in c])

    def test_no_windows_asset_returns_none(self):
        releases = [{"assets": [{"name": "macOS.zip", "size": 10,
                                 "browser_download_url": "http://x/mac.zip"}]}]
        with mock.patch("hackiclab.builder.fetcher.download_bytes",
                        return_value=json.dumps(releases).encode()):
            self.assertIsNone(usb_map.download_usbtoolbox_zip(self.root))


if __name__ == "__main__":
    unittest.main()

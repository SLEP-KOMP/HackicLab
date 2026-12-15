"""Выбор файла релиза кекста: только стабильные сборки, версия по числам."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.downloader import Downloader, pick_release_asset


class PickReleaseAssetTests(unittest.TestCase):
    def test_release_preferred_over_debug(self):
        self.assertEqual(
            pick_release_asset(["Lilu-1.7.2-DEBUG.zip", "Lilu-1.7.2-RELEASE.zip"]),
            "Lilu-1.7.2-RELEASE.zip")

    def test_dsym_and_dmg_are_skipped(self):
        # YogaSMC присылает dSYM-архив и dmg рядом с кекстом: сборка длиннее,
        # но кекста в ней нет.
        self.assertEqual(
            pick_release_asset([
                "YogaSMC-App-Debug.dmg", "YogaSMC-App-Release.dmg",
                "YogaSMC-Debug.zip", "YogaSMC-Release-dSYM.zip",
                "YogaSMC-Release.zip",
            ]),
            "YogaSMC-Release.zip")

    def test_research_build_is_not_stable(self):
        self.assertEqual(
            pick_release_asset([
                "NootedRed-0.8.10-DEBUG.zip", "NootedRed-0.8.10-RELEASE.zip",
                "NootedRed-0.8.10-RESEARCH_RELEASE.zip",
            ]),
            "NootedRed-0.8.10-RELEASE.zip")

    def test_newer_number_wins(self):
        self.assertEqual(
            pick_release_asset(["FakeSMC.kext-356.zip", "FakeSMC.kext-v354b.zip"]),
            "FakeSMC.kext-356.zip")

    def test_uppercase_release_is_a_release(self):
        self.assertEqual(pick_release_asset(["1.2.6.RELEASE.zip"]),
                         "1.2.6.RELEASE.zip")

    def test_empty_list_gives_empty_name(self):
        self.assertEqual(pick_release_asset([]), "")


class ExtractAssetsTests(unittest.TestCase):
    def test_pattern_is_case_insensitive(self):
        # У ATH9KFixup ассет называется 1.2.6.RELEASE.zip, шаблон — «release».
        html = ('<a href="/o/r/releases/download/1.2.6/1.2.6.RELEASE.zip">x</a>'
                '<a href="/o/r/releases/download/1.2.6/ATH9KInjector.zip">y</a>')
        names = Downloader()._extract_assets(html, "release")
        self.assertEqual(names, ["1.2.6.RELEASE.zip"])


class KextBundleTests(unittest.TestCase):
    """Кекст без исполняемого файла нельзя писать в config.plist."""

    def test_bundle_with_binary_is_ok(self):
        import plistlib
        import tempfile
        from pathlib import Path

        from hackiclab.builder.builder import kext_bundle_ok

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "SMCSuperIO.kext"
            (root / "Contents" / "MacOS").mkdir(parents=True)
            (root / "Contents" / "Info.plist").write_bytes(plistlib.dumps(
                {"CFBundleExecutable": "SMCSuperIO"}))
            (root / "Contents" / "MacOS" / "SMCSuperIO").write_bytes(b"x")
            self.assertTrue(kext_bundle_ok(root))

    def test_bundle_without_binary_is_broken(self):
        import plistlib
        import tempfile
        from pathlib import Path

        from hackiclab.builder.builder import kext_bundle_ok

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "SMCSuperIO.kext"
            (root / "Contents").mkdir(parents=True)
            (root / "Contents" / "Info.plist").write_bytes(plistlib.dumps(
                {"CFBundleExecutable": "SMCSuperIO"}))
            self.assertFalse(kext_bundle_ok(root))

    def test_plistless_bundle_is_broken(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder.builder import kext_bundle_ok

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Empty.kext"
            root.mkdir()
            self.assertFalse(kext_bundle_ok(root))


if __name__ == "__main__":
    unittest.main()

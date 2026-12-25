"""Тесты проверки и установки обновлений: Setup.exe и портативный ZIP."""

from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab import updater


def asset_dict(version: str, kind: str, size: int = 1234, digest: str = "") -> dict:
    if kind == "setup":
        name = f"HackicLab_{version}_windows_x64_setup.exe"
    else:
        name = f"HackicLab_{version}_windows_x64.zip"
    return {
        "name": name,
        "browser_download_url": f"https://example.com/{version}/{name}",
        "size": size,
        "digest": digest,
    }


def release(version: str, asset: bool = True, size: int = 1234,
            digest: str = "", only: str = "") -> dict:
    assets: list[dict] = []
    if asset:
        if only == "setup":
            assets = [asset_dict(version, "setup", size, digest)]
        elif only == "zip":
            assets = [asset_dict(version, "zip", size, digest)]
        else:
            assets = [
                asset_dict(version, "setup", size, digest),
                asset_dict(version, "zip", size, digest),
            ]
    return {
        "tag_name": f"v{version}",
        "html_url": f"https://github.com/slep-komp-labs/HackicLab/releases/tag/v{version}",
        "body": "Что нового",
        "assets": assets,
    }


class VersionTests(unittest.TestCase):
    def test_parse_version(self):
        self.assertEqual(updater.parse_version("v1.2.3"), (1, 2, 3))
        self.assertEqual(updater.parse_version("1.0.1-beta"), (1, 0, 1))
        self.assertEqual(updater.parse_version("2"), (2,))
        self.assertEqual(updater.parse_version(""), (0,))

    def test_is_newer(self):
        self.assertTrue(updater.is_newer("1.0.2", "1.0.1"))
        self.assertTrue(updater.is_newer("1.1.0", "1.0.9"))
        self.assertTrue(updater.is_newer("2.0", "1.9.9"))
        self.assertFalse(updater.is_newer("1.0.1", "1.0.1"))
        self.assertFalse(updater.is_newer("1.0.0", "1.0.1"))

    def test_is_newer_handles_short_tags(self):
        self.assertFalse(updater.is_newer("1.0", "1.0.0"))
        self.assertTrue(updater.is_newer("1.0.0.1", "1.0.0"))


class ParseReleaseTests(unittest.TestCase):
    def test_newer_release_has_setup_and_portable(self):
        info = updater.parse_release(release("9.9.9", digest="sha256:abc"))
        assert info is not None
        self.assertEqual(info.version, "9.9.9")
        self.assertTrue(info.has_asset)
        assert info.setup is not None and info.portable is not None
        self.assertIn("HackicLab_9.9.9_windows_x64_setup.exe", info.setup.url)
        self.assertIn("HackicLab_9.9.9_windows_x64.zip", info.portable.url)
        self.assertEqual(info.setup.size, 1234)
        self.assertEqual(info.setup.digest, "sha256:abc")
        self.assertEqual(info.portable.digest, "sha256:abc")

    def test_asset_for_mode(self):
        info = updater.parse_release(release("9.9.9"))
        assert info is not None
        assert info.setup is not None and info.portable is not None
        self.assertEqual(info.asset_for("installed"), info.setup)
        self.assertEqual(info.asset_for("portable"), info.portable)
        self.assertIsNone(info.asset_for("source"))

    def test_same_version_is_ignored(self):
        self.assertIsNone(updater.parse_release(release(updater.__version__)))

    def test_release_without_assets(self):
        info = updater.parse_release(release("9.9.9", asset=False))
        self.assertIsNotNone(info)
        assert info is not None
        self.assertFalse(info.has_asset)

    def test_release_without_tag(self):
        self.assertIsNone(updater.parse_release({"assets": []}))

    def test_only_setup_release(self):
        info = updater.parse_release(release("9.9.9", only="setup"))
        assert info is not None
        self.assertTrue(info.has_asset)
        self.assertIsNotNone(info.setup)
        self.assertIsNone(info.portable)

    def test_check_for_update_uses_github_json(self):
        payload = json.dumps(release("9.9.9")).encode("utf-8")
        self._temp_cache()
        with mock.patch.object(updater, "_http", return_value=(200, {"ETag": '"abc"'}, payload)) as http:
            info = updater.check_for_update(force=True)
        assert info is not None
        self.assertEqual(info.version, "9.9.9")
        called_url = http.call_args[0][0]
        self.assertIn("api.github.com", called_url)
        self.assertIn("slep-komp-labs/HackicLab", called_url)

    def _temp_cache(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.object(updater, "update_dir",
                                    return_value=Path(tmp.name) / "update")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_network_error_falls_back_and_explains(self):
        self._temp_cache()
        with mock.patch.object(updater, "_http", side_effect=updater.UpdateError("нет сети")), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value=""):
            with self.assertRaises(updater.UpdateError) as ctx:
                updater.check_for_update(force=True)
        self.assertIn("GitHub", str(ctx.exception))

    def test_rate_limit_falls_back_to_atom_feed(self):
        limited = updater._RateLimited("0")

        def fake_http(url, **kwargs):
            if "api.github.com" in url:
                raise limited
            if url.endswith(".sha256"):
                return 200, {}, b"a" * 64 + b"  file\n"
            if kwargs.get("method") == "HEAD":
                return 200, {"Content-Length": "42"}, b""
            return 200, {}, b"<feed/>"

        self._temp_cache()
        with mock.patch.object(updater, "_http", side_effect=fake_http), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value="v9.9.9"):
            info = updater.check_for_update(force=True)
        assert info is not None
        self.assertEqual(info.version, "9.9.9")
        assert info.setup is not None and info.portable is not None
        self.assertIn("HackicLab_9.9.9_windows_x64_setup.exe", info.setup.url)
        self.assertIn("HackicLab_9.9.9_windows_x64.zip", info.portable.url)
        self.assertEqual(info.setup.size, 42)
        self.assertEqual(info.setup.digest, "sha256:" + "a" * 64)

    def test_atom_tag_skips_feed_link(self):
        feed = (
            '<feed><link rel="alternate" href="https://github.com/SLEP-KOMP/'
            'HackicLab/releases"/><entry><id>tag:github.com,2008:Repository/'
            '1457460896/v1.4.0.4</id><link rel="alternate" href="https://github.com/'
            'slep-komp-labs/HackicLab/releases/tag/v1.4.0.4"/></entry>'
            '<entry><id>tag:github.com,2008:Repository/1457460896/v1.2.1.0</id>'
            '</entry></feed>'
        )
        with mock.patch.object(updater, "_http",
                               return_value=(200, {}, feed.encode("utf-8"))):
            self.assertEqual(updater._fetch_atom_tag(), "v1.4.0.4")

    def test_atom_tag_without_id_uses_entry_link(self):
        feed = ('<feed><entry><link rel="alternate" href="https://github.com/'
                'slep-komp-labs/HackicLab/releases/tag/v2.0.0"/></entry></feed>')
        with mock.patch.object(updater, "_http",
                               return_value=(200, {}, feed.encode("utf-8"))):
            self.assertEqual(updater._fetch_atom_tag(), "v2.0.0")

    def test_atom_tag_empty_feed(self):
        with mock.patch.object(updater, "_http",
                               return_value=(200, {}, b"<feed/>")):
            self.assertEqual(updater._fetch_atom_tag(), "")

    def test_rate_limit_without_fallbacks_is_friendly(self):
        self._temp_cache()
        with mock.patch.object(updater, "_http", side_effect=updater._RateLimited("0")), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value=""):
            with self.assertRaises(updater.UpdateError) as ctx:
                updater.check_for_update(force=True)
        text = str(ctx.exception)
        self.assertIn("ограничил", text)
        self.assertNotIn("403", text)

    def test_cached_release_used_when_network_fails(self):
        payload = json.dumps(release("9.9.8")).encode("utf-8")
        self._temp_cache()
        with mock.patch.object(updater, "_http", return_value=(200, {}, payload)):
            updater.check_for_update(force=True)
        with mock.patch.object(updater, "_http", side_effect=updater.UpdateError("нет сети")), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value=""):
            info = updater.check_for_update(force=True)
        assert info is not None
        self.assertEqual(info.version, "9.9.8")

    def test_cache_respected_without_network(self):
        payload = json.dumps(release("9.9.7")).encode("utf-8")
        self._temp_cache()
        with mock.patch.object(updater, "_http", return_value=(200, {}, payload)):
            updater.check_for_update(force=True)
        with mock.patch.object(updater, "_http",
                               side_effect=updater.UpdateError("нет сети")), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value=""):
            info = updater.check_for_update()
        assert info is not None
        self.assertEqual(info.version, "9.9.7")

    def test_not_modified_uses_cache(self):
        payload = json.dumps(release("9.9.6")).encode("utf-8")
        self._temp_cache()
        with mock.patch.object(updater, "_http", return_value=(200, {}, payload)):
            updater.check_for_update(force=True)
        with mock.patch.object(updater, "_http", return_value=(304, {}, b"")):
            info = updater.check_for_update(force=True)
        assert info is not None
        self.assertEqual(info.version, "9.9.6")

    def test_removed_release_in_cache_not_offered_when_network_ok(self):
        payload = json.dumps(release("1.0.5")).encode("utf-8")
        self._temp_cache()
        with mock.patch.object(updater, "_http", return_value=(200, {}, payload)):
            updater.check_for_update(force=True)
        with mock.patch.object(updater, "_http",
                               return_value=(200, {}, json.dumps(
                                   release("9.9.9")).encode("utf-8"))):
            info = updater.check_for_update()
        assert info is not None
        self.assertEqual(info.version, "9.9.9")

    def test_stale_cache_does_not_offer_same_version(self):
        tag = f"v{updater.__version__}"
        self._temp_cache()
        updater._write_cache({
            "tag": tag, "version": updater.__version__, "notes": "",
            "page_url": "https://example.com",
            "setup": {"url": "https://example.com/setup.exe", "size": 100,
                      "digest": ""},
            "portable": {"url": "https://example.com/app.zip", "size": 100,
                         "digest": ""},
            "ts": 9e12,
        })
        with mock.patch.object(updater, "_http", side_effect=updater._RateLimited("0")), \
                mock.patch.object(updater, "_fetch_atom_tag", return_value=tag):
            self.assertIsNone(updater.check_for_update())
            self.assertIsNone(updater.check_for_update(force=True))

    def test_sidecar_digest_is_parsed(self):
        body = b"58cf12c7b54662a1bee6d4b5cf67d34cf0483ab0bc28b58b94578248bf42d25a  file.exe\n"
        with mock.patch.object(updater, "_http", return_value=(200, {}, body)):
            digest = updater.remote_asset_digest(
                f"v{updater.__version__}", "HackicLab_1.0.0_windows_x64_setup.exe")
        self.assertEqual(
            digest,
            "sha256:58cf12c7b54662a1bee6d4b5cf67d34cf0483ab0bc28b58b94578248bf42d25a",
        )

    def test_sidecar_digest_missing_is_empty(self):
        with mock.patch.object(updater, "_http", side_effect=updater.UpdateError("404")):
            self.assertEqual(
                updater.remote_asset_digest("v1.0.2", "missing.zip"), "")


class ModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.app_dir = self.root / "HackicLab_1.7.0.0_windows_x64"
        self.app_dir.mkdir()
        self.exe = self.app_dir / "HackicLab_1.7.0.0_windows_x64.exe"

    def _frozen(self, executable: Path, meipass: Path):
        patchers = [
            mock.patch.object(updater.sys, "frozen", True, create=True),
            mock.patch.object(updater.sys, "executable", str(executable)),
            mock.patch.object(updater.sys, "_MEIPASS", str(meipass), create=True),
        ]
        for patcher in patchers:
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_onedir_is_detected_by_internal_folder(self):
        self._frozen(self.exe, self.app_dir / "_internal")
        self.assertTrue(updater.is_onedir())

    def test_onefile_temp_dir_is_not_onedir(self):
        self._frozen(self.root / "Downloads" / "app.exe",
                     self.root / "Temp" / "_MEI12345")
        self.assertFalse(updater.is_onedir())

    def test_source_run_is_not_onedir(self):
        with mock.patch.object(updater.sys, "frozen", False, create=True):
            self.assertFalse(updater.is_onedir())

    def test_install_mode_installed(self):
        self._frozen(self.exe, self.app_dir / "_internal")
        with mock.patch.object(updater, "_is_windows", return_value=True), \
                mock.patch.object(updater, "installed_dir", return_value=self.app_dir):
            self.assertTrue(updater.is_installed())
            self.assertEqual(updater.install_mode(), "installed")
            self.assertTrue(updater.can_self_update())

    def test_install_mode_portable(self):
        self._frozen(self.exe, self.app_dir / "_internal")
        with mock.patch.object(updater, "_is_windows", return_value=True), \
                mock.patch.object(updater, "installed_dir", return_value=self.root / "Other"):
            self.assertFalse(updater.is_installed())
            self.assertEqual(updater.install_mode(), "portable")
            self.assertTrue(updater.can_self_update())

    def test_source_mode_cannot_self_update(self):
        with mock.patch.object(updater, "_is_windows", return_value=True), \
                mock.patch.object(updater.sys, "frozen", False, create=True):
            self.assertEqual(updater.install_mode(), "source")
            self.assertFalse(updater.can_self_update())

    def test_non_windows_cannot_self_update(self):
        self._frozen(self.exe, self.app_dir / "_internal")
        with mock.patch.object(updater, "_is_windows", return_value=False):
            self.assertFalse(updater.can_self_update())

    def test_installed_dir_returns_none_outside_windows(self):
        with mock.patch.object(updater.sys, "platform", "linux"):
            self.assertIsNone(updater.installed_dir())


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict("os.environ", {"LOCALAPPDATA": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def _info(self, **kwargs) -> updater.UpdateInfo:
        defaults = {
            "version": "9.9.9", "tag": "v9.9.9", "notes": "", "page_url": "",
            "setup": updater.UpdateAsset(url="https://example.com/setup.exe", size=0),
            "portable": updater.UpdateAsset(url="https://example.com/app.zip", size=0),
        }
        defaults.update(kwargs)
        return updater.UpdateInfo(**defaults)

    def test_installed_downloads_setup(self):
        data = b"MZ" + b"0" * 2048
        with mock.patch.object(updater, "install_mode", return_value="installed"), \
                mock.patch.object(updater, "download_bytes", return_value=data):
            path = updater.download_update(self._info())
        self.assertTrue(path.exists())
        self.assertEqual(path.read_bytes(), data)
        self.assertTrue(path.name.endswith("-setup.exe"))
        self.assertIn("9.9.9", path.name)

    def test_portable_downloads_zip(self):
        data = b"PK" + b"0" * 2048
        with mock.patch.object(updater, "install_mode", return_value="portable"), \
                mock.patch.object(updater, "download_bytes", return_value=data):
            path = updater.download_update(self._info())
        self.assertEqual(path.read_bytes(), data)
        self.assertTrue(path.name.endswith(".zip"))

    def test_missing_asset_for_mode_raises(self):
        info = self._info(portable=None)
        with mock.patch.object(updater, "install_mode", return_value="portable"):
            with self.assertRaises(updater.UpdateError):
                updater.download_update(info)

    def test_size_mismatch_raises(self):
        info = self._info(setup=updater.UpdateAsset(url="https://example.com/setup.exe", size=100000))
        with mock.patch.object(updater, "install_mode", return_value="installed"), \
                mock.patch.object(updater, "download_bytes", return_value=b"x" * 10):
            with self.assertRaises(updater.UpdateError):
                updater.download_update(info)

    def test_digest_mismatch_rejected(self):
        info = self._info(setup=updater.UpdateAsset(
            url="https://example.com/setup.exe", digest="sha256:deadbeef"))
        with mock.patch.object(updater, "install_mode", return_value="installed"), \
                mock.patch.object(updater, "download_bytes", return_value=b"MZ" + b"0" * 64):
            with self.assertRaises(updater.UpdateError) as ctx:
                updater.download_update(info)
        self.assertIn("не совпал", str(ctx.exception))

    def test_digest_match_accepted(self):
        data = b"MZ" + b"7" * 128
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        info = self._info(setup=updater.UpdateAsset(
            url="https://example.com/setup.exe", size=len(data), digest=digest))
        with mock.patch.object(updater, "install_mode", return_value="installed"), \
                mock.patch.object(updater, "download_bytes", return_value=data):
            path = updater.download_update(info)
        self.assertEqual(path.read_bytes(), data)

    def test_cached_file_not_downloaded_twice(self):
        data = b"PK" + b"5" * 64
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        info = self._info(portable=updater.UpdateAsset(
            url="https://example.com/app.zip", size=len(data), digest=digest))
        with mock.patch.object(updater, "install_mode", return_value="portable"), \
                mock.patch.object(updater, "download_bytes", return_value=data) as fetch:
            first = updater.download_update(info)
            second = updater.download_update(info)
        self.assertEqual(first, second)
        self.assertEqual(fetch.call_count, 1)

    def test_progress_reaches_100(self):
        seen: list[int] = []
        with mock.patch.object(updater, "install_mode", return_value="portable"), \
                mock.patch.object(updater, "download_bytes", return_value=b"PK" + b"0" * 32):
            updater.download_update(self._info(), progress=seen.append)
        self.assertEqual(seen[-1], 100)


class StartUpdateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.app_dir = self.root / "HackicLab_1.7.0.0_windows_x64"
        self.app_dir.mkdir()
        self.exe = self.app_dir / "HackicLab_1.7.0.0_windows_x64.exe"
        self.exe.write_bytes(b"EXE")
        self.update_file = self.root / "HackicLab-1.7.0.1-setup.exe"
        self.update_file.write_bytes(b"NEW")

    def _run(self, mode: str, can: bool = True, version: str = "1.7.0.1") -> bool:
        with mock.patch.object(updater, "can_self_update", return_value=can), \
                mock.patch.object(updater, "install_mode", return_value=mode), \
                mock.patch.object(updater.sys, "executable", str(self.exe)), \
                mock.patch.object(updater.subprocess, "Popen") as popen:
            result = updater.start_update(self.update_file, version)
            self.popen = popen
        return result

    def test_installed_starts_helper_with_setup(self):
        self.assertTrue(self._run("installed"))
        self.assertEqual(self.popen.call_count, 1)
        args = self.popen.call_args[0][0]
        self.assertIn("-EncodedCommand", args)
        env = self.popen.call_args[1]["env"]
        self.assertEqual(env["HACKICLAB_UPDATE_KIND"], "installed")
        self.assertEqual(env["HACKICLAB_UPDATE_FILE"], str(self.update_file.resolve()))
        self.assertEqual(
            env["HACKICLAB_UPDATE_EXE"],
            str(self.app_dir / "HackicLab_1.7.0.1_windows_x64.exe"),
        )

    def test_portable_starts_helper_with_zip(self):
        self.assertTrue(self._run("portable"))
        env = self.popen.call_args[1]["env"]
        self.assertEqual(env["HACKICLAB_UPDATE_KIND"], "portable")
        self.assertEqual(env["HACKICLAB_UPDATE_DIR"], str(self.app_dir.resolve()))

    def test_refuses_when_not_updatable(self):
        self.assertFalse(self._run("installed", can=False))
        self.popen.assert_not_called()

    def test_refuses_missing_file(self):
        with mock.patch.object(updater, "can_self_update", return_value=True), \
                mock.patch.object(updater, "install_mode", return_value="installed"), \
                mock.patch.object(updater.subprocess, "Popen") as popen:
            self.assertFalse(updater.start_update(self.root / "absent.exe", "1.7.0.1"))
        popen.assert_not_called()

    def test_refuses_empty_version(self):
        self.assertFalse(self._run("installed", version=""))

    def test_helper_does_silent_install_and_portable_swap(self):
        script = updater._update_helper_script()
        for marker in (
            "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
            "ExtractToDirectory", "Move-Item", "old-", "HACKICLAB_OLD_EXE",
            "Get-Process -Id $pidToWait", "Start-Process -FilePath $env:HACKICLAB_UPDATE_EXE",
            "application still running", "HACKICLAB_UPDATE_KIND -ne 'portable'",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, script)

    def test_cleanup_removes_old_copy(self):
        old = self.app_dir / (self.exe.name + ".old")
        old.write_bytes(b"OLD")
        with mock.patch.object(updater.sys, "frozen", True, create=True), \
                mock.patch.object(updater.sys, "executable", str(self.exe)):
            updater.cleanup_old_binaries()
        self.assertFalse(old.exists())


if __name__ == "__main__":
    unittest.main()

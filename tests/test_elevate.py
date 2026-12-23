"""Тесты перезапуска с правами администратора (Windows UAC)."""

from __future__ import annotations

import unittest
from unittest import mock

import _bootstrap  # noqa: F401

from hackiclab import elevate


class ElevateTests(unittest.TestCase):
    def test_flag_stripped_from_arguments(self):
        with mock.patch.object(elevate.sys, "argv", ["app.exe", "--check-i18n=x",
                                                       elevate.ELEVATED_FLAG]):
            self.assertEqual(elevate._parameters(), "--check-i18n=x")

    def test_quotes_arguments_with_spaces(self):
        with mock.patch.object(elevate.sys, "argv", ["app.exe", "two words", "x"]):
            self.assertEqual(elevate._parameters(), '"two words" x')

    def test_should_elevate_false_when_admin(self):
        with mock.patch.object(elevate.os, "name", "nt"), \
                mock.patch.object(elevate, "is_admin", return_value=True):
            self.assertFalse(elevate.should_elevate())

    def test_should_elevate_true_when_not_admin_windows(self):
        with mock.patch.object(elevate.os, "name", "nt"), \
                mock.patch.object(elevate, "is_admin", return_value=False):
            self.assertTrue(elevate.should_elevate())

    def test_elevate_calls_runas_with_flag(self):
        fake_shell = mock.Mock()
        fake_shell.ShellExecuteW.return_value = 42
        with mock.patch.object(elevate.os, "name", "nt"), \
                mock.patch.object(elevate, "is_admin", return_value=False), \
                mock.patch.object(elevate, "_exe_path", return_value="C:\\App\\app.exe"), \
                mock.patch.object(elevate.sys, "argv", ["app.exe"]), \
                mock.patch.object(elevate.ctypes, "windll", create=True) as windll:
            windll.shell32 = fake_shell
            self.assertTrue(elevate.elevate())
        args = fake_shell.ShellExecuteW.call_args[0]
        self.assertEqual(args[1], "runas")
        self.assertEqual(args[2], "C:\\App\\app.exe")
        self.assertIn(elevate.ELEVATED_FLAG, args[3])

    def test_elevate_returns_false_when_uac_declined(self):
        fake_shell = mock.Mock()
        fake_shell.ShellExecuteW.return_value = 5
        with mock.patch.object(elevate.os, "name", "nt"), \
                mock.patch.object(elevate, "is_admin", return_value=False), \
                mock.patch.object(elevate.ctypes, "windll", create=True) as windll:
            windll.shell32 = fake_shell
            self.assertFalse(elevate.elevate())

    def test_elevate_does_not_run_when_already_admin(self):
        with mock.patch.object(elevate.os, "name", "nt"), \
                mock.patch.object(elevate, "is_admin", return_value=True):
            self.assertFalse(elevate.elevate())


if __name__ == "__main__":
    unittest.main()

"""Темы и подсветка меню: системная высокая контрастность и hover-плашка."""

from __future__ import annotations

import unittest
from unittest import mock

import _bootstrap  # noqa: F401


class HighContrastThemeTests(unittest.TestCase):
    COLORS = {
        "Window": "#000000",
        "WindowText": "#ffffff",
        "ButtonFace": "#000000",
        "ButtonText": "#ffffff",
        "Highlight": "#1aebff",
        "HighlightedText": "#000000",
        "GrayText": "#c0c0c0",
        "HotTrackingColor": "#0057ff",
    }

    def test_hc_palette_takes_system_colors(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_colors", return_value=self.COLORS):
            p = themes.hc_palette()
        self.assertEqual(p.name, "hc")
        self.assertEqual(p.bg, self.COLORS["Window"])
        self.assertEqual(p.text, self.COLORS["WindowText"])
        self.assertEqual(p.accent, self.COLORS["Highlight"])
        self.assertEqual(p.accent_text, self.COLORS["HighlightedText"])

    def test_hc_qss_is_built_for_explicit_hc_theme(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_colors", return_value=self.COLORS):
            qss = themes.get_qss("hc")
        self.assertIn(self.COLORS["Highlight"], qss)
        self.assertIn(self.COLORS["Window"], qss)

    def test_system_follows_os_contrast_when_enabled(self):
        """«Системная» = текущее оформление ОС: при контрастной теме Windows
        это палитра hc, иначе — светлая/тёмная схема приложений."""
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=True):
            self.assertEqual(themes.resolve("system"), "hc")
        with mock.patch.object(themes, "_hc_enabled", return_value=False), \
                mock.patch.object(themes, "_apps_light", return_value=True):
            self.assertEqual(themes.resolve("system"), "light")
        with mock.patch.object(themes, "_hc_enabled", return_value=False), \
                mock.patch.object(themes, "_apps_light", return_value=False):
            self.assertEqual(themes.resolve("system"), "dark")

    def test_explicit_themes_ignore_high_contrast(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=True):
            self.assertEqual(themes.resolve("light"), "light")
            self.assertEqual(themes.resolve("aqua"), "aqua")

    def test_explicit_hc_theme_still_resolves(self):
        from hackiclab import themes

        self.assertEqual(themes.resolve("hc"), "hc")


class NavHighlightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_theme_and_hover_row_are_applied(self):
        from PySide6.QtWidgets import QListWidgetItem

        from hackiclab.ui.nav_highlight import NavList

        nav = NavList()
        nav.addItem(QListWidgetItem("A"))
        nav.addItem(QListWidgetItem("B"))
        nav.set_theme("hc")
        delegate = nav.itemDelegate()
        self.assertTrue(hasattr(delegate, "set_hover_row"))

        delegate.set_hover_row(1)
        self.assertEqual(nav.indexAt(nav.visualItemRect(nav.item(1)).center()).row(), 1)
        delegate.set_hover_row(-1)


class SystemAccentTests(unittest.TestCase):
    COLORS = {
        "Window": "#000000",
        "WindowText": "#ffffff",
        "ButtonFace": "#000000",
        "ButtonText": "#ffffff",
        "Highlight": "#1aebff",
        "HighlightedText": "#000000",
        "GrayText": "#c0c0c0",
        "HotTrackingColor": "#0057ff",
    }

    def test_abgr_decoding(self):
        from hackiclab import themes

        # Windows хранит акцент как 0xAABBGGRR: #0078d4 — фирменный синий.
        self.assertEqual(themes._abgr_to_hex(0xFFD47800), "#0078d4")

    def test_effective_accent_rules(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=False), \
                mock.patch.object(themes, "system_accent", return_value="#0078d4"):
            self.assertEqual(themes.effective_accent("system"), "#0078d4")
            self.assertEqual(themes.effective_accent("system", "#abcdef"), "#abcdef")
            self.assertEqual(themes.effective_accent("dark"), "")
        with mock.patch.object(themes, "_hc_enabled", return_value=True), \
                mock.patch.object(themes, "system_accent", return_value="#0078d4"):
            self.assertEqual(themes.effective_accent("system"), "")

    def test_system_qss_uses_windows_accent(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=False), \
                mock.patch.object(themes, "_apps_light", return_value=False), \
                mock.patch.object(themes, "system_accent", return_value="#0078d4"):
            qss = themes.get_qss("system")
        self.assertIn("#0078d4", qss)

    def test_user_accent_overrides_windows_accent(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=False), \
                mock.patch.object(themes, "_apps_light", return_value=False), \
                mock.patch.object(themes, "system_accent", return_value="#0078d4"):
            qss = themes.get_qss("system", "", "#abcdef")
        self.assertIn("#abcdef", qss)
        self.assertNotIn("#0078d4", qss)

    def test_high_contrast_ignores_windows_accent(self):
        from hackiclab import themes

        with mock.patch.object(themes, "_hc_enabled", return_value=True), \
                mock.patch.object(themes, "_hc_colors", return_value=self.COLORS), \
                mock.patch.object(themes, "system_accent", return_value="#0078d4"):
            qss = themes.get_qss("system")
        self.assertIn(self.COLORS["Highlight"], qss)
        self.assertNotIn("#0078d4", qss)


if __name__ == "__main__":
    unittest.main()

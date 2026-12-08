"""Доступность интерфейса: объявления для скринридеров и названия разделов."""

from __future__ import annotations

import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import _bootstrap  # noqa: F401


class AnnounceTests(unittest.TestCase):
    """Объявление уходит в Qt как событие и не трогает фокус."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from exc
        cls.app = QApplication.instance() or QApplication([])

    def test_announce_posts_event(self):
        from PySide6.QtWidgets import QWidget

        from hackiclab.ui import _common

        widget = QWidget()
        seen = []
        with mock.patch.object(
            _common.QAccessible,
            "updateAccessibility",
            lambda event: seen.append(event.message()),
        ):
            _common.announce("Готово", widget)
            _common.announce("   ", widget)
            _common.announce("", widget)
            _common.announce("Проверьте параметры", widget, assertive=True)
        self.assertEqual(seen, ["Готово", "Проверьте параметры"])

    def test_announce_without_target_is_silent(self):
        from hackiclab.ui import _common

        seen = []
        with mock.patch.object(
            _common.QAccessible,
            "updateAccessibility",
            lambda event: seen.append(event.message()),
        ):
            _common.announce("Текст без цели")
        self.assertEqual(seen, [])


class PageAnnounceTests(unittest.TestCase):
    """Смена страницы и шага мастера проговариваются."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from exc
        from hackiclab.ui import main_window as mw

        cls.mw = mw
        cls.app = QApplication.instance() or QApplication([])

    def _window(self):
        return self.mw.MainWindow()

    def test_page_title_matches_menu(self):
        from PySide6.QtCore import Qt

        window = self._window()
        window._go_page(0)
        title = window._page_title(window.stack.currentWidget())
        self.assertTrue(title)
        self.assertEqual(
            title,
            window.nav.item(0).data(Qt.ItemDataRole.AccessibleTextRole))

    def test_corner_page_title(self):
        window = self._window()
        window._go_page(window.page_settings)
        self.assertEqual(window._page_title(window.stack.currentWidget()),
                         window.btn_settings.text())

    def test_page_switch_is_announced(self):
        from hackiclab.ui import _core

        window = self._window()
        heard = []
        with mock.patch.object(_core, "announce",
                               lambda text, *a, **k: heard.append(text)):
            window._go_page(0)
            window._go_page(window.page_about)
        self.assertTrue(heard[0])
        self.assertEqual(heard[-1], window.btn_about.text())

    def test_wizard_step_is_announced(self):
        from hackiclab.ui import _wizard

        window = self._window()
        heard = []
        with mock.patch.object(_wizard, "announce",
                               lambda text, *a, **k: heard.append(text)):
            window._wiz_show(1)
        self.assertTrue(heard, "шаг мастера не проговаривается")
        self.assertIn("macOS", heard[-1])


if __name__ == "__main__":
    unittest.main()

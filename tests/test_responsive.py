"""Адаптивность интерфейса: размеры окна, меню и отсутствие прокрутки по ширине."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.ui._common import (
    WINDOW_FLOOR,
    fit_window_size,
    min_window_size,
    sidebar_width,
)


class WindowSizeTests(unittest.TestCase):
    def test_window_never_exceeds_screen(self):
        for w, h in ((1920, 1080), (1366, 768), (1280, 720), (1024, 600), (800, 600)):
            size = fit_window_size(w, h)
            self.assertLessEqual(size[0], w, (w, h))
            self.assertLessEqual(size[1], h, (w, h))

    def test_small_screen_keeps_readable_floor(self):
        w, h = fit_window_size(1024, 600)
        self.assertGreaterEqual(w, WINDOW_FLOOR[0])
        self.assertGreaterEqual(h, WINDOW_FLOOR[1])

    def test_large_screen_uses_more_space_but_stays_capped(self):
        w, h = fit_window_size(2560, 1440)
        self.assertGreater(w, 1180)
        self.assertLessEqual(w, 1600)
        self.assertLessEqual(h, 1000)
        w4k, h4k = fit_window_size(3840, 2160)
        self.assertEqual((w4k, h4k), (1600, 1000))

    def test_minimum_size_is_below_screen(self):
        for w, h in ((1920, 1080), (1366, 768), (1024, 768)):
            mw, mh = min_window_size(w, h)
            self.assertLessEqual(mw, w)
            self.assertLessEqual(mh, h)

    def test_sidebar_keeps_labels_readable(self):
        # 240 px — минимальная ширина, при которой подписи меню не обрезаются;
        # она же используется на поддерживаемых узких окнах (от 880 px).
        self.assertEqual(sidebar_width(1920), 240)
        self.assertEqual(sidebar_width(1024), 240)
        self.assertEqual(sidebar_width(900), 240)
        self.assertLess(sidebar_width(760), 240)


class ResponsiveLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_pages_have_no_horizontal_scroll(self):
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            window.setMinimumSize(0, 0)
            for width, height in ((1920, 1080), (1366, 768), (1024, 768)):
                window.resize(width, height)
                self.app.processEvents()
                for index in range(window.stack.count()):
                    window._go_page(index)
                    self.app.processEvents()
                    area = window.stack.widget(index)
                    self.assertEqual(
                        area.horizontalScrollBar().maximum(), 0,
                        f"{width}x{height}: страница {index} шире окна")
        finally:
            window.close()
            window.deleteLater()


if __name__ == "__main__":
    unittest.main()

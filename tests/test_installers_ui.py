"""Тесты вкладки установщиков и выбора ISO в записи USB."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401


class InstallersUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from hackiclab.ui.main_window import MainWindow
        self.window = MainWindow()
        self.window.show()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()

    def test_installers_page_has_versions(self):
        self.assertTrue(hasattr(self.window, "page_installers"))
        self.assertGreater(self.window.installer_version.count(), 0)
        self.assertEqual(self.window.installer_kind.count(), 2)

    def test_usb_switches_between_recovery_and_iso(self):
        self.window._go_page(self.window.page_usb)
        self.app.processEvents()
        iso_index = self.window.usb_media.findData("iso")
        self.window.usb_media.setCurrentIndex(iso_index)
        self.app.processEvents()
        self.assertTrue(self.window.usb_iso_row.isVisible())
        self.assertFalse(self.window.usb_recovery_chk.isVisible())
        recovery_index = self.window.usb_media.findData("recovery")
        self.window.usb_media.setCurrentIndex(recovery_index)
        self.app.processEvents()
        self.assertFalse(self.window.usb_iso_row.isVisible())
        self.assertTrue(self.window.usb_recovery_chk.isVisible())


if __name__ == "__main__":
    unittest.main()

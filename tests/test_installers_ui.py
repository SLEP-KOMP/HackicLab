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
        self.assertTrue(hasattr(self.window, "installer_dest_label"))
        self.assertTrue(hasattr(self.window, "installer_pick_btn"))
        self.assertEqual(self.window.installer_dest_label.text(),
                         str(self.window._installer_destination()))

    def test_usb_page_has_only_recovery(self):
        self.window._go_page(self.window.page_usb)
        self.app.processEvents()
        self.assertFalse(hasattr(self.window, "usb_media"))
        self.assertFalse(hasattr(self.window, "usb_iso_row"))
        self.assertTrue(self.window.usb_recovery_chk.isVisible())
        self.assertTrue(hasattr(self.window, "backup_save_btn"))
        self.assertTrue(hasattr(self.window, "backup_clear_btn"))


if __name__ == "__main__":
    unittest.main()

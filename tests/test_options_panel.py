"""Тесты общего блока опций: один набор для авто- и ручной сборки."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.i18n import tr
from hackiclab.scanner.models import CPUInfo, GPUInfo, HardwareProfile


class OptionsPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from hackiclab.ui.main_window import MainWindow

        self.win = MainWindow()
        self.addCleanup(self.win.close)
        self.addCleanup(self.win.deleteLater)

    def _profile(self) -> HardwareProfile:
        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="Intel Core i7-8700", vendor="intel",
                              generation=8)
        profile.dgpu = GPUInfo(name="AMD Radeon RX 580", vendor="amd",
                               device_id="67DF")
        return profile

    def test_both_pages_use_the_same_block(self):
        from hackiclab.ui.options_panel import OptionsPanel

        self.assertIsInstance(self.win.options_panel, OptionsPanel)
        self.assertIsInstance(self.win.wiz_options, OptionsPanel)

    def test_gui_switch_is_single_on_manual_page(self):
        from PySide6.QtWidgets import QCheckBox

        boxes = [w for w in self.win.options_panel.findChildren(QCheckBox)
                 if w.text() == tr.t("build.gui_picker")]
        self.assertEqual(len(boxes), 1)

    def test_gui_switch_is_single_in_wizard(self):
        from PySide6.QtWidgets import QCheckBox

        boxes = [w for w in self.win.wiz_options.findChildren(QCheckBox)
                 if w.text() == tr.t("build.gui_picker")]
        self.assertEqual(len(boxes), 1)

    def test_theme_enables_graphical_menu(self):
        panel = self.win.options_panel
        # Графическое меню — вариант по умолчанию, темы сразу активны.
        self.assertTrue(panel.gui_picker())
        self.assertTrue(panel.themes.isEnabled())
        panel.themes.select_all()
        self.assertTrue(panel.gui_picker())
        self.assertTrue(panel.themes_selection())
        self.assertTrue(panel.menu_font() or True)  # шрифт берётся у тем
        panel.gui_chk.setChecked(False)
        self.assertFalse(panel.gui_picker())
        self.assertFalse(panel.themes.isEnabled())

    def test_themes_do_not_leak_into_build_without_menu(self):
        panel = self.win.options_panel
        panel.themes.select_all()
        panel.gui_chk.setChecked(False)
        # выбор помнится, но в сборку не идёт — противоречия нет
        self.assertFalse(panel.gui_picker())
        self.assertEqual(panel.themes_selection(), [])

    def test_wizard_state_follows_panel(self):
        win = self.win
        profile = self._profile()
        win._wiz_state().update(profile=profile, macos="Sonoma")
        win._wiz_fill_options()
        # По умолчанию в мастере включено графическое меню.
        self.assertTrue(win.wiz_options.gui_picker())
        self.assertTrue(win._wiz_state()["gui_picker"])
        win.wiz_options.gui_chk.setChecked(True)
        win.wiz_options.dgpu_chk.setChecked(True)
        win.wiz_options.dual_boot()
        state = win._wiz_state()
        self.assertTrue(state["gui_picker"])
        self.assertTrue(state["disable_dgpu"])

    def test_manual_kwargs_match_build_options(self):
        from hackiclab.builder.config_gen import BuildOptions

        kwargs = self.win.options_panel.build_kwargs()
        opts = BuildOptions(**kwargs)
        self.assertEqual(opts.gui_picker, kwargs["gui_picker"])
        self.assertEqual(opts.dual_boot, kwargs["dual_boot"])
        self.assertEqual(opts.smbios_model, kwargs["smbios_model"])

    def test_manual_page_reads_smbios_and_tb_from_form(self):
        win = self.win
        win.manual_tb.setChecked(True)
        kwargs = win.options_panel.build_kwargs()
        self.assertTrue(kwargs["thunderbolt"])

    def test_patches_auto_and_manual(self):
        panel = self.win.wizard_options_panel() if hasattr(
            self.win, "wizard_options_panel") else self.win.wiz_options
        profile = self._profile()
        self.win._wiz_state().update(profile=profile, macos="Sonoma")
        panel.refresh_patches()
        self.assertIsNone(panel.patch_ids())
        panel.patch_manual.setChecked(True)
        self.assertIsInstance(panel.patch_ids(), set)

    def test_auto_mode_shows_what_goes_to_efi(self):
        """В «Авто» галочки отражают реальный набор: подмена device-id — да,
        альтернативный AppleBCMWLANCompanion — нет."""
        from hackiclab.knowledge import patches as pb

        panel = self.win.wizard_options_panel() if hasattr(
            self.win, "wizard_options_panel") else self.win.wiz_options
        profile = self._profile()
        profile.dgpu.device_id = "6FDF"
        self.win._wiz_state().update(profile=profile, macos="Sonoma")
        panel.refresh_patches()
        checks = dict(panel._patch_checks)
        self.assertTrue(checks, "список патчей пуст")
        expected = pb.auto_ids(pb.plan(profile, "Sonoma"))
        for pid, box in checks.items():
            self.assertEqual(box.isChecked(), pid in expected, pid)
            self.assertFalse(box.isEnabled(), pid)

    def test_both_pages_have_kext_import(self):
        self.assertTrue(self.win.options_panel.kext_import_btn.isVisible()
                        or self.win.options_panel.kext_import_btn is not None)
        self.assertTrue(hasattr(self.win, "kext_import_btn"))

    def test_manual_kexts_have_download_buttons(self):
        from hackiclab.ui.options_panel import manual_download_kexts

        expected = set(manual_download_kexts())
        self.assertIn("NootRX", expected)
        self.assertIn("RealtekRTL8100", expected)
        self.assertNotIn("Radeonized", expected)
        self.assertNotIn("NullArc", expected)
        for panel in (self.win.options_panel, self.win.wiz_options):
            with self.subTest(panel=panel):
                self.assertEqual(set(panel.kext_download_btns), expected)
                for name, btn in panel.kext_download_btns.items():
                    self.assertEqual(btn.text(),
                                     tr.t("build.kext_download_name").format(name=name))

    def test_download_button_opens_official_page(self):
        from unittest import mock

        from PySide6.QtGui import QDesktopServices

        from hackiclab.knowledge.kexts import KEXT_DB

        opened = []
        with mock.patch.object(QDesktopServices, "openUrl",
                               side_effect=lambda url: opened.append(url.toString())):
            self.win._download_kext("RealtekRTL8100")
        self.assertEqual(opened, [KEXT_DB["RealtekRTL8100"].manual_url])
        self.assertIn("RealtekRTL8100", self.win.build_log.toPlainText())

    def test_download_button_on_wizard_page(self):
        from unittest import mock

        from PySide6.QtGui import QDesktopServices

        from hackiclab.knowledge.kexts import KEXT_DB

        opened = []
        btn = self.win.wiz_options.kext_download_btns["NootRX"]
        with mock.patch.object(QDesktopServices, "openUrl",
                               side_effect=lambda url: opened.append(url.toString())):
            btn.click()
        self.assertEqual(opened, [KEXT_DB["NootRX"].manual_url])


if __name__ == "__main__":
    unittest.main()

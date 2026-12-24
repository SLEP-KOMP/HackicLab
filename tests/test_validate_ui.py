"""Тесты страницы валидации: плитки-метрики."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401


class ValidateTilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_tiles_show_errors_and_warnings(self):
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            window._set_val_tiles("err", 3, 5)
            self.assertEqual(window.val_tile_err.text(), "3")
            self.assertEqual(window.val_tile_warn.text(), "5")
            self.assertEqual(window.val_tile_state.property("tone"), "err")
            window._set_val_tiles("ok", 0, 0)
            self.assertEqual(window.val_tile_state.property("tone"), "ok")
        finally:
            window.close()
            window.deleteLater()

    def test_audio_variants_are_labeled(self):
        from PySide6.QtWidgets import QPushButton

        from hackiclab.i18n import tr
        from hackiclab.ui.main_window import MainWindow

        # Тест проверяет русские подписи — язык задаём явно, иначе на
        # англоязычном раннере (CI) интерфейс собирается по-английски.
        previous = tr.current
        tr.set_lang("ru")
        window = MainWindow()
        try:
            window.quick_codec.setText("ALC1220")
            window._quick_audio()
            texts = [b.text() for b in window.audio_variants.findChildren(QPushButton)]
            self.assertTrue(texts)
            self.assertIn("alcid=7", texts[0])
            self.assertIn("чаще всего", texts[0])
            self.assertIn("AppleALC", window.audio_note.text())
        finally:
            window.close()
            window.deleteLater()
            tr.set_lang(previous)

    def test_boot_args_editor_toggles_presets(self):
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            editor = window.quick_bootargs
            editor.set_text("-v")
            editor._toggle_preset(("-wegnoegpu",))
            self.assertIn("-wegnoegpu", editor.text())
            editor._toggle_preset(("-wegnoegpu",))
            self.assertNotIn("-wegnoegpu", editor.text())
            editor.add("alcid=11")
            self.assertEqual(editor.args()[-1], "alcid=11")
        finally:
            window.close()
            window.deleteLater()

    def test_accent_swatch_repaints_stylesheet(self):
        from PySide6.QtWidgets import QApplication

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            # высокая контрастность игнорирует пользовательский акцент
            window.apply_theme("dark")
            for tile in getattr(window, "_theme_tiles", {}).values():
                self.assertEqual(tile._theme, "dark")
            window.apply_theme("light")
            for tile in getattr(window, "_theme_tiles", {}).values():
                self.assertEqual(tile._theme, "light")
            window.apply_theme("dark")
            window._set_accent("#3b82f6")
            self.assertIn("#3b82f6", QApplication.instance().styleSheet())
            window._set_accent("")
        finally:
            window.close()
            window.deleteLater()

    def test_apply_theme_does_not_persist_and_tile_click_does(self):
        import tempfile
        from pathlib import Path
        from unittest import mock

        from hackiclab import uistate
        from hackiclab.ui.main_window import MainWindow

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ui.json"
            with mock.patch.object(uistate, "_file", return_value=path):
                window = MainWindow()
                try:
                    window.apply_theme("dark")
                    self.assertEqual(uistate.load().get("theme"), "system")
                    window._on_theme_tile(window._theme_tiles["dark"])
                    self.assertEqual(uistate.load().get("theme"), "dark")
                finally:
                    window.close()
                    window.deleteLater()

    def test_accent_is_persisted_in_ui_state(self):
        import tempfile
        from pathlib import Path
        from unittest import mock

        from hackiclab import uistate

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ui.json"
            with mock.patch.object(uistate, "_file", return_value=path):
                uistate.save(accent="#06b6d4")
                self.assertEqual(uistate.load().get("accent"), "#06b6d4")

    def test_load_quick_reads_config_values(self):
        import tempfile
        from pathlib import Path

        from hackiclab.builder import config_editor as ce
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "EFI" / "OC" / "config.plist"
                path.parent.mkdir(parents=True)
                cfg: dict = {}
                ce.set_timeout(cfg, 7)
                ce.set_secure_boot_model(cfg, "Disabled")
                ce.set_smbios(cfg, "MacPro7,1")
                ce.set_boot_args(cfg, "-v alcid=11")
                ce.set_oc_file_log(cfg, True)
                ce.set_igpu_platform_id(cfg, "0x3E9B0007")
                ce.save_config(path, cfg)

                window.val_config_path = path
                window._load_quick()
                self.assertTrue(window.quick_card.isEnabled())
                self.assertEqual(window.quick_timeout.value(), 7)
                self.assertEqual(window.quick_sbm.currentText(), "Disabled")
                self.assertEqual(window.quick_smbios.text(), "MacPro7,1")
                self.assertEqual(window.quick_bootargs.args(), ("-v", "alcid=11"))
                self.assertTrue(window.quick_log.isChecked())
                self.assertEqual(window.quick_fb.text(), "0x3E9B0007")
        finally:
            window.close()
            window.deleteLater()

    def test_efi_root_for_folder(self):
        from pathlib import Path

        from hackiclab.ui.main_window import _efi_root_for

        self.assertEqual(_efi_root_for(r"C:\build\oc-lab"), Path(r"C:\build\oc-lab"))
        self.assertEqual(_efi_root_for(r"C:\build\oc-lab\EFI"), Path(r"C:\build\oc-lab"))
        self.assertEqual(_efi_root_for(r"C:\build\oc-lab\efi"), Path(r"C:\build\oc-lab"))

    def test_broadcom_bt_warning_only_for_third_party(self):
        """Нативный Apple BT (05AC) не требует BrcmPatchRAM — предупреждения нет."""
        from PySide6.QtWidgets import QLabel

        from hackiclab.scanner.models import HardwareProfile, NetInfo
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            profile = HardwareProfile(platform="desktop")
            profile.net = NetInfo(wifi_name="Broadcom 802.11ac Network Adapter",
                                  wifi_chipset="broadcom", wifi_pci_id="14e4-43a0",
                                  bt_chipset="broadcom", has_bt=True,
                                  bt_native_apple=True)
            window.profile = profile
            window._refresh_validate_hw()
            texts = [lbl.text() for lbl in window.val_hw_card.findChildren(QLabel)]
            self.assertFalse(any("BrcmPatchRAM3" in t for t in texts), texts)

            profile.net.bt_native_apple = False
            window._refresh_validate_hw()
            texts = [lbl.text() for lbl in window.val_hw_card.findChildren(QLabel)]
            self.assertTrue(any("BrcmPatchRAM3" in t for t in texts), texts)
        finally:
            window.close()
            window.deleteLater()

    def test_manual_build_makes_validation_see_config(self):
        from pathlib import Path
        from types import SimpleNamespace

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                cfg = root / "EFI" / "OC" / "config.plist"
                cfg.parent.mkdir(parents=True)
                cfg.write_text("<plist/>", encoding="utf-8")
                window.profile = None
                window._build_done(SimpleNamespace(ok=True, root=root, errors=[], log=[], stats={}))
                self.assertEqual(window.last_build_dir, root)
                self.assertEqual(window._resolve_config(), cfg)
        finally:
            window.close()
            window.deleteLater()

    def test_manual_build_warns_about_manual_kexts(self):
        from types import SimpleNamespace

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            window.profile = None
            window._build_done(SimpleNamespace(
                ok=True, root=None, errors=[], log=[],
                stats={"kexts_missing": ["NootRX"]}))
            log = window.build_log.toPlainText()
            self.assertIn("NootRX", log)
            self.assertIn("chefkiss.dev", log)
            self.assertEqual(window.manual_result.property("tone"), "warn")
        finally:
            window.close()
            window.deleteLater()


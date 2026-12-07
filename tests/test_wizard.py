"""Тесты нового интерфейса: меню с группами, мастер сборки, карточка железа."""

from __future__ import annotations

import unittest
from pathlib import Path

import _bootstrap

from hackiclab.i18n import tr
from hackiclab.scanner.models import (
    AudioInfo,
    CPUInfo,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)
from hackiclab.ui.hwview import hardware_rows, wifi_model


def desktop_profile() -> HardwareProfile:
    profile = HardwareProfile(platform="desktop", board_vendor="ASUS", board_name="B450")
    profile.cpu = CPUInfo(name="AMD Ryzen 5 3600 6-Core Processor", vendor="amd",
                          generation=10, codename="Zen 2",
                          core_count=6, thread_count=12)
    profile.dgpu = GPUInfo(name="Radeon RX 580 2048SP", vendor="amd", device_id="6FDF")
    profile.audio = AudioInfo(name="Realtek High Definition Audio", codec="ALC1220",
                              layout_id=1)
    profile.net = NetInfo(eth_name="Intel(R) I211 Gigabit Network Connection",
                          eth_chipset="i211",
                          wifi_name="MediaTek Wi-Fi 7 MT7925 Wireless LAN Card",
                          wifi_chipset="mediatek", has_bt=True, bt_chipset="MediaTek")
    profile.storage = StorageInfo(nvme_present=True, sata_present=True)
    return profile


def macos_labels(win) -> list[str]:
    from PySide6.QtWidgets import QPushButton
    labels: list[str] = []
    for index in range(win.wiz_macos_box.count()):
        item = win.wiz_macos_box.itemAt(index)
        widget = item.widget() if item is not None else None
        if isinstance(widget, QPushButton):
            labels.append(widget.text())
    return labels


class HardwareRowsTests(unittest.TestCase):
    def test_wifi_model_is_extracted(self):
        self.assertEqual(
            wifi_model("MediaTek Wi-Fi 7 MT7925 Wireless LAN Card", "mediatek"), "MT7925")
        self.assertEqual(wifi_model("Intel(R) Wi-Fi 6 AX201 160MHz", "intel"), "AX201")
        self.assertEqual(wifi_model("", "broadcom"), "Broadcom")

    def test_unsupported_wifi_gets_hint_to_swap(self):
        profile = desktop_profile()
        profile.net.ignored_wifi = ["Broadcom 802.11ac Network Adapter"]
        rows = {row["key"]: row for row in hardware_rows(profile, "Sonoma")}
        from hackiclab.i18n import tr
        note = rows["hw.wifi"]["note"]
        self.assertIn(tr.t("hw.wifi.unsupported"), note)
        self.assertIn("Broadcom", note)

    def test_rows_cover_all_devices(self):
        rows = {row["key"]: row for row in hardware_rows(desktop_profile(), "Sonoma")}
        self.assertIn("hw.cpu", rows)
        self.assertIn("hw.wifi", rows)
        self.assertIn("hw.ethernet", rows)
        self.assertIn("hw.audio", rows)
        self.assertIn("hw.bluetooth", rows)
        self.assertIn("hw.smbios", rows)
        self.assertIn("MT7925", rows["hw.wifi"]["value"])
        self.assertIn("gen 10", rows["hw.cpu"]["note"])
        self.assertEqual(rows["hw.audio"]["note"], "ALC1220 · layout 1")
        self.assertTrue(rows["hw.smbios"]["value"])

    def test_empty_profile_has_no_rows(self):
        self.assertEqual(hardware_rows(None), [])


class WindowTests(unittest.TestCase):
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

    def test_nav_has_groups_and_all_pages(self):
        titles = self.win._nav_titles()
        # 9 пунктов в списке: «Настройки» и «О программе» — кнопки в углу
        self.assertEqual(len(titles), 9)
        self.assertEqual(titles[0], tr.t("nav.auto"))
        self.assertIn(tr.t("usbmap.nav"), titles)
        headers = [self.win.nav.item(i) for i in range(self.win.nav.count())
                   if self.win._nav_rows[i] < 0]
        self.assertEqual(len(headers), 2)

    def test_scan_hint_opens_manual_build(self):
        self.win._wiz_scan_ready(True)
        self.assertFalse(self.win.wiz_scan_next.isHidden())
        self.win.wiz_manual_btn.click()
        self.assertTrue(self.win.stack.currentWidget().isAncestorOf(
            self.win.manual_cpu))

    def test_every_nav_row_opens_its_page(self):
        for page, row in self.win._page_rows.items():
            self.win.nav.setCurrentRow(row)
            self.app.processEvents()
            self.assertEqual(self.win.stack.currentIndex(), page)

    def test_wizard_has_seven_steps(self):
        self.assertEqual(self.win.wiz_stack.count(), 7)
        self.assertEqual(len(self.win.wiz_chips), 7)
        self.assertEqual(self.win._wiz_state()["step"], 0)

    def test_next_requires_scan(self):
        self.win._wiz_next()
        self.assertEqual(self.win._wiz_state()["step"], 0)
        self.assertEqual(self.win.wiz_hint.text(), tr.t("wizard.hw.need_scan"))

    def test_wizard_flow_collects_choices(self):
        self.win._wiz_state()["profile"] = desktop_profile()
        self.win._wiz_fill_hw()
        self.win._wiz_show(1)
        self.assertGreater(self.win.wiz_macos_box.count(), 0)
        self.win._wiz_show(2)
        # «Заменить EFI в папке» — сводка показывает саму папку;
        # в режиме «новая подпапка» там будет путь с HackicLab-EFI-дата.
        # Папка не должна называться EFI: тогда сборка идёт в её родителя.
        self.win._wiz_state().update({"folder": "C:/build-out", "kind": "folder",
                                      "mode": "folder_replace"})
        self.win._wiz_fill_target()
        self.assertEqual(self.win._wiz_target_label(), str(Path("C:/build-out")))
        self.win._wiz_state().update({"mode": "folder_new"})
        self.assertIn("HackicLab-EFI-", self.win._wiz_target_label())
        self.win._wiz_state().update({"macos": "macOS Sonoma"})
        self.win._wiz_show(6)
        self.assertGreater(self.win.wiz_sum_rows.count(), 0)

    def test_macos_list_respects_generation(self):
        self.win._wiz_state()["profile"] = desktop_profile()
        self.win._wiz_show(1)
        labels = macos_labels(self.win)
        self.assertTrue(labels)
        self.assertTrue(any("Tahoe" in label for label in labels))

        old_intel = desktop_profile()
        old_intel.cpu.vendor = "intel"
        old_intel.cpu.generation = 9
        self.win._wiz_state()["profile"] = old_intel
        self.win._wiz_show(1)
        labels = macos_labels(self.win)
        self.assertTrue(labels)
        self.assertFalse(any("Tahoe" in label for label in labels))


class OptionsStepTests(unittest.TestCase):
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

    def test_wizard_has_seven_steps(self):
        self.assertEqual(self.win.wiz_stack.count(), 7)
        self.assertEqual(len(self.win.wiz_chips), 7)

    def test_options_step_collects_choices(self):
        from hackiclab import uistate

        profile = desktop_profile()
        self.win._wiz_state().update({"profile": profile, "macos": "macOS Sonoma",
                                      "folder": "C:/EFI", "kind": "folder"})
        self.win._wiz_show(5)
        # мультизагрузка — радиокнопки общего блока опций
        self.win.wiz_options._dual_buttons["both"].setChecked(True)
        self.win.wiz_share_chk.setChecked(True)
        state = self.win._wiz_state()
        self.assertEqual(state["dual_boot"], "both")
        self.assertTrue(uistate.get("share_reports"))
        self.win.wiz_share_chk.setChecked(False)

    def test_options_step_suggests_dgpu_disable_for_nvidia(self):
        profile = desktop_profile()
        profile.dgpu = GPUInfo(name="GeForce RTX 3060", vendor="nvidia")
        self.win._wiz_state().update({"profile": profile})
        self.win._wiz_show(5)
        self.assertTrue(self.win.wiz_dgpu_chk.isChecked())

    def test_summary_shows_options(self):
        from hackiclab import uistate

        profile = desktop_profile()
        self.win._wiz_state().update({
            "profile": profile, "macos": "macOS Sonoma", "folder": "C:/EFI",
            "kind": "folder", "dual_boot": "both", "disable_dgpu": True,
        })
        # «предлагать отчёт» — общая настройка (одна на обе сборки)
        uistate.save(share_reports=True)
        self.addCleanup(uistate.save, share_reports=False)
        self.win._wiz_show(6)
        from PySide6.QtWidgets import QLabel
        text = []
        for i in range(self.win.wiz_sum_rows.count()):
            row_item = self.win.wiz_sum_rows.itemAt(i)
            widget = row_item.widget() if row_item is not None else None
            if widget is not None:
                text.extend(label.text() for label in widget.findChildren(QLabel))
        joined = " ".join(text)
        self.assertIn(tr.t("wizard.sum.dual"), joined)
        self.assertIn(tr.t("wizard.sum.dgpu"), joined)
        self.assertIn(tr.t("wizard.sum.share"), joined)

    def test_pick_folder_ignores_missing_dir(self):
        import tempfile
        from unittest import mock

        from PySide6.QtWidgets import QFileDialog

        state = self.win._wiz_state()
        state["step"] = 2
        missing = str(__import__("pathlib").Path(tempfile.gettempdir()) / "hl-no-such-dir-xyz")
        with mock.patch.object(QFileDialog, "getExistingDirectory", return_value=missing):
            self.win._wiz_pick_folder()
        self.assertEqual(state.get("folder", ""), "")

    def test_pick_folder_accepts_existing_dir(self):
        import tempfile
        from unittest import mock

        from PySide6.QtWidgets import QFileDialog

        tmp = tempfile.mkdtemp(prefix="hl_folder_")
        with mock.patch.object(QFileDialog, "getExistingDirectory", return_value=tmp):
            self.win._wiz_pick_folder()
        self.assertEqual(self.win._wiz_state().get("folder"), tmp)

    def test_option_card_exposes_accessible_name(self):
        from PySide6.QtWidgets import QVBoxLayout, QWidget

        holder = QWidget()
        lay = QVBoxLayout(holder)
        card = self.win._wiz_option(None, lay, "macos", "macOS Sonoma",
                                    "macOS Sonoma", "14 · 2023")
        self.assertEqual(card.accessibleName(), "macOS Sonoma")
        self.assertEqual(card.accessibleDescription(), "14 · 2023")

    def test_rebuild_does_not_prompt_on_startup(self):
        from unittest import mock

        from hackiclab.updater import UpdateInfo

        info = UpdateInfo(version="1.0.3", tag="v1.0.3", notes="", page_url="p",
                          asset_url="https://x", asset_size=1, asset_digest="d",
                          is_rebuild=True)
        self.win._upd_silent = True
        with mock.patch.object(self.win, "_confirm") as confirm:
            self.win._updates_found(info)
        confirm.assert_not_called()


class MergedPagesTests(unittest.TestCase):
    """Первая вкладка убрана: скан живёт в автоматической сборке."""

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

    def test_scan_lives_in_auto_page(self):
        self.assertTrue(self.win.page_auto.isAncestorOf(self.win.wiz_scan_btn))
        self.assertTrue(self.win.page_auto.isAncestorOf(self.win.hw_grid.parentWidget()))

    def test_manual_form_lives_in_build_page(self):
        self.assertTrue(self.win.page_build.isAncestorOf(self.win.manual_cpu))
        self.assertTrue(self.win.page_build.isAncestorOf(self.win.manual_share_btn))

    def test_summary_shows_vendor_badges(self):
        from hackiclab.scanner.models import CPUInfo, HardwareProfile

        profile = HardwareProfile(platform="desktop")
        profile.cpu = CPUInfo(name="AMD Ryzen 5 3600", vendor="amd", generation=12)
        self.win._wiz_state()["profile"] = profile
        self.win._wiz_fill_summary()
        self.assertGreater(self.win.wiz_badges.count(), 1)

    def test_wizard_button_opens_usb_page(self):
        self.win._wiz_to_usb()
        self.assertEqual(self.win.stack.currentIndex(),
                         self.win._page_index(self.win.page_usb))

    def test_build_log_survives_language_rebuild(self):
        self.win.wiz_log.setPlainText("[100%] ready")
        self.win._wiz_record = "C:/tmp/record.json"
        self.win._rebuild_pages()
        self.assertIn("ready", self.win.wiz_log.toPlainText())
        self.assertFalse(self.win.wiz_share_btn.isHidden())

    def test_recovery_version_follows_wizard_macos(self):
        self.win._wiz_state()["macos"] = "macOS Sonoma"
        self.win._sync_recovery_version("macOS Sonoma")
        self.assertTrue(str(self.win.usb_recovery_ver.currentData()).startswith("macOS Sonoma"))

    def test_wifi_step_hides_intel_modes_for_broadcom(self):
        from hackiclab.scanner.models import HardwareProfile, NetInfo

        profile = HardwareProfile(platform="desktop")
        profile.net = NetInfo(wifi_chipset="broadcom", bt_native_apple=True)
        self.win._wiz_state()["profile"] = profile
        self.win._wiz_build_wifi_options()
        self.assertEqual(self.win._wiz_state()["wifi"], "native")
        self.assertEqual(self.win.wiz_wifi_box.count(), 1)

    def _mode_values(self) -> list[str]:
        from PySide6.QtWidgets import QPushButton

        values: list[str] = []
        for i in range(self.win.wiz_mode_box.count()):
            item = self.win.wiz_mode_box.itemAt(i)
            widget = item.widget() if item is not None else None
            if isinstance(widget, QPushButton):
                values.append(str(widget.property("value")))
        return values

    def test_mode_step_follows_target_kind(self):
        """После выбора папки шаг «Режим» спрашивает про папку, не про флешку."""
        state = self.win._wiz_state()
        state.update(kind="usb", device="E", folder="", mode="full")
        self.win._wiz_show(3)
        self.assertEqual(self._mode_values(), ["full", "formatted", "repair"])

        state.update(kind="folder", device="", folder=str(_bootstrap.ROOT),
                     mode="folder_new")
        self.win._wiz_show(3)
        self.assertEqual(self._mode_values(), ["folder_new", "folder_replace"])
        self.assertEqual(state["mode"], "folder_new")

    def test_folder_target_writes_to_new_subfolder(self):
        """По умолчанию ничего в выбранной папке не перезаписывается."""
        state = self.win._wiz_state()
        state.update(kind="folder", folder=str(_bootstrap.ROOT),
                     mode="folder_new")
        fresh = self.win._wiz_target_dir()
        self.assertEqual(fresh.parent, _bootstrap.ROOT)
        self.assertIn("HackicLab-EFI-", fresh.name)

        state["mode"] = "folder_replace"
        self.assertEqual(self.win._wiz_target_dir(), _bootstrap.ROOT)

    def test_switching_target_resets_mode(self):
        state = self.win._wiz_state()
        state.update(kind="folder", folder=str(_bootstrap.ROOT),
                     mode="folder_replace")
        self.win._wiz_select("device", "E", self.win.wiz_mode_box)
        self.assertEqual(state["kind"], "usb")
        self.assertEqual(state["mode"], "full")
        self.win._wiz_select("folder", str(_bootstrap.ROOT),
                             self.win.wiz_mode_box)
        self.assertEqual(state["kind"], "folder")
        self.assertEqual(state["mode"], "folder_new")

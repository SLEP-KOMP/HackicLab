"""Дизайн-токены и компоненты интерфейса: карточки, баннеры, тосты, темы."""

from __future__ import annotations

import os
import unittest

import _bootstrap  # noqa: F401

from hackiclab import design_tokens as tokens
from hackiclab import themes


class TokenTests(unittest.TestCase):
    def test_scale_is_consistent(self):
        for value in (tokens.SPACE_XS, tokens.SPACE_S, tokens.SPACE_M,
                      tokens.SPACE_L, tokens.SPACE_XL, tokens.SPACE_2XL,
                      tokens.SPACE_3XL):
            self.assertEqual(value % 4, 0)
        self.assertLess(tokens.SPACE_XS, tokens.SPACE_3XL)

    def test_typography_grows_with_importance(self):
        self.assertLess(tokens.FONT_SMALL, tokens.FONT_MUTED)
        self.assertLessEqual(tokens.FONT_MUTED, tokens.FONT_BODY)
        self.assertLess(tokens.FONT_BODY, tokens.FONT_H1)

    def test_page_margins_use_scale(self):
        for value in tokens.PAGE_MARGINS:
            self.assertIn(value, (tokens.SPACE_L, tokens.SPACE_XL,
                                  tokens.SPACE_2XL, tokens.SPACE_3XL))

    def test_animations_can_be_disabled(self):
        previous = os.environ.get("HACKICLAB_NO_ANIMATIONS")
        os.environ["HACKICLAB_NO_ANIMATIONS"] = "1"
        try:
            self.assertFalse(tokens.animations_enabled())
        finally:
            if previous is None:
                os.environ.pop("HACKICLAB_NO_ANIMATIONS", None)
            else:
                os.environ["HACKICLAB_NO_ANIMATIONS"] = previous


class QssTests(unittest.TestCase):
    def test_tokens_reach_the_stylesheet(self):
        qss = themes.build_qss("dark")
        self.assertIn(f"font-size: {tokens.FONT_BODY}px", qss)
        self.assertIn(f"border-radius: {tokens.RADIUS_L}px", qss)

    def test_component_styles_exist_in_every_theme(self):
        for name in ("dark", "light", "hc", "graphite"):
            qss = themes.build_qss(name)
            for selector in ("QLabel#banner", "QLabel#toast",
                             "QFrame#emptyState", "QFrame#divider"):
                self.assertIn(selector, qss, name)


class ComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_card_is_styled_surface(self):
        from hackiclab.ui import components

        frame = components.card()
        self.assertEqual(frame.objectName(), "card")
        layout = components.card_layout(frame)
        self.assertEqual(layout.spacing(), tokens.CARD_SPACING)

    def test_banner_keeps_tone(self):
        from hackiclab.ui import components

        for tone in ("info", "ok", "warn", "err"):
            label = components.banner(None, "текст", tone)
            self.assertEqual(label.objectName(), "banner")
            self.assertEqual(label.property("tone"), tone)
            self.assertTrue(label.wordWrap())

    def test_empty_state_has_title_and_hint(self):
        from PySide6.QtWidgets import QLabel

        from hackiclab.ui import components

        holder = components.empty_state(None, "Пусто", "Подсказка")
        texts = [w.text() for w in holder.findChildren(QLabel)]
        self.assertIn("Пусто", texts)
        self.assertIn("Подсказка", texts)

    def test_toast_is_shown_over_window(self):
        from PySide6.QtWidgets import QWidget

        from hackiclab.ui import components

        window = QWidget()
        window.resize(900, 640)
        toast = components.show_toast(window, "Скопировано", 500)
        self.assertIs(toast.parentWidget(), window)
        self.assertEqual(toast.objectName(), "toast")
        self.assertTrue(0 < toast.width() <= window.width())
        toast.deleteLater()
        window.deleteLater()

    def test_fade_in_is_noop_offscreen(self):
        from PySide6.QtWidgets import QWidget

        from hackiclab.ui import components

        widget = QWidget()
        components.fade_in(widget)  # не должно падать и не создавать эффект
        self.assertIsNone(widget.graphicsEffect())

    def test_theme_tile_paints_preview(self):
        """Плитка темы рисует превью и галочку без ошибок."""
        from hackiclab.ui.theme_tiles import MonitorButton

        btn = MonitorButton("dark", "Тёмная")
        btn.resize(MonitorButton.WIDTH, MonitorButton.HEIGHT)
        self.assertFalse(btn.grab().isNull())

        btn.setChecked(True)
        self.assertFalse(btn.grab().isNull())
        btn.deleteLater()


class CommunityLinksTests(unittest.TestCase):
    """Ссылки на VK и Telegram есть в «Настройках» и «О HackicLab»."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_community_buttons_open_vk_and_telegram(self):
        from unittest import mock

        from PySide6.QtGui import QDesktopServices

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            buttons = (
                (window.settings_vk_btn, window._COMMUNITY_VK_URL),
                (window.settings_tg_btn, window._COMMUNITY_TG_URL),
                (window.about_vk_btn, window._COMMUNITY_VK_URL),
                (window.about_tg_btn, window._COMMUNITY_TG_URL),
                (window.about_bot_btn, window._COMMUNITY_BOT_URL),
            )
            with mock.patch.object(QDesktopServices, "openUrl",
                                   return_value=True) as opened:
                for button, expected in buttons:
                    self.assertEqual(button.objectName(), "socialButton"
                                     if button is not window.about_bot_btn
                                     else "ghost")
                    self.assertFalse(button.icon().isNull())
                    button.click()
                    self.assertEqual(opened.call_args.args[0].toString(), expected)
        finally:
            window.close()
            window.deleteLater()

    def test_about_page_has_logo_stats_and_brand_icons(self):
        from PySide6.QtWidgets import QLabel

        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        try:
            logo = window.findChild(QLabel, "aboutLogo")
            self.assertIsNotNone(logo)
            self.assertFalse(logo.pixmap().isNull())
            stats = window.findChildren(QLabel, "aboutStat")
            self.assertGreaterEqual(len(stats), 4)
            from hackiclab.knowledge.configs import CONFIGS

            text = " ".join(label.text() for label in stats)
            self.assertIn(str(len(CONFIGS)), text)
            self.assertIn("718", text)
            for button in (window.settings_vk_btn, window.settings_tg_btn,
                           window.about_vk_btn, window.about_tg_btn):
                self.assertFalse(button.icon().isNull())
                self.assertTrue(button.accessibleName())
        finally:
            window.close()
            window.deleteLater()


class ThemeAwareWidgetTests(unittest.TestCase):
    """Виджеты с собственной отрисовкой берут цвета из палитры HackicLab."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def test_preview_colors_follow_theme(self):
        from hackiclab.ui.theme_cards import _preview_theme_colors

        self.assertEqual(_preview_theme_colors("dark"), ("#14161c", "#3a3f4b"))
        self.assertEqual(_preview_theme_colors("light"), ("#f2f4f8", "#c0c4cc"))
        self.assertEqual(_preview_theme_colors("aqua"), ("#f2f4f8", "#c0c4cc"))

    def test_theme_cards_apply_theme(self):
        from hackiclab.ui.theme_cards import ThemeCards

        cards = ThemeCards()
        try:
            cards.set_theme("light")
            for card in cards._cards.values():
                self.assertEqual(card._theme, "light")
                self.assertIn("#c0c4cc", card.preview.styleSheet())
            cards.set_theme("dark")
            for card in cards._cards.values():
                self.assertIn("#3a3f4b", card.preview.styleSheet())
            # Фон превью зависит от самой темы, а не от темы окна:
            self.assertIn("#f2f4f8",
                          cards._cards["Acidanthera\\Chardonnay"].preview.styleSheet())
            self.assertIn("#14161c",
                          cards._cards["Acidanthera\\GoldenGate"].preview.styleSheet())
        finally:
            cards.deleteLater()

    def test_theme_cards_stand_in_one_row(self):
        from hackiclab.knowledge import themes as canopy_themes
        from hackiclab.ui.theme_cards import ThemeCards

        cards = ThemeCards()
        try:
            self.assertEqual(cards._row_layout.count(),
                             len(canopy_themes.all_variant_ids()) + 1)
            # Все карточки лежат в одном ряду без сетки.
            for index in range(len(cards._cards)):
                item = cards._row_layout.itemAt(index)
                self.assertIsNotNone(item)
                self.assertIsNotNone(item.widget())
        finally:
            cards.deleteLater()

    def test_monitor_button_uses_theme_text_color(self):
        from PySide6.QtGui import QColor

        from hackiclab.ui.theme_tiles import MonitorButton

        btn = MonitorButton("dark", "Тёмная")
        try:
            btn.set_theme("dark")
            dark = btn._colors()
            btn.set_theme("light")
            light = btn._colors()
            self.assertEqual(dark[-1].name(), QColor(themes.palette("dark").text).name())
            self.assertEqual(light[-1].name(), QColor(themes.palette("light").text).name())
            self.assertNotEqual(dark[4].getRgb(), light[4].getRgb())
        finally:
            btn.deleteLater()

    def test_usb_picker_muted_color_uses_theme(self):
        from PySide6.QtGui import QColor

        from hackiclab.ui.usb_picker import UsbPortPicker

        picker = UsbPortPicker()
        try:
            picker.set_theme("dark")
            self.assertEqual(picker._muted_color().name(),
                             QColor(themes.palette("dark").muted).name())
            picker.set_theme("light")
            self.assertEqual(picker._muted_color().name(),
                             QColor(themes.palette("light").muted).name())
        finally:
            picker.deleteLater()


if __name__ == "__main__":
    unittest.main()

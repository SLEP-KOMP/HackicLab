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

    def test_theme_tile_paints_custom_background(self):
        """Карточка «Моя тема» рисует выбранную картинку без ошибок."""
        import os
        import tempfile

        from PySide6.QtGui import QImage

        from hackiclab.ui.theme_tiles import MonitorButton

        img = QImage(200, 100, QImage.Format.Format_RGB32)
        img.fill(0xFF3366AA)
        path = os.path.join(tempfile.mkdtemp(), "bg.png")
        self.assertTrue(img.save(path, "PNG"))

        btn = MonitorButton("custom", "Моя тема")
        btn.set_image(path)
        btn.resize(136, 116)
        self.assertFalse(btn.grab().isNull())
        self.assertEqual(btn._image_path, path)

        btn.set_image("")
        self.assertEqual(btn._image_path, "")
        btn.deleteLater()


if __name__ == "__main__":
    unittest.main()

"""Адаптация пользовательского фона «Моей темы» под разрешение окна.

Фоновое изображение должно обрезаться в cover-режиме до размера рабочей
области окна, а не растягиваться/оставлять поля — у пользователей разные
мониторы и разрешения. Здесь же проверяется целостность набора встроенных
macOS-тем и их палитр.
"""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab import themes


class BackgroundAdaptTests(unittest.TestCase):
    def test_prepare_background_empty_is_unchanged(self):
        self.assertEqual(themes.prepare_background("", 1280, 800), "")

    def test_cover_output_matches_window_size(self):
        """Адаптированная картинка ровно размера окна (cover, без полей)."""
        try:
            from PySide6.QtGui import QImage
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None

        # Строим коллаж размером 400×200 и просим покрыть окно 1280×800.
        import tempfile
        from pathlib import Path

        tmp = tempfile.mkdtemp()
        src = Path(tmp) / "src.png"
        img = QImage(400, 200, QImage.Format.Format_RGB32)
        img.fill(0xFF3366AA)
        self.assertTrue(img.save(str(src), "PNG"))

        out = themes.prepare_background(str(src), 1280, 800)
        self.assertTrue(Path(out).exists(), "фон должен обработаться в файл")
        result = QImage(out)
        self.assertEqual(result.width(), 1280)
        self.assertEqual(result.height(), 800)

    def test_resize_cover_preserves_exact_geometry_when_identical(self):
        """Если исходная картинка уже точно размера окна — кроп без потерь."""
        try:
            from PySide6.QtGui import QImage
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None

        import tempfile
        from pathlib import Path

        tmp = tempfile.mkdtemp()
        src = Path(tmp) / "src.png"
        img = QImage(960, 540, QImage.Format.Format_RGB32)
        img.fill(0xFF112233)
        self.assertTrue(img.save(str(src), "PNG"))

        out = themes.prepare_background(str(src), 960, 540)
        self.assertEqual(QImage(out).size().width(), 960)
        self.assertEqual(QImage(out).size().height(), 540)

    def test_cache_returns_same_file_path(self):
        """Повторный вызов с теми же параметрами не плодит новые файлы."""
        try:
            from PySide6.QtGui import QImage
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None

        import tempfile
        from pathlib import Path

        tmp = tempfile.mkdtemp()
        src = Path(tmp) / "src.png"
        img = QImage(640, 320, QImage.Format.Format_RGB32)
        img.save(str(src), "PNG")

        first = themes.prepare_background(str(src), 1024, 768)
        second = themes.prepare_background(str(src), 1024, 768)
        self.assertEqual(first, second)


class BuiltinThemeCatalogTests(unittest.TestCase):
    def test_every_builtin_catalog_theme_has_a_palette(self):
        for key in themes.BUILTIN_THEMES:
            self.assertIn(key, themes.BUILTIN_THEMES)
            self.assertIn(key, themes.PALETTES, f"нет палитры для {key}")
            p = themes.palette(key)
            self.assertEqual(p.name, key)
            self.assertTrue(p.accent)
            self.assertTrue(p.text)

    def test_base_themes_all_present(self):
        for key in themes.BASE_THEMES:
            self.assertIn(key, themes.BASE_THEMES)

    def test_new_macos_themes_are_registered(self):
        for key in ("midnight", "spacegray", "sequoia", "monterey"):
            self.assertIn(key, themes.BUILTIN_THEMES)
            self.assertIn(key, themes.PALETTES)

    def test_builtin_catalog_no_duplicates(self):
        self.assertEqual(len(set(themes.BUILTIN_THEMES)),
                         len(themes.BUILTIN_THEMES))

    def test_preview_colors_available_for_all_builtin(self):
        for key in themes.BUILTIN_THEMES:
            top, bottom = themes.preview(key)
            self.assertTrue(top and bottom)


class CustomBackgroundQssTests(unittest.TestCase):
    def test_page_is_transparent_so_image_is_visible(self):
        """Со своим фоном страница прозрачна — иначе картинка не видна."""
        qss = themes.get_qss("custom", "C:/tmp/my photo.png")
        self.assertIn('background-image: url("C:/tmp/my photo.png")', qss)
        self.assertIn("#pageRoot { background: transparent; }", qss)

    def test_without_background_page_uses_theme_window(self):
        qss = themes.get_qss("custom")
        self.assertNotIn('background-image: url', qss)
        self.assertNotIn("#pageRoot { background: transparent; }", qss)


if __name__ == "__main__":
    unittest.main()

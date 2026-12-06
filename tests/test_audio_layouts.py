"""Тесты таблицы layout-id: только реально поддерживаемые AppleALC значения."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge.audio_layouts import (
    LAYOUTS,
    is_usb_audio,
    layouts_for,
    recommended,
)


class LayoutTableTests(unittest.TestCase):
    def test_table_covers_known_codecs(self):
        self.assertGreater(len(LAYOUTS), 80)
        for codec in ("ALC1220", "ALC295", "ALC257", "ALC897"):
            self.assertGreater(len(layouts_for(codec)), 0, codec)

    def test_every_entry_is_sorted_tuple_of_ints(self):
        for codec, ids in LAYOUTS.items():
            self.assertIsInstance(ids, tuple, codec)
            self.assertTrue(all(isinstance(i, int) and i >= 0 for i in ids), codec)
            self.assertEqual(list(ids), sorted(ids), codec)

    def test_recommended_is_supported(self):
        for codec in ("ALC1220", "ALC295", "ALC257"):
            self.assertIn(recommended(codec), layouts_for(codec))

    def test_alc1220_matches_applealc_wiki(self):
        """Таблица сверена с вики AppleALC v1.9.8: 1, 2, 3, 5, 7 тоже рабочие."""
        self.assertIn(1, layouts_for("ALC1220"))
        self.assertIn(7, layouts_for("ALC1220"))
        self.assertIn(69, layouts_for("ALC1220"))

    def test_unknown_codec_gives_zero(self):
        self.assertEqual(recommended("ALC9999"), 0)
        self.assertEqual(layouts_for(""), ())

    def test_lookup_is_case_insensitive(self):
        self.assertEqual(layouts_for("alc1220"), layouts_for("ALC1220"))

    def test_usb_codec_has_no_layout(self):
        """ALC4080/ALC4082 висят на USB: AppleALC их не патчит, alcid бесполезен."""
        for codec in ("ALC4080", "ALC4082", "alc4082"):
            self.assertTrue(is_usb_audio(codec), codec)
            self.assertEqual(layouts_for(codec), (), codec)
            self.assertEqual(recommended(codec), 0, codec)

    def test_hda_codec_is_not_usb(self):
        for codec in ("ALC1220", "ALC295", "ALC1200", "ALC897"):
            self.assertFalse(is_usb_audio(codec), codec)


if __name__ == "__main__":
    unittest.main()

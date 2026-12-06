"""Подсказки alcid: полнота таблицы AppleALC и порядок рекомендаций."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge.audio_layouts import (
    LAYOUTS,
    LayoutSuggestion,
    canonical,
    layouts_for,
    recommended,
    suggestions,
)


class AppleAlcTableTests(unittest.TestCase):
    def test_alc1220_has_base_layouts(self):
        # Вики AppleALC v1.9.8: 1, 2, 3, 5, 7 — базовые раскладки ALC1220.
        for layout in (1, 2, 3, 5, 7, 11, 13, 16):
            self.assertIn(layout, LAYOUTS["ALC1220"])
        self.assertEqual(len(LAYOUTS["ALC1220"]), 24)

    def test_alias_maps_to_same_table(self):
        self.assertEqual(canonical("alc1220-vb"), "ALC1220")
        self.assertEqual(layouts_for("ALC1220-VB"), layouts_for("ALC1220"))

    def test_usb_codec_has_no_layouts(self):
        self.assertEqual(layouts_for("ALC4080"), ())

    def test_unknown_codec(self):
        self.assertEqual(suggestions("НЕТ-ТАКОГО"), ())


class SuggestionOrderTests(unittest.TestCase):
    def test_gigabyte_board_gets_layout_16_early(self):
        found = suggestions("ALC1220", board="Gigabyte Z790 AORUS Elite")
        self.assertEqual(found[0], LayoutSuggestion(7, "most_desktops"))
        self.assertEqual(found[1], LayoutSuggestion(16, "gigabyte"))

    def test_other_boards_do_not_claim_gigabyte_hint(self):
        found = suggestions("ALC1220", board="ASUS Prime Z790")
        self.assertEqual(found[0].layout, 7)
        sixteenth = next(item for item in found if item.layout == 16)
        self.assertEqual(sixteenth.reason, "alt")

    def test_table_order_is_preserved(self):
        self.assertEqual([s.layout for s in suggestions("ALC892")][:3], [1, 7, 11])

    def test_recommended_uses_first_suggestion(self):
        self.assertEqual(recommended("ALC1220", board="Gigabyte"), 7)
        self.assertEqual(recommended("ALC295"), 3)

    def test_config_editor_returns_ordered_ids(self):
        from hackiclab.builder.config_editor import suggest_audio_layouts

        self.assertEqual(suggest_audio_layouts("ALC1220", limit=2,
                                               board="Gigabyte"), (7, 16))


if __name__ == "__main__":
    unittest.main()

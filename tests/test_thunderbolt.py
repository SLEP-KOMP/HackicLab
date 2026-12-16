"""База контроллеров Thunderbolt и авто-звук в меню загрузчика."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.builder import BuildPlan
from hackiclab.builder.config_gen import BuildOptions
from hackiclab.knowledge import thunderbolt as tb
from hackiclab.knowledge.manual_hw import ManualSelection, build_profile


class ThunderboltTests(unittest.TestCase):
    def test_known_controllers(self):
        self.assertIn("Titan Ridge", tb.model_name(tb.find_controller(["15EA"])))
        self.assertIn("Alpine Ridge", tb.model_name(tb.find_controller(["15d3"])))
        self.assertIn("Maple Ridge", tb.model_name(tb.find_controller(["1137"])))

    def test_unknown_id(self):
        self.assertIsNone(tb.find_controller(["ffff"]))
        self.assertEqual("", tb.model_name(None))

    def test_statuses(self):
        titan = tb.find_controller(["15ea"])
        self.assertEqual("native", tb.status_for(titan))
        maple = tb.find_controller(["1136"])
        self.assertEqual("cold", tb.status_for(maple))

    def test_goshen_and_alpine_lp_ids_are_not_confused(self):
        # 15c0/15c1 — Alpine Ridge LP (JHL6240), а Goshen Ridge — 0b26.
        alpine_lp = tb.find_controller(["15c0"])
        self.assertEqual("alpine-ridge", alpine_lp.key)
        goshen = tb.find_controller(["0b26"])
        self.assertEqual("goshen-ridge", goshen.key)

    def test_additional_generations(self):
        self.assertEqual("cactus-ridge", tb.find_controller(["1547"]).key)
        self.assertEqual("falcon-ridge", tb.find_controller(["156c"]).key)
        self.assertEqual("titan-ridge", tb.find_controller(["15e7"]).key)
        self.assertEqual("maple-ridge", tb.find_controller(["1133"]).key)
        self.assertEqual("barlow-ridge", tb.find_controller(["5781"]).key)
        self.assertEqual("legacy", tb.status_for(tb.find_controller(["1547"])))
        self.assertEqual("unsupported", tb.status_for(tb.find_controller(["5781"])))

    def test_controllers_and_cards_have_notes(self):
        keys = [model.key for model in tb.CONTROLLERS]
        self.assertEqual(len(keys), len(set(keys)))
        for model in tb.CONTROLLERS:
            self.assertTrue(model.ids)
            self.assertTrue(model.ru and model.en)
        for card in tb.CARDS:
            self.assertIn(card.controller, keys)
            self.assertIn(card.status, tb.STATUSES)
            self.assertTrue(card.ru and card.en)
        self.assertTrue(tb.requirement_lines("ru"))
        self.assertTrue(tb.requirement_lines("en"))

    def test_find_model_by_key_and_name(self):
        self.assertEqual(tb.find_model("titan-ridge").key, "titan-ridge")
        found = tb.find_model("Titan Ridge (JHL7540 / JHL7440, Thunderbolt 3)")
        self.assertEqual(found.key, "titan-ridge")
        self.assertIsNone(tb.find_model("неизвестно"))


class AudioAutoTests(unittest.TestCase):
    def _profile(self, codec: str = "ALC892"):
        return build_profile(ManualSelection(cpu="intel-10d", audio_codec=codec))

    def test_audio_enabled_with_codec(self):
        plan = BuildPlan(profile=self._profile())
        self.assertTrue(plan.options.audio_dxe)

    def test_audio_off_without_codec(self):
        plan = BuildPlan(profile=self._profile(""))
        self.assertFalse(plan.options.audio_dxe)

    def test_audio_off_with_windows_dual_boot(self):
        plan = BuildPlan(profile=self._profile(),
                         options=BuildOptions(dual_boot="both"))
        self.assertFalse(plan.options.audio_dxe)

    def test_audio_explicit_override(self):
        plan = BuildPlan(profile=self._profile(),
                         options=BuildOptions(audio_dxe=False))
        self.assertFalse(plan.options.audio_dxe)


if __name__ == "__main__":
    unittest.main()

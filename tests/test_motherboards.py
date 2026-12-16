"""Каталог материнских плат с Thunderbolt и интеграция в карточку железа."""
from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.knowledge import chipsets, motherboards
from hackiclab.knowledge.sources import SOURCES
from hackiclab.scanner.models import CPUInfo, HardwareProfile


class MotherboardCatalogTests(unittest.TestCase):
    def test_keys_unique_and_chipsets_known(self):
        keys = [b.key for b in motherboards.BOARDS]
        self.assertEqual(len(keys), len(set(keys)))
        for board in motherboards.BOARDS:
            with self.subTest(board=board.key):
                self.assertIn(board.chipset_key, chipsets.BY_KEY)
                self.assertTrue(board.ru and board.en)
                self.assertIn(board.tb_status, (
                    "verified", "compatible", "experimental", "unsupported"))
                for src in board.sources:
                    self.assertIn(src, SOURCES)

    def test_expected_boards_present(self):
        keys = {b.key for b in motherboards.BOARDS}
        self.assertTrue({
            "gigabyte_z390_designare", "gigabyte_z490_vision_d",
            "gigabyte_b550_vision_d", "gigabyte_x299x_designare_10g",
            "asrock_z390_phantom_itx_ac", "asrock_z490_phantom_itx_tb3",
            "asus_proart_z490_creator_10g", "gigabyte_z390_aorus_xtreme",
        } <= keys)

    def test_find_board_by_dmi_strings(self):
        board = motherboards.find_board("Gigabyte Technology Co., Ltd.",
                                        "Z390 DESIGNARE-CF")
        self.assertEqual(board.key, "gigabyte_z390_designare")
        board = motherboards.find_board("Gigabyte", "B550 VISION D")
        self.assertEqual(board.key, "gigabyte_b550_vision_d")
        self.assertIsNone(motherboards.find_board("Gigabyte", "B460M DS3H"))

    def test_board_note_and_boards_for_chipset(self):
        board = motherboards.board_by_key("gigabyte_z390_designare")
        ru = motherboards.board_note(board, "ru")
        en = motherboards.board_note(board, "en")
        self.assertIn("Thunderbolt 3", ru)
        self.assertIn("SSDT", ru)
        self.assertIn("Thunderbolt 3", en)
        self.assertTrue(motherboards.boards_for_chipset("intel_z390"))
        self.assertEqual(motherboards.boards_for_chipset("unknown"), ())


class HardwareRowsThunderboltTests(unittest.TestCase):
    def _profile(self, vendor: str = "Gigabyte",
                 board: str = "Z390 DESIGNARE") -> HardwareProfile:
        p = HardwareProfile(platform="desktop",
                            board_vendor=vendor, board_name=board)
        p.cpu = CPUInfo(name="Intel Core i7-9700K", vendor="intel", generation=9)
        p.has_thunderbolt = True
        p.tb_model = "Titan Ridge (JHL7540 / JHL7440 / JHL7340, Thunderbolt 3)"
        return p

    def test_board_row_has_catalog_note(self):
        from hackiclab.ui.hwview import hardware_rows

        rows = {r["key"]: r for r in hardware_rows(self._profile())}
        self.assertIn("hw.board", rows)
        self.assertIn("Thunderbolt 3", rows["hw.board"]["note"])

    def test_thunderbolt_row_shows_controller_note(self):
        from hackiclab.ui.hwview import hardware_rows

        rows = {r["key"]: r for r in hardware_rows(self._profile())}
        self.assertIn("hw.thunderbolt", rows)
        self.assertIn("Titan Ridge", rows["hw.thunderbolt"]["value"])
        self.assertTrue(rows["hw.thunderbolt"]["note"])

    def test_no_thunderbolt_row_when_absent(self):
        from hackiclab.ui.hwview import hardware_rows

        p = HardwareProfile(platform="desktop")
        p.cpu = CPUInfo(name="Intel Core i5-9400", vendor="intel", generation=9)
        rows = {r["key"] for r in hardware_rows(p)}
        self.assertNotIn("hw.thunderbolt", rows)


if __name__ == "__main__":
    unittest.main()

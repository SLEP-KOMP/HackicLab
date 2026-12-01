"""Проверка правила версий: четыре числа и в публичной версии, и в файле."""

from __future__ import annotations

import unittest
from pathlib import Path

import _bootstrap  # noqa: F401

from hackiclab import BUILD, __version__, versioning


class VersionRuleTests(unittest.TestCase):
    def test_public_version_has_four_numbers(self):
        parts = __version__.split(".")
        self.assertEqual(len(parts), 4)
        self.assertEqual(versioning.file_version_text(__version__, BUILD), __version__)
        self.assertEqual(int(parts[3]), BUILD)

    def test_file_version_has_four_numbers(self):
        numbers = versioning.file_version(__version__, BUILD)
        self.assertEqual(len(numbers), 4)
        self.assertEqual(numbers, versioning.parse_version(__version__))
        self.assertEqual(numbers[3], BUILD)

    def test_release_tag_has_four_numbers(self):
        self.assertEqual(versioning.release_tag(__version__), f"v{__version__}")
        self.assertEqual(versioning.release_tag("1.4.0.4"), "v1.4.0.4")
        with self.assertRaises(ValueError):
            versioning.release_tag("1.4.0")

    def test_text_version_matches_numbers(self):
        text = versioning.file_version_text(__version__, BUILD)
        numbers = versioning.file_version(__version__, BUILD)
        self.assertEqual(text, ".".join(str(n) for n in numbers))

    def test_short_version_is_padded(self):
        self.assertEqual(versioning.file_version("1.2", 0), (1, 2, 0, 0))
        self.assertEqual(versioning.parse_version("2"), (2,))

    def test_fourth_number_wins_over_build(self):
        self.assertEqual(versioning.file_version("1.4.0.2", 7), (1, 4, 0, 2))
        self.assertEqual(versioning.file_version("1.3.0", 2), (1, 3, 0, 2))

    def test_build_number_is_not_negative(self):
        self.assertEqual(versioning.file_version("1.0.0", -5)[3], 0)


class RepoVersionInfoTests(unittest.TestCase):
    """Файл в репозитории не должен расходиться с __version__ и BUILD."""

    def test_version_info_matches_generator(self):
        path = Path(__file__).resolve().parents[1] / "version_info.txt"
        actual = path.read_text(encoding="utf-8").splitlines()
        expected = versioning.version_info_text(__version__, BUILD).splitlines()
        self.assertEqual(actual, expected)

    def test_numeric_and_string_fields_agree(self):
        text = Path(__file__).resolve().parents[1].joinpath("version_info.txt").read_text(
            encoding="utf-8")
        expected = versioning.file_version_text(__version__, BUILD)
        self.assertIn(f"filevers={versioning.file_version(__version__, BUILD)}", text)
        self.assertIn(f"prodvers={versioning.file_version(__version__, BUILD)}", text)
        self.assertEqual(text.count(f"'{expected}'"), 2)  # FileVersion и ProductVersion
        self.assertIn(f"HackicLab_{__version__}_windows_x64.exe", text)


if __name__ == "__main__":
    unittest.main()

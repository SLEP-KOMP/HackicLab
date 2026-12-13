"""Страница поддержки: ЮMoney для RU и DonationAlerts как второй способ."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.i18n import tr


class DonatePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def _page(self, lang: str):
        from hackiclab.ui.main_window import MainWindow

        previous = tr.current
        tr.set_lang(lang)
        self.addCleanup(tr.set_lang, previous)
        win = MainWindow()
        self.addCleanup(win.close)
        self.addCleanup(win.deleteLater)
        return win, win.page_donate

    def test_link_points_to_project_page(self):
        from hackiclab.ui.main_window import MainWindow

        self.assertEqual(MainWindow._DONATE_ALERTS_URL,
                         "https://www.donationalerts.com/r/hackiclab")

    def test_russian_page_has_both_methods(self):
        from PySide6.QtWidgets import QLabel, QPushButton
        win, page = self._page("ru")
        labels = [w.text() for w in page.findChildren(QLabel)]
        buttons = [b.text() for b in page.findChildren(QPushButton)]
        self.assertTrue(any(win._DONATE_WALLET in text for text in labels))
        self.assertIn(tr.t("donate.da_button"), buttons)

    def test_fee_is_paid_by_author(self):
        """Комиссию платит автор — одна фраза, без повторов процентов."""
        from PySide6.QtWidgets import QLabel, QPushButton
        _win, page = self._page("ru")
        labels = " ".join(w.text() for w in page.findChildren(QLabel))
        buttons = " ".join(b.text() for b in page.findChildren(QPushButton))
        self.assertIn(tr.t("donate.hero_fee_note"), labels)
        self.assertNotIn("3%", labels)
        self.assertNotIn("1%", labels)
        # В кнопке перевода стоит выбранная сумма, а не «комиссия».
        self.assertIn(
            tr.t("donate.pay_amount").format(amount="1 200"), buttons)
        self.assertNotIn("Комиссия 12", labels)

    def test_no_duplicate_explainer_blocks(self):
        """«Зачем это нужно» и «Как это работает» дублировали страницу."""
        from PySide6.QtWidgets import QLabel
        _win, page = self._page("ru")
        labels = " ".join(w.text() for w in page.findChildren(QLabel))
        self.assertNotIn("Зачем это нужно", labels)
        self.assertNotIn("Как это работает", labels)

    def test_logos_are_visible(self):
        """Логотипы ЮMoney, МИР и СБП действительно нарисованы."""
        from PySide6.QtWidgets import QLabel
        _win, page = self._page("ru")
        shown = [w for w in page.findChildren(QLabel)
                 if not w.pixmap().isNull()]
        self.assertGreaterEqual(len(shown), 3)
        labels = " ".join(w.text() for w in page.findChildren(QLabel))
        self.assertIn(tr.t("donate.logos_note"), labels)

    def test_english_page_has_only_donation_alerts(self):
        from PySide6.QtWidgets import QLabel, QPushButton
        win, page = self._page("en")
        labels = [w.text() for w in page.findChildren(QLabel)]
        buttons = [b.text() for b in page.findChildren(QPushButton)]
        self.assertFalse(any(win._DONATE_WALLET in text for text in labels))
        self.assertIn(tr.t("donate.da_button"), buttons)
        # Калькулятор ЮMoney в английском интерфейсе не строится — расчёт
        # комиссии должен молча выйти, а не упасть.
        win._donate_recalc()


if __name__ == "__main__":
    unittest.main()

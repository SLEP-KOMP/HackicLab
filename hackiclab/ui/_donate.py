"""Миксин DonateMixin: методы главного окна (donate).

Выделено из ``main_window.py``; поведение не менялось.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import (
    QDesktopServices,
    QGuiApplication,
    QPixmap,
)
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ..i18n import tr
from ._common import _h2, _muted


class DonateMixin:
    def _asset(self, *parts) -> Path:
        """Путь к ассету пакета — работает и в собранном EXE.

        В onefile-сборке ``__file__`` модуля из PYZ бывает относительным,
        поэтому базой служит ``sys._MEIPASS``.
        """
        bundled = getattr(sys, "_MEIPASS", None)
        if bundled:
            base = Path(bundled) / "hackiclab" / "assets"
        else:
            base = Path(__file__).resolve().parents[2] / "hackiclab" / "assets"
        return base / Path(*parts)
    def _logo_pixmap(self, name: str, height: int) -> QPixmap:
        pix = QPixmap(str(self._asset("brands", name)))
        if pix.isNull():
            return pix
        scaled = pix.scaledToHeight(height * 2, Qt.TransformationMode.SmoothTransformation)
        scaled.setDevicePixelRatio(2.0)
        return scaled
    def _build_donate(self):
        """Вкладка «Поддержать проект»: акцентный блок, суммы, способы оплаты.

        Для русской локализации основной способ — ЮMoney, а DonationAlerts идёт
        дополнительным. Для остальных языков (в том числе зарубежных) остаётся
        только DonationAlerts — он принимает международные карты.
        """
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(28, 24, 28, 24)
        self._page_header(page, v, "donate.title", "donate.subtitle")

        yoomoney = str(tr.current).startswith("ru")

        v.addWidget(self._build_donate_hero(page, yoomoney))

        why = self._card(page)
        wv = QVBoxLayout(why)
        wv.addWidget(_h2(page, tr.t("donate.why_title")))
        why_text = _muted(page, tr.t("donate.why_text"))
        why_text.setWordWrap(True)
        wv.addWidget(why_text)
        v.addWidget(why)

        if yoomoney:
            v.addWidget(self._build_donate_yoomoney(page))
            v.addWidget(self._build_donate_methods(page))

        # DonationAlerts: для RU — дополнительный способ; для остальных языков
        # это единственный способ и он уже показан кнопкой в верхнем блоке.
        if yoomoney:
            v.addWidget(self._build_donate_alerts(page))

        v.addWidget(self._build_donate_use(page))
        v.addWidget(self._build_donate_steps(page))
        v.addWidget(self._build_donate_author(page))

        legal = self._card(page)
        lv = QVBoxLayout(legal)
        legal_text = _muted(page, tr.t("donate.legal"))
        legal_text.setWordWrap(True)
        lv.addWidget(legal_text)
        v.addWidget(legal)

        thanks = _muted(page, tr.t("donate.author_thanks"))
        thanks.setWordWrap(True)
        v.addWidget(thanks)
        v.addStretch(1)

        self._donate_recalc()
        return page

    def _build_donate_hero(self, page, yoomoney: bool) -> QFrame:
        """Крупный акцентный блок с призывом и основной кнопкой."""
        hero = QFrame(page)
        hero.setObjectName("donateHero")
        hv = QVBoxLayout(hero)
        hv.setContentsMargins(22, 20, 22, 20)
        hv.setSpacing(10)

        title = QLabel(tr.t("donate.hero_title"))
        title.setObjectName("donateHeroTitle")
        title.setWordWrap(True)
        hv.addWidget(title)

        text = QLabel(tr.t("donate.hero_text"))
        text.setObjectName("donateHeroText")
        text.setWordWrap(True)
        hv.addWidget(text)

        badges = QHBoxLayout()
        badges.setSpacing(8)
        for key in ("donate.badge_once", "donate.badge_nosub",
                    "donate.badge_transparent"):
            badge = QLabel(tr.t(key))
            badge.setObjectName("donateBadge")
            badges.addWidget(badge)
        badges.addStretch()
        hv.addLayout(badges)

        cta = QHBoxLayout()
        cta.setSpacing(8)
        if yoomoney:
            primary = QPushButton(tr.t("donate.pay"))
            primary.clicked.connect(self._open_donate)
            cta.addWidget(primary)
            copy = QPushButton(tr.t("donate.copy"))
            copy.setObjectName("ghost")
            copy.clicked.connect(self._copy_wallet)
            cta.addWidget(copy)
        else:
            primary = QPushButton(tr.t("donate.da_button"))
            primary.clicked.connect(self._open_donationalerts)
            cta.addWidget(primary)
        cta.addStretch()
        hv.addLayout(cta)

        note = QLabel(tr.t("donate.hero_note"))
        note.setObjectName("donateHeroText")
        note.setWordWrap(True)
        hv.addWidget(note)
        return hero

    def _build_donate_methods(self, page) -> QFrame:
        """Способы оплаты ЮMoney с логотипами и пояснением про зарубеж."""
        methods = self._card(page)
        mv = QVBoxLayout(methods)
        mv.addWidget(_h2(page, tr.t("donate.methods_title")))

        strip = QFrame(page)
        strip.setObjectName("logoStrip")
        strip.setFixedHeight(44)
        policy = strip.sizePolicy()
        policy.setHorizontalPolicy(policy.Policy.Maximum)
        strip.setSizePolicy(policy)
        sl = QHBoxLayout(strip)
        sl.setContentsMargins(16, 0, 16, 0)
        sl.setSpacing(22)
        for name, height in (("yoomoney.png", 20), ("mir.png", 18), ("sbp.png", 19)):
            lbl = QLabel()
            pix = self._logo_pixmap(name, height)
            if not pix.isNull():
                lbl.setPixmap(pix)
            sl.addWidget(lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        logo_row = QHBoxLayout()
        logo_row.addWidget(strip, 0, Qt.AlignmentFlag.AlignLeft)
        logo_row.addStretch()
        mv.addLayout(logo_row)

        for key in ("donate.methods_text", "donate.limits_text"):
            lbl = _muted(page, tr.t(key))
            lbl.setWordWrap(True)
            mv.addWidget(lbl)

        intl = _h2(page, tr.t("donate.intl_title"))
        mv.addWidget(intl)
        intl_text = _muted(page, tr.t("donate.intl_text"))
        intl_text.setWordWrap(True)
        mv.addWidget(intl_text)

        logos = _muted(page, tr.t("donate.logos_note"))
        logos.setWordWrap(True)
        mv.addWidget(logos)
        return methods

    def _build_donate_alerts(self, page) -> QFrame:
        """Карточка DonationAlerts как дополнительного способа (RU)."""
        da = self._card(page)
        dv = QVBoxLayout(da)
        dv.addWidget(_h2(page, tr.t("donate.da_title")))
        da_text = _muted(page, tr.t("donate.da_text"))
        da_text.setWordWrap(True)
        dv.addWidget(da_text)
        da_row = QHBoxLayout()
        da_btn = QPushButton(tr.t("donate.da_button"))
        da_btn.clicked.connect(self._open_donationalerts)
        da_row.addWidget(da_btn)
        da_row.addStretch()
        dv.addLayout(da_row)
        return da

    def _build_donate_use(self, page) -> QFrame:
        use = self._card(page)
        uv = QVBoxLayout(use)
        uv.addWidget(_h2(page, tr.t("donate.use_title")))
        for key in ("donate.use1", "donate.use2", "donate.use3", "donate.use4"):
            item = QLabel("✓  " + tr.t(key))
            item.setObjectName("donateStep")
            item.setWordWrap(True)
            uv.addWidget(item)
        return use

    def _build_donate_steps(self, page) -> QFrame:
        steps = self._card(page)
        sv = QVBoxLayout(steps)
        sv.addWidget(_h2(page, tr.t("donate.steps_title")))
        for number, key in enumerate(
                ("donate.step1", "donate.step2", "donate.step3"), start=1):
            row = QHBoxLayout()
            num = QLabel(str(number))
            num.setObjectName("donateStepNum")
            num.setFixedSize(26, 26)
            num.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(num)
            txt = _muted(page, tr.t(key))
            txt.setWordWrap(True)
            row.addWidget(txt, 1)
            sv.addLayout(row)
        return steps

    def _build_donate_author(self, page) -> QFrame:
        card = self._card(page)
        av = QVBoxLayout(card)
        role = _muted(page, tr.t("donate.author_role"))
        role.setWordWrap(True)
        av.addWidget(role)
        quote = QLabel("«" + tr.t("donate.author_quote") + "»")
        quote.setObjectName("donateHeroText")
        quote.setWordWrap(True)
        av.addWidget(quote)
        return card

    def _build_donate_yoomoney(self, page) -> QFrame:
        """Карточка ЮMoney: суммы-плитки, своя сумма, кошелёк (только RU)."""
        form = self._card(page)
        fv = QVBoxLayout(form)
        fv.addWidget(_h2(page, tr.t("donate.amount_title")))
        hint = _muted(page, tr.t("donate.amount_hint"))
        hint.setWordWrap(True)
        fv.addWidget(hint)

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        self.donate_group = QButtonGroup(self)
        for index, (amount, note_key) in enumerate((
                (300, "donate.tier1"),
                (600, "donate.tier2"),
                (1200, "donate.tier3"),
                (3000, "donate.tier4"),
                (5000, "donate.tier5"),
        )):
            tier = QPushButton(f"{amount} ₽\n{tr.t(note_key)}")
            tier.setObjectName("donateTier")
            tier.setCheckable(True)
            tier.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            tier.setProperty("amount", amount)
            tier.setCursor(Qt.CursorShape.PointingHandCursor)
            tier.clicked.connect(
                lambda _=False, a=amount: self.donate_amount.setValue(a))
            self.donate_group.addButton(tier)
            grid.addWidget(tier, index // 3, index % 3)
        for col in range(3):
            grid.setColumnStretch(col, 1)
        fv.addLayout(grid)

        amount_row = QHBoxLayout()
        amount_row.addWidget(_h2(page, tr.t("donate.amount_custom")))
        self.donate_amount = QSpinBox()
        self.donate_amount.setRange(100, 100000)
        self.donate_amount.setSingleStep(100)
        self.donate_amount.setSuffix(" ₽")
        self.donate_amount.setValue(1200)
        self.donate_amount.valueChanged.connect(self._donate_recalc)
        amount_row.addWidget(self.donate_amount, 1)
        fv.addLayout(amount_row)

        self.donate_fee = _muted(page, "")
        self.donate_fee.setWordWrap(True)
        fv.addWidget(self.donate_fee)
        self.donate_limit = _muted(page, "")
        self.donate_limit.setWordWrap(True)
        fv.addWidget(self.donate_limit)

        wallet_row = QHBoxLayout()
        wallet_row.addWidget(_h2(page, tr.t("donate.wallet")))
        self.donate_wallet = QLabel(self._DONATE_WALLET)
        self.donate_wallet.setObjectName("kv")
        self.donate_wallet.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        wallet_row.addWidget(self.donate_wallet, 1)
        fv.addLayout(wallet_row)

        btns = QHBoxLayout()
        pay = QPushButton(tr.t("donate.pay"))
        pay.clicked.connect(self._open_donate)
        copy = QPushButton(tr.t("donate.copy"))
        copy.setObjectName("ghost")
        copy.clicked.connect(self._copy_wallet)
        btns.addWidget(pay)
        btns.addWidget(copy)
        btns.addStretch()
        fv.addLayout(btns)
        return form

    def _donate_recalc(self, *_args):
        """Считает комиссию и подсказывает про лимит в один перевод."""
        spin = getattr(self, "donate_amount", None)
        if spin is None:
            return  # английский интерфейс: карточек ЮMoney нет
        amount = spin.value()
        fee = 0 if amount >= 4000 else max(1, round(amount * 0.01))
        self.donate_fee.setText(
            tr.t("donate.fee_free") if fee == 0
            else tr.t("donate.fee_percent").format(fee=fee))
        over = amount > 15000
        self.donate_limit.setText(
            tr.t("donate.limit_over") if over else tr.t("donate.limit_ok"))
        wanted = "warn" if over else "muted"
        if self.donate_limit.objectName() != wanted:
            self.donate_limit.setObjectName(wanted)
            self.donate_limit.style().unpolish(self.donate_limit)
            self.donate_limit.style().polish(self.donate_limit)
        for btn in self.donate_group.buttons():
            value = btn.property("amount")
            if isinstance(value, int) and btn.isChecked() != (value == amount):
                btn.blockSignals(True)
                btn.setChecked(value == amount)
                btn.blockSignals(False)
    def _open_donate(self):
        QDesktopServices.openUrl(QUrl(self._DONATE_URL))
    def _open_donationalerts(self):
        QDesktopServices.openUrl(QUrl(self._DONATE_ALERTS_URL))
    def _copy_wallet(self):
        QGuiApplication.clipboard().setText(self._DONATE_WALLET)
        text = tr.t("donate.copied").format(wallet=self._DONATE_WALLET)
        self.statusBar().showMessage(text, 5000)
        self._toast(text)

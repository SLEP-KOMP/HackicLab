"""Миксин DonateMixin: методы главного окна (donate).

Выделено из ``main_window.py``; поведение не менялось.

Страница поддержки собрана так, чтобы у человека не возникало ощущения
«с меня ещё и комиссию берут»: главный акцент — что комиссию сервиса
платит автор проекта, а переводящий отдаёт ровно выбранную сумму.
Кнопки ЮMoney стоят рядом с суммами, а не в шапке: сначала выбор суммы,
потом действие.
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

    @staticmethod
    def _money(amount: int) -> str:
        """₽-сумма с пробелом между разрядами: 10 000 ₽ вместо 10000 ₽."""
        return f"{int(amount):,}".replace(",", " ")

    # --- сборка страницы -------------------------------------------------

    def _build_donate(self):
        """Вкладка «Поддержать проект»: шапка, суммы, способы оплаты.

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
        v.addWidget(self._build_donate_why(page))
        if yoomoney:
            v.addWidget(self._build_donate_amount(page))
        v.addWidget(self._build_donate_methods(page, yoomoney))
        v.addWidget(self._build_donate_alerts(page, show_button=yoomoney))
        v.addWidget(self._build_donate_use(page))
        v.addWidget(self._build_donate_steps(page))
        v.addWidget(self._build_donate_author(page))

        legal = self._card(page)
        lv = QVBoxLayout(legal)
        lv.addWidget(_muted(page, tr.t("donate.legal")))
        v.addWidget(legal)

        thanks = _muted(page, tr.t("donate.author_thanks"))
        v.addWidget(thanks)
        v.addStretch(1)

        self._donate_recalc()
        return page

    def _build_donate_hero(self, page, yoomoney: bool) -> QFrame:
        """Акцентный блок: зачем поддерживать и что комиссию платим мы."""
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

        # Главное возражение снимаем прямо здесь, до сумм и кнопок.
        fee_note = QLabel(tr.t("donate.hero_fee_note"))
        fee_note.setObjectName("donateHeroNote")
        fee_note.setWordWrap(True)
        hv.addWidget(fee_note)

        if not yoomoney:
            cta = QHBoxLayout()
            cta.setSpacing(8)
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

    def _build_donate_why(self, page) -> QFrame:
        why = self._card(page)
        wv = QVBoxLayout(why)
        wv.addWidget(_h2(page, tr.t("donate.why_title")))
        wv.addWidget(_muted(page, tr.t("donate.why_text")))
        return why

    def _build_donate_amount(self, page) -> QFrame:
        """Суммы, своя сумма и кнопки ЮMoney — в одной карточке (только RU)."""
        form = self._card(page)
        fv = QVBoxLayout(form)
        fv.addWidget(_h2(page, tr.t("donate.amount_title")))
        fv.addWidget(_muted(page, tr.t("donate.amount_hint")))

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        self.donate_group = QButtonGroup(self)
        for index, (amount, note_key, icon) in enumerate((
                (300, "donate.tier1", "☕"),
                (600, "donate.tier2", "🧪"),
                (1200, "donate.tier3", "🖥"),
                (3000, "donate.tier4", "💻"),
                (5000, "donate.tier5", "🧩"),
                (10000, "donate.tier6", "❤"),
        )):
            tier = QPushButton(f"{icon}  {self._money(amount)} ₽\n{tr.t(note_key)}")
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
        amount_row.setSpacing(10)
        custom_label = QLabel(tr.t("donate.amount_custom"))
        custom_label.setWordWrap(False)
        amount_row.addWidget(custom_label)
        self.donate_amount = QSpinBox()
        self.donate_amount.setRange(100, 100000)
        self.donate_amount.setSingleStep(100)
        self.donate_amount.setSuffix(" ₽")
        self.donate_amount.setGroupSeparatorShown(True)
        self.donate_amount.setValue(1200)
        self.donate_amount.valueChanged.connect(self._donate_recalc)
        amount_row.addWidget(self.donate_amount, 1)
        fv.addLayout(amount_row)

        # Действие сразу под суммой: выбрал сумму — перевёл.
        action = QHBoxLayout()
        action.setSpacing(8)
        self.donate_pay = QPushButton(tr.t("donate.pay_amount").format(amount=""))
        self.donate_pay.setObjectName("donatePay")
        self.donate_pay.setCursor(Qt.CursorShape.PointingHandCursor)
        self.donate_pay.clicked.connect(self._open_donate)
        action.addWidget(self.donate_pay)
        copy = QPushButton(tr.t("donate.copy"))
        copy.setObjectName("ghost")
        copy.setCursor(Qt.CursorShape.PointingHandCursor)
        copy.clicked.connect(self._copy_wallet)
        action.addWidget(copy)
        action.addStretch()
        fv.addLayout(action)

        self.donate_wallet_line = _muted(page, "")
        fv.addWidget(self.donate_wallet_line)

        self.donate_fee = QLabel("")
        self.donate_fee.setObjectName("donateNote")
        self.donate_fee.setWordWrap(True)
        fv.addWidget(self.donate_fee)

        self.donate_limit = _muted(page, "")
        fv.addWidget(self.donate_limit)
        return form

    def _build_donate_methods(self, page, yoomoney: bool) -> QFrame:
        """Способы оплаты плитками: карты, СБП, кошелёк — с логотипами."""
        methods = self._card(page)
        mv = QVBoxLayout(methods)
        mv.addWidget(_h2(page, tr.t("donate.methods_title")))

        if yoomoney:
            tiles = (
                ("donate.method_wallet_title", "donate.method_wallet_note",
                 "yoomoney.png", 18),
                ("donate.method_cards_title", "donate.method_cards_note",
                 "mir.png", 16),
                ("donate.method_sbp_title", "donate.method_sbp_note",
                 "sbp.png", 18),
            )
        else:
            tiles = (
                ("donate.method_cards_title", "donate.method_cards_note",
                 "", 0),
                ("donate.method_sbp_title", "donate.method_sbp_note",
                 "sbp.png", 18),
                ("donate.method_wallet_title", "donate.method_wallet_note",
                 "yoomoney.png", 18),
            )

        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        for column, (title_key, note_key, logo, logo_h) in enumerate(tiles):
            grid.addWidget(
                self._donate_tile(page, title_key, note_key, logo, logo_h),
                0, column)
            grid.setColumnStretch(column, 1)
        mv.addLayout(grid)

        for key in ("donate.methods_note", "donate.limits_text", "donate.logos_note"):
            mv.addWidget(_muted(page, tr.t(key)))
        return methods

    def _donate_tile(self, page, title_key: str, note_key: str,
                     logo: str, logo_h: int) -> QFrame:
        """Плитка одного способа оплаты: логотип, название, пояснение."""
        tile = QFrame(page)
        tile.setObjectName("donateMethod")
        tv = QVBoxLayout(tile)
        tv.setContentsMargins(14, 12, 14, 12)
        tv.setSpacing(4)

        picture = QLabel()
        picture.setFixedHeight(22)
        if logo:
            pix = self._logo_pixmap(logo, logo_h)
            if not pix.isNull():
                picture.setPixmap(pix)
        tv.addWidget(picture)

        name = QLabel(tr.t(title_key))
        name.setObjectName("donateMethodTitle")
        name.setWordWrap(True)
        tv.addWidget(name)

        note = QLabel(tr.t(note_key))
        note.setObjectName("donateMethodText")
        note.setWordWrap(True)
        tv.addWidget(note)
        tv.addStretch(1)
        return tile

    def _build_donate_alerts(self, page, show_button: bool = True) -> QFrame:
        """Карточка про DonationAlerts: карты за пределами России."""
        da = self._card(page)
        dv = QVBoxLayout(da)
        dv.addWidget(_h2(page, tr.t("donate.da_title")))
        dv.addWidget(_muted(page, tr.t("donate.da_text")))
        if show_button:
            da_row = QHBoxLayout()
            da_btn = QPushButton(tr.t("donate.da_button"))
            da_btn.setCursor(Qt.CursorShape.PointingHandCursor)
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
            row.addWidget(_muted(page, tr.t(key)), 1)
            sv.addLayout(row)
        return steps

    def _build_donate_author(self, page) -> QFrame:
        card = self._card(page)
        av = QVBoxLayout(card)
        av.addWidget(_muted(page, tr.t("donate.author_role")))
        quote = QLabel("«" + tr.t("donate.author_quote") + "»")
        quote.setObjectName("donateHeroText")
        quote.setWordWrap(True)
        av.addWidget(quote)
        return card

    # --- поведение -------------------------------------------------------

    def _donate_recalc(self, *_args):
        """Обновляет подписи под выбранную сумму; комиссию считает не пользователь.

        Раньше здесь показывалась «комиссия 12 ₽», из-за чего казалось, что к
        переводу добавляется сбор. На деле ЮMoney удерживает процент из суммы
        перевода, поэтому пользователь платит ровно выбранное, и об этом
        написано прямым текстом.
        """
        spin = getattr(self, "donate_amount", None)
        if spin is None:
            return  # английский интерфейс: карточек ЮMoney нет
        amount = spin.value()
        money = self._money(amount)
        pay = getattr(self, "donate_pay", None)
        if pay is not None:
            pay.setText(tr.t("donate.pay_amount").format(amount=money))
        if getattr(self, "donate_wallet_line", None) is not None:
            self.donate_wallet_line.setText(
                tr.t("donate.wallet_line").format(wallet=self._DONATE_WALLET))
        if getattr(self, "donate_fee", None) is not None:
            self.donate_fee.setText(
                tr.t("donate.fee_details").format(amount=money))
        if getattr(self, "donate_limit", None) is not None:
            over = amount > 15000
            self.donate_limit.setText(
                tr.t("donate.limit_over") if over else tr.t("donate.limit_ok"))
            wanted = "warn" if over else "muted"
            if self.donate_limit.objectName() != wanted:
                self.donate_limit.setObjectName(wanted)
                self.donate_limit.style().unpolish(self.donate_limit)
                self.donate_limit.style().polish(self.donate_limit)
        group = getattr(self, "donate_group", None)
        if group is not None:
            for btn in group.buttons():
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

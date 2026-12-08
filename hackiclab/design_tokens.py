"""Дизайн-токены HackicLab: отступы, радиусы, типографика, длительности.

Один источник правды для QSS (``hackiclab/themes.py``) и компонентов
(``hackiclab/ui/components.py``). Числа здесь не случайные: шкала кратна 4,
радиусы — 6/10/14/18, кегли подобраны под Segoe UI Variable.

Правило: новые отступы и радиусы в интерфейсе берутся отсюда, а не
вписываются числами по месту — иначе страницы снова разъедутся.
"""

from __future__ import annotations

import os

# --- Отступы (кратны 4) ---
SPACE_XS = 4
SPACE_S = 8
SPACE_M = 12
SPACE_L = 16
SPACE_XL = 20
SPACE_2XL = 24
SPACE_3XL = 32

#: Поля страницы: контент не прилипает к краям и к сайдбару.
PAGE_MARGINS = (SPACE_2XL, SPACE_2XL, SPACE_2XL, SPACE_2XL)
#: Поля карточки: чуть плотнее по вертикали, чтобы текст дышал ровно.
CARD_MARGINS = (SPACE_L, SPACE_L - 2, SPACE_L, SPACE_L - 2)
CARD_SPACING = SPACE_S + 2
#: Ширина читаемой колонки на широком окне.
CONTENT_MAX_WIDTH = 1180

# --- Радиусы ---
RADIUS_S = 6
RADIUS_M = 10
RADIUS_L = 14
RADIUS_XL = 18
RADIUS_PILL = 15

# --- Типографика (px) ---
FONT_SMALL = 11
FONT_MUTED = 12
FONT_BODY = 13
FONT_H2 = 14
FONT_H1 = 26
FONT_TILE = 20
FONT_LOGO = 21

# --- Анимации (мс) ---
DURATION_FAST = 120
DURATION = 180
DURATION_SLOW = 260


def animations_enabled() -> bool:
    """Можно ли анимировать: в offscreen-тестах и при явном отключении — нет."""
    if os.environ.get("HACKICLAB_NO_ANIMATIONS"):
        return False
    platform = (os.environ.get("QT_QPA_PLATFORM") or "").lower()
    return platform not in ("offscreen", "minimal")

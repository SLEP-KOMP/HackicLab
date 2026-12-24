"""Темы оформления HackicLab.

Темы строятся из палитр, а не из независимых QSS-простыней: так проще
добавлять новые оформления и подмешивать пользовательский фон.

- ``system`` — следует теме Windows (реестр AppsUseLightTheme);
- ``light`` / ``dark`` — базовые;
- ``custom`` — фирменная тема с возможностью подставить своё изображение
  (фон автоматически подстраивается под разрешение окна в cover-режиме);
- ``aqua``, ``graphite``, ``sonoma``, ``bigsur``, ``midnight``,
  ``spacegray``, ``sequoia`` — встроенные оформления в духе macOS: свои
  поверхности, градиенты и акценты, без ассетов Apple.
"""

from __future__ import annotations

import hashlib
import os
import sys
import tempfile
from dataclasses import dataclass, replace

from .design_tokens import (
    FONT_BODY,
    FONT_H1,
    FONT_H2,
    FONT_MUTED,
    FONT_TILE,
    RADIUS_L,
    RADIUS_M,
    RADIUS_PILL,
)


@dataclass(frozen=True)
class Palette:
    name: str
    bg: str
    panel: str
    border: str
    text: str
    muted: str
    accent: str
    accent_hover: str
    accent_text: str
    input_bg: str
    code_bg: str
    hover: str
    gradient: str = ""          # градиент для кнопок и выделения
    surface: str = ""           # фон карточек
    window: str = ""            # фон рабочей области (можно градиент)
    ok: str = "#16a34a"
    warn: str = "#d97706"
    danger: str = "#dc2626"


DARK = Palette(
    "dark", "#14151f", "#0f1018", "#2b2d3d", "#e6e8f2", "#8d92a8",
    "#8b5cf6", "#a78bfa", "#0b0d12", "#12131c", "#0d0e15", "#232537",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #7c5cff, stop:1 #b06cff)",
    surface="#1b1c29",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #161724, stop:1 #101119)",
    ok="#4ade80", warn="#fbbf24", danger="#fb7185",
)

LIGHT = Palette(
    "light", "#f2f4f8", "#ffffff", "#dde1e9", "#14161c", "#62687a",
    "#6d4bff", "#8568ff", "#ffffff", "#ffffff", "#f7f8fb", "#e6e9f0",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #6d4bff, stop:1 #9a6bff)",
    surface="#ffffff",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #f7f9fc, stop:1 #eef1f7)",
    ok="#15803d", warn="#b45309", danger="#be123c",
)

CUSTOM = Palette(
    "custom", "#0f172a", "#0b1120", "#1e293b", "#e2e8f0", "#7c8aa5",
    "#06b6d4", "#22d3ee", "#ffffff", "#0b1120", "#0b1120", "#1e293b",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #06b6d4, stop:1 #8b5cf6)",
    surface="#111c33",
    window="qlineargradient(x1:0,y1:0,x2:0.7,y2:1, stop:0 #0d1628, stop:1 #0a101f)",
    ok="#34d399", warn="#fbbf24", danger="#fb7185",
)

AQUA = Palette(
    "aqua", "#eaf2fb", "#ffffff", "#cbdcee", "#0d2238", "#526784",
    "#0a84ff", "#3d9bff", "#0b0d12", "#ffffff", "#f5f9fd", "#dbe8f4",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0a84ff, stop:1 #40c8e0)",
    surface="#ffffff",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #f2f8ff, stop:1 #e3eefb)",
    ok="#0f766e", warn="#b45309", danger="#be123c",
)

GRAPHITE = Palette(
    "graphite", "#16171b", "#0f1014", "#34373f", "#edeef2", "#9a9ea9",
    "#b9becb", "#d3d7df", "#101114", "#1c1e23", "#121317", "#24262c",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #8b909c, stop:1 #c9ced8)",
    surface="#202228",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #191a1f, stop:1 #121317)",
    ok="#5eead4", warn="#fcd34d", danger="#fda4af",
)

SONOMA = Palette(
    "sonoma", "#170f1d", "#1f1426", "#46304f", "#f8eef4", "#b9a2b4",
    "#ff6fae", "#ff8fc2", "#2b0f1c", "#2a1a33", "#180f1d", "#31203a",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #ff6fae, stop:1 #ffa14a)",
    surface="#2a1a33",
    window="qlineargradient(x1:0,y1:0,x2:0.7,y2:1, stop:0 #1d1224, stop:1 #241430)",
    ok="#86efac", warn="#fde68a", danger="#fda4af",
)

BIGSUR = Palette(
    "bigsur", "#071022", "#0a1529", "#24355e", "#e8eefc", "#93a4c9",
    "#4f8cff", "#7aa6ff", "#0b0d12", "#122043", "#0a1020", "#1b2647",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #4f8cff, stop:1 #9d6bff)",
    surface="#122043",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #0a1428, stop:1 #0b1731)",
    ok="#7dd3fc", warn="#fcd34d", danger="#fda4af",
)

MIDNIGHT = Palette(
    "midnight", "#0b1020", "#0e1429", "#232c45", "#e6ecf8", "#7f8db0",
    "#5b8bff", "#7fa6ff", "#0a0f1f", "#0d1326", "#0a0f1f", "#1c2740",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #5b8bff, stop:1 #9d6bff)",
    surface="#131a30",
    window="qlineargradient(x1:0,y1:0,x2:0.7,y2:1, stop:0 #0c1326, stop:1 #101b36)",
    ok="#7dd3fc", warn="#fcd34d", danger="#fda4af",
)

SPACEGRAY = Palette(
    "spacegray", "#14161a", "#16181d", "#2c2f36", "#eceef1", "#9aa0aa",
    "#8a919c", "#aab0ba", "#14161a", "#1b1d23", "#121418", "#24262c",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #7c838e, stop:1 #b6bcc6)",
    surface="#1c1f25",
    window="qlineargradient(x1:0,y1:0,x2:0.6,y2:1, stop:0 #16181d, stop:1 #121418)",
    ok="#7dd3fc", warn="#fcd34d", danger="#fda4af",
)

SEQUOIA = Palette(
    "sequoia", "#0a1626", "#0c1c33", "#1f3452", "#e9f0fa", "#8ba1c4",
    "#3f8cff", "#6aa6ff", "#07111f", "#0e1f38", "#0a1522", "#182940",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #3f8cff, stop:1 #5fd0f0)",
    surface="#11233c",
    window="qlineargradient(x1:0,y1:0,x2:0.7,y2:1, stop:0 #0a1a2e, stop:1 #0e2440)",
    ok="#7dd3fc", warn="#fcd34d", danger="#fda4af",
)

MONTEREY = Palette(
    "monterey", "#fbf3ec", "#ffffff", "#ecd9c8", "#3a2317", "#7a6453",
    "#f26b3a", "#ff8a5c", "#0b0d12", "#fffaf5", "#fbf1e8", "#f3e4d5",
    "qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #f2703e, stop:1 #ff9f6b)",
    surface="#fffaf5",
    window="qlineargradient(x1:0,y1:0,x2:0.7,y2:1, stop:0 #fdf4ec, stop:1 #f6e6d7)",
    ok="#0f766e", warn="#b45309", danger="#be123c",
)

PALETTES: dict[str, Palette] = {
    p.name: p for p in (DARK, LIGHT, CUSTOM, AQUA, GRAPHITE, SONOMA, BIGSUR,
                        MIDNIGHT, SPACEGRAY, SEQUOIA, MONTEREY)
}

#: Темы, которые можно выбрать плиткой. Порядок важен для интерфейса.
BUILTIN_THEMES: tuple[str, ...] = (
    "aqua", "graphite", "sonoma", "bigsur",
    "midnight", "spacegray", "sequoia", "monterey",
)
BASE_THEMES: tuple[str, ...] = ("system", "light", "dark")


def _hc_enabled() -> bool:
    """Включён ли режим высокой контрастности Windows.

    В этом режиме Windows подменяет системные цвета своей схемой, а
    ``AppsUseLightTheme`` продолжает показывать обычную тему приложений —
    из-за этого «системная» тема могла оказаться светлой на чёрной схеме.
    """
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Control Panel\Accessibility\HighContrast",
        ) as key:
            flags, _ = winreg.QueryValueEx(key, "Flags")
        return bool(int(flags) & 0x1)
    except Exception:
        return False


def _hc_scheme() -> str | None:
    """Схема высокой контрастности по цвету системного окна."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Control Panel\Colors",
        ) as key:
            value, _ = winreg.QueryValueEx(key, "Window")
        parts = [int(p) for p in str(value).split()[:3]]
        if len(parts) != 3:
            return None
        r, g, b = parts
        luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
        return "dark" if luminance < 128 else "light"
    except Exception:
        return None


def _hc_colors() -> dict[str, str]:
    """Цвета схемы высокой контрастности из реестра (Windows → hex).

    ``Control Panel\\Colors`` хранит значения в виде «R G B» через пробел.
    Если ключ недоступен или значение битое, подставляется классическая
    чёрно-жёлтая схема, а не цвета обычной темы: иначе интерфейс в режиме
    высокой контрастности снова станет нечитаемым.
    """
    defaults = {
        "Window": "0 0 0",
        "WindowText": "255 255 255",
        "ButtonFace": "0 0 0",
        "ButtonText": "255 255 255",
        "Highlight": "255 255 0",
        "HighlightedText": "0 0 0",
        "GrayText": "192 192 192",
        "HotTrackingColor": "0 0 255",
    }
    raw = dict(defaults)
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, r"Control Panel\Colors",
            ) as key:
                for name in defaults:
                    try:
                        value, _ = winreg.QueryValueEx(key, name)
                    except OSError:
                        continue
                    if isinstance(value, str) and len(value.split()) >= 3:
                        raw[name] = value
        except Exception:
            pass
    out: dict[str, str] = {}
    for name, value in raw.items():
        try:
            r, g, b = (max(0, min(255, int(p))) for p in value.split()[:3])
        except (TypeError, ValueError):
            r, g, b = (max(0, min(255, int(p)))
                       for p in defaults[name].split()[:3])
        out[name] = f"#{r:02x}{g:02x}{b:02x}"
    return out


def high_contrast() -> bool:
    """Публичная проверка режима высокой контрастности."""
    return _hc_enabled()


def hc_palette() -> Palette:
    """Палитра «системная высокая контрастность» на цветах Windows.

    Акцент берётся из Highlight/HighlightedText, поэтому кнопки и выделение
    совпадают с системными, а не с фирменными градиентами HackicLab.
    """
    c = _hc_colors()

    def _tint(color: str, alpha: float) -> str:
        return _rgba(color, alpha)

    highlight = c["Highlight"]
    return Palette(
        "hc",
        bg=c["Window"],
        panel=c["ButtonFace"],
        border=c["WindowText"],
        text=c["WindowText"],
        muted=c["GrayText"],
        accent=highlight,
        accent_hover=c["HotTrackingColor"],
        accent_text=c["HighlightedText"],
        input_bg=c["Window"],
        code_bg=c["Window"],
        hover=_tint(highlight, 0.28),
        gradient=highlight,
        surface=c["ButtonFace"],
        window=c["Window"],
        ok=c["WindowText"],
        warn=c["WindowText"],
        danger=c["WindowText"],
    )


def _apps_light() -> bool | None:
    """Значение AppsUseLightTheme из реестра (None, если недоступно)."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        ) as key:
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        return bool(int(value))
    except Exception:
        return None


def _qt_color_scheme() -> str | None:
    try:  # Qt 6.5+: реальная схема оформления
        from PySide6.QtGui import QGuiApplication
        hints = QGuiApplication.styleHints()
        name = getattr(hints.colorScheme(), "name", "").lower()
        if "light" in name:
            return "light"
        if "dark" in name:
            return "dark"
    except Exception:
        pass
    return None


def _palette_scheme() -> str | None:
    """Запасной вариант: светлый/тёмный цвет окна в текущей палитре Qt."""
    try:
        from PySide6.QtGui import QPalette
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if not isinstance(app, QApplication):
            return None
        color = app.palette().color(QPalette.ColorRole.Window)
        return "dark" if color.lightness() < 128 else "light"
    except Exception:
        return None


def _abgr_to_hex(value: int) -> str:
    """DWORD Windows в формате 0xAABBGGRR → «#rrggbb»."""
    v = int(value) & 0xFFFFFFFF
    r = v & 0xFF
    g = (v >> 8) & 0xFF
    b = (v >> 16) & 0xFF
    return f"#{r:02x}{g:02x}{b:02x}"


def system_accent() -> str:
    """Акцентный цвет оформления Windows как «#rrggbb» (или "" если нет).

    Windows хранит его в ``HKCU\\Software\\Microsoft\\Windows\\DWM`` в поле
    ``AccentColor`` (0xAABBGGRR). Значение меняется, когда пользователь
    выбирает другой акцент в «Персонализации».
    """
    if sys.platform != "win32":
        return ""
    try:
        import winreg
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\DWM",
        ) as key:
            value, _ = winreg.QueryValueEx(key, "AccentColor")
        return _abgr_to_hex(value)
    except Exception:
        return ""


def effective_accent(theme: str, user_accent: str = "") -> str:
    """Акцент, который реально применяется к теме.

    Явный выбор пользователя важнее всего. Если акцент не выбран (режим
    «Как в теме»), «Системная» берёт акцентный цвет Windows — так она
    повторяет оформление ОС полностью. В высокой контрастности акцент
    системный из палитры ``hc``, а остальные темы используют свой.
    """
    if user_accent:
        return user_accent
    if theme == "system" and not _hc_enabled():
        return system_accent()
    return ""


def detect_system_scheme() -> str:
    """Возвращает «light» или «dark» по настройке приложений Windows.

    Порядок: AppsUseLightTheme → схема Qt → фактическая палитра → тёмная по
    умолчанию. Контрастная тема обрабатывается отдельно в ``resolve``: она
    важнее light/dark, чтобы «Системная» совпадала с реальным оформлением ОС.
    """
    light = _apps_light()
    if light is not None:
        return "light" if light else "dark"
    return _qt_color_scheme() or _palette_scheme() or "dark"


def resolve(theme: str) -> str:
    """Имя темы → конкретная палитра.

    «Системная» повторяет текущее оформление ОС: при включённой контрастной
    теме Windows — палитра ``hc`` на её реальных цветах, иначе — светлая или
    тёмная схема из ``AppsUseLightTheme``. Явная тема ``hc`` тоже работает.
    """
    if theme == "system":
        return "hc" if _hc_enabled() else detect_system_scheme()
    return theme if theme in PALETTES or theme == "hc" else "dark"


def palette(theme: str) -> Palette:
    name = resolve(theme)
    if name == "hc":
        return hc_palette()
    return PALETTES.get(name, DARK)


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha:g})"


def _accent(p: Palette) -> str:
    return p.gradient or p.accent


def _accent_hover(p: Palette) -> str:
    return p.accent_hover


def tone(theme: str, level: str) -> tuple[str, str]:
    """Цвет текста и подложки для статуса: (текст, плашка)."""
    p = palette(theme)
    color = {"ok": p.ok, "warn": p.warn, "err": p.danger}.get(level, p.muted)
    return color, _rgba(color, 0.16)


def _blend(hex_color: str, other: str, amount: float) -> str:
    """Смешивает два цвета в пропорции ``amount`` (0 — первый, 1 — второй)."""

    def _rgb(value: str) -> tuple[int, int, int]:
        h = value.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

    a, b = _rgb(hex_color), _rgb(other)
    mixed = tuple(round(x + (y - x) * amount) for x, y in zip(a, b, strict=True))
    return "#" + "".join(f"{c:02x}" for c in mixed)


def _relative_luminance(color: str) -> float:
    """Относительная яркость sRGB-цвета для расчёта контраста WCAG."""
    h = color.lstrip("#")
    channels = []
    for i in (0, 2, 4):
        value = int(h[i:i + 2], 16) / 255
        channels.append(value / 12.92 if value <= 0.04045
                        else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast_ratio(a: str, b: str) -> float:
    hi, lo = sorted((_relative_luminance(a), _relative_luminance(b)),
                    reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def accent_text_on(color: str) -> str:
    """Цвет текста на акцентной плашке: выбираем максимальный контраст."""
    white, dark = "#ffffff", "#0b0d12"
    return (white if _contrast_ratio(white, color)
            >= _contrast_ratio(dark, color) else dark)


def with_accent(theme: str, accent: str) -> Palette:
    """Палитра темы с пользовательским акцентом (в HC акцент системный)."""
    p = palette(theme)
    if p.name == "hc" or not accent:
        return p
    try:
        hover = _blend(accent, "#ffffff", 0.16)
        return replace(
            p,
            accent=accent,
            accent_hover=hover,
            accent_text=accent_text_on(accent),
            gradient=(f"qlineargradient(x1:0,y1:0,x2:1,y2:1, "
                      f"stop:0 {accent}, stop:1 {hover})"),
        )
    except (ValueError, IndexError):
        return p


def build_qss(theme: str, background: str = "", accent: str = "") -> str:
    """Собирает QSS для темы. ``background`` — путь к картинке своей темы."""
    p = with_accent(theme, effective_accent(theme, accent))
    translucent = bool(background)
    bg = _rgba(p.bg, 0.88) if translucent else p.bg
    panel = _rgba(p.panel, 0.90) if translucent else p.panel
    surface = _rgba(p.surface or p.panel, 0.84) if translucent else (p.surface or p.panel)
    field = _rgba(p.input_bg, 0.86) if translucent else p.input_bg
    code = _rgba(p.code_bg, 0.90) if translucent else p.code_bg
    border = _rgba(p.border, 0.80) if translucent else p.border
    hover = _rgba(p.hover, 0.90) if translucent else p.hover
    # В высокой контрастности полупрозрачная подложка должна быть заметнее.
    soft_alpha = 0.36 if p.name == "hc" else 0.14
    soft_hover_alpha = 0.50 if p.name == "hc" else 0.22
    soft = _rgba(p.accent, soft_alpha)
    soft_hover = _rgba(p.accent, soft_hover_alpha)
    window = p.window or p.bg
    # При своём фоне рабочая область страницы становится прозрачной, чтобы
    # выбранная картинка была видна, а поверх неё лежит лёгкое затемнение —
    # иначе поверх яркой картинки текст читается плохо. Без фона страница
    # заливается обычным градиентом темы.
    if background:
        page_root_bg = "transparent"
        shell = _rgba(p.bg, 0.45)
    else:
        page_root_bg = window
        shell = "transparent"

    bg_image = ""
    if background:
        safe = background.replace("\\", "/").replace('"', '\\"')
        bg_image = (
            f'background-image: url("{safe}"); '
            "background-position: center; background-repeat: no-repeat;"
        )

    # В высокой контрастности кнопки Windows не заливаются акцентом: у них
    # поверхность ButtonFace, текст ButtonText и рамка, а подсветка при
    # наведении — системный Highlight с HighlightedText.
    hc_extra = ""
    if p.name == "hc":
        hc_extra = f"""
QPushButton {{
    background: {p.surface}; color: {p.text};
    border: 1px solid {p.text}; border-radius: 6px;
}}
QPushButton:hover, QPushButton:focus {{
    background: {p.accent}; color: {p.accent_text};
    border-color: {p.accent};
}}
QPushButton:pressed {{ background: {p.accent_hover}; color: {p.accent_text}; }}
QPushButton:disabled {{
    background: {p.surface}; color: {p.muted}; border-color: {p.muted};
}}
QPushButton#ghost, QPushButton#chip, QPushButton#optionCard,
QPushButton#cornerBtn, QPushButton#socialButton {{
    background: {p.surface}; color: {p.text}; border: 1px solid {p.text};
}}
QPushButton#ghost:hover, QPushButton#chip:hover, QPushButton#optionCard:hover,
QPushButton#cornerBtn:hover, QPushButton#cornerBtn:checked,
QPushButton#socialButton:hover, QPushButton#socialButton:focus,
QPushButton#ghost:focus, QPushButton#chip:focus, QPushButton#optionCard:focus,
QPushButton#cornerBtn:focus {{
    background: {p.accent}; color: {p.accent_text}; border-color: {p.accent};
}}
QPushButton#chip:checked, QPushButton#optionCard:checked {{
    background: {p.accent}; color: {p.accent_text}; border-color: {p.accent};
}}
QPushButton#optionCard:hover, QPushButton#optionCard:focus {{
    background: {hover}; color: {p.text}; border-color: {p.accent};
}}
QPushButton#optionCard:checked {{
    background: {soft}; color: {p.text}; border: 2px solid {p.accent};
}}
QLabel#donateHeroText, QLabel#donateMethodText {{ color: {p.text}; }}
"""

    return f"""
QWidget {{
    background-color: transparent;
    color: {p.text};
    font-family: 'Segoe UI Variable Text', 'Segoe UI';
    font-size: {FONT_BODY}px;
}}
QMainWindow, QDialog {{ background: {bg}; {bg_image} }}
#pageRoot {{ background: {page_root_bg}; }}
#pageShell {{ background: {shell}; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
#sidebar {{ background-color: {panel}; border-right: 1px solid {border}; }}
#sidebar QLabel#logo {{
    color: {p.text}; font-size: 21px; font-weight: 800;
    letter-spacing: 0.2px; padding: 18px 14px 2px 14px;
}}
#sidebar QLabel#sub {{ color: {p.muted}; font-size: 11px; padding: 0 14px 14px 14px; }}
#navList {{ background: transparent; border: none; outline: none; }}
#navList::item {{
    padding: 0 2px; margin: 1px 8px; border-radius: 9px;
    color: {p.muted}; font-size: 13px;
}}
#navList::item:hover {{ color: {p.text}; }}
#navList::item:selected {{
    background: {soft}; color: {p.text}; font-weight: 600;
}}
#navList[corner="true"]::item:selected {{
    background: transparent; color: {p.muted}; font-weight: 400;
}}
#navList::item:focus {{ outline: none; }}
#navList::item:disabled {{ color: {p.muted}; font-size: 10px; font-weight: 700; letter-spacing: 1px; }}
#navList QLabel#navTitle {{
    color: {p.text}; font-size: 13px; font-weight: 600; background: transparent;
}}
#navList QLabel#navSub {{
    color: {p.muted}; font-size: 11px; background: transparent;
}}
#stepChip {{
    color: {p.muted}; background: transparent; border: 1px solid {border};
    border-radius: 11px; padding: 4px 10px; font-size: 11px;
}}
#stepChip[active="true"] {{
    color: {p.accent_text}; background: {_accent(p)}; border-color: {_accent(p)};
    font-weight: 600;
}}
#stepChip:hover {{ border-color: {p.accent}; color: {p.text}; }}
QPushButton#optionCard {{
    text-align: left; padding: 12px 16px; background: {surface}; color: {p.text};
    border: 1px solid {border}; border-radius: 12px; font-weight: 500;
}}
QPushButton#optionCard:hover {{ border-color: {p.accent}; background: {hover}; }}
QPushButton#optionCard:focus {{ border-color: {p.accent}; background: {hover}; }}
QPushButton#optionCard:checked {{
    border: 2px solid {p.accent}; background: {soft}; font-weight: 600;
}}
QPushButton {{
    background: {_accent(p)}; color: {p.accent_text}; border: none;
    border-radius: 9px; padding: 9px 18px; font-weight: 600;
}}
QPushButton:hover {{ background: {_accent_hover(p)}; }}
QPushButton:pressed {{ background: {p.accent}; }}
QPushButton:focus {{ background: {_accent_hover(p)}; }}
QPushButton:disabled {{ background: {border}; color: {p.muted}; }}
QPushButton#ghost {{
    background: {surface}; border: 1px solid {border}; color: {p.text};
    padding: 8px 14px; font-weight: 500;
}}
QPushButton#ghost:hover {{ background: {hover}; border-color: {p.accent}; }}
QPushButton#ghost:focus {{ background: {hover}; border-color: {p.accent}; }}
QPushButton#ghost:disabled {{ background: transparent; color: {p.muted}; }}
QPushButton#socialButton {{
    background: {surface}; border: 1px solid {border}; color: {p.text};
    padding: 9px 16px; font-weight: 600; text-align: left;
}}
QPushButton#socialButton:hover {{ background: {hover}; border-color: {p.accent}; }}
QPushButton#socialButton:focus {{ background: {hover}; border-color: {p.accent}; }}
QPushButton#socialButton:pressed {{ background: {soft}; border-color: {p.accent}; }}
QPushButton#cornerBtn {{
    background: {surface}; color: {p.text}; border: 1px solid {border};
    border-radius: 8px; padding: 7px 4px; font-size: 12px; font-weight: 500;
    text-align: center;
}}
QPushButton#cornerBtn:hover {{ background: {hover}; border-color: {p.accent}; }}
QPushButton#cornerBtn:focus {{ border-color: {p.accent}; }}
QPushButton#cornerBtn:checked {{
    background: {soft}; border-color: {p.accent}; font-weight: 600;
}}
QPushButton#chip {{
    background: {p.input_bg}; border: 1px solid {border}; color: {p.text};
    border-radius: {RADIUS_PILL}px; padding: 6px 16px; font-size: {FONT_MUTED}px; font-weight: 600;
}}
QPushButton#chip:hover {{ border-color: {p.accent}; color: {p.accent}; background: {hover}; }}
QPushButton#chip:focus {{ border-color: {p.accent}; color: {p.accent}; }}
QFrame#logoStrip {{
    background: {surface}; border: 1px solid {border}; border-radius: 9px;
}}
QPushButton#chip:checked {{
    border-color: {p.accent}; color: {p.accent};
    background: {_rgba(p.accent, 0.14)};
}}
#card {{
    background: {surface}; border: 1px solid {border};
    border-radius: {RADIUS_L}px;
}}
QLabel#h1 {{ font-size: {FONT_H1}px; font-weight: 800; letter-spacing: -0.3px; color: {p.text}; }}
QLabel#aboutName {{ font-size: 28px; font-weight: 800; letter-spacing: -0.2px; color: {p.text}; }}
QLabel#aboutStat {{
    background: {_rgba(p.accent, 0.14)}; color: {p.accent};
    border: 1px solid {_rgba(p.accent, 0.38)}; border-radius: 10px;
    padding: 4px 11px; font-size: 12px; font-weight: 600;
}}
QLabel#tileValue {{ font-size: {FONT_TILE}px; font-weight: 700; color: {p.text}; }}
QLabel#h2 {{ font-size: {FONT_H2}px; font-weight: 700; color: {p.text}; letter-spacing: 0.2px; }}
QLabel#val {{ font-size: 13px; color: {p.text}; }}
QLabel#val[tone="ok"] {{ color: {p.ok}; }}
QLabel#val[tone="warn"] {{ color: {p.warn}; }}
QLabel#val[tone="err"] {{ color: {p.danger}; }}
QLabel#muted, QLabel#kv {{ color: {p.muted}; font-size: {FONT_MUTED}px; }}
QLabel#ok {{ color: {p.ok}; font-size: 12px; font-weight: 600; }}
QLabel#warn {{ color: {p.warn}; font-size: 12px; font-weight: 600; }}
QLabel#err {{ color: {p.danger}; font-size: 12px; font-weight: 600; }}
QLabel#badge {{
    border-radius: 9px; padding: 2px 9px; font-size: 11px; font-weight: 600;
}}
QLabel#badge[tone="ok"] {{ color: {p.ok}; background: {_rgba(p.ok, 0.16)}; }}
QLabel#badge[tone="warn"] {{ color: {p.warn}; background: {_rgba(p.warn, 0.16)}; }}
QLabel#badge[tone="err"] {{ color: {p.danger}; background: {_rgba(p.danger, 0.16)}; }}
QLabel#badge[tone="muted"] {{ color: {p.muted}; background: {_rgba(p.muted, 0.16)}; }}
QGroupBox {{
    background: {surface}; border: 1px solid {border}; border-radius: 12px;
    margin-top: 16px; padding: 14px 12px 12px 12px;
    font-size: 12px; font-weight: 700; color: {p.muted};
}}
QGroupBox::title {{ subcontrol-origin: margin; left: 14px; padding: 0 6px; }}
QProgressBar {{
    background: {_rgba(p.border, 0.6)}; border: none; border-radius: 5px;
    height: 6px; text-align: center; color: transparent;
}}
QProgressBar::chunk {{ background: {_accent(p)}; border-radius: 5px; }}
QFrame#appleCard {{
    background: {surface}; border: 1px solid {border}; border-radius: 16px;
}}
QLabel#applePercent {{
    font-size: 21px; font-weight: 800; letter-spacing: 1px; color: {p.text};
}}
QProgressBar#appleProgress {{
    background: {_rgba(p.border, 0.7)}; border: none; border-radius: 3px;
    height: 6px; text-align: center; color: transparent;
}}
QProgressBar#appleProgress::chunk {{ background: {_accent(p)}; border-radius: 3px; }}
QPlainTextEdit, QTextEdit, QTextBrowser {{
    background: {code}; border: 1px solid {border}; border-radius: 10px;
    color: {p.text}; font-family: 'Cascadia Code', 'Consolas', monospace;
    font-size: 12px; padding: 8px; selection-background-color: {p.accent};
}}
QListWidget {{
    background: {surface}; border: 1px solid {border}; border-radius: 10px;
    padding: 4px;
}}
QListWidget::item {{ padding: 8px 10px; border-radius: 8px; }}
QListWidget::item:hover {{ background: {hover}; }}
QListWidget::item:selected {{ background: {soft_hover}; color: {p.text}; }}
QListWidget#issueList::item {{ border-bottom: 1px solid {border}; padding: 6px 8px; }}
QTreeWidget, QTreeView, QTableWidget, QTableView {{
    background: {surface}; alternate-background-color: {code};
    border: 1px solid {border}; border-radius: 10px;
    color: {p.text}; selection-background-color: {soft_hover};
    selection-color: {p.text}; outline: none;
}}
QTreeWidget::item, QTableWidget::item {{ padding: 5px 8px; }}
QTreeWidget::item:hover, QTableWidget::item:hover {{ background: {hover}; }}
QTreeWidget::item:selected, QTableWidget::item:selected {{
    background: {soft_hover}; color: {p.text};
}}
QHeaderView::section {{
    background: {panel}; color: {p.muted}; border: none;
    border-bottom: 1px solid {border}; padding: 6px 8px;
    font-size: 12px; font-weight: 600;
}}
QHeaderView::section:first {{ border-top-left-radius: 9px; }}
QHeaderView::section:last {{ border-top-right-radius: 9px; }}
QTableCornerButton::section {{ background: {panel}; border: none; }}
QComboBox {{
    background: {field}; border: 1px solid {border}; border-radius: 9px;
    padding: 7px 12px; min-height: 20px;
}}
QComboBox:hover {{ border-color: {p.accent}; }}
QComboBox:focus {{ border-color: {p.accent}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{
    background: {field}; color: {p.text}; border: 1px solid {border};
    selection-background-color: {soft_hover};
}}
QCheckBox {{ spacing: 9px; font-size: 13px; }}
QCheckBox::indicator {{
    width: 17px; height: 17px; border-radius: 5px;
    border: 1.5px solid {border}; background: {field};
}}
QCheckBox::indicator:hover {{ border-color: {p.accent}; }}
QCheckBox::indicator:checked {{ background: {_accent(p)}; border-color: {p.accent}; }}
QCheckBox::indicator:checked:hover {{ background: {_accent_hover(p)}; }}
/* --- Компоненты на дизайн-токенах --- */
QLabel#banner {{
    border-radius: {RADIUS_M}px; padding: 8px 12px;
    font-size: {FONT_MUTED}px; border: 1px solid transparent;
}}
QLabel#banner[tone="info"] {{
    color: {p.text}; background: {soft};
    border-color: {_rgba(p.accent, 0.35)};
}}
QLabel#banner[tone="ok"] {{
    color: {p.ok}; background: {_rgba(p.ok, 0.12)};
    border-color: {_rgba(p.ok, 0.35)};
}}
QLabel#banner[tone="warn"] {{
    color: {p.warn}; background: {_rgba(p.warn, 0.12)};
    border-color: {_rgba(p.warn, 0.40)};
}}
QLabel#banner[tone="err"] {{
    color: {p.danger}; background: {_rgba(p.danger, 0.12)};
    border-color: {_rgba(p.danger, 0.40)};
}}
QFrame#emptyState {{
    background: {_rgba(p.border, 0.14)}; border: 1px dashed {border};
    border-radius: {RADIUS_M}px;
}}
QLabel#emptyTitle {{ font-size: {FONT_BODY}px; font-weight: 600; color: {p.text}; }}
QLabel#toast {{
    background: {_rgba(p.panel, 0.97)}; color: {p.text};
    border: 1px solid {border}; border-radius: {RADIUS_M}px;
    padding: 8px 16px; font-size: {FONT_MUTED}px;
}}
QFrame#divider {{ background: {_rgba(p.border, 0.55)}; border: none; }}

QSplitter::handle {{ background: {border}; }}
QLineEdit {{
    background: {field}; border: 1px solid {border}; border-radius: 9px;
    padding: 8px 12px; selection-background-color: {p.accent};
}}
QLineEdit:focus {{ border-color: {p.accent}; }}
QScrollBar:vertical {{
    background: transparent; width: 10px; margin: 4px 2px 4px 0;
}}
QScrollBar::handle:vertical {{
    background: {_rgba(p.muted, 0.45)}; border-radius: 5px; min-height: 32px;
}}
QScrollBar::handle:vertical:hover {{ background: {_rgba(p.muted, 0.7)}; }}
QScrollBar:horizontal {{
    background: transparent; height: 10px; margin: 0 4px 2px 4px;
}}
QScrollBar::handle:horizontal {{
    background: {_rgba(p.muted, 0.45)}; border-radius: 5px; min-width: 32px;
}}
QScrollBar::handle:horizontal:hover {{ background: {_rgba(p.muted, 0.7)}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QStatusBar {{ background: {panel}; border-top: 1px solid {border}; color: {p.muted}; }}
QMenu {{
    background: {surface}; border: 1px solid {border}; border-radius: 10px;
    padding: 6px;
}}
QMenu::item {{ padding: 7px 18px; border-radius: 7px; }}
QMenu::item:selected {{ background: {soft_hover}; }}
QToolTip {{
    background-color: {surface}; color: {p.text};
    border: 1px solid {border}; border-radius: 8px; padding: 6px 9px;
}}
/* --- Страница «Поддержать проект» --- */
QFrame#donateHero {{
    background: {soft}; border: 1px solid {_rgba(p.accent, 0.45)};
    border-radius: {RADIUS_L}px;
}}
QLabel#donateHeroTitle {{
    font-size: 22px; font-weight: 800; color: {p.text}; letter-spacing: -0.2px;
}}
QLabel#donateHeroText {{ font-size: 13px; color: {p.muted}; }}
QLabel#donateHeroNote {{
    font-size: 13px; font-weight: 600; color: {p.accent};
    background: {_rgba(p.accent, 0.10)}; border-radius: 8px; padding: 8px 10px;
}}
QLabel#donateBadge {{
    background: {_rgba(p.accent, 0.16)}; color: {p.accent};
    border: 1px solid {_rgba(p.accent, 0.35)};
    border-radius: 10px; padding: 3px 10px; font-size: 11px; font-weight: 600;
}}
QPushButton#donateTier {{
    text-align: left; padding: 10px 14px; min-height: 56px;
    background: {surface}; border: 1px solid {border};
    border-radius: {RADIUS_M}px; color: {p.text}; font-weight: 600;
}}
QPushButton#donateTier:hover {{ border-color: {p.accent}; background: {hover}; }}
QPushButton#donateTier:checked {{
    border: 2px solid {p.accent}; background: {soft}; color: {p.text};
}}
QPushButton#donatePay {{ padding: 9px 18px; font-weight: 700; }}
QFrame#donateMethod {{
    background: {surface}; border: 1px solid {border};
    border-radius: {RADIUS_M}px;
}}
QFrame#donateMethod:hover {{ border-color: {_rgba(p.accent, 0.55)}; }}
QLabel#donateMethodTitle {{ font-size: 14px; font-weight: 700; color: {p.text}; }}
QLabel#donateMethodText {{ font-size: 12px; color: {p.muted}; }}
QLabel#donateStep {{ font-size: 12px; color: {p.text}; }}
{hc_extra}"""


def get_qss(theme: str, background: str = "", accent: str = "") -> str:
    """QSS выбранной темы; для ``custom`` можно передать картинку фона."""
    if (theme not in ("custom", "hc", "system")
            and theme not in PALETTES):
        theme = "dark"
    return build_qss(theme, background if theme == "custom" else "", accent)


# --- Адаптация пользовательского фона под разрешение экрана ---

_BG_CACHE: dict[tuple[str, int, int], str] = {}
_BG_TMP = ""


def _bg_dir() -> str:
    """Стабильная temp-папка для адаптированного фона (живёт между вызовами)."""
    global _BG_TMP
    if not _BG_TMP:
        base = tempfile.gettempdir()
        _BG_TMP = os.path.join(base, "hackiclab-bg")
        try:
            os.makedirs(_BG_TMP, exist_ok=True)
        except OSError:
            _BG_TMP = base
    return _BG_TMP


def _resize_cover(src: str, width: int, height: int) -> str | None:
    """Масштабирует фоновую картинку под окно в режиме «cover».

    Изображение увеличивается/уменьшается так, чтобы целиком покрыть область
    ``width × height`` и не исказиться, а выступающие края обрезаются по центру.
    Возвращает путь к обработанному файлу (PNG во временной папке) или None,
    если картинку открыть/масштабировать не удалось.
    """
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QImage
    except Exception:
        return None
    cache_key = (src, width, height)
    cached = _BG_CACHE.get(cache_key)
    if cached and _cached_file_exists(cached):
        return cached

    img = QImage(src)
    if img.isNull():
        return None
    sw, sh = img.width(), img.height()
    if sw <= 0 or sh <= 0 or width <= 0 or height <= 0:
        return None
    scale = max(width / sw, height / sh)
    tw, th = max(1, round(sw * scale)), max(1, round(sh * scale))
    transform = Qt.TransformationMode.SmoothTransformation
    scaled = img.scaled(tw, th, Qt.AspectRatioMode.IgnoreAspectRatio, transform)
    x = max(0, (tw - width) // 2)
    y = max(0, (th - height) // 2)
    cropped = scaled.copy(
        min(x, tw - 1), min(y, th - 1),
        min(width, tw - x), min(height, th - y),
    )
    if cropped.isNull():
        return None
    digest = hashlib.md5(f"{src}\0{width}x{height}".encode()).hexdigest()
    path = os.path.join(_bg_dir(), f"bg_{digest}.png")
    if not cropped.save(path, "PNG"):
        return None
    _BG_CACHE[cache_key] = path
    return path


def _cached_file_exists(path: str) -> bool:
    try:
        import os
        return bool(path) and os.path.exists(path)
    except Exception:
        return False


def prepare_background(background: str, width: int, height: int) -> str:
    """Возвращает путь к фону, адаптированному под разрешение окна.

    Для темы «custom» картинка обрезается в cover-режиме до размера рабочей
    области окна: фон не растягивается и не оставляет полей у пользователей с
    разными мониторами и разрешениями. Если адаптация невозможна, возвращается
    исходный путь — QSS нарисует картинку по ``background-position: center``.
    """
    if not background:
        return background
    path = _resize_cover(background, width, height)
    return path if path is not None else background


def preview(theme: str) -> tuple[str, str]:
    """Два цвета для плитки-превью: верх и низ «экрана монитора»."""
    p = palette(theme)
    if p.name != "hc":
        acc = effective_accent(theme)
        if acc:
            p = with_accent(theme, acc)
    return p.panel, p.accent


# Совместимость со старым API: тема → готовый QSS.
THEMES: dict[str, str] = {
    name: build_qss(name) for name in ("dark", "light", "system", "custom",
                                       "hc", *BUILTIN_THEMES)
}

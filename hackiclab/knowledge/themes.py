"""Темы графического меню OpenCanopy и превью из реальных иконок темы.

Официальный источник — acidanthera/OcBinaryData: тема «Acidanthera» с
вариантами Chardonnay / GoldenGate / Syrah. OpenCore показывает один вариант
(Misc → Boot → PickerVariant), но в EFI можно положить несколько и
переключать их в самом меню.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

THEME_NAME = "Acidanthera"


@dataclass(frozen=True)
class RemoteTheme:
    """Современная сторонняя тема OpenCanopy, скачиваемая с GitHub."""

    variant: str
    ru: str
    en: str
    archive_url: str
    folder: str
    source_url: str
    license: str
    short: str = ""
    light: bool = False


#: Проверенные современные темы сообщества. Файлы не встраиваем в программу:
#: приложение скачивает их из исходного репозитория по запросу пользователя.
REMOTE_VARIANTS: tuple[RemoteTheme, ...] = (
    RemoteTheme(
        variant="Modern\\Tahoe",
        ru="Tahoe 26 — современное меню в стиле macOS 26",
        en="Tahoe 26 — modern macOS 26-style menu",
        archive_url=("https://codeload.github.com/xtomasnemec/OpenCore-26/"
                     "zip/refs/heads/main"),
        folder="OpenCore-26",
        source_url="https://github.com/xtomasnemec/OpenCore-26",
        license="CC-BY-NC-SA-4.0",
        short="Tahoe",
    ),
    RemoteTheme(
        variant="Blackosx\\BsxM1",
        ru="BsxM1 — популярное минималистичное тёмное меню (Blackosx)",
        en="BsxM1 — popular minimalist dark menu (Blackosx)",
        archive_url=("https://codeload.github.com/blackosx/BsxM1/"
                     "zip/refs/heads/main"),
        folder="Blackosx/BsxM1",
        source_url="https://github.com/blackosx/BsxM1",
        license="Blackosx custom theme",
        short="BsxM1",
    ),
    RemoteTheme(
        variant="Blackosx\\BsxDebossBlueSkyWater",
        ru="BlueSky — светлое меню с фоном неба и воды (Blackosx)",
        en="BlueSky — light menu with a sky-and-water background (Blackosx)",
        archive_url=("https://codeload.github.com/blackosx/"
                     "BsxDebossBlueSkyWater/zip/refs/heads/main"),
        folder="Blackosx/BsxDebossBlueSkyWater",
        source_url="https://github.com/blackosx/BsxDebossBlueSkyWater",
        license="Blackosx custom theme",
        short="BlueSky",
        light=True,
    ),
    RemoteTheme(
        variant="Blackosx\\BsxDebossBluePlain",
        ru="BluePlain — светлое меню с ярко-синим фоном (Blackosx)",
        en="BluePlain — light menu with a bright blue background (Blackosx)",
        archive_url=("https://codeload.github.com/blackosx/"
                     "BsxDebossBluePlain/zip/refs/heads/main"),
        folder="Blackosx/BsxDebossBluePlain",
        source_url="https://github.com/blackosx/BsxDebossBluePlain",
        license="Blackosx custom theme",
        short="BluePlain",
        light=True,
    ),
    RemoteTheme(
        variant="Blackosx\\BsxImacSilver",
        ru="Silver — светлое серебристое меню с фоном (Blackosx)",
        en="Silver — light silver menu with a background (Blackosx)",
        archive_url=("https://codeload.github.com/blackosx/BsxImacSilver/"
                     "zip/refs/heads/main"),
        folder="Blackosx/BsxImacSilver",
        source_url="https://github.com/blackosx/BsxImacSilver",
        license="Blackosx custom theme",
        short="Silver",
        light=True,
    ),
)

#: Светлые варианты Acidanthera (для правильного фона превью).
_LIGHT_VARIANTS = frozenset({"Chardonnay"})

#: (вариант, подпись RU, подпись EN)
VARIANTS: tuple[tuple[str, str, str], ...] = (
    ("GoldenGate", "GoldenGate — тёмное меню в стиле macOS",
     "GoldenGate — dark macOS-style menu"),
    ("Chardonnay", "Chardonnay — светлая классика",
     "Chardonnay — light classic"),
    ("Syrah", "Syrah — контрастная тёмная",
     "Syrah — high-contrast dark"),
)

#: Иконки, из которых собирается превью карточки.
PREVIEW_ICONS = ("AppleRecv", "HardDrive", "Windows", "Tool")

_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def variant_ids() -> tuple[str, ...]:
    """Официальные варианты Acidanthera (для совместимости и матрицы)."""
    return tuple(f"{THEME_NAME}\\{name}" for name, _ru, _en in VARIANTS)


def catalog() -> list[tuple[str, str, str]]:
    """Все доступные темы: (полный id, подпись RU, подпись EN)."""
    out = [(f"{THEME_NAME}\\{name}", ru, en) for name, ru, en in VARIANTS]
    out.extend((item.variant, item.ru, item.en) for item in REMOTE_VARIANTS)
    return out


def all_variant_ids() -> tuple[str, ...]:
    """Полные id всех тем, включая современные сторонние."""
    return tuple(item[0] for item in catalog())


def remote_spec(variant: str) -> RemoteTheme | None:
    """Описание современной темы или None для встроенного варианта."""
    wanted = str(variant or "").replace("/", "\\").strip("\\")
    for item in REMOTE_VARIANTS:
        if item.variant == wanted:
            return item
    return None


def is_remote(variant: str) -> bool:
    return remote_spec(variant) is not None


def variant_label(variant: str, lang: str = "ru") -> str:
    """Человеческая подпись варианта по id или короткому имени."""
    short = short_name(variant)
    full = picker_variant(variant)
    for item_variant, ru, en in catalog():
        if item_variant == full or short_name(item_variant) == short:
            return en if str(lang).startswith("en") else ru
    return short


def short_name(variant: str) -> str:
    """«Acidanthera\\GoldenGate» → «GoldenGate»."""
    return (variant or "").replace("/", "\\").split("\\")[-1]


def short_label(variant: str) -> str:
    """Короткое имя для галочки карточки: без длинных имён вроде BlueSky."""
    spec = remote_spec(variant)
    if spec is not None and spec.short:
        return spec.short
    return short_name(variant)


def is_light(variant: str) -> bool:
    """Светлая ли тема — от этого зависит фон её превью."""
    spec = remote_spec(variant)
    if spec is not None:
        return bool(spec.light)
    return short_name(variant) in _LIGHT_VARIANTS


def split_variant(variant: str) -> tuple[str, str]:
    """«Vendor\\Theme» → (Vendor, Theme); короткое имя — вендор Acidanthera."""
    raw = str(variant or "").replace("/", "\\").strip("\\")
    if not raw:
        return "", ""
    if "\\" in raw:
        vendor, name = raw.split("\\", 1)
        return vendor, name
    return THEME_NAME, raw


def picker_variant(variant: str) -> str:
    """Значение для Misc → Boot → PickerVariant."""
    raw = str(variant or "").replace("/", "\\").strip("\\")
    if not raw:
        return ""
    if "\\" in raw:
        return raw
    return f"{THEME_NAME}\\{raw}"


def variant_dir(resources: Path, variant: str) -> Path:
    """Папка варианта внутри EFI/OC/Resources/Image/<Vendor>/<Theme>."""
    vendor, name = split_variant(variant)
    if not vendor or not name:
        return Path(resources) / "Image"
    return Path(resources) / "Image" / vendor / name


def available(resources: Path) -> list[str]:
    """Какие варианты реально лежат в Resources (полные id)."""
    out: list[str] = []
    for variant in all_variant_ids():
        folder = variant_dir(resources, variant)
        if folder.is_dir() and any(folder.iterdir()):
            out.append(variant)
    return out


def prune_image(resources: Path, keep: set[str], *, protect: set[str] | None = None) -> None:
    """Оставляет в Resources/Image только перечисленные варианты тем."""
    import shutil

    image = Path(resources) / "Image"
    if not image.is_dir():
        return
    keep_pairs = {split_variant(item) for item in (keep or set())}
    keep_pairs |= {split_variant(item) for item in (protect or set())}
    for vendor_dir in list(image.iterdir()):
        if not vendor_dir.is_dir():
            continue
        for theme_dir in list(vendor_dir.iterdir()):
            if not theme_dir.is_dir():
                continue
            if (vendor_dir.name, theme_dir.name) not in keep_pairs:
                shutil.rmtree(str(theme_dir), ignore_errors=True)
        if not any(vendor_dir.iterdir()):
            vendor_dir.rmdir()


def extract_png(icns_path: Path) -> bytes | None:
    """PNG из .icns: в контейнере Apple лежит готовый PNG-поток.

    Обходим без сторонних библиотек: берём самый крупный PNG-поток
    (в фоновых .icns их несколько — от маленького до 4K).
    """
    try:
        data = Path(icns_path).read_bytes()
    except OSError:
        return None
    best: bytes | None = None
    pos = 0
    while True:
        start = data.find(_PNG_MAGIC, pos)
        if start < 0:
            break
        end = data.find(b"IEND", start)
        if end < 0:
            break
        chunk = data[start:end + 8]
        if best is None or len(chunk) > len(best):
            best = chunk
        pos = end + 8
    return best


def background_png_from_dir(folder: Path) -> bytes | None:
    """Фоновое изображение темы (Background.icns/png/jpg) для превью."""
    base = Path(folder)
    if not base.is_dir():
        return None
    files = {p.name.lower(): p for p in base.iterdir() if p.is_file()}
    for name in ("background.icns", "background.png",
                 "background.jpg", "background.jpeg"):
        path = files.get(name)
        if path is None:
            continue
        if path.suffix.lower() == ".icns":
            return extract_png(path)
        return path.read_bytes()
    return None


def background_png(resources: Path, variant: str) -> bytes | None:
    """Фон варианта из Resources/Image/<Vendor>/<Theme>."""
    return background_png_from_dir(variant_dir(resources, variant))


def preview_pngs_from_dir(folder: Path) -> list[bytes]:
    """PNG-иконки из указанной папки темы (порядок как в PREVIEW_ICONS)."""
    out: list[bytes] = []
    base = Path(folder)
    for name in PREVIEW_ICONS:
        for suffix in (".icns", ".png", ".jpg"):
            path = base / f"{name}{suffix}"
            if not path.is_file():
                continue
            png = (extract_png(path) if suffix == ".icns" else path.read_bytes())
            if png:
                out.append(png)
            break
    return out


def preview_pngs(resources: Path, variant: str) -> list[bytes]:
    """PNG-иконки варианта для карточки."""
    return preview_pngs_from_dir(variant_dir(resources, variant))


def looks_like_theme(folder: Path) -> bool:
    """Похожа ли папка на тему OpenCanopy (есть файлы .icns)."""
    path = Path(folder)
    return path.is_dir() and any(path.glob("*.icns"))


def custom_id(folder: Path) -> str:
    """Идентификатор сторонней темы: «custom\\<имя папки>»."""
    return f"custom\\{Path(folder).name}"


def is_custom(variant: str) -> bool:
    """Сторонняя ли тема (импортирована из папки)."""
    return str(variant).replace("/", "\\").startswith("custom\\")

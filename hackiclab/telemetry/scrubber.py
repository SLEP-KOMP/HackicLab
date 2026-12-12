"""Обезличивание строк отчёта: пути, имена ПК, MAC, серийники, e-mail.

Правила намеренно узкие: они не должны портить названия железа (Intel,
ALC1220, B450), поэтому маскируются только узнаваемые шаблоны. Из пути
остаётся последний компонент — имя файла полезно для разбора, каталоги
пользователя нет. Любая строка усечена, чтобы одно длинное сообщение об
ошибке не раздувало отчёт.
"""

from __future__ import annotations

import re

#: Предел длины одной строки отчёта.
MAX_FIELD = 300
#: Сколько элементов списка (ошибки, предупреждения) сохраняем.
MAX_LIST = 20
#: Предел длины свободного текста целиком.
MAX_TEXT = 4000

_MAC = re.compile(r"(?i)\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b")
_UUID = re.compile(r"(?i)\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b")
_EMAIL = re.compile(r"(?i)\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_ON_COMPUTER = re.compile(r"(?i)\bon computer\b\s*[:=]?\s*\S*")
_WIN_USER = re.compile(r"(?i)([a-z]:\\users\\)[^\\\s\"'<>|]+")
_WIN_OLD = re.compile(r"(?i)([a-z]:\\documents and settings\\)[^\\\s\"'<>|]+")
_POSIX_USERS = re.compile(r"(/Users/)[^/\s\"'<>]+")
_POSIX_HOME = re.compile(r"(/home/)[^/\s\"'<>]+")
_VOLUME = re.compile(r"(?i)\\\\+\?\\volume\{[0-9a-f-]+\}\\?")
_DEVICE = re.compile(r"(?i)\\device\\harddiskvolume\d+")
_SERIAL = re.compile(
    r"(?i)\b(?:s/n|sn|serial(?:[\s_]?number)?)\s*[:=]\s*[A-Za-z0-9][A-Za-z0-9_-]{3,}")
_WIN_PATH = re.compile(r"(?i)\b([a-z]:\\)((?:[^\\\s\"'<>|]+\\)+)([^\\\s\"'<>|]*)")
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _win_path(match: re.Match) -> str:
    tail = (match.group(3) or "").strip()
    return f"<path>\\{tail}" if tail else "<path>\\"


def scrub_text(value) -> str:
    """Возвращает обезличенную строку (пустую, если на входе пусто)."""
    if value is None:
        return ""
    text = str(value)
    if not text:
        return ""
    text = _CTRL.sub("", text)
    text = _ON_COMPUTER.sub("On computer: <host>", text)
    text = _WIN_USER.sub(r"\1<user>", text)
    text = _WIN_OLD.sub(r"\1<user>", text)
    text = _POSIX_USERS.sub(r"\1<user>", text)
    text = _POSIX_HOME.sub(r"\1<user>", text)
    text = _VOLUME.sub(lambda _m: "<volume>\\", text)
    text = _DEVICE.sub("<volume>", text)
    text = _WIN_PATH.sub(_win_path, text)
    text = _MAC.sub("<mac>", text)
    text = _UUID.sub("<uuid>", text)
    text = _EMAIL.sub("<email>", text)
    text = _SERIAL.sub("SN: <redacted>", text)
    text = " ".join(text.split())
    if len(text) > MAX_FIELD:
        text = text[: MAX_FIELD - 1] + "…"
    return text


def scrub_list(values, limit: int = MAX_LIST) -> list[str]:
    """Обезличенный список строк без пустых элементов."""
    result: list[str] = []
    for value in list(values or [])[:limit]:
        text = scrub_text(value)
        if text:
            result.append(text)
    return result


def scrub_value(value, depth: int = 0):
    """Рекурсивно обезличивает строки в словарях и списках.

    Ключи не трогаются: они задаются схемой, а не данными пользователя.
    """
    if depth > 6:
        return ""
    if isinstance(value, str):
        return scrub_text(value)
    if isinstance(value, dict):
        return {str(k): scrub_value(v, depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [scrub_value(v, depth + 1) for v in list(value)[:MAX_LIST]]
    return value

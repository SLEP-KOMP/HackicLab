"""Перезапуск HackicLab с правами администратора на Windows.

В некоторых оболочках (проводник, ярлык, запуск из установщика Inno Setup)
Windows не даёт автоматически запросить UAC по манифесту вложенного EXE:
CreateProcess завершается ошибкой 740 («Запрошенная операция требует
повышения»). Поэтому программу принудительно перезапускает ShellExecuteW с
глаголом ``runas``; дочерний процесс после перезапуска получает признак
``--elevated`` и дальше запускается обычным путём.
"""

from __future__ import annotations

import ctypes
import os
import sys

#: Флаг, который передаётся уже повышенной копии (чтобы не зациклиться).
ELEVATED_FLAG = "--elevated"


def is_admin() -> bool:
    """Запущен ли процесс с правами администратора (Windows)."""
    if os.name != "nt":
        return True
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _exe_path() -> str:
    return str(sys.executable)


def _parameters() -> str:
    """Аргументы командной строки без нашего флага."""
    args = [a for a in sys.argv[1:] if a != ELEVATED_FLAG]
    parts = []
    for arg in args:
        if not arg:
            parts.append('""')
        elif any(ch in arg for ch in ' \t"'):
            parts.append('"' + arg.replace('"', '\\"') + '"')
        else:
            parts.append(arg)
    return " ".join(parts)


def should_elevate() -> bool:
    """Нужно ли перезапускать текущий процесс с правами администратора."""
    if os.name != "nt" or is_admin():
        return False
    if getattr(sys, "frozen", False):
        return True
    # Из исходников перезапускаем только python.exe с тем же скриптом.
    return True


def elevate() -> bool:
    """Перезапускает себя через ShellExecuteW(runas).

    Возвращает True, если запрос UAC отправлен и текущему процессу нужно
    завершиться (код выхода 0). False — повышение не удалось/не требуется.
    """
    if not should_elevate():
        return False
    try:
        shell32 = ctypes.windll.shell32
        shell32.ShellExecuteW.argtypes = [
            ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p,
            ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_int,
        ]
        shell32.ShellExecuteW.restype = ctypes.c_void_p
        params = _parameters()
        script_args = ""
        if not getattr(sys, "frozen", False):
            script = os.path.abspath(sys.argv[0])
            script_args = f'"{script}"'
        params = (params + " " + ELEVATED_FLAG).strip()
        result = shell32.ShellExecuteW(
            None, "runas", _exe_path(), f"{script_args} {params}".strip(), None, 1)
        # ShellExecuteW возвращает значение > 32 при успехе, 5 — отказ UAC.
        return int(result or 0) > 32
    except Exception:
        return False


def add_elevated_flag() -> None:
    """Помечает argv как уже повышенный (для тестов и повторного запуска)."""
    if ELEVATED_FLAG not in sys.argv:
        sys.argv.append(ELEVATED_FLAG)

"""Общие настройки тестов: делают корень проекта импортируемым."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("HACKICLAB_NO_UPDATES", "1")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def destroy_window(window) -> None:
    """Закрывает окно и сразу выполняет отложенное удаление.

    Без прогона ``DeferredDelete`` окна копятся в ``QApplication``: каждое
    следующее окно строит все страницы заново, а применение темы обходит все
    виджеты приложения — время теста растёт квадратично.
    """
    window.close()
    window.deleteLater()
    try:
        from PySide6.QtCore import QCoreApplication, QEvent
    except Exception:  # pragma: no cover - без Qt чистить нечего
        return
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    QCoreApplication.processEvents()

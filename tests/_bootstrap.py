"""Общие настройки тестов: делают корень проекта импортируемым."""

from __future__ import annotations

import atexit
import os
import shutil
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("HACKICLAB_NO_UPDATES", "1")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Тесты не должны перезаписывать настоящий ~/.hackiclab/ui.json: иначе
# программные вызовы apply_theme/_set_accent меняют тему при следующем
# запуске приложения (например, оставляют dark вместо system).
_TEST_UI_DIR = Path(tempfile.mkdtemp(prefix="hackiclab-test-ui-"))
_TEST_UI_FILE = _TEST_UI_DIR / "ui.json"
atexit.register(shutil.rmtree, str(_TEST_UI_DIR), True)
try:
    from hackiclab import uistate as _uistate

    _uistate._file = lambda: _TEST_UI_FILE
except Exception:  # pragma: no cover - без пакета тесты всё равно упадут
    pass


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

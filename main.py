"""Точка входа в приложение HackicLab."""

import os
import sys
from pathlib import Path

# Гарантируем, что корень пакета доступен
sys.path.insert(0, str(Path(__file__).resolve().parent))

#: Интерфейс на Qt Quick включается флагом --qml или переменной окружения.
#: Все разделы уже перенесены в QML; виджеты остаются по умолчанию до решения
#: о смене основного интерфейса.
_USE_QML = "--qml" in sys.argv or os.environ.get("HACKICLAB_UI", "").lower() == "qml"

if _USE_QML:
    from hackiclab.ui_qml import run_qml_app

    if __name__ == "__main__":
        sys.exit(run_qml_app())
else:
    from hackiclab.ui import run_app

    if __name__ == "__main__":
        sys.exit(run_app())

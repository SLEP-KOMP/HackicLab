"""Точка входа в приложение HackicLab."""

import sys
from pathlib import Path

# Гарантируем, что корень пакета доступен
sys.path.insert(0, str(Path(__file__).resolve().parent))

from hackiclab.elevate import ELEVATED_FLAG, elevate

if __name__ == "__main__":
    if ELEVATED_FLAG in sys.argv:
        sys.argv = [a for a in sys.argv if a != ELEVATED_FLAG]
    elif elevate():
        raise SystemExit(0)
    from hackiclab.ui import run_app

    sys.exit(run_app())

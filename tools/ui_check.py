"""Проверка GUI HackicLab без реального экрана (Qt offscreen).

Проверяет то, что ломается при правках тем и вёрстки:
* все встроенные темы собирают QSS и имеют контраст текста/кнопок;
* приложение открывается во всех темах без исключений;
* у каждой кнопки есть подпись/подсказка/accessibleName и ненулевой размер;
* страницы не получают горизонтальную прокрутку на 1024×768;
* виджеты с собственной отрисовкой (ThemeCards, UsbPortPicker, MonitorButton)
  корректно перерисовываются при смене темы.

Запуск: python tools/ui_check.py [--out build/ui-check.json]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _contrast(fg: str, bg: str) -> float:
    def lum(color: str) -> float:
        h = color.lstrip("#")
        if len(h) != 6:
            return 0.0
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

        def f(c: float) -> float:
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

    hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


REQUIRED_SELECTORS = (
    "QPushButton", "QPushButton:hover", "QPushButton:pressed",
    "QPushButton:disabled", "QPushButton#ghost", "QPushButton:focus",
)


def _theme_checks() -> dict:
    from hackiclab import themes

    names = ["light", "dark", "hc", *themes.BUILTIN_THEMES]
    report: dict[str, dict] = {}
    problems: list[str] = []
    warnings: list[str] = []
    for name in names:
        qss = themes.get_qss(name)
        missing = [sel for sel in REQUIRED_SELECTORS if sel not in qss]
        p = themes.palette(name)
        text_cr = round(_contrast(p.text, p.bg), 2)
        muted_cr = round(_contrast(p.muted, p.bg), 2)
        accent_cr = round(_contrast(p.accent_text, p.accent), 2)
        item = {
            "qss_len": len(qss),
            "missing_selectors": missing,
            "text_contrast": text_cr,
            "muted_contrast": muted_cr,
            "accent_text_contrast": accent_cr,
        }
        report[name] = item
        if missing:
            problems.append(f"{name}: в QSS нет {', '.join(missing)}")
        if text_cr < 4.5:
            problems.append(f"{name}: низкий контраст текста {text_cr}")
        if muted_cr < 3.0:
            problems.append(f"{name}: низкий контраст приглушённого текста {muted_cr}")
        if accent_cr < 3.0:
            problems.append(f"{name}: нечитаемый текст на акценте {accent_cr}")
        elif accent_cr < 4.5:
            warnings.append(f"{name}: текст на акценте {accent_cr} (< 4.5)")
    return {"themes": report, "problems": problems, "warnings": warnings}


def run_ui_audit() -> dict:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("HACKICLAB_NO_UPDATES", "1")
    from hackiclab import i18n, themes

    result: dict = {"theme_static": _theme_checks()}
    problems: list[str] = list(result["theme_static"]["problems"])
    warnings: list[str] = list(result["theme_static"].get("warnings", []))

    try:
        from PySide6.QtWidgets import QApplication, QPushButton
    except Exception as exc:
        result["ok"] = False
        result["skipped"] = f"PySide6 недоступен: {exc}"
        result["problems"] = [*problems, f"PySide6: {exc}"]
        return result

    old_home = {k: os.environ.get(k) for k in ("USERPROFILE", "HOME")}
    tmp_home = tempfile.TemporaryDirectory(prefix="hackiclab-ui-")
    for key in ("USERPROFILE", "HOME"):
        os.environ[key] = tmp_home.name
    app = QApplication.instance() or QApplication([])
    window = None
    try:
        tr = i18n.tr
        language = i18n.detect_system_language()
        tr.set_lang(language)
        from hackiclab.ui.main_window import MainWindow

        window = MainWindow()
        window.show()
        app.processEvents()
        page_count = window.stack.count()
        result["pages"] = page_count
        if page_count < 5:
            problems.append(f"слишком мало страниц: {page_count}")

        all_themes = ["light", "dark", "hc", *themes.BUILTIN_THEMES]
        theme_results: dict[str, dict] = {}
        for name in all_themes:
            try:
                window.apply_theme(name)
                app.processEvents()
                qss = app.styleSheet() if app else ""
                theme_results[name] = {"applied": bool(qss), "qss_len": len(qss)}
                if not qss:
                    problems.append(f"{name}: QSS не применён")
            except Exception as exc:
                theme_results[name] = {"error": f"{type(exc).__name__}: {exc}"}
                problems.append(f"{name}: ошибка применения темы: {exc}")
        result["theme_apply"] = theme_results

        window.apply_theme(language and "dark")
        app.processEvents()

        # Все страницы: переход и отсутствие горизонтальной прокрутки.
        window.resize(1024, 768)
        app.processEvents()
        page_checks = []
        for index in range(page_count):
            window._go_page(index)
            app.processEvents()
            area = window.stack.widget(index)
            hmax = area.horizontalScrollBar().maximum() if hasattr(area, "horizontalScrollBar") else 0
            page_checks.append({"index": index, "horizontal_scroll": hmax})
            if hmax > 0:
                problems.append(f"страница {index}: горизонтальная прокрутка {hmax}px на 1024x768")
        result["pages_check"] = page_checks

        # Кнопки: подпись/подсказка/accessibleName и ненулевой sizeHint.
        buttons = window.findChildren(QPushButton)
        result["buttons_total"] = len(buttons)
        button_problems: list[dict] = []
        for btn in buttons:
            label = (btn.text() or "").strip()
            tip = (btn.toolTip() or "").strip()
            acc = (btn.accessibleName() or "").strip()
            hint = btn.sizeHint()
            issue = []
            if not (label or tip or acc):
                issue.append("нет текста/подсказки/accessibleName")
            if hint.width() <= 0 or hint.height() <= 0:
                issue.append(f"нулевой sizeHint {hint.width()}x{hint.height()}")
            if issue:
                button_problems.append({
                    "text": label[:40], "object": btn.objectName(),
                    "issues": issue,
                })
        result["button_problems"] = button_problems[:80]
        if button_problems:
            problems.append(f"проблемных кнопок: {len(button_problems)}")

        # Виджеты с собственной отрисовкой: смена темы не должна падать.
        custom_errors: list[str] = []
        for widget in window.findChildren(object):
            set_theme = getattr(widget, "set_theme", None)
            if not callable(set_theme):
                continue
            try:
                set_theme("light")
                set_theme("dark")
            except Exception as exc:
                custom_errors.append(f"{type(widget).__name__}: {exc}")
        result["custom_widget_errors"] = custom_errors
        if custom_errors:
            problems.append("кастомные виджеты тем: " + "; ".join(custom_errors[:5]))

        # Проверка переключения языка: страницы пересобираются, подписи меняются.
        try:
            if hasattr(window, "settings_lang"):
                before = window.windowTitle()
                idx_en = window.settings_lang.findData("en")
                if idx_en >= 0:
                    window.settings_lang.setCurrentIndex(idx_en)
                    app.processEvents()
                    window._rebuild_pages()
                    app.processEvents()
                    after = window.windowTitle()
                    result["language_switch"] = {
                        "from": language, "to": "en",
                        "title_before": before, "title_after": after,
                    }
                    if i18n.tr.current != "en":
                        problems.append("переключение языка на en не сработало")
                window.settings_lang.setCurrentIndex(
                    window.settings_lang.findData(language))
                window._rebuild_pages()
                app.processEvents()
        except Exception as exc:
            problems.append(f"переключение языка: {exc}")

        result["ok"] = not problems
        result["problems"] = problems
        result["warnings"] = warnings
        return result
    except Exception as exc:
        result["ok"] = False
        result["problems"] = [*problems, f"исключение GUI: {type(exc).__name__}: {exc}"]
        return result
    finally:
        if window is not None:
            try:
                window.close()
                window.deleteLater()
                app.processEvents()
            except Exception:
                pass
        tmp_home.cleanup()
        for key, value in old_home.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(ROOT / "build" / "ui-check.json"))
    args = parser.parse_args(argv)
    report = run_ui_audit()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: report.get(k) for k in
                      ("ok", "pages", "buttons_total", "problems", "warnings")},
                     ensure_ascii=False, indent=1))
    print(f"Отчёт: {out}")
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Диагностические отчёты HackicLab (этап 0: только локально).

Что делает пакет:

* собирает отчёт о железе и результате операции строго по allowlist;
* обезличивает строки (пути, имена ПК, MAC, серийники, e-mail);
* отдаёт JSON, читаемое превью, имя файла, сохранение и ссылку на задачу.

Чего пакет не делает: не отправляет ничего по сети и не читает настройки
согласия. Отправка появится отдельным этапом; до тех пор единственный способ
передать отчёт — сохранить файл или открыть форму GitHub самостоятельно.
"""

from __future__ import annotations

from .collector import APP_NAME, collect, fit
from .report import (
    BODY_LIMIT,
    BOT_URL,
    LABEL,
    REPO,
    bot_url,
    filename,
    issue_url,
    save,
    to_json,
    to_preview,
)
from .schema import MAX_BYTES, SCHEMA, allowed_paths, validate
from .scrubber import MAX_FIELD, MAX_LIST, scrub_list, scrub_text, scrub_value

__all__ = [
    "APP_NAME",
    "BODY_LIMIT",
    "BOT_URL",
    "LABEL",
    "MAX_BYTES",
    "MAX_FIELD",
    "MAX_LIST",
    "REPO",
    "SCHEMA",
    "allowed_paths",
    "bot_url",
    "collect",
    "filename",
    "fit",
    "issue_url",
    "save",
    "scrub_list",
    "scrub_text",
    "scrub_value",
    "to_json",
    "to_preview",
    "validate",
]

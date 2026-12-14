"""Локальный приём отчётов HackicLab из Telegram (этап 1 плана).

Запуск:

    python tools/tg_pull.py                 # один проход: забрать новые сообщения
    python tools/tg_pull.py --loop          # ждать новые, пока не остановят
    python tools/tg_pull.py --reports X     # другая папка для отчётов

Токен берётся из переменной окружения ``TELEGRAM_BOT_TOKEN`` или из ``.env``
в корне репозитория. Токен нигде не печатается.

Что делает: отвечает на ``/start``, ``/help`` и ``/report``, принимает
``.json``-отчёты, складывает их в ``reports/inbox`` и проверенные — в
``reports/valid``, ведёт ``reports/index.jsonl``. Аккаунт отправителя не
сохраняется: в метаданных только ``message_id`` и дата.

Бот работает по long polling, без вебхука и без хостинга: скрипт запускается
вручную, когда компьютер включён.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

API = "https://api.telegram.org/bot"
FILE_API = "https://api.telegram.org/file/bot"
MAX_DOWNLOAD = 20 * 1024 * 1024
DEFAULT_TIMEOUT = 30
POLL_TIMEOUT = 25
NAME_LIMIT = 64
SAFE_NAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
# Задача планировщика запускает скрипт через pythonw: консоли нет, и любой
# сбой пропадал бесследно — код 1 в планировщике без причины. Пишем журнал.
LOG_LIMIT = 256 * 1024
ONCE_ATTEMPTS = 4

HELP_TEXT = (
    "HackicLab — бот для отчётов о железе.\n\n"
    "Как прислать отчёт:\n"
    "1. В приложении: Настройки → Диагностика → Сохранить JSON.\n"
    "2. Пришлите полученный файл сюда, в этот чат.\n\n"
    "В отчёте нет имени компьютера, серийных номеров, MAC-адресов и путей — "
    "только модель CPU и GPU, чипсеты, целевая macOS и результат сборки.\n\n"
    "Команды:\n"
    "/report — как сохранить отчёт\n"
    "/help — это сообщение\n\n"
    "Присланные файлы читает владелец бота вручную; в сеть ничего не уходит."
)

REPORT_TEXT = (
    "Отчёт сохраняется в приложении: Настройки → Диагностика → «Сохранить JSON».\n"
    "Перед отправкой посмотрите превью: там ровно то, что попадёт в файл.\n"
    "Затем пришлите файл сюда — я подтвержу получение и присвою номер."
)

START_TEXT = (
    "Привет! Я принимаю обезличенные отчёты о железе для HackicLab.\n\n"
    "Настройки → Диагностика → Сохранить JSON, затем пришлите файл сюда.\n"
    "Подробности — /help."
)


class ApiError(RuntimeError):
    """Ошибка Telegram API без токена в тексте."""


def _reconfigure() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def log_path(reports: Path | None = None) -> Path:
    """Журнал лежит рядом с состоянием приёма, в папке отчётов."""
    return Path(reports) if reports else ROOT / "reports"


def log(message: str, reports: Path | None = None) -> None:
    """Дописывает строку в журнал; старый файл уходит в ``.1``."""
    target = log_path(reports) / "tg_pull.log"
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.stat().st_size > LOG_LIMIT:
            target.replace(target.with_name(target.name + ".1"))
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with target.open("a", encoding="utf-8") as handle:
            handle.write(f"{stamp} {message}\n")
    except OSError:
        pass  # журнал не должен ломать приём отчётов


def load_env(path: Path | None = None) -> dict[str, str]:
    """Читает ``KEY=VALUE`` из ``.env``; отсутствующий файл — пустой словарь."""
    path = Path(path) if path else ROOT / ".env"
    values: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return values
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def find_token() -> str:
    """Токен из окружения или ``.env``; иначе понятная ошибка без подсказок."""
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        token = load_env().get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Не найден TELEGRAM_BOT_TOKEN: задайте переменную окружения "
            "или положите токен в .env в корне репозитория.")
    return token


def _describe_http(exc: urllib.error.HTTPError) -> str:
    """Описание ошибки из тела ответа; сам URL с токеном не показывается."""
    try:
        payload = json.loads(exc.read().decode("utf-8"))
        description = payload.get("description")
        if description:
            return str(description)
    except (ValueError, OSError):
        pass
    return f"HTTP {exc.code}"


def call(token: str, method: str, params: dict | None = None,
         timeout: int = DEFAULT_TIMEOUT):
    """Вызов метода Bot API; возвращает ``result``."""
    url = f"{API}{token}/{method}"
    data = json.dumps(params or {}).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ApiError(_describe_http(exc)) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise ApiError(f"нет связи с Telegram: {reason}") from None
    if not payload.get("ok"):
        raise ApiError(str(payload.get("description") or "неизвестная ошибка"))
    return payload.get("result")


def get_updates(token: str, offset: int | None, timeout: int = POLL_TIMEOUT,
                limit: int = 20, api=call) -> list[dict]:
    params: dict = {"timeout": timeout, "limit": limit,
                    "allowed_updates": ["message"]}
    if offset:
        params["offset"] = offset
    return api(token, "getUpdates", params, timeout=timeout + DEFAULT_TIMEOUT) or []


def send_message(token: str, chat_id, text: str, thread_id: int | None = None,
                 api=call) -> None:
    params: dict = {"chat_id": chat_id, "text": text,
                    "disable_web_page_preview": True}
    if thread_id:
        params["message_thread_id"] = thread_id
    api(token, "sendMessage", params)


def safe_name(name: str, fallback: str = "report.json") -> str:
    """Имя файла без каталогов и запрещённых в Windows символов."""
    base = Path(str(name or "").replace("\\", "/")).name
    cleaned = SAFE_NAME.sub("_", base).strip(" .")
    if not cleaned or not any(ch.isalnum() for ch in cleaned):
        cleaned = fallback
    if len(cleaned) > NAME_LIMIT:
        stem, suffix = os.path.splitext(cleaned)
        cleaned = stem[: max(1, NAME_LIMIT - len(suffix))] + suffix
    return cleaned


def read_report(path: Path) -> dict:
    """Читает JSON-отчёт; битый файл — ValueError."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"файл не читается как JSON: {exc}") from None
    if not isinstance(data, dict):
        raise ValueError("JSON — не объект с полями отчёта")
    return data


def check_report(report: dict) -> tuple[str, list[str]]:
    """Проверяет отчёт схемой HackicLab; возвращает ключ железа и замечания."""
    from hackiclab.telemetry.schema import MAX_BYTES, SCHEMA, validate

    problems = validate(report)
    if report.get("schema") != SCHEMA:
        problems.append(f"схема {report.get('schema')!r} вместо {SCHEMA}")
    size = len(json.dumps(report, ensure_ascii=False).encode("utf-8"))
    if size > MAX_BYTES:
        problems.append(f"отчёт больше {MAX_BYTES} байт")
    key = str(report.get("anon", {}).get("hardware_key") or "")[:8]
    return key, problems


def load_state(reports: Path) -> dict:
    path = reports / "state.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"offset": 0, "received": 0}
    if not isinstance(data, dict):
        return {"offset": 0, "received": 0}
    return {"offset": int(data.get("offset") or 0),
            "received": int(data.get("received") or 0)}


def save_state(reports: Path, state: dict) -> None:
    reports.mkdir(parents=True, exist_ok=True)
    path = reports / "state.json"
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                    encoding="utf-8")


def _append_index(reports: Path, entry: dict) -> None:
    reports.mkdir(parents=True, exist_ok=True)
    line = json.dumps(entry, ensure_ascii=False, sort_keys=True)
    with (reports / "index.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def download(token: str, file_id: str, dest: Path, api=call) -> int:
    """Скачивает файл по ``file_id``; возвращает число байт."""
    info = api(token, "getFile", {"file_id": file_id})
    remote = str(info.get("file_path") or "")
    if not remote:
        raise ApiError("Telegram не вернул путь к файлу")
    url = f"{FILE_API}{token}/{remote}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=DEFAULT_TIMEOUT) as response:
            size = 0
            with dest.open("wb") as out:
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_DOWNLOAD:
                        raise ApiError("файл больше 20 МБ")
                    out.write(chunk)
    except urllib.error.HTTPError as exc:
        raise ApiError(_describe_http(exc)) from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", exc)
        raise ApiError(f"файл не скачался: {reason}") from None
    return size


def _document_handle(update: dict, token: str, reports: Path, state: dict,
                     api=call) -> dict:
    """Принимает файл отчёта: сохраняет, проверяет и отвечает номером."""
    message = update.get("message") or {}
    document = message.get("document") or {}
    chat_id = (message.get("chat") or {}).get("id")
    thread_id = message.get("message_thread_id")
    message_id = int(message.get("message_id") or 0)
    date = int(message.get("date") or 0)
    name = safe_name(document.get("file_name") or f"report-{message_id}.json")
    entry: dict = {
        "message_id": message_id,
        "date": date,
        "file": name,
        "size": int(document.get("file_size") or 0),
        "hardware_key": "",
        "problems": [],
    }

    inbox = reports / "inbox"
    dest = inbox / f"{message_id}-{name}"
    try:
        download(token, str(document.get("file_id") or ""), dest, api=api)
    except ApiError as exc:
        entry["problems"] = [str(exc)]
        _append_index(reports, entry)
        if chat_id:
            send_message(token, chat_id,
                         "Файл не скачался. Пришлите его ещё раз.", thread_id, api)
        return entry

    if dest.suffix.lower() != ".json":
        entry["problems"] = ["это не .json"]
        _append_index(reports, entry)
        if chat_id:
            send_message(token, chat_id,
                         "Нужен именно .json из «Настройки → Диагностика».",
                         thread_id, api)
        return entry

    try:
        report = read_report(dest)
        key, problems = check_report(report)
    except ValueError as exc:
        entry["problems"] = [str(exc)]
        _append_index(reports, entry)
        if chat_id:
            send_message(token, chat_id,
                         "Файл получен, но это не отчёт HackicLab. "
                         "Пришлите JSON из «Настройки → Диагностика».", thread_id, api)
        return entry

    entry["hardware_key"] = key
    entry["problems"] = problems
    if problems:
        _append_index(reports, entry)
        if chat_id:
            send_message(
                token, chat_id,
                "Файл получен, но проверка не прошла: "
                + "; ".join(problems[:3])
                + ". Пришлите свежий отчёт из приложения.", thread_id, api)
        return entry

    valid = reports / "valid"
    valid.mkdir(parents=True, exist_ok=True)
    stamp = datetime.fromtimestamp(date, tz=timezone.utc).strftime("%Y%m%d")
    target = valid / f"report-{stamp}-{key or message_id}.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    state["received"] = int(state.get("received") or 0) + 1
    entry["saved"] = str(target.relative_to(reports)).replace("\\", "/")
    _append_index(reports, entry)
    if chat_id:
        send_message(
            token, chat_id,
            f"Спасибо, отчёт получен, номер {state['received']}. "
            "Файл сохранён, схема проверена.", thread_id, api)
    return entry


def handle_update(update: dict, token: str, reports: Path, state: dict,
                  api=call) -> dict | None:
    """Обрабатывает одно сообщение; возвращает запись или None."""
    message = update.get("message")
    if not isinstance(message, dict):
        return None
    chat_id = (message.get("chat") or {}).get("id")
    thread_id = message.get("message_thread_id")
    if message.get("document"):
        return _document_handle(update, token, reports, state, api=api)

    text = str(message.get("text") or "").strip()
    if not text.lower().startswith("/"):
        return None
    command = text[1:].split()[0].split("@")[0].lower()
    reply = {"/start": START_TEXT, "/report": REPORT_TEXT, "/help": HELP_TEXT}.get(
        command, HELP_TEXT)
    if chat_id:
        send_message(token, chat_id, reply, thread_id, api)
    return {"message_id": int(message.get("message_id") or 0),
            "date": int(message.get("date") or 0),
            "command": command}


def pull_once(token: str, reports: Path, api=call) -> int:
    """Один проход: забирает все новые сообщения и сохраняет смещение."""
    reports.mkdir(parents=True, exist_ok=True)
    state = load_state(reports)
    offset = int(state.get("offset") or 0)
    updates = get_updates(token, offset or None, api=api)
    accepted = 0
    for update in updates:
        update_id = int(update.get("update_id") or 0)
        try:
            entry = handle_update(update, token, reports, state, api=api)
        except ApiError as exc:
            print(f"ошибка обработки update {update_id}: {exc}")
            entry = None
        if entry and entry.get("saved"):
            accepted += 1
            print(f"отчёт принят: {entry['saved']} (номер {state['received']})")
        elif entry and entry.get("command"):
            print(f"команда /{entry['command']}")
        if update_id >= offset:
            offset = update_id + 1
            state["offset"] = offset
    save_state(reports, state)
    return accepted


def next_delay(failures: int, base: int = 15, limit: int = 300) -> int:
    """Пауза перед повтором: 15, 30, 60 … секунд, но не больше пяти минут."""
    step = max(1, int(failures))
    return min(limit, base * (2 ** (step - 1)))


def _is_network_error(exc: ApiError) -> bool:
    """Сетевые сбои повторяем, ошибки API (неверный запрос) — нет."""
    text = str(exc).lower()
    return "нет связи" in text or "timed out" in text or "unreachable" in text


def watch(token: str, reports: Path, api=call) -> None:
    """Ждёт сеть и забирает отчёты, пока процесс не остановят.

    Задача планировщика запускает обычный проход, а этот режим держит окно
    открытым: после обрыва связи он засыпает и сам продолжает работу, когда
    сеть вернётся.
    """
    failures = 0
    print("жду сеть и новые отчёты; остановка — Ctrl+C")
    while True:
        try:
            pull_once(token, reports, api=api)
            failures = 0
        except ApiError as exc:
            if not _is_network_error(exc):
                raise
            failures += 1
            delay = next_delay(failures)
            print(f"сеть недоступна ({exc}); повтор через {delay} c")
            time.sleep(delay)
            continue
        time.sleep(1)


def pull_with_retry(token: str, reports: Path, attempts: int = ONCE_ATTEMPTS,
                    api=call) -> int:
    """Один проход, повторяющий сетевые сбои.

    Задача планировщика стартует при входе в систему, когда сеть ещё
    поднимается: одиночный проход падал с кодом 1 без единого отчёта в
    очереди. Ждём сеть короткими паузами, а ошибки API (неверный токен,
    отказанный запрос) не скрываем.
    """
    failures = 0
    while True:
        try:
            return pull_once(token, reports, api=api)
        except ApiError as exc:
            if not _is_network_error(exc) or failures + 1 >= max(1, attempts):
                raise
            failures += 1
            delay = next_delay(failures)
            log(f"сеть недоступна ({exc}); повтор через {delay} c", reports)
            print(f"сеть недоступна ({exc}); повтор через {delay} c")
            time.sleep(delay)


def main(argv: list[str] | None = None) -> int:
    _reconfigure()
    parser = argparse.ArgumentParser(
        description="Локальный приём отчётов HackicLab из Telegram.")
    parser.add_argument("--reports", default=str(ROOT / "reports"),
                        help="папка для отчётов (по умолчанию reports/)")
    parser.add_argument("--once", action="store_true",
                        help="один проход и выход (по умолчанию)")
    parser.add_argument("--loop", action="store_true",
                        help="ждать новые сообщения, пока не остановят")
    parser.add_argument("--watch", action="store_true",
                        help="как --loop, но переживает обрыв сети")
    parser.add_argument("--interval", type=int, default=POLL_TIMEOUT,
                        help="таймаут long polling, секунды")
    args = parser.parse_args(argv)

    token = find_token()
    reports = Path(args.reports)
    try:
        if args.watch:
            watch(token, reports)
            return 0
        if not args.loop:
            log("старт: проход по расписанию", reports)
            accepted = pull_with_retry(token, reports)
            if not accepted:
                print("готово: новых отчётов нет")
            log(f"проход: принято отчётов — {accepted}", reports)
            return 0
        print("жду сообщения; остановка — Ctrl+C")
        while True:
            pull_once(token, reports)
            time.sleep(1)
    except ApiError as exc:
        print(f"Telegram: {exc}")
        log(f"ошибка: {exc}", reports)
        return 1
    except KeyboardInterrupt:
        print("остановлено")
        return 0


if __name__ == "__main__":
    sys.exit(main())

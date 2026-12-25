"""Представление отчёта: JSON, читаемое превью, имя файла, ссылка на задачу.

Модуль не делает сетевых запросов. Ссылка на GitHub лишь открывается
пользователем в браузере: форму отправляет он сам.
"""

from __future__ import annotations

import json
import urllib.parse
from datetime import date
from pathlib import Path

from .schema import MAX_BYTES

#: Репозиторий, куда пользователь может отправить отчёт вручную.
REPO = "slep-komp-labs/HackicLab"

#: Бот, который принимает отчёты, когда его запустят локально.
BOT_URL = "https://t.me/hackiclab_bot"


def bot_url() -> str:
    """Ссылка на чат с ботом: открывает Telegram, ничего не отправляет."""
    return BOT_URL


#: Метка задачи: по ней отчёты отличаются от обычных обращений.
LABEL = "diagnostics"

#: Предел тела задачи, чтобы ссылка открывалась в любом браузере.
BODY_LIMIT = 6000
#: Предел готовой ссылки: браузеры и GitHub режут более длинные адреса.
URL_LIMIT = 7500


def to_json(report: dict, indent: int = 1) -> str:
    """Отчёт в JSON. Порядок ключей задан сборщиком и не сортируется."""
    text = json.dumps(report, ensure_ascii=False, indent=indent)
    return text[: MAX_BYTES * 2]


def _join(*parts) -> str:
    return " · ".join(str(p) for p in parts if p not in (None, "", 0, False))


def _line(label: str, *values) -> str:
    """Строка превью: подпись и значения через разделитель."""
    body = _join(*values)
    return f"{label}: {body}" if body else f"{label}:"


def _gpu_line(gpu) -> str:
    if not gpu:
        return "none"
    return _join(gpu.get("name"), gpu.get("vendor"), gpu.get("device_id"))


def to_preview(report: dict) -> str:
    """Человекочитаемое превью — ровно то, что попадёт в отчёт."""
    app = report.get("app", {})
    hw = report.get("hardware", {})
    cpu = hw.get("cpu", {})
    net = hw.get("net", {})
    audio = hw.get("audio", {})
    storage = hw.get("storage", {})
    target = report.get("target", {})
    result = report.get("result", {})
    anon = report.get("anon", {})
    board = " ".join(p for p in (hw.get("board_vendor"), hw.get("board_name")) if p)
    cores = (f"{cpu['core_count']}/{cpu['thread_count']}"
             if cpu.get("core_count") else "")

    lines = [
        f"HackicLab {app.get('version', '?')} (build {app.get('build', 0)})"
        f" · {app.get('host_os', '?')}",
        _line("platform", hw.get("platform"), board),
        _line("cpu", cpu.get("name"), cpu.get("vendor"),
              f"gen {cpu['generation']}" if cpu.get("generation") else "",
              cpu.get("codename"), cores),
        f"igpu: {_gpu_line(hw.get('igpu'))}",
        f"dgpu: {_gpu_line(hw.get('dgpu'))}",
        _line("audio", audio.get("codec") or audio.get("name"),
              f"layout {audio['layout_id']}" if audio.get("layout_id") else ""),
        _line("ethernet", net.get("eth_chipset"), net.get("eth_name")),
        _line("wifi", net.get("wifi_chipset"), net.get("wifi_name")),
        _line("bt", net.get("bt_chipset")),
        _line("touchpad", hw.get("touchpad_type"),
              "thunderbolt" if hw.get("has_thunderbolt") else "",
              "nvme" if storage.get("nvme_present") else "",
              "resizable bar" if hw.get("resizable_bar") else ""),
        _line("target macos", target.get("macos") or "n/a",
              target.get("smbios")),
        _line("feature", target.get("feature"),
              f"kexts {target['kext_count']}" if target.get("kext_count") else ""),
        f"result: {result.get('outcome', 'none')}",
    ]
    errors = result.get("errors") or []
    warnings = result.get("warnings") or []
    if errors:
        lines.append("errors:")
        lines.extend(f"  - {item}" for item in errors)
    if warnings:
        lines.append("warnings:")
        lines.extend(f"  - {item}" for item in warnings)
    if anon.get("hardware_key"):
        lines.append(f"hardware_key: {anon['hardware_key']}")
    return "\n".join(lines)


def filename(report: dict, prefix: str = "HackicLab-report") -> str:
    """Имя файла: дата и короткий отпечаток железа."""
    key = str(report.get("anon", {}).get("hardware_key") or "")[:8]
    stamp = date.today().strftime("%Y%m%d")
    tail = f"-{key}" if key else ""
    return f"{prefix}-{stamp}{tail}.json"


def save(report: dict, target=None) -> Path:
    """Сохраняет отчёт рядом с загрузками и возвращает путь.

    Ошибки файловой системы не глушатся: вызывающий код показывает их
    пользователю — иначе он будет думать, что отчёт сохранён.
    """
    if target is None:
        folder = Path.home() / "Downloads"
        if not folder.is_dir():
            folder = Path.home()
        path = folder / filename(report)
    else:
        path = Path(target)
        if path.suffix.lower() != ".json":
            path = path.with_suffix(".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_json(report), encoding="utf-8")
    return path


def _title(report: dict) -> str:
    hw = report.get("hardware", {})
    cpu = str(hw.get("cpu", {}).get("name") or "CPU")
    gpu = hw.get("dgpu") or hw.get("igpu") or {}
    gpu_name = str((gpu or {}).get("name") or "GPU")
    macos = str(report.get("target", {}).get("macos") or "")
    title = " · ".join(part for part in (f"[diag] {cpu}", gpu_name, macos) if part)
    return title[:120]


def _issue_url(report: dict, body: str, repo: str) -> str:
    """Собирает ссылку на форму задачи с готовым телом."""
    query = urllib.parse.urlencode({
        "title": _title(report),
        "body": body,
        "labels": LABEL,
    })
    return f"https://github.com/{repo}/issues/new?{query}"


def issue_url(report: dict, repo: str = REPO) -> str:
    """Ссылка на новую задачу с телом отчёта (отправляет пользователь).

    Длина ссылки ограничена: кириллица в URL-кодировании раздувается втрое,
    поэтому при выходе за предел тело укорачивается бинарным подбором, а
    вместо полного JSON остаётся короткая запись с ``hardware_key``.
    """
    preview = to_preview(report)
    json_block = "\n".join((
        "",
        "```json",
        to_json(report),
        "```",
        "",
        "_Отчёт обезличен: без имени компьютера, серийников, MAC-адресов и путей._",
    ))
    body = preview + json_block
    if len(body) > BODY_LIMIT:
        room = BODY_LIMIT - len(json_block)
        body = (preview[:room].rstrip() + json_block) if room >= 200 \
            else preview[:BODY_LIMIT]
    url = _issue_url(report, body, repo)
    if len(url) > URL_LIMIT:
        # Короткая форма: обрезаем только текст превью (без markdown-блоков),
        # а полный JSON заменяем маленьким валидным блоком с hardware_key.
        short = report.get("anon", {}).get("hardware_key", "")
        tail = (f"\n\n```json\n{{\"schema\": {json.dumps(report.get('schema'))}, "
                f"\"anon\": {{\"hardware_key\": \"{short}\"}}}}\n```")
        low, high = 0, len(preview)
        best = tail
        while low < high:
            middle = (low + high + 1) // 2
            candidate = preview[:middle].rstrip() + tail
            if len(_issue_url(report, candidate, repo)) <= URL_LIMIT:
                low = middle
                best = candidate
            else:
                high = middle - 1
        url = _issue_url(report, best, repo)
    return url


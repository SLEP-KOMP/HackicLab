"""Схема диагностического отчёта: версия, allowlist полей и запреты.

Отчёт — единственное, что может покинуть машину, и только вручную: файл или
форма GitHub, открытая самим пользователем. Список полей фиксирован, поэтому
всё, чего в нём нет, физически не попадает в файл. Тест
``tests/test_telemetry.py`` падает, если в отчёт добавлено поле вне схемы.
"""

from __future__ import annotations

SCHEMA = 1

TOP_KEYS = ("schema", "app", "hardware", "target", "result", "anon")

APP_KEYS = ("name", "version", "build", "host_os", "language")

HARDWARE_KEYS = (
    "platform", "board_vendor", "board_name", "chipset",
    "cpu", "igpu", "dgpu", "audio", "net", "storage",
    "has_touchpad", "touchpad_type", "has_thunderbolt", "resizable_bar",
    "virtual_machine",
)

CPU_KEYS = (
    "name", "vendor", "generation", "codename", "family",
    "core_count", "thread_count", "brand", "model_number",
)

GPU_KEYS = ("name", "vendor", "device_id", "vram_mb")

AUDIO_KEYS = ("name", "codec", "layout_id")

NET_KEYS = ("eth_name", "eth_chipset", "wifi_name", "wifi_chipset",
            "bt_chipset", "has_bt")

STORAGE_KEYS = ("nvme_present", "sata_present")

TARGET_KEYS = ("macos", "feature", "platform_class", "smbios", "kext_count", "kexts")

RESULT_KEYS = ("outcome", "stage", "errors", "warnings", "duration_ms")

ANON_KEYS = ("hardware_key",)

#: Ключи, которых в отчёте не бывает никогда. Проверяются и на верхнем
#: уровне, и во вложенных словарях: это защита от случайного расширения.
FORBIDDEN_KEYS = (
    "serial", "system_serial", "mlb", "uuid", "system_uuid", "rom",
    "mac", "mac_address", "user", "username", "hostname", "host",
    "path", "file", "files", "ip", "ip_address", "product_id",
    "machine_guid", "license", "email",
)

#: Вложенные разделы: имя -> допустимые ключи.
NESTED = {
    "cpu": CPU_KEYS,
    "igpu": GPU_KEYS,
    "dgpu": GPU_KEYS,
    "audio": AUDIO_KEYS,
    "net": NET_KEYS,
    "storage": STORAGE_KEYS,
}

#: Предельный размер отчёта в байтах: столько тело задачи помещается в URL.
MAX_BYTES = 16384


def allowed_paths() -> set[str]:
    """Все допустимые пути полей в виде ``hardware.cpu.generation``."""
    paths: set[str] = set(TOP_KEYS)
    for key in APP_KEYS:
        paths.add(f"app.{key}")
    for key in TARGET_KEYS:
        paths.add(f"target.{key}")
    for key in RESULT_KEYS:
        paths.add(f"result.{key}")
    for key in ANON_KEYS:
        paths.add(f"anon.{key}")
    for key in HARDWARE_KEYS:
        paths.add(f"hardware.{key}")
    for parent, keys in NESTED.items():
        for key in keys:
            paths.add(f"hardware.{parent}.{key}")
    return paths


def _walk(node, prefix: str, problems: list[str]) -> None:
    if not isinstance(node, dict):
        return
    for key, value in node.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if str(key).lower() in FORBIDDEN_KEYS:
            problems.append(f"запрещённое поле: {path}")
            continue
        # Вложенные словари проверяются по своим спискам ключей.
        if path not in _ALLOWED and not isinstance(value, dict):
            problems.append(f"поле вне схемы: {path}")
        if isinstance(value, dict):
            _walk(value, path, problems)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    _walk(item, path, problems)


_ALLOWED = allowed_paths()


def validate(report: dict) -> list[str]:
    """Список нарушений схемы: пусто — отчёт соответствует allowlist."""
    problems: list[str] = []
    for key in report:
        if key not in TOP_KEYS:
            problems.append(f"раздел вне схемы: {key}")
    _walk(report, "", problems)
    return problems

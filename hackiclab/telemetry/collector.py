"""Сбор диагностического отчёта строго по allowlist.

Сеть здесь не используется: функция только формирует словарь из уже
известного профиля железа, версии приложения и результата операции. Всё, что
попадает в отчёт, перечислено в :mod:`hackiclab.telemetry.schema`; строки
проходят через скруббер.
"""

from __future__ import annotations

import json
import sys

from .. import BUILD, __version__
from .schema import MAX_BYTES, SCHEMA
from .scrubber import MAX_LIST, scrub_list, scrub_text

#: Имя приложения в отчёте (не зависит от локали).
APP_NAME = "HackicLab"


def _text(value) -> str:
    if value in (None, "", -1):
        return ""
    return scrub_text(value)


def _number(value, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _bool(value) -> bool:
    return bool(value)


def _host_os(profile) -> str:
    value = str(getattr(profile, "host_os", "") or "").strip().lower()
    if value:
        return value
    if sys.platform.startswith("win"):
        return "windows"
    return "linux"


def _platform_class(profile) -> str:
    return "laptop" if "laptop" in str(getattr(profile, "platform", "")).lower() else "desktop"


def _hardware(profile) -> dict:
    cpu = getattr(profile, "cpu", None)
    audio = getattr(profile, "audio", None)
    net = getattr(profile, "net", None)
    storage = getattr(profile, "storage", None)

    def gpu(obj) -> dict | None:
        if obj is None:
            return None
        return {
            "name": _text(getattr(obj, "name", "")),
            "vendor": _text(getattr(obj, "vendor", "")),
            "device_id": _text(getattr(obj, "device_id", "")),
            "vram_mb": _number(getattr(obj, "vram_mb", 0)),
        }

    return {
        "platform": _text(getattr(profile, "platform", "")),
        "board_vendor": _text(getattr(profile, "board_vendor", "")),
        "board_name": _text(getattr(profile, "board_name", "")),
        "chipset": _text(getattr(profile, "chipset", "")),
        "cpu": {
            "name": _text(getattr(cpu, "name", "")),
            "vendor": _text(getattr(cpu, "vendor", "")),
            "generation": _number(getattr(cpu, "generation", 0)),
            "codename": _text(getattr(cpu, "codename", "")),
            "family": _text(getattr(cpu, "family", "")),
            "core_count": _number(getattr(cpu, "core_count", 0)),
            "thread_count": _number(getattr(cpu, "thread_count", 0)),
            "brand": _text(getattr(cpu, "brand", "")),
            "model_number": _text(getattr(cpu, "model_number", "")),
        },
        "igpu": gpu(getattr(profile, "igpu", None)),
        "dgpu": gpu(getattr(profile, "dgpu", None)),
        "audio": {
            "name": _text(getattr(audio, "name", "")),
            "codec": _text(getattr(audio, "codec", "")),
            "layout_id": _number(getattr(audio, "layout_id", 0)),
        },
        "net": {
            "eth_name": _text(getattr(net, "eth_name", "")),
            "eth_chipset": _text(getattr(net, "eth_chipset", "")),
            "wifi_name": _text(getattr(net, "wifi_name", "")),
            "wifi_chipset": _text(getattr(net, "wifi_chipset", "")),
            "bt_chipset": _text(getattr(net, "bt_chipset", "")),
            "has_bt": _bool(getattr(net, "has_bt", False)),
        },
        "storage": {
            "nvme_present": _bool(getattr(storage, "nvme_present", False)),
            "sata_present": _bool(getattr(storage, "sata_present", False)),
        },
        "has_touchpad": _bool(getattr(profile, "has_touchpad", False)),
        "touchpad_type": _text(getattr(profile, "touchpad_type", "")),
        "has_thunderbolt": _bool(getattr(profile, "has_thunderbolt", False)),
        "resizable_bar": _bool(getattr(profile, "resizable_bar", False)),
        "virtual_machine": _text(getattr(profile, "virtual_machine", "")),
    }


def _language() -> str:
    try:
        from ..i18n import tr

        return str(getattr(tr, "current", "") or "")
    except Exception:
        return ""


def _hardware_key(profile) -> str:
    if profile is None:
        return ""
    try:
        from ..knowledge import registry

        return registry.fingerprint(profile)
    except Exception:
        return ""


def _kext_names(options, kexts) -> list[str]:
    source = kexts if kexts is not None else getattr(options, "kexts", None)
    names: list[str] = []
    for item in list(source or [])[:40]:
        name = str(item).replace("\\", "/").rstrip("/").split("/")[-1]
        name = name.strip()
        if name:
            names.append(name)
    return names


def _size(report: dict) -> int:
    return len(json.dumps(report, ensure_ascii=False).encode("utf-8"))


def fit(report: dict) -> dict:
    """Ужимает отчёт до :data:`MAX_BYTES`, начиная с самых объёмных списков."""
    if _size(report) <= MAX_BYTES:
        return report
    result = report["result"]
    errors = list(result.get("errors") or [])
    for limit in (5, 2, 1):
        result["errors"] = errors[:limit]
        if _size(report) <= MAX_BYTES:
            return report
    result["warnings"] = []
    result["errors"] = errors[:1]
    if _size(report) <= MAX_BYTES:
        return report
    result["warnings"] = []
    result["errors"] = []
    target = report["target"]
    target["kexts"] = list(target.get("kexts") or [])[:10]
    target["kext_count"] = len(target["kexts"])
    if _size(report) <= MAX_BYTES:
        return report
    for key in ("name", "codename", "brand", "model_number"):
        report["hardware"]["cpu"][key] = report["hardware"]["cpu"][key][:40]
    return report


def collect(profile=None, *, options=None, result=None, kexts=None,
            feature: str = "scan") -> dict:
    """Собирает отчёт: железо, цель сборки, результат операции.

    ``profile`` — :class:`hackiclab.scanner.models.HardwareProfile`;
    ``options`` — опции сборки (нужна ``target_macos``), ``result`` — объект с
    ``ok``/``errors``/``warnings``. Любой аргумент может быть ``None``:
    отчёт остаётся корректным, просто менее подробным.
    """
    errors = getattr(result, "errors", None) if result is not None else None
    warnings = getattr(result, "warnings", None) if result is not None else None
    if result is None:
        outcome = "none"
    else:
        outcome = "ok" if bool(getattr(result, "ok", False)) else "fail"

    names = _kext_names(options, kexts)
    report = {
        "schema": SCHEMA,
        "app": {
            "name": APP_NAME,
            "version": str(__version__),
            "build": _number(BUILD),
            "host_os": _host_os(profile),
            "language": _language(),
        },
        "hardware": _hardware(profile) if profile is not None else _hardware(object()),
        "target": {
            "macos": _text(getattr(options, "target_macos", "")),
            "feature": _text(feature),
            "platform_class": _platform_class(profile),
            "smbios": _text(getattr(profile, "smbios_model", "")),
            "kext_count": len(names),
            "kexts": names,
        },
        "result": {
            "outcome": outcome,
            "stage": _text(feature),
            "errors": scrub_list(errors, limit=MAX_LIST),
            "warnings": scrub_list(warnings, limit=MAX_LIST),
            "duration_ms": _number(getattr(result, "duration_ms", 0)),
        },
        "anon": {"hardware_key": _hardware_key(profile)},
    }
    return fit(report)

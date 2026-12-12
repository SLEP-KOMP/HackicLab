"""Модуль сканирования и модели аппаратного профиля.

Инструмент работает на Windows: железо читается через WMI/PnP, а остальной
код работает с общим ``HardwareProfile`` и о платформе не думает.
"""

from __future__ import annotations

from .models import (
    AudioInfo,
    CPUInfo,
    DisplayProfile,
    GPUInfo,
    HardwareProfile,
    NetInfo,
    StorageInfo,
)
from .windows_scanner import WindowsScanner as Scanner
from .windows_scanner import scan_hardware

__all__ = [
    "AudioInfo",
    "CPUInfo",
    "DisplayProfile",
    "GPUInfo",
    "HardwareProfile",
    "NetInfo",
    "Scanner",
    "StorageInfo",
    "scan_hardware",
]

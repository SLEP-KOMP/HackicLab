"""Правило версий HackicLab: публичная версия и версия файла.

Публичная версия (``hackiclab.__version__``) — четыре числа: 1.4.0.2. Её видят
пользователи: заголовки релизов, страница «О программе», имена файлов.

Версия файла Windows — те же четыре числа: 1.4.0.2. Четвёртое число —
номер пересборки того же релиза: при замене файла в уже вышедшем релизе оно
растёт, поэтому Windows и установщики отличают сборки, а апдейтер не путает
пересборку с новой версией.

Раньше строка ``FileVersion`` и числовой ``filevers`` жили порознь, и релизы
1.1.0/1.2.0 уехали с версией 1.0.0 в свойствах файла. Теперь оба поля
собираются из одной функции, а тест сверяет файл ``version_info.txt`` в
репозитории с этой функцией.
"""

from __future__ import annotations

import re

_BUILD_DEFAULT = 0


def parse_version(version: str) -> tuple[int, int, int]:
    """``"1.3.0"`` → ``(1, 3, 0)``; мусор в конце отбрасывается."""
    numbers = [int(part) for part in re.findall(r"\d+", version or "")[:3]]
    while len(numbers) < 3:
        numbers.append(0)
    return numbers[0], numbers[1], numbers[2]


def file_version(version: str, build: int = _BUILD_DEFAULT) -> tuple[int, int, int, int]:
    major, minor, patch = parse_version(version)
    return major, minor, patch, max(0, int(build))


def file_version_text(version: str, build: int = _BUILD_DEFAULT) -> str:
    return ".".join(str(part) for part in file_version(version, build))


def version_info_text(version: str, build: int = _BUILD_DEFAULT,
                      description: str = "HackicLab - сборщик EFI для Hackintosh (OpenCore)",
                      exe_name: str | None = None) -> str:
    """Содержимое version_info.txt для PyInstaller (числа == строки)."""
    numbers = file_version(version, build)
    text = file_version_text(version, build)
    exe = exe_name or f"HackicLab_{version}_windows_x64.exe"
    return (
        "VSVersionInfo(\n"
        "  ffi=FixedFileInfo(\n"
        f"    filevers={numbers},\n"
        f"    prodvers={numbers},\n"
        "    mask=0x3f,\n"
        "    flags=0x0,\n"
        "    OS=0x40004,\n"
        "    fileType=0x1,\n"
        "    subtype=0x0,\n"
        "    date=(0, 0)\n"
        "  ),\n"
        "  kids=[\n"
        "    StringFileInfo([\n"
        "      StringTable('040904B0', [\n"
        "        StringStruct('CompanyName', 'HackicLab'),\n"
        f"        StringStruct('FileDescription', '{description}'),\n"
        f"        StringStruct('FileVersion', '{text}'),\n"
        "        StringStruct('InternalName', 'HackicLab'),\n"
        "        StringStruct('LegalCopyright', 'MIT License'),\n"
        f"        StringStruct('OriginalFilename', '{exe}'),\n"
        "        StringStruct('ProductName', 'HackicLab'),\n"
        f"        StringStruct('ProductVersion', '{text}')\n"
        "      ])\n"
        "    ]),\n"
        "    VarFileInfo([VarStruct('Translation', [1033, 1200])])\n"
        "  ]\n"
        ")\n"
    )

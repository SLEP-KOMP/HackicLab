# HackicLab 1.7.0.0 — 871 конфигурация, KEXT_DB v2 и офлайн-набор кекстов

Обновление базы железа, сборщика и встроенного набора кекстов. Каталог
вырос до **871 конфигурации**, сборщик переведён на **KEXT_DB v2** с
зависимостями, конфликтами и Darwin-диапазонами, а встроенный
офлайн-набор пополнен проверенными кекстами с лицензиями и исходниками.

Варианты поставки:

- `HackicLab_1.7.0.0_windows_x64_setup.exe` — установщик Inno Setup: выбор
  языка, ярлыки в меню «Пуск» и на рабочем столе, удаление через панель
  управления «Программы и компоненты» с очисткой пользовательских данных;
- `HackicLab_1.7.0.0_windows_x64.zip` — портативная onedir-папка (EXE и
  `_internal/`), быстрый запуск без распаковки во временный каталог.

## Каталог железа: 871 конфигурация

Добавлены 10 новых конфигураций:

- Gigabyte Z890 GAMING X WIFI7 · Intel Core Ultra 7 265K + RX 6800 XT
  (Sequoia 15);
- MSI PRO X870-P WIFI · AMD Ryzen 9 9950X + RX 6800 (Sequoia 15);
- ThinkPad X13 Gen 3 Intel · Core i7-1260P + Iris Xe (WhateverXe,
  Sequoia/Tahoe);
- CHUWI MiniBook X U300 · Intel U300 + UHD 48 EU (WhateverXe,
  Big Sur–Tahoe);
- GPD MicroPC 2 · Intel N250 (Twin Lake) + 32 EU (WhateverXe,
  Big Sur–Sequoia);
- Beelink Mini S12 Pro / EQ12 · Intel N100 + UHD 24 EU (WhateverXe,
  Big Sur–Tahoe);
- ThinkPad T14 Gen 4 AMD · Ryzen 7 PRO 7840U + Radeon 780M (NullArc,
  Tahoe);
- ThinkPad T14 Gen 4 AMD · Ryzen 5 PRO 7540U + Radeon 740M (NullArc,
  Tahoe);
- AM5 · Ryzen 7 8700G + Radeon 780M (NullArc, Tahoe);
- AM5 · Ryzen 5 8600G + Radeon 760M (NullArc, Tahoe).

У всех новых карточек указаны корректные потолки macOS, кексты, SSDT и
источники; для APU-сборок на Phoenix/Rembrandt — исследовательские
профили с `NullArc`, для Intel Iris Xe/UHD — `WhateverXe`.

## KEXT_DB v2 и сборщик

- Поля `source_type`, `selection_mode`, `components`, `dependencies`,
  `conflicts`, `load_after`, `hardware_match`, `darwin_min/max`,
  `stability`, `install_target`, `verified_version`,
  `verification_status`, `source_commit`.
- Топосортировка `load_after` (Lilu первым, защита от циклов), разрешение
  зависимостей в `select_kexts()`, компонентный allow-list в сборщике,
  логирование конфликтов `find_kext_conflicts()`.
- `MinKernel`/`MaxKernel` в `Kernel/Add` выводятся из `darwin_min/max`;
  в `EFI/OC/kext-install-manifest.json` (`schema_version: 2`) пишутся
  компоненты и статусы `installed/missing/generated/manual_required`.

## Офлайн-набор кекстов и лицензии

Встроенный набор (`hackiclab/assets/kexts/offline`, `manifest.json`)
вырос до **18 кекстов**; сборщик берёт их из набора раньше сети с
обязательной сверкой SHA-256:

- Acidanthera, BSD-3-Clause: `Lilu` 1.7.2, `VirtualSMC` 1.3.8,
  `WhateverGreen` 1.7.1, `AppleALC` 1.9.8, `NVMeFix` 1.1.3,
  `RestrictEvents` 1.1.6, `AirportBrcmFixup` 2.2.1, `CPUFriend` 1.3.0,
  `HibernationFixup` 1.5.4, `FeatureUnlock` 1.1.8, `BrightnessKeys` 1.0.3,
  `RTCMemoryFixup` 1.0.7;
- `WhateverXe` 0.9.0 (BSD-3-Clause), `Radeonized` 0.1.1 (MIT + AMD
  microcode), `NullArc` 0.4.0-alpha (MIT/GPL-2.0);
- GPL/APSL-кексты с текстами лицензий и архивами исходников:
  `IntelMausiEthernet` 1.0.8 (GPL-2.0), `VoodooI2C` 2.9.1 (GPL-3.0),
  `VoodooPS2Controller` 2.3.7 (APSL-2.0; в PlugIns входит `VoodooInput.kext`).

Лицензионная модель KEXT_DB: `license_id`, `license_files`,
`third_party_licenses`, `redistribution_policy`
(`allowed_with_notices` / `source_required` / `verbatim_only` /
`manual_only` / `blocked` / `unknown`), `source_archive_url`,
`source_archive_sha256`; для смешанных пакетов лицензия задаётся и на
уровне `KextComponent`.

Не входят в набор: `NootRX`/`NootedRed` (лицензия ChefKiss OKL,
`blocked`), `RealtekRTL8100` (лицензия не указана), `USBToolBox`
(в репозитории кекста нет файла лицензии, MIT только у утилиты
`USBToolBox/Tool`), `itlwm`/`AirportItlwm` (GPL-2.0 + отдельная лицензия
Intel iwlwifi firmware, версионные архивы ~15 МБ). Они остаются
сетевыми или ручными.

## Интерфейс, диагностика и прочее

- Кнопки «Скачать …» для всех ручных кекстов (`NootRX`,
  `RealtekRTL8100`, `AppleIntelE1000e`, `FakePCIID`, `ACPIBatteryManager`,
  `SATA-unsupported`, `Sinetek-rtsx`, `VoodooTSCSync`) — на странице
  ручной сборки и в мастере автосборки; каждая открывает официальную
  страницу загрузки.
- Диалог «Источники кекстов»: `RTL812xLucy`, ручные и прямые ссылки
  помечаются корректно; встроенные кексты — «встроен в программу
  (офлайн-набор)».
- Исправления запуска установленной программы с правами администратора
  (код 740: `shellexec` в установщике и самоповышение через
  `ShellExecuteW("runas")`), `Resources/Audio` для текстового меню,
  обновлённые payloads OCLP, исправленные потолки и классификация
  оборудования из предыдущих итераций 1.7.0.0.

## Thunderbolt, платы, чипсеты и периферия

Сохранены обновления базы знаний: контроллеры Thunderbolt 1–5 и платы
расширения, каталог материнских плат с встроенным Thunderbolt, чипсеты
AMD AM5/HEDT и Intel LGA1851/LGA2011/LGA1151/1151v2/LGA3647/4189,
Ethernet (I350, Intel 10GbE, RTL8100, Killer E2600/E3000/E3100X и др.),
предупреждения по eMMC/RAID/SAS, ручной выбор Threadripper и
синхронизация VK Mini App.

## Документация

- `AGENTS.md` и `docs/matrix-verification.md` дополнены разделами о
  KEXT_DB v2, лицензионной модели, офлайн-наборе и проверках матрицы.
- `tools/matrix_check.py`, `tools/intake.py`, `tools/ui_check.py` и
  `tools/vm_boot_test.py` остаются единым контуром проверки.

## Проверено

- `ruff check hackiclab tests tools` — чисто.
- Точечные тесты: `test_kext_offline.py` 15/15, `test_kext_v2.py` 8/8,
  `test_kexts.py` 68/68, `test_ocboot_hw.py` 14/14, `test_integrity.py`
  6/6, `test_kext_order.py` 8/8, `test_kext_manual.py` 14/14,
  `test_configs.py` 21/21, `test_options_panel.py` 14/14.
- Быстрый матричный срез `python tools/matrix_check.py --quick` — 94/94 OK
  (187 с) после расширения каталога; CI `tests` на `3174a5a` и `10d18bf`
  — success.
- Сборки `HackicLab_1.7.0.0_windows_x64.zip` (SHA-256
  `91ecc6ea0b39ea6b49413ce4dbcc3a3152b1b6d9300d124a33cab8dbf67c1e61`)
  и `HackicLab_1.7.0.0_windows_x64_setup.exe` (SHA-256
  `b93212f97f08fea3e9423cc44c6cee28cc0c7f77d8df0a784eeefdfe1f97939d`)
  пересобраны локально 24.12.2026; `--check-i18n` у собранного EXE —
  код 0; офлайн-набор (18 кекстов, включая P2-исходники и лицензии)
  проверен внутри onedir-сборки.

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы:
ВКонтакте https://vk.ru/hackiclab и Telegram https://t.me/+1i2afjeSEoxMTEy.

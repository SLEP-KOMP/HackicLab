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
теперь содержит **только 8 ручных кекстов**, которые нельзя скачать
автоматически из GitHub-релизов; сборщик берёт их из набора раньше сети с
обязательной сверкой SHA-256:

- `ACPIBatteryManager` 1.90.1 (APSL-2.0), `AppleIntelE1000e` 3.3.7
  (GPL-2.0), `FakePCIID` 1.3.15 (GPL-2.0), `RealtekRTL8100` 2.0.1
  (GPL-2.0-or-later), `SATA-unsupported` 1.0.2 (CC-BY-NC-SA-4.0,
  `AMD-SATA-unsupported.kext`), `Sinetek-rtsx` 1.0 (ISC),
  `VoodooTSCSync` 2.0 (GPL-2.0) — с текстами лицензий и архивами
  исходников;
- `NootRX` 1.0.0 — ChefKiss Open Knowledge License (неизменённая
  официальная сборка, вложение `NootRX-LICENSE.txt`).

Кексты, которые нормально скачиваются с GitHub (`Lilu`, `VirtualSMC`,
`WhateverGreen`, `AppleALC`, `NVMeFix`, `RestrictEvents`,
`AirportBrcmFixup`, `CPUFriend`, `HibernationFixup`, `FeatureUnlock`,
`BrightnessKeys`, `RTCMemoryFixup`, `WhateverXe`, `Radeonized`, `NullArc`,
`IntelMausiEthernet`, `VoodooI2C`, `VoodooPS2Controller`), из офлайн-набора
убраны и снова скачиваются из официальных источников.

Лицензионная модель KEXT_DB: `license_id`, `license_files`,
`third_party_licenses`, `redistribution_policy`
(`allowed_with_notices` / `source_required` / `verbatim_only` /
`manual_only` / `blocked` / `unknown`), `source_archive_url`,
`source_archive_sha256`; для смешанных пакетов лицензия задаётся и на
уровне `KextComponent`.

Не входят в набор: `NootedRed` (ChefKiss OKL, `blocked`), `USBToolBox`
(в репозитории кекста нет файла лицензии, MIT только у утилиты
`USBToolBox/Tool`), `itlwm`/`AirportItlwm` (GPL-2.0 + отдельная лицензия
Intel iwlwifi firmware, версионные архивы ~15 МБ).

## Графическое меню и темы OpenCanopy

- Исправлены пустые карточки тем: превью теперь читаются из того же кэша
  `cache/canopy/Resources`, куда `ensure_resources` скачивает OcBinaryData
  (раньше карточки искали иконки в `cache/resources` и оставались тёмными,
  даже когда иконки уже были загружены).
- Добавлены современные темы OpenCanopy:
  - **Tahoe 26** — в стиле macOS 26 (`xtomasnemec/OpenCore-26`,
    CC-BY-NC-SA-4.0);
  - **BsxM1** — популярная минималистичная тёмная тема от Blackosx
    (`blackosx/BsxM1`);
  - светлые темы с собственным фоном от Blackosx:
    **BlueSky** (`blackosx/BsxDebossBlueSkyWater` — фон неба и воды),
    **BluePlain** (`blackosx/BsxDebossBluePlain` — ярко-синий фон) и
    **Silver** (`blackosx/BsxImacSilver` — серебристый фон).
- Карточки тем теперь всегда стоят в один ряд: на широком окне помещаются
  все темы, на узком ряд прокручивается по горизонтали, а не переносится на
  второй ряд с пустой половиной.
- Превью темы рисуется из её собственных иконок и фона (`Background.icns`);
  светлый или тёмный фон превью определяется самой темой, а не темой окна
  (раньше все превью выглядели тёмными). Пока сторонняя тема не скачана,
  вместо пустой чёрной карточки показывается её короткое имя; подписи
  вариантов — короткие (`Tahoe`, `BsxM1`, `BlueSky`, `BluePlain`, `Silver`).
- Темы не встроены в программу: они скачиваются по запросу из исходных
  GitHub-репозиториев в `EFI/OC/Resources/Image/<Vendor>/<Theme>` и попадают
  в EFI только если выбраны. Кнопка «Загрузить превью» подтягивает и
  официальные варианты Acidanthera, и современные темы.
- Исправлено копирование сторонних тем из папки (`custom/<имя>`) и проверка
  `missing_parts` для тем с вендором.
- В `README.md` добавлено пояснение про уведомление Microsoft Defender при
  запуске портативной сборки из скачанного ZIP (Mark of the Web): помочь
  может `Setup.exe`, «Разблокировать» ZIP перед распаковкой или
  `Unblock-File`; полностью убирает предупреждение только подпись кода.

## Интерфейс, диагностика и прочее

- Чекбокс «Отключить dGPU» перенесён в строку «Графика» ручной сборки
  рядом с выбором GPU (как «Нативный интерфейс» у Wi-Fi) и получил короткую
  подпись; в ручном блоке «Дополнительно» он больше не дублируется.
- Все ручные кексты (`NootRX`, `RealtekRTL8100`, `AppleIntelE1000e`,
  `FakePCIID`, `ACPIBatteryManager`, `SATA-unsupported`, `Sinetek-rtsx`,
  `VoodooTSCSync`) перенесены в офлайн-набор, поэтому блок «Кексты, которых
  нет в релизах» с кнопками «Скачать …» и «Импортировать кекст…» убран из
  интерфейса автоматической и ручной сборки.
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
- Исправлена тема по умолчанию: тесты больше не перезаписывают
  `~/.hackiclab/ui.json` (иначе после тестов запускалась `dark` вместо
  `system`), а `apply_theme()` не сохраняет тему — это делает только клик по
  плитке. Контраст тем приведён к WCAG ≥ 4.5.
- Полный набор тестов: **88/88 модулей OK**, пропущенных тестов нет; в том
  числе UI-тесты кнопок, тем, USB-карты, диагностики, i18n и валидации.
- Полная матрица `python tools/matrix_check.py --stage all --full --workers 6`:
  **4079/4079 OK** за 5125 с — каталог 1740, ручные наборы 149, миксы 2175
  (GPU 870, Wi-Fi 870, jumble 435), extras 15. У всех кейсов подтверждены
  `recovery_ok`, `audio_ok`, `menu_ok`, `gui_ok`, `usbmap_ok`, `manifest_ok`,
  `ocvalidate_ok`; UI-аудит: 11 страниц, 116 кнопок, 0 ошибок.
- Отдельные стадии: `--stage usb` — OK (3 контроллера, 27 портов),
  `--stage pack` — OK (5/5 проверок).
- Реальная загрузка современных тем проверена: `Modern\Tahoe` — 89 файлов
  `.icns`, `Blackosx\BsxM1` — 85 файлов `.icns`, новые светлые
  `BlueSky`, `BluePlain` и `Silver` — по 85 файлов `.icns` с `Background.icns`.
- Тесты тем и интерфейса после правки: `test_themes` — 20/20,
  `test_components` — 19/19, `test_options_panel` — 14/14,
  `test_canopy` — 8/8, `test_bg_adapt` — 11/11,
  `test_i18n.TranslationTests` — 6/6; `python tools/ui_check.py` —
  `ok: true` (11 страниц, 116 кнопок, 0 проблем).
- CI `tests` на `3b685a2` — success.
- Сборки `HackicLab_1.7.0.0_windows_x64.zip` (SHA-256
  `3ac2b4baf8c1fe01a5a1a4ea4ba6c60aba60b2dd83542cfaf63b269d9fa1cc0d`)
  и `HackicLab_1.7.0.0_windows_x64_setup.exe` (SHA-256
  `05bd1fc858709cfa374fe3fce6355ccfdb2342f8b082f7e341d65f610b077faa`)
  пересобраны локально 24.12.2026; `--check-i18n` у собранного EXE —
  код 0; офлайн-набор (8 ручных кекстов, лицензии и исходники)
  проверен внутри onedir-сборки и ZIP (25 файлов).

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы:
ВКонтакте https://vk.ru/hackiclab и Telegram https://t.me/+1i2afjeSEoxMTEy.

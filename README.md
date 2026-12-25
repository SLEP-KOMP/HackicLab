# HackicLab

<p align="center">
  <img src="hackiclab/assets/branding/logo-256.png" alt="Логотип HackicLab: синий градиентный квадрат с белой буквой H и дорожкой к узлу" width="140">
</p>

**Интеллектуальный сборщик Hackintosh EFI** — GUI-приложение (RU/EN), которое сканирует ваше железо на Windows, автоматически подбирает и **реально скачивает** kext и OpenCore, генерирует `config.plist` по **полной схеме OpenCore**, прогоняет его через **ocvalidate** начисто и даёт рекомендации. Включает запись EFI на USB и полноценный установщик macOS Recovery.

[![Release](https://img.shields.io/github/v/release/slep-komp-labs/HackicLab?include_prereleases&style=flat-square&label=Release)](https://github.com/slep-komp-labs/HackicLab/releases)
[![Downloads](https://img.shields.io/github/downloads/slep-komp-labs/HackicLab/total?style=flat-square&label=Downloads)](https://github.com/slep-komp-labs/HackicLab/releases)
[![Лицензия: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Платформа: Windows](https://img.shields.io/badge/platform-Windows-0078d6.svg)](https://github.com/slep-komp-labs/HackicLab)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![GUI: PySide6](https://img.shields.io/badge/GUI-PySide6-green.svg)](https://doc.qt.io/qtforpython/)
[![ВКонтакте](https://img.shields.io/badge/VK-HackicLab-0077FF.svg)](https://vk.ru/hackiclab)
[![Telegram](https://img.shields.io/badge/Telegram-HackicLab%20Chat-229ED9.svg)](https://t.me/+1i2afjeSEoxMTEy)

> **Статус:** опубликованная версия v1.6.0.1 — обычный (Latest) релиз; в репозитории готовится 1.7.0.0 (пока не опубликована). Функции активно
> развиваются; перед операциями записи EFI на USB обязательно сохраняйте резервные копии
> важных данных.

## Возможности

- **Автоматическая сборка** — первый пункт меню: сканирование и семь шагов (железо → macOS → носитель → режим → Wi-Fi → опции → сборка) с навигацией «Назад/Далее», подсказками по каждому шагу и живым журналом. Список macOS ограничен тем, что поддерживает ваше железо, а на Sequoia/Tahoe мастер сам подставляет `itlwm`, если выбран `AirportItlwm`. На шаге «Опции» — отключение дискретной видеокарты (`-wegnoegpu`), мультизагрузка с Linux (`OpenLinuxBoot.efi`) и отчёт о сборке рядом с EFI.
- **Восстановление EFI из резервных копий** — копии создаются автоматически перед перезаписью EFI на флешке; на вкладке «Запись на USB» можно вернуть любую из них, текущая EFI при этом тоже сохраняется.
- **Два режима сборки** — «Автоматическая» со сканированием по шагам и «Ручная»: железо вручную, параметры и сборка отдельными шагами, с отчётом после сборки.
- **Меню с группами и подписями** — девять пунктов в группах «Начало», «Сборка», «Инструменты» и «Ещё»; у каждого пункта есть короткое пояснение, активный пункт выделяется акцентом темы.
- **Подробная карточка железа** — процессор с поколением и ядрами, графика с device-id, аудиокодек с layout, Ethernet, **модель Wi-Fi-адаптера** (например, MediaTek MT7925), Bluetooth, накопители, платформа, Thunderbolt (контроллер и заметка из базы), материнская плата с заметкой каталога (Thunderbolt/SSDT) и целевой SMBIOS.
- **Автосканирование железа** на Windows (CPU/GPU/аудио/сеть/host-платформа) через WMI/CIM/PnP/PowerShell с аккуратной детекцией активных беспроводных адаптеров (Wi-Fi/BT по PnP device-id, включая нативные Apple-модули Broadcom BCM94360).
- **Реальная загрузка** OpenCore и kext (Lilu, VirtualSMC, AppleALC и др.) с GitHub с локальным кэшем и обходом лимитов API.
- **Генерация `config.plist` по полной схеме OpenCore (сейчас 1.0.8)** — проходит `ocvalidate` начисто, без ошибок «Missing key».
- **Автоподбор SMBIOS под выбранную macOS-версию** — модель (iMacPro1,1 / MacPro7,1 и т.д.) и Serial/MLB/UUID/ROM подбираются автоматически и реально записываются в `config.plist`. Серийный номер собирается в формате Apple (12 символов, base34, согласованные год и неделя), ROM — unicast MAC. Нужную модель можно указать и вручную («Авто» / iMacPro1,1 / MacPro7,1 / …) — и в ручной сборке, и в мастере; список моделей подстраивается под платформу (ноутбук / AMD / Intel), а несовместимая с выбранной macOS модель отмечается предупреждением. Выбор сохраняется между запусками.
- **UEFI-пути PCI из PnP** — сканер строит `PciRoot(0x0)/Pci(…)` по дереву устройств, поэтому в `DeviceProperties` попадают `layout-id` аудио и `built-in` для Ethernet/Wi-Fi (от этого зависят iMessage и App Store).
- **Layout-id по базе AppleALC** — таблица поддерживаемых layout для 122 кодеков (AppleALC 1.9.8): предлагается только то, что реально есть в кексте, иначе звука не будет.
- **SSDT-USB-Reset по DSDT** — таблица собирается под конкретную плату (поиск `Device (RHUB)`) и компилируется `iasl`; AWAC-таблица добавляется только если часы AWAC есть в DSDT.
- **«Почему так собрано»** — после сборки HackicLab объясняет каждое решение (SMBIOS, SecureBootModel, SSDT, kexts, квирки Booter/Kernel, SIP, iGPU) по реально сгенерированному `config.plist`; объяснение можно сохранить в `.md` рядом с EFI.
- **Проверка обновлений кекстов** — кнопка на вкладке сборки читает версии из `Contents/Info.plist` собранного EFI и сверяет с последними релизами GitHub: показывает «было → вышло» по каждому кексту. Ничего не скачивает и не меняет.
- **Отдельная вкладка «Валидация»** — детальный свод `ocvalidate` по категориям (пропущенные ключи / ошибки схемы / предупреждения), повторная и ручная валидация.
- **Аудит готового EFI** прямо на вкладке «Валидация»: структура `BOOT/OpenCore.efi`, UEFI-драйверы, kexts и порядок загрузки (Lilu), осиротевшие ACPI-ренеймы, USB-маппинг, PlatformInfo/SMBIOS, SIP и boot-args — с уровнями «ошибка / предупреждение / инфо». В конце — **проверка целостности**: сборка оставляет `.hackiclab-manifest.json` со sha256 всех файлов (в корне папки сборки рядом с `EFI`, а после записи на USB — в корне `EFI`), и аудит показывает, что изменили, удалили или добавили после сборки (правка config.plist руками, подмена кекста, вирус). 
- **Выбор macOS-версии** перед сборкой (Tahoe…High Sierra) с защитой от несовместимости железа.
- **Анализ ваших файлов**: укажите папку с kext/EFI — HackicLab сопоставит с железом, найдёт недостающие kext, несовместимости и даст рекомендации.
- **Проверки совместимости по источникам** — RX 580 2048SP (device-id `6FDF`) помечается как неподдерживаемая, Intel I211 получает AppleIGB вместо IntelMausi, MediaTek Wi-Fi/BT и Broadcom на Sonoma+ получают явные предупреждения, на Ryzen проверяется наличие патчей AMD Vanilla в `config.plist`, а для Thunderbolt выводится статус контроллера (Titan/Alpine/Maple Ridge, TB1/2/5) и подсказка по BIOS/SSDT.
- **База Thunderbolt и материнских плат** — контроллеры Thunderbolt 1–5 с PCI Device ID (Light/Cactus/Falcon/Alpine/Titan/Maple/Goshen/Barlow Ridge), платы расширения (Gigabyte GC-TITAN/ALPINE/MAPLE RIDGE, ASUS ThunderboltEX 3, ASRock TB3 AIC), требования к подключению (Thunderbolt header, DP IN, PCIe x4, SSDT) и каталог плат с встроенным TB3 (Gigabyte Z390 DESIGNARE / Z490 VISION D / B550 VISION D / X299X DESIGNARE 10G / Z390 AORUS XTREME, ASRock ITX, ASUS ProArt Z490-CREATOR 10G).
- **Вкладка «Источники»** — проверенные ссылки (Dortania OpenCore/AMD/GPU/Wireless, AppleIGB, itlwm, OCLP, примеры готовых EFI mikigal/subhead/Maxritz) плюс **каталог типовых конфигураций**: настольные Intel и AMD, ноутбуки, мини-ПК и рабочие станции с поиском, фильтром по категориям, статусом поддержки и списком нужных kext/SSDT/quirks.
- **Запись EFI на USB**: выбор флешки, режимы Full/Formatted/Repair, подтверждение вводом фразы, BIOS-чеклист. Карта портов и карта дисков живут на отдельной вкладке «USB-карта для своей EFI», а не в записи.
- **Карта USB-портов (UTBMap)** — вкладка «USB-карта для своей EFI»: порты и скорости читаются через `usbdump.exe` из USBToolBox (скачивается сам), а если его запустить нельзя — из DSDT прошивки через `iasl`. macOS держит только 15 портов на контроллер, поэтому лишние порты снимаются флажками, а готовая карта сохраняется как `UTBMap.kext`.
- **Вкладка «Для админов»** — сетевая загрузка PXE/HTTP(S) из меню OpenCore (OpenNetworkBoot): режим (PXE, HTTP(S) или оба), адрес образа, статический IPv4, сертификат для HTTPS, проверка параметров и готовая инструкция для сервера с опциями DHCP 66/67. Настройки попадают в следующие сборки — и автоматическую, и ручную; обычной установке с флешки они не нужны.
- **Карта дисков и загрузчиков** — только чтение: диски, разделы, ESP, Windows / OpenCore / Linux / rEFInd, предупреждения о дубликатах OpenCore и MBR-разметке.
- **Проверка лога OpenCore (Log Checker)** — разбор boot-лога по 17 типовым ошибкам с подсказкой на RU/EN и кнопкой включения логирования в `config.plist`.
- **Полноценный установщик macOS Recovery** — загрузка установочных файлов Apple (BaseSystem.dmg, ≈0,9 ГБ) в `com.apple.recovery.boot`.
- **Оформление** — по умолчанию следует теме Windows; переключатели в виде экранов монитора (системная, светлая, тёмная), встроенные темы в духе macOS (Aqua, Графит, Sonoma, Big Sur, Midnight, Space Gray, Sequoia, Monterey) и выбор акцентного цвета. Интерфейс подстраивается под низкие и высокие разрешения (от 1024×768 до 4K). Современный интерфейс PySide6, **два языка** (русский/английский).
- **Проверка и установка обновлений** — приложение спрашивает последний релиз на GitHub, показывает список изменений и обновляет себя: установленная копия тихо запускает новый `Setup.exe`, портативная — скачивает ZIP, проверяет sha256, заменяет папку и перезапускается. Скачанные файлы сверяются по `sha256`.
- **Модель «сначала бесплатно»**: скан, сборка и анализ бесплатны; задел под Premium-функции (`license.py`).

## Требования

- **Платформа:** Windows (64-бит).
- **Python 3.10+** (для запуска из исходников) либо готовый `HackicLab_<версия>_windows_x64_setup.exe` или `HackicLab_<версия>_windows_x64.zip`.

## Загрузка

Готовый дистрибутив для Windows — в разделе [Releases](https://github.com/slep-komp-labs/HackicLab/releases). Два варианта на выбор:

- `HackicLab_<версия>_windows_x64_setup.exe` — **установщик** (Inno Setup). Сначала спрашивает язык установки, затем устанавливает программу в `Program Files`, создаёт ярлык в меню «Пуск» и (по желанию) на рабочем столе; удаляется через «Установка и удаление программ» / «Программы и компоненты» вместе с пользовательскими данными в `%USERPROFILE%\.hackiclab` и `%LOCALAPPDATA%\HackicLab`. Запуск быстрый, без временной распаковки.
- `HackicLab_<версия>_windows_x64.zip` — **портативная папка** (onedir). Распакуйте архив целиком и запускайте `HackicLab_<версия>_windows_x64.exe` из папки: установка не нужна, временной распаковки нет, окно не мелькает, запуск быстрый. Переносить нужно всю папку, а не только EXE.

Оба варианта запускаются от администратора и умеют обновляться из GitHub. ZIP поддерживается Windows «из коробки» (без RAR и дополнительных программ), а контрольная сумма лежит рядом файлом `*.sha256`.

> **Уведомление Windows при запуске из ZIP.** Если скачанный с GitHub ZIP распаковать Проводником, Windows ставит файлам метку «скачано из интернета» (Mark of the Web). Неподписанный EXE с такой меткой Microsoft Defender проверяет в облаке — отсюда уведомление «Требуется сканирование в системе безопасности». Это поведение Windows, а не ошибка HackicLab. Чтобы не видеть его при каждом запуске: установите программу через `Setup.exe` (у установленной копии метки уже нет) или перед распаковкой ZIP откройте его свойства → «Разблокировать» (либо выполните `Unblock-File .\HackicLab_<версия>_windows_x64.zip`), затем распакуйте заново. Полностью исключить предупреждение для портативной сборки можно только цифровой подписью кода.

[Скачать последнюю опубликованную сборку](https://github.com/slep-komp-labs/HackicLab/releases/latest).

## Технологии

| Слой | Технология |
|------|-----------|
| Язык | Python 3.10+ |
| GUI | PySide6 (Qt), темы (системная по умолчанию), i18n |
| Сканер | WMI / CIM / PnP / PowerShell |
| Конфиг | plistlib (config.plist OpenCore) |
| Валидация | встроенный `ocvalidate` из пакета OpenCore |
| Сеть | GitHub Releases (redirect `latest` + `expanded_assets`) |
| Упаковка | PyInstaller (onedir) → `..._windows_x64.zip`; Inno Setup → `..._windows_x64_setup.exe` |
| Монетизация | `license.py` (Free → Premium) |

Архитектура ядра переиспользует проверенные подходы экосистемы OpenCore: [OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify), [SSDTTime](https://github.com/corpnewt/SSDTTime), [USBToolBox](https://github.com/USBToolBox/tool), [acidanthera/OpenCorePkg](https://github.com/acidanthera/OpenCorePkg).

## Установка (разработка)

```powershell
python -m pip install -r requirements.txt
python main.py
```

Собранная программа всегда запускается от администратора: права запрашиваются один раз при старте, поэтому запись на флешку идёт без отдельного UAC-подтверждения.

## Тесты

```powershell
python tests/run_blocks.py --list
python tests/run_blocks.py --block smoke
python tests/run_blocks.py --block all
```

Каждый модуль запускается отдельным процессом. `smoke` — быстрый обязательный
блок, `all` — полный прогон перед релизом. Полный прогон также доступен напрямую:

```powershell
python -m unittest discover -s tests -t tests -v
```

Тесты проверяют чистую логику без обращения к реальным дискам и сети: разбор вывода diskpart-скриптов, генерацию `config.plist`, стабильность идентификатора устройства, полноту переводов RU/EN.

### Матричная проверка всей базы

Чтобы убедиться, что после изменений собираются корректные EFI для всей базы
железа (а не только для одного примера), есть единый контур
`tools/matrix_check.py` (подробно — в `docs/matrix-verification.md`):

```powershell
python tools/matrix_check.py --quick            # быстрый срез, ~2–3 мин
python tools/matrix_check.py --full --workers 3 # все карточки, миксы и extras
python tools/matrix_check.py --stage ui         # GUI: темы, кнопки, вёрстка
python tools/matrix_check.py --stage usb        # USB-карта UTBMap
python tools/matrix_check.py --stage qemu       # EFI в QEMU до меню OpenCore
python tools/intake.py report.json              # разбор чужого отчёта/конфига
```

Каждый кейс проверяет `config.plist` и ссылки на файлы, `ocvalidate`, аудит
EFI, анализатор, манифест, графическое меню OpenCanopy, звук загрузчика
AudioDxe, recovery-версию и USB-карту. Отчёт — `build/matrix-check/report.json`,
сводка — `summary.md`.

## Проверка EFI в виртуальной машине

Собранный EFI можно прогнать в QEMU с прошивкой OVMF и убедиться, что загрузчик доходит до меню — без ребута и без флешки:

```powershell
python tools/vm_boot_test.py --efi out\EFI          # ждёт меню до 70 секунд
python tools/vm_boot_test.py --efi out\EFI --keep   # оставить VHD и снимок экрана
```

Скрипт сам создаёт VHD с FAT32, копирует туда `EFI/`, поднимает QEMU, снимает экран через монитор и проверяет, что в верхней части кадра появился текст меню. Нужны установленный QEMU (`winget install SoftwareFreedomConservancy.QEMU`) и права администратора — для `diskpart`.

## Сборка релиза

Оба варианта собираются одним скриптом из onedir-папки (ZIP и установщик Inno Setup, `.sha256` рядом с каждым). Для установщика нужен [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe` в PATH или переменная `INNO_SETUP_ISCC`):

```powershell
python -m pip install -r requirements-dev.txt
python tools/build_release.py                   # ZIP и Setup.exe
python tools/build_release.py --variant zip       # только портативная папка в ZIP
python tools/build_release.py --variant installer # только Setup.exe
# результат:
#   dist/HackicLab_<версия>_windows_x64.zip (+ .sha256)
#   dist/HackicLab_<версия>_windows_x64_setup.exe (+ .sha256)
```

Релиз на GitHub собирается автоматически: workflow `build-release` запускается
при push тега `v<версия>` (и при публикации релиза без файлов), собирает ZIP,
установщик и `.sha256`, проверяет сборку и прикрепляет файлы к релизу. Для ручного
повтора используйте `workflow_dispatch` с указанием тега.

Вручную onedir-папка собирается так:

```powershell
python -m PyInstaller --noconfirm --clean HackicLab.spec
# папка dist/HackicLab_<версия>_windows_x64/ упаковывается в ZIP целиком
```

### Версии и пересборки

- **Публичная версия** (`hackiclab.__version__`) — четыре числа: `1.7.0.0`. Её видят
  заголовки релизов, имена файлов, страница «О программе» и апдейтер.
- **Версия файла** Windows — те же четыре числа: `1.7.0.0`. Четвёртое число —
  номер пересборки того же релиза (`hackiclab.BUILD`). Оно растёт, когда
  файлы перезаливают в уже вышедший релиз, поэтому Windows отличает сборки,
  а апдейтер не принимает пересборку за новую версию.
- Тег GitHub-релиза — это `v` + полная четырёхзначная версия: `v1.7.0.0`.
  Трёхзначные теги больше не используются.
- Оба поля собираются в `version_info.txt` одной функцией
  `hackiclab.versioning.version_info_text()`, а тест
  `tests/test_version_info.py` проверяет, что файл в репозитории с ней
  совпадает — расхождение «строка `1.7.0.0`, числа `1.7.0.0`» больше не пройдёт.

## Ложное срабатывание антивируса

Сборки без цифровой подписи иногда попадают под эвристику Windows Defender
как «троян». Это ложное срабатывание: EXE собирается из этого репозитория
через PyInstaller, исходный код открыт.

Сверьте SHA-256 файла с хэшем из релиза (рядом лежит `*.sha256`):

```powershell
Get-FileHash .\HackicLab_<версия>_windows_x64.zip -Algorithm SHA256
Get-FileHash .\HackicLab_<версия>_windows_x64_setup.exe -Algorithm SHA256
```

Сравните результат с содержимым соответствующего файла `*.sha256` в том же
релизе: хэш там всегда соответствует опубликованному файлу, поэтому в README
он не дублируется.

Если хэш совпал — файл можно восстановить в «Журнале защиты» кнопкой
«Разрешить» и сообщить о ложном срабатывании в Microsoft:
https://www.microsoft.com/en-us/wdsi/filesubmission

## Структура проекта

```
hackiclab/
  scanner/      # модели + сканер железа Windows, карта дисков (diskmap)
  knowledge/    # kextDB, OC-платформы, SSDT-логика, rationale, sources
  builder/      # загрузка, config.plist, SMBIOS, EFI, ocvalidate,
                # config_editor, history, usb_writer, usb_map (UTBMap)
  analyzer/     # модели, анализ файлов, аудит EFI (efi_health), лог OC (oc_log)
  ui/           # главное окно PySide6
  assets/acpi/  # встроенные SSDT (.aml)
  i18n.py       # RU/EN переводы
  themes.py     # темы оформления
  license.py    # Free/Premium
main.py         # точка входа
tools/          # vm_boot_test.py — прогон EFI в QEMU до меню OpenCore
HackicLab.spec  # конфигурация PyInstaller (onedir)
tools/build_release.py  # сборка релиза: ZIP + Setup.exe + .sha256
tools/matrix_check.py   # матричная проверка: база, миксы, меню, звук, recovery, USB
tools/ui_check.py       # GUI-аудит: темы, кнопки, прокрутка, язык
installer/HackicLab.iss # установщик Inno Setup (язык, ярлыки, удаление с данными)
requirements.txt       # зависимости для запуска
requirements-dev.txt   # зависимости для сборки EXE
tests/          # unittest-тесты чистой логики
```

## Дорожная карта

1. **Сейчас**: скан железа (с точной детекцией Wi-Fi/BT), реальная загрузка OpenCore/kext, генерация `config.plist` по полной схеме OpenCore, выбор macOS-версии, валидация ocvalidate начисто, авто-подбор SMBIOS под версию, отдельная вкладка «Валидация», запись EFI на USB + установщик macOS Recovery, анализ своих EFI-файлов, аудит готового EFI, объяснение решений («Почему так собрано»), быстрые правки `config.plist`, безопасная перезапись с резервной копией, история сборок, карта USB-портов (UTBMap), карта дисков и загрузчиков, проверка лога OpenCore, каталог источников и проверки совместимости (RX 580 2048SP, Intel I211, Wi-Fi/BT, AMD-патчи).
2. **Скоро**: процентный прогресс скачивания, сборка баннеров/скриншотов для README.
3. **Premium (будущее)**: облачные профили, авто-обновления, расширенный анализ совместимости.

## Сообщество

- **ВКонтакте:** [vk.ru/hackiclab](https://vk.ru/hackiclab) — новости проекта, вопросы и обмен опытом.
- **Telegram:** [HackicLab Chat](https://t.me/+1i2afjeSEoxMTEy) — чат сообщества, темы по установке и новости релизов.
- **Бот диагностики:** [@hackiclab_bot](https://t.me/hackiclab_bot) — приём файлов отчётов без отправки данных из приложения.

Ссылки также есть в приложении: «Настройки → Сообщество и связь» и «О HackicLab».

## Лицензия

MIT. Построено на открытых технологиях сообщества OpenCore.

> ⚠️ Проект создан для изучения и законного использования. Устанавливайте macOS только на оборудование, которое вы имеете право использовать, соблюдая лицензию Apple. Инструмент помогает автоматизировать рутинную работу; конечная ответственность за совместимость — на пользователе.
# Матричная проверка HackicLab (контур стабильности)

Документ для разработки: как после любого изменения в базе железа, сборщике,
темах или GUI прогнать всю матрицу и убедиться, что EFI собираются
корректно, а не «вроде должно работать». Это дополнение к `AGENTS.md` и
`README.md`; здесь — практический чек-лист и команды.

## Что проверяем и почему

Последние прогоны базы (871 запись, миксы и ручные наборы) показали, что
проверять нужно не только «сборка не упала»:

| Слой | Что проверяет контур | Почему это важно |
|---|---|---|
| Каталог `CONFIGS` | Все карточки: авто и ручная сборка, `config.plist`, кексты, SSDT, SMBIOS, `ocvalidate` | Одна сломанная карточка = пользователь получает нерабочий EFI |
| Ручные наборы | Все CPU/GPU/Wi-Fi/Ethernet/Touchpad из `manual_hw` | Ручная сборка — основной путь для нестандартного железа |
| Миксы | Подмена GPU, Wi-Fi и случайные комбинации CPU/GPU/Wi-Fi/Ethernet/аудио | Ловит конфликты правил, которые не видны на «типовых» карточках |
| **Графическое меню** | `OpenCanopy.efi`, `PickerMode=External`, `PickerVariant`, `Resources/{Font,Image,Label}`, выбранные темы, `missing_parts` | Без этого меню будет текстовым или пустым |
| **Звук загрузчика** | `AudioDxe.efi`, `AudioSupport`, `PlayChime`, `Resources/Audio`, `AudioDevice` | Звук и сигнал ошибки в меню; раньше для текстового меню Audio не копировался |
| **Recovery** | `recovery_version_for_target` для каждой целевой macOS, `board_id`, `mlb`, версия | Установка macOS с флешки должна иметь recovery-слой |
| **USB-карта** | `UTBMap.kext` валиден, портов 1–15 на контроллер, есть `port`, ссылка в `Kernel/Add`; отдельно `usbdump`/DSDT-конвейер | Кастомная USB-карта ломается молча |
| **Ссылки config.plist** | Все `Kernel/Add`, `ACPI/Add`, `UEFI/Drivers` указывают на существующие файлы | Кекст «в списке, но без файла» = macOS не загрузится |
| **GUI** | Все встроенные темы применяются, контраст, QSS-состояния кнопок (`hover/pressed/disabled/focus`), у кнопок подпись/подсказка, нет горизонтальной прокрутки на 1024×768 | Встроенные темы и вёрстка кнопок должны работать на всех темах |
| **QEMU** | Собранный EFI грузится в OVMF до меню OpenCore (`tools/vm_boot_test.py`) | Проверка реальной загрузки, а не только файлов |
| **Функциональные опции** | `double boot`, `thunderbolt`, `netboot` HTTP/PXE, `disable_dgpu`, `smbios_model`, текстовое меню, несколько тем, `menu_font`, `boot_args`, `audio_dxe` on/off, `usb_toolbox` off | Флаги в GUI должны менять EFI как ожидается |

Ограничение: QEMU с OVMF проверяет только то, что меню OpenCore появилось.
Настоящую загрузку macOS и установку на конкретном железе это не заменяет;
для этого нужны реальные тесты на машинах. Поэтому контур — «обязательный
минимум перед релизом», а не «гарантия успеха на любом ПК».

## Один инструмент — `tools/matrix_check.py`

Вся логика вынесена из `build/` в `tools/`, чтобы не терялась при чистке
сборки:

- `tools/matrix_lib.py` — сборка EFI, проверки меню/звука/recovery/USB/ссылок
  config, `ocvalidate`, аудит, анализатор, манифест.
- `tools/matrix_check.py` — кейсы, пул воркеров, отчёты JSON/README.
- `tools/ui_check.py` — GUI-аудит (темы, кнопки, прокрутка, язык).
- `tools/vm_boot_test.py` — QEMU-прогон EFI до меню OpenCore.
- `tools/intake.py` — приём чужого `config.plist`/отчёта: ближайшие карточки,
  проверка macOS и сборка EFI для железа вне базы.

### Команды

```powershell
# 1. Быстрый срез (≈3–4 минуты, 94 кейса + GUI-аудит) — перед любым коммитом
python tools/matrix_check.py --quick

# 2. Полная матрица: весь каталог (871 карточка, авто+ручная), ручные
#    наборы, все миксы и extras — перед релизом (десятки минут)
python tools/matrix_check.py --full --workers 3

# 3. Отдельные стадии
python tools/matrix_check.py --stage base      # каталог + ручные
python tools/matrix_check.py --stage mixes     # миксы
python tools/matrix_check.py --stage extras    # флаги и опции
python tools/matrix_check.py --stage ui        # GUI: темы, кнопки, прокрутка
python tools/matrix_check.py --stage usb       # USB-карта: usbdump/DSDT -> UTBMap
python tools/matrix_check.py --stage pack      # пакеты: меню, звук, темы, config
python tools/matrix_check.py --stage qemu      # EFI в QEMU до меню OpenCore
python tools/matrix_check.py --stage qemu --case extra_text_picker --wait 45

# 4. Один кейс или перезапуск только упавших
python tools/matrix_check.py --case catalog_amd_ryzen_3600_auto
python tools/matrix_check.py --only-failed build/matrix-check/report.json

# 5. Без сети (только кэш OpenCore/кекстов)
python tools/matrix_check.py --quick --offline

# 6. Отдельно GUI-аудит
python tools/ui_check.py --out build/ui-check.json
```

Код возврата: `0` — всё прошло, `1` — есть провалы, `2` — ошибка запуска.
Отчёт пишется в `build/matrix-check/report.json`, сводка — в
`build/matrix-check/summary.md` (папку можно менять через `--out-dir`).

### Как читать отчёт

`report.json` содержит:

- `summary.total/ok/failed`, разбивку `by_kind`, счётчики `hard_failures`;
- `summary.failed_cases` — имя, вид, `hard_failures`, первые сообщения
  `gui_problems`, `menu_problems`, `audio_problems`, `recovery_problems`;
- `results[]` — по каждому кейсу: `ok`, `hard_failures`, `ocvalidate_*`,
  `audit_*`, `analyzer_*`, `menu_ok`, `audio_ok`, `recovery_ok`,
  `usbmap_*`, `config_problems`, `usbmap_problems`.

Типичные `hard_failures`:

- `kexts_missing` — не скачался кекст (сеть/ручной кекст NootRX или
  RealtekRTL8100). Для локального прогона матрица сама подключает
  `build/matrix/kexts_manual/`; на чистой машине положите туда ручные кексты
  или запустите сборку с сетью.
- `menu` — проблемы OpenCanopy/Resources.
- `audio` — нет `AudioDxe.efi`, `AudioSupport`, `Resources/Audio`.
- `recovery` — нет recovery-версии или пустые параметры.
- `config_refs` — ссылка config.plist на отсутствующий файл.
- `usbmap` / `usbmap_problems` — карта USB отсутствует или невалидна.
- `ocvalidate` — блокирующие ошибки схемы (не `Missing key`).
- `audit_errors` / `analyzer_errors` — ошибки аудита/анализатора.

Предупреждения (`gui_problems` для намеренно отключённых опций,
`analyzer_warnings` вроде неподдерживаемого Wi-Fi) не валят кейс.

## Что уже проверяется по умолчанию

`validate_build` в `tools/matrix_lib.py` для каждого кейса проверяет:

1. сборку EFI и отсутствие `kexts_missing`;
2. `config.plist` читается, ссылки `Kernel/Add`, `ACPI/Add`, `UEFI/Drivers`
   ведут на существующие файлы;
3. GUI-меню: `OpenCanopy.efi` в списке и в `Drivers`, `PickerMode=External`,
   непустой `PickerVariant`, `Resources/{Font,Image,Label}`, выбранные темы,
   отсутствие лишних тем, `missing_parts`;
4. звук: `AudioDxe.efi`, `AudioSupport`, `Resources/Audio` с файлами;
5. recovery: версия для целевой macOS, непустые `board_id/mlb/version`;
6. USB-карту: валидный `UTBMap.kext/Contents/Info.plist`, 1–15 портов на
   контроллер, `port` у каждого порта, запись в `Kernel/Add`;
7. `ocvalidate` (без `Missing key`), структурный аудит, анализатор,
   манифест целостности.

## Кексты, лицензии и офлайн-набор

- `kexts_missing` — жёсткий провал: кекст из `Kernel/Add` должен реально
  оказаться в `EFI/OC/Kexts`; дополнительно проверяется манифест
  целостности сборки (`manifest_ok`).
- Сборщик берёт кексты из встроенного офлайн-набора
  `hackiclab/assets/kexts/offline` раньше сети (после сверки SHA-256 из
  `manifest.json`). В наборе только 8 ручных кекстов, которые нельзя
  скачать автоматически: `ACPIBatteryManager`, `AppleIntelE1000e`,
  `FakePCIID`, `NootRX`, `RealtekRTL8100`, `SATA-unsupported`,
  `Sinetek-rtsx`, `VoodooTSCSync`; для GPL/APSL/ISC рядом лежат лицензии
  и исходники. Автоматически скачиваемые кексты (`Lilu`, `VirtualSMC`,
  `AppleALC` и др.) из набора убраны и качаются с GitHub.
- Не входят: `NootedRed` (ChefKiss OKL, `blocked`), `USBToolBox`
  (лицензия кекста не подтверждена), `itlwm`/`AirportItlwm` (GPL-2.0 +
  Intel firmware, версионные архивы ~15 МБ).
- Лицензионные поля KEXT_DB (`redistribution_policy`, `license_id`,
  `license_files`, `third_party_licenses`, `source_archive_*`) и
  `manifest.json` проверяются `test_kext_offline.py` и `test_kext_v2.py`.
  При добавлении кекста в набор: скачать релиз и лицензию (+ исходники
  для GPL/APSL), проверить SHA-256, обновить `manifest.json`, `_KEXT_V2`,
  `_KEXT_LICENSES`, описание в `kext_offline.py` и тесты, затем
  `python -m unittest discover -s tests -t tests -p "test_kext_offline.py"`
  и `python tools/matrix_check.py --quick`.

## Графическое меню и звук: важные детали

- Звук загрузчика (`BuildOptions.audio_dxe=True`) теперь включает копирование
  `Resources` (включая `Audio`) даже при **текстовом** меню (`gui_picker=False`).
  Раньше `Resources` копировались только для OpenCanopy, и `AudioDxe` молча
  оставался без звуков.
- `HackicLab.spec`/сборка всегда кладут в EFI темы из `OcBinaryData`:
  `Font`, `Image/Acidanthera/<варианты>`, `Label`, `Audio`.
- Для выбора нескольких тем оставляются только выбранные варианты; при
  выборе одной темы и `picker_variant` конфиг ссылается на неё.

## QEMU: что реально проверено

`tools/vm_boot_test.py` поднимает QEMU с OVMF и VHD (512 МБ FAT32), копирует
EFI и снимает экран. На текущей машине:

- текстовое меню (`extra_text_picker`) — меню OpenCore найдено (доля ярких
  пикселей ≈1,27%);
- графическое меню OpenCanopy (`extra_theme_goldengate`, а также обычные
  `catalog_*`) — экран полностью чёрный, меню в QEMU не появляется.

Это ограничение OVMF/std-vga в QEMU: OpenCanopy не отрисовывается в
виртуальной среде без GOP-дисплея/реального GPU. Поэтому QEMU-стадия
считается **диагностической**: для текстового меню она обязательна, для
OpenCanopy смотрите файловые проверки (`menu_ok`) и реальный запуск на ПК.
Не используйте QEMU-провал OpenCanopy как повод ломать GUI-сборку.

## GUI-аудит (`tools/ui_check.py`)

Проверяет без экрана (Qt offscreen):

- QSS всех тем (`light`, `dark`, `hc` + 8 встроенных): обязательные
  селекторы `QPushButton`, `:hover`, `:pressed`, `:disabled`, `:focus`,
  `#ghost`;
- контраст: текст ≥ 4,5, приглушённый ≥ 3,0, акцент ≥ 3,0 (ниже 4,5 —
  предупреждение, а не провал);
- применение каждой темы к `MainWindow`: нет исключений, QSS не пустой;
- все 11 страниц: переход и отсутствие горизонтальной прокрутки на 1024×768;
- 120 кнопок: есть текст/подсказка/accessibleName, ненулевой `sizeHint`;
- кастомные виджеты (`ThemeCards`, `UsbPortPicker`, `MonitorButton`):
  `set_theme` туда и обратно без ошибок;
- переключение языка RU ↔ EN: страницы пересобираются, `tr.current` меняется.

## USB-карта

`--stage usb` отдельно прогоняет `hackiclab.builder.usb_map.generate_auto_map`:

- `usbdump.exe` (если есть сеть/кэш) либо DSDT-путь;
- карта не пустая, контроллеров и портов > 0;
- `<= 15` портов на контроллер;
- `write_map_kext` пишет `Info.plist` без служебных `_hackiclab_*`;
- `filter_ports` оставляет ровно выбранный порт.

На машине с реальными USB-контроллерами ожидаем не 0 портов; на CI без
usbdump/DSDT стадия может вернуть провал — это повод проверить окружение,
а не игнорировать.

## Функциональные пакеты (`--stage pack`)

Проверяет то, что не связано с конкретной карточкой:

- `menu_assets` — в кэше `canopy/Resources` есть шрифты, выбранная тема,
  подписи;
- `ui` — полный GUI-аудит;
- `audio` — `AudioSupport=True`, `PlayChime=Auto`;
- `themes` — у каждой темы есть QSS-состояния кнопок;
- `config_refs` — генератор отдаёт все секции `config.plist`.

## Порядок работы после изменений

1. Мелкая правка (текст, правило одного кейса):
   `python -m ruff check hackiclab tests tools`
   + `python tools/matrix_check.py --quick`.
2. Правка в `knowledge/` (чипсеты, GPU, Wi-Fi, kexts, темы): `--quick`, затем
   `--stage base` (или `--full`, если менялось много правил).
3. Правка в `builder/` (config_gen, builder, canopy, usb_map, recovery):
   `--quick`, затем `--stage extras --stage pack --stage usb` и полный
   `--full` перед релизом.
4. Правка в `ui/` или `themes.py`: `python tools/matrix_check.py --stage ui`
   и `python tools/matrix_check.py --stage pack`.
5. Релиз: `python tests/run_blocks.py --block all` (полный набор unittest),
   `python tools/matrix_check.py --full`, затем `tools/build_release.py`.
6. Если упал один кейс: `--case <имя>`, после исправления
   `--only-failed <report.json>`.

## Рост базы и нестандартное железо (`tools/intake.py`)

Быстрый срез (`--quick`) — стратифицированная выборка, а не первые N записей:

- каталог: первая и последняя карточка каждой группы `(category, vendor)` —
  новые карточки в конце списков попадают в срез автоматически;
- ручные наборы: по первой и последней записи каждого семейства CPU
  (Intel/AMD, настольные/ноутбучные/HEDT), вендора и типа GPU, семейства
  Wi-Fi (Intel/Broadcom/Atheros), вендора Ethernet; touchpad — все варианты;
- миксы: равномерная выборка по каталогу.

При росте базы `--full` растёт линейно, поэтому запускать его следует по
триггеру (крупные правки `knowledge/`, `builder/`, перед релизом), между
ними — `--quick` и точечные `--case`. Новая карточка должна проверяться
через `--case catalog_<key>_auto` до слияния.

Если пользователь прислал `config.plist`, папку EFI или диагностический
отчёт для железа, которого нет в базе:

```powershell
python tools/intake.py HackicLab-report-2026-12-23.json
python tools/intake.py path/to/EFI                   # config.plist + аудит EFI
python tools/intake.py config.plist --report report.json
python tools/intake.py report.json --macos Sequoia --build
```

Инструмент:

- проверяет отчёт по схеме `hackiclab.telemetry.schema` и восстанавливает из
  него `HardwareProfile`;
- ищет точные (`card_found`) и похожие (`similar`) карточки каталога через
  `similar_configs`, проверяет целевую macOS по потолку платформы;
- для `config.plist` выводит SMBIOS, набор кекстов, `PickerMode`, `boot-args`
  (без серийников и MLB), для папки EFI — структурный аудит;
- по `--build` собирает и валидирует EFI тем же `matrix_lib.run_case`, что и
  матрица, но для профиля вне каталога — это позволяет проверить редкое
  железо, не добавляя его в базу.

Результат — `build/intake/report.json` и `summary.md`. Если железо нужно
добавить в базу, новая карточка вносится в `hackiclab/knowledge/configs.py`,
проверяется `--case` и закрепляется тестом.

## Чего контур не ловит (и что делать)

- Реальную загрузку macOS, установку и драйверы на конкретном железе —
  только тесты на железе.
- Платные/недоступные источники кекстов и ограничения сети — отдельно
  проверяйте `kexts_missing` и предупреждения сборки.
- Визуальную эстетику тем (только контраст и наличие селекторов) — смотрите
  скриншоты/руками.
- Локализацию всех строк — есть `test_i18n.py` и `--check-i18n`.

## Артефакты

- `build/matrix-check/` — отчёт последнего прогона (в git не попадает).
- `build/matrix-check-quick/`, `build/matrix-check-extras/` и т.п. —
  результаты отдельных стадий.
- `build/ui-check.json` — GUI-аудит.
- `build/intake/` — разбор принятых конфигов/отчётов (`report.json`, `summary.md`).
- `build/matrix/kexts_manual/` — локальные ручные кексты (NootRX,
  RealtekRTL8100); не коммитить, но именно эта папка подключается матрицей
  автоматически, если лежит рядом.

## Текущий контрольный прогон (24.12.2026)

- `python tools/matrix_check.py --quick` (стратифицированный срез):
  **94/94 OK** за 194 с (16 карточек каталога — первая и последняя в каждой
  группе, 33 ручных кейса, 30 миксов, 15 extras; проверки меню/звука/recovery/
  USB-карты/ссылок config, GUI-аудит отдельно — OK).
- Полная матрица `--stage all --full --workers 8`: **4079/4079 OK** за
  5419 с (каталог 1740, ручные наборы 149, миксы 2175, extras 15).
- Сборка железа вне каталога и ручных опций: произвольные профили
  (неизвестные CPU/GPU/аудиокодек/сеть) — **OK** для десктопа (графическое
  меню) и ноутбука (текстовое меню): `menu_ok`, `audio_ok`, `recovery_ok`,
  `usbmap_ok`, `ocvalidate_ok`, `manifest_ok`.
- `python tools/intake.py report.json --build`: разбор отчёта, поиск карточки
  в каталоге и сборка/валидация EFI — **OK**.
- `--stage extras`: 15/15 OK (включая текстовое меню, одну тему, все три
  темы, `audio_dxe` вкл/выкл, `menu_font`, `boot_args`, `disable_dgpu`,
  `smbios_model`, dual boot, Thunderbolt, netboot HTTP/PXE, `usb_toolbox` off).
- `--stage ui`: OK, 11 страниц, 116 кнопок, 0 проблем, 0 предупреждений.
- `--stage pack`: 5/5 OK; `--stage usb`: OK (3 контроллера, 27 портов).
- QEMU: `extra_text_picker` — меню OpenCore найдено (~1,27% ярких пикселей);
  OpenCanopy в QEMU/OVMF — чёрный экран (ограничение виртуалки, файловые
  проверки `menu_ok` при этом зелёные).
- При прогоне найдено и исправлено:
  1. `builder.py`: `Resources/Audio` теперь копируется и для текстового меню,
     если включён `AudioDxe` (раньше звук оставался без файлов);
  2. `knowledge/kexts.py`: обновлены устаревшие payloads OCLP —
     `IOSkywalkFamily-v1.2.1.zip`, `IO80211FamilyLegacy-v1.0.1.zip`,
     `AirPortBrcmNIC-Tahoe-v1.0.1.zip` (старые имена давали HTTP 404);
  3. `tools/vm_boot_test.py`: VHD увеличен до 512 МБ, добавлено сохранение
     снимка экрана для разбора и параметр `vga`.

Полная матрица (`--full`) перед релизом должна пройти все **4079** кейсов
(каталог авто+ручная, ручные наборы, миксы, extras). Полный `--full` стоит
запускать после крупных правок базы и сборщика.

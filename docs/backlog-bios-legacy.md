# Легаси-загрузка (BIOS): задел на будущее

**Статус:** убрано из инструмента 14.12.2026. Возвращать или нет — открытый
вопрос; этот документ хранит всё, что нужно, чтобы решение принять и, если
понадобится, вернуть функцию без археологии по коммитам.

## Почему убрали

- macOS на платах без UEFI загружается иначе: сам OpenCore должен запускаться
  через BIOS-прошивку. Для этого служит `OpenDuet` (DuetPkg из OpenCorePkg),
  а не `OpenLegacyBoot.efi`. `OpenLegacyBoot.efi` умеет только отдавать
  управление уже существующим MBR/PBR-записям (BOOTMGR, NTLDR, ISOLINUX, GRLDR)
  и требует протокола `Legacy8259` — то есть CSM в прошивке или загрузку
  OpenCore через OpenDuet.
- Наша галочка «Легаси-загрузка (BIOS)» добавляла в `EFI/OC/Drivers` файлы
  `OpenLegacyBoot.efi` и `HfsPlusLegacy.efi` (`HfsPlusLegacy.efi`
  докачивался из `acidanthera/OcBinaryData`). Установщик macOS на плате
  без UEFI от этого не появлялся в меню: OpenCore туда не стартовал без
  OpenDuet, а сама по себе связка драйверов ничего не решала.
- Итог: опция вводила в заблуждение и требовала отдельной поддержки драйверов
  и «легаси-кекстов», которых на нормальном UEFI-железе не нужно.

## Что именно убрано из проекта

- `BuildOptions.legacy_boot` (`hackiclab/builder/config_gen.py`);
- добавление `OpenLegacyBoot.efi`/`HfsPlusLegacy.efi` в `want_drivers()`
  (`hackiclab/builder/builder.py`);
- предупреждения сборки про «включите Легаси-загрузку» и про пропавший
  `HfsPlusLegacy.efi` — вместо них осталось одно предупреждение, что
  платформа старше Sandy Bridge не поддерживается;
- модуль `hackiclab/builder/extra_drivers.py` (он существовал только ради
  скачивания `HfsPlusLegacy.efi` из `OcBinaryData`);
- галочка «Легаси-загрузка (BIOS)» в блоке «Дополнительно» панели опций
  ручной сборки и в мастере (`hackiclab/ui/options_panel.py`,
  `hackiclab/ui/_wizard.py`), её сохранение в состоянии мастера и описание;
- ключи перевода `options.legacy_boot` / `options.legacy_boot_desc` (RU/EN);
- кекст `telemetrap` в `hackiclab/knowledge/kexts.py` — эмуляция SSE4.2 для
  Core 2/Penryn, нужен только этому железу;
- две конфигурации каталога, которым требовалась BIOS-загрузка:
  - `intel_core2_duo` — Core 2 Duo E8400 / Core 2 Quad Q9400 + Radeon HD 5770,
    High Sierra 10.13;
  - `intel_lga775_legacy` — LGA775, Core 2 Quad Q9650/Q6600 + Radeon HD 5450,
    Mountain Lion 10.8 – High Sierra 10.13;
- тесты опции в `tests/test_drivers_picker.py` (заменены проверкой, что
  BIOS-драйверы больше не добавляются ни при каких флагах).

В каталоге осталось 85 конфигураций (было 87).

## Какое железо требовало легаси-загрузку

Это платы без UEFI (UEFI появился массово только к LGA1155 / Sandy Bridge,
2011): загрузка начиналась с классического BIOS и MBR-раздела.

| Платформа / сокет | Железо | Как это выглядело у нас |
|---|---|---|
| LGA775 | Intel Core 2 Duo/Quad/Extreme, Pentium Dual-Core, Celeron; чипсеты i945, i965, P31/P35/P43/P45, G31/G41 | Конфигурации `intel_core2_duo` и `intel_lga775_legacy`; советовали галочку BIOS, а пределом macOS был High Sierra (Penryn без SSE4.2 — ещё и `telemetrap` на Mojave+) |
| LGA775 (поздние) | платы G41/последние P45 с «гибридным» UEFI | UEFI там урезанный, часть вендоров требовала включать CSM/Legacy |
| Socket 478 | Pentium 4, Celeron, Pentium D | В каталог не входило, но по описанию опции «платы без UEFI» это и есть «старше LGA775» |
| Socket 775-предшественники / Socket 940 / Socket 754 / 939 | AMD Athlon 64, Athlon 64 X2, Opteron; ранние Athlon XP на 462 | В каталог не входило; потолок macOS — не выше Lion/Mountain Lion |
| AM2 / AM2+ / AM3 | AMD Athlon II, Phenom II, ранние FX | В каталог не входило, но это тот же класс BIOS-плат |
| LGA1156 (часть плат) | Core i3/i5/i7 8xx–6xx, P55/H55/H57 | Обычно уже с UEFI (или загрузкой UEFI в BIOS-режиме), в каталоге таких нет |

Проще правило: **всё, что старше Sandy Bridge (LGA1155, 2011) и особенно
LGA775 и Socket 478/AM2/AM3 — зона BIOS-загрузки**. Начиная с Sandy Bridge
инструмент работает только через UEFI.

## Если когда-нибудь возвращать

1. Сначала решить, есть ли смысл: у этого железа потолок macOS — High Sierra
   (10.13, 2017), Apple давно его не поддерживает, а сообщество пользователей
   таких машин мало.
2. Правильный путь — **OpenDuet** (устаревший загрузчик OpenCore для BIOS)
   как отдельный сценарий сборки/записи флешки, а не флаг в UEFI-сборке.
   `OpenLegacyBoot.efi` и `HfsPlusLegacy.efi` кладут в `EFI/OC/Drivers`
   вместе с OpenDuet-структурой; `HfsPlusLegacy.efi` берут из
   `acidanthera/OcBinaryData`.
3. Вернуть при необходимости:
   - `extra_drivers.py` из истории (`git log -- hackiclab/builder/extra_drivers.py`);
   - поле `legacy_boot` в `BuildOptions` и логику `want_drivers()`;
   - две конфигурации каталога и кекст `telemetrap` (SSE4.2 для Core 2);
   - ключи перевода и чекбокс в панели опций и мастере.
4. Обязательно добавить проверку на реальном BIOS-железе (LGA775 без UEFI):
   без неё смысл возвращать опцию был бы тот же — «галочка есть, а не грузится».

## Дополнительный задел по разделам базы (из плана GPT, 16.12.2026)

Ниже — железо из расширенного плана «большой базы совместимости», которое
**сейчас в инструмент не берём** (зона BIOS/CSM-загрузки и старых macOS).
Это задел на случай, если решим возвращать легаси-поддержку. В активные
модули (`chipsets.py`, `manual_hw.py`, `wifi_bt.py`, `storage_support.py`)
оно не добавлялось: для него нужен OpenDuet, а потолок macOS — High Sierra
и ниже, поэтому пользовательская ценность и поддержка сильно ограничены.

### Чипсеты (вне активной базы)

| Платформа | Сокет | Семейства чипсетов |
|---|---|---|
| Intel Core 2 | LGA775 | 945, G31, G33, P35, P43, P45, X38, X48 |
| Intel Nehalem/Westmere | LGA1156 | H55, H57, P55, Q57 |
| AMD K10 | AM2/AM2+ | 690G, 740G, 760G, 770, 780G, 790X, 790FX, 790GX |
| AMD K10 | AM3/AM3+ | 760G, 770, 780G, 785G, 790X, 790FX, 880G, 890GX, 890FX, 970, 990X, 990FX |
| AMD (Llano/Bulldozer APU) | FM1/FM2/FM2+ | A55, A75, A85X, A58, A68H, A78, A88X |

### Процессоры (вне активной базы)

- Intel Core 2 (Conroe, Wolfdale, Yorkfield) — Core 2 Duo/Quad; Penryn без
  SSE4.2 требует эмуляции.
- Intel Nehalem/Westmere — i5-750, i7-920, i5-650, i7-980X.
- AMD K10 (Phenom II, Athlon II), Bulldozer (FX-4xxx/6xxx/8xxx), Piledriver,
  Excavator (Athlon / A-серия), ранние Athlon XP.
- Intel Arrandale (1-е поколение мобильных с iGPU), старые Xeon 3000/5000/7000.

### Встроенная графика (вне активной базы)

- Intel HD Graphics (Arrandale), HD 2000/3000 (Sandy Bridge), HD 2500/4000
  (Ivy Bridge) — потолок Monterey; выше не заводятся.
- AMD Radeon HD 3000/4000/5000/6000 (Radeon R3–R7, Vega 3/6/8/9/10/11 —
  последние через NootedRed, уже учтены в `manual_hw.GPU_OPTIONS`).

### Дискретная графика (вне активной базы)

- AMD TeraScale (HD 4000/5000/6000), GCN 1/2/3 (HD 7000, R9 200/300/Fury) —
  только старые macOS; в `manual_hw` как отдельные поддерживаемые карты не
  добавлялись.
- NVIDIA Tesla/Fermi (GeForce 8000–500), Kepler (600/700, до Big Sur),
  Maxwell/Pascal (900/10xx, High Sierra с Web Drivers), Volta/Turing/Ampere/
  Ada/Blackwell — в списке есть только сводная запись `nvidia` (hidden).
- Intel Arc A/B-серии — без поддержки macOS.

### Звук, сеть, Wi-Fi (вне активной базы)

- Старые кодеки Analog Devices / Cirrus / IDT / VIA — раскладки AppleALC для
  них в `audio_layouts.py` уже есть, но на платах этого класса вне BIOS-зоны
  их использование не приоритетно.
- Проводная сеть: старые Intel 82540EM/82541PI/82566MM/82567LM/82574L,
  Realtek RTL8100–8103/8110/8169, Broadcom BCM5701 серии, Marvell 88E80xx —
  из основных (кроме RTL8100 и Intel 10GbE) в правила не добавлены.
- Wi-Fi: старые Atheros AR92xx (до High Sierra/Mojave), старые Broadcom без
  драйвера, MediaTek/Realtek/Qualcomm — статусы уже описаны в `wifi_bt.py`.
- Накопители: eMMC/MMC (экспериментальный EmeraldSDHC) и RAID/SAS — в
  `storage_support.py` только предупреждения, полноценной поддержки нет.

### Тачпады, интерфейсы (вне активной базы)

- Synaptics/ELAN/ALPS/Goodix/Wacom — VoodooPS2/VoodooI2C/VoodooSMBus/VoodooRMI
  (выбор уже есть для I2C/PS/2 в ручной форме).
- Thunderbolt 1/2/3/4 — поддержка описана в `thunderbolt.py` (Titan Ridge,
  Alpine Ridge, Maple Ridge), USB 2.0–USB4 — по необходимости.
- Контроллеры ASMedia ASM1042/1142/2142/3242, Fresco Logic FL1100, FireWire
  IEEE 1394, SD-кардридеры Realtek RTS5227/5250/5260, USB-NVMe/SATA мосты —
  в базу не включались: macOS их либо поддерживает нативно, либо нет, и это
  не влияет на текущий каталог конфигураций.

### Система оценки совместимости (задел, не реализовано)

GPT предложил шкалу A (нативно) — B (kext) — C (патчи) — D (экспериментально)
— E (не поддерживается) с указанием последней версии macOS для каждого
компонента. У нас статусы уже фактически есть: `supported` в `wifi_bt`,
`hidden`/заметки в `manual_hw`, статусы каталога (`native`/`patched`/
`limited`). Отдельная унифицированная шкала — кандидат на будущее, но не
требуется для текущей базы.

**_Вывод:_** план GPT в активную часть внедрена частично — современные
чипсеты (AMD B840/B850/WRX90/SP5, Intel B860/H810/C232/C236/C242/C622/X79),
Threadripper 1xxx/2xxx/PRO в ручной выбор и пробелы по Ethernet (I350, Intel
10GbE, RTL8100) и накопителям (eMMC, RAID/SAS). Всё легаси-железо и всё, что
требует BIOS/CSM-загрузки, остаётся в этом документе как задел.

## Ссылки

- Dortania OpenCore Install Guide, раздел про legacy-платформы и OpenDuet:
  https://dortania.github.io/OpenCore-Install-Guide/
- `OpenLegacyBoot.efi` и `HfsPlusLegacy.efi` в OcBinaryData:
  https://github.com/acidanthera/OcBinaryData
- История вопроса в проекте: `IDEAS.md` (раздел про OpenLegacyBoot) и коммит
  `e1b87a5`… (см. `git log -- hackiclab/builder/extra_drivers.py`).

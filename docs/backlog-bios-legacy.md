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

## Ссылки

- Dortania OpenCore Install Guide, раздел про legacy-платформы и OpenDuet:
  https://dortania.github.io/OpenCore-Install-Guide/
- `OpenLegacyBoot.efi` и `HfsPlusLegacy.efi` в OcBinaryData:
  https://github.com/acidanthera/OcBinaryData
- История вопроса в проекте: `IDEAS.md` (раздел про OpenLegacyBoot) и коммит
  `e1b87a5`… (см. `git log -- hackiclab/builder/extra_drivers.py`).

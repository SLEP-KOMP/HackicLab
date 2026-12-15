# Идеи и планы HackicLab

Список потенциальных фич и улучшений. Это НЕ обязательные пункты — только идеи
для обдумывания. Реализация каждой требует отдельного описания (UX, зависимости,
тесты, i18n). Версия приложения и релизы этим файлом не затрагиваются.

## Сетевая загрузка: OpenNetworkBoot (реализовано)

**Статус:** реализовано — галочка «Сетевая загрузка PXE/HTTP(S)» в шаге «Опции»
мастера и на вкладке «Сборка» (`BuildOptions.network_boot`).

**Что делает:** кладёт `OpenNetworkBoot.efi` и полный сетевой стек OpenCore
(SNP, MNP, ARP, DHCP4/6, IP4/6, UDP4/6, MTFTP4/6, TCP, PXE BC, DNS, HTTP,
HTTPUtilities, HttpBoot, TLS) в `UEFI/Drivers` в правильном порядке.

**Ограничение:** нужен сетевой сервер (PXE/NAS) и сетевой адаптер, видимый
прошивке; для обычной установки с флешки не требуется. Ключей OpenCore не
добавляется — плагин работает через `OC_BOOT_ENTRY_PROTOCOL`.

## Другие идеи из обзора сообщество / документации

- **AudioDxe** (звук в загрузчике) — реализовано: галочка «Звук в меню
  загрузчика», драйвер `AudioDxe.efi` + `UEFI/Audio` (`AudioSupport`,
  `PlayChime`, `AudioDevice` из сканирования).
- **OpenLegacyBoot** (загрузка legacy-ОС) — удалено из продукта. Драйвер
  `OpenLegacyBoot.efi` лишь добавляет в меню OpenCore записи уже существующих
  MBR/PBR-систем (`BOOTMGR`, `NTLDR`, `ISOLINUX`, `GRLDR`) и передаёт им
  управление через BIOS-прерывания. Для этого нужен протокол `Legacy8259`,
  то есть CSM в прошивке или загрузка самого OpenCore через OpenDuet; на
  обычном UEFI без CSM драйвер молча ничего не делает. К записи флешки он
  отношения не имеет и legacy-загрузку не создаёт, поэтому галочка вводила
  в заблуждение и убрана из ручной сборки и мастера. Правильный путь для
  старых MBR-систем — OpenDuet/rEFInd, а не флаг в UEFI-сборке.
- **Легаси-загрузка (BIOS) целиком** — убрана из инструмента 14.12.2026
  вместе с железом, которому она нужна (LGA775, Socket 478, AM2/AM3 и прочее
  старше Sandy Bridge). Что было, какое железо подпадало и что понадобится
  для возврата — `docs/backlog-bios-legacy.md`.
- Сторонние инструменты из закреплённой шапки сообщество: **PowerDownHackintosh**
  (выключение кнопкой корпуса в одно касание), **Mist** (загрузка образов
  macOS) — изучить как источник идей.

## Расширение каталога железом из сообществ (в очереди)

**Сделать после того, как пройдут текущие процессы** (матрица 849 сборок →
разбор результатов → исправление найденных багов → повторные тесты → коммит,
пуш → публикация готового релиза 1.5.0.0 — сделано). Только потом берёмся за железо:
сначала каталог, потом релиз — не наоборот.

### Что уже проверено по VK (04.12.2026)

Поиск сообществ VK (`vk.ru/search?c[section]=communities`) по запросам
*hackintosh, хакинтош, opencore, osx86, hackintosh intel amd, hackintosh клуб*
даёт всего пять профильных сообществ:

| Сообщество | id | Что внутри |
|---|---|---|
| HackicLab — Hackintosh EFI для PC | `club243866830` | наша группа |
| macOS (osx86project/hackintosh) | `club242493540` | дампы образов macOS («Публикация: … [образ для BDU]»), железа в постах нет, обсуждения пустые |
| Разное для macOS (Apple/hackintosh) | `club243012841` | дампы утилит (`Blank Board Serializer` и т.п.), обсуждений нет |
| macOS (Apple Hackintosh) | `club241643598` | посты-образы, обсуждения отдают «Ошибка. Повторить попытку» |
| √ MAC OS X codename "Hackintosh" (OSx86 Project) | `club711454` | старый архив образов, обсуждения тоже с ошибкой |

Вывод: в VK железа почти нет — сообщества живут как файловые архивы, списки
успешных конфигураций там не ведутся. Поиск по постам (`c[section]=statuses`)
по запросу *hackintosh* ничего не возвращает.

### Где железо реально есть (проверено 04.12.2026)

- Reddit `r/hackintosh` — работает: посты с флейром SUCCESS. Прямой `.json`
  отдаёт 403, тексты берутся через архив `api.pullpush.io`.
- 4PDA, тема «Hackintosh на PC» (`4pda.to/forum/index.php?showtopic=84979`) —
  открывается, но шапка там из инструкций и опроса, списка конфигураций нет;
  в сообщениях попадаются единичные описания железа.
- GitHub-трекеры `acidanthera/OpenCorePkg`, `dortania/*` — отчётов «работает на
  такой-то плате» нет, только PR и баги. Как источник железа бесполезны.
- Discord Dortania/ChefKiss — недоступно: в ChefKiss нас удалили, в Dortania
  не состоим.


### Найденное железо, которого нет в каталоге (04.12.2026)

Собрано из r/hackintosh (посты с флейром SUCCESS, тексты читались через архив
PullPush — анонимный reddit JSON отдаёт 403) и темы 4PDA. Ниже — только то,
чего в наших 40 конфигурациях нет; дубликаты (T480, T480s-подобные, NUC 10,
i5-12400+B660, R5 3600+RX 6600, T14/X1C6-родственники) отброшены.

| Платформа | CPU | Плата / ноутбук | GPU | macOS | Источник | Уверенность |
|---|---|---|---|---|---|---|
| десктоп, Z890 | Intel Core Ultra 7 270K Plus | Asus ProArt Z890 Creator WiFi | RX 6950 XT + BCM94360CD | Tahoe 26.7.1 | reddit `1x508o3` | высокая |
| десктоп, Z790 | i9-14900K | Asus Z790 ProArt Creator | RX 6950 XT (spoof) | не указано | reddit `1bzwd15` | средняя |
| десктоп, Z690 | i7-12700 | Asus Z690 ProArt Creator | RX 6600 XT | Sonoma 14.5 | reddit `1d8dujk` | средняя |
| десктоп, Z690 | i5-12600K | ASRock Z690 Pro RS | RX 5600 XT | Monterey 12.2 | reddit `rps44y` | высокая |
| десктоп, B660 | i5-12600K | MSI PRO B660M-A DDR4 | GT 710 / GT 1030 (только Big Sur) | Big Sur | github `Yash-Garg/OpenCore-B660M-12600K` | средняя |
| десктоп, B760 | i5-12400 | Asus B760M-A D4 | RX 570 | Sonoma 14.4.1 | reddit `1cq7in5` | высокая |
| десктоп, B460 | i5-10400 | Asus B460M-A R2.0 | RX 580 | Sequoia | reddit `1g1jx4s` | высокая |
| десктоп, B550 | Ryzen 5 5600 (не X) | MSI MAG B550M Mortar Max | RX 6600 XT | Ventura | reddit `zvcmoy` | высокая |
| десктоп, B550 | Ryzen 5 5600 | Gigabyte B550M DS3H | RX 6600 Pulse | Ventura | reddit `13on0za` | высокая |
| десктоп, AM5 | Ryzen 5 7600X | не указано | RX 5700 | Sonoma | reddit `1iult7r` | средняя |
| ноутбук | i7-10610U | ThinkPad X1 Carbon Gen 8 | UHD 620 | Sonoma 14.1.1 | reddit `184ogb7` | высокая |
| ноутбук (Tiger Lake) | i5-1145G7 | ThinkPad T14 Gen 2 | Iris Xe — без QE/CI | Ventura | reddit `1nai932` | средняя |
| ноутбук | не указано | ThinkPad T480s | не указано | Sonoma 14.5 | reddit `1de33t7` | средняя |
| ноутбук | не указано | ThinkPad X1 Carbon Gen 5 | не указано | не указано | reddit `z7njqn` | низкая |
| ноутбук (Comet-U) | i3-10110U | не указано, MX250 отключена | UHD | Ventura beta 2 | reddit `vqzpte` | средняя |
| десктоп (ретро) | не указано | Dell Latitude D630 | не указано | Snow Leopard | reddit `1csn2q5` | высокая |
| десктоп, Coffee i3 | i3-8300 | плата не указана | UHD 630 | не указано | 4PDA #83303 | низкая |

Важные оговорки из тех же постов (учесть при добавлении в каталог):
- Core Ultra 7 + Z890: Thunderbolt 4/5 работает без hot-plug; нужен OpenCore 1.0.8.
- i5-12600K на Z690: для всех ядер с HT требовался OC 0.7.7 — старые версии
  не активировали E-ядра/HT корректно.
- Некоторые «успехи» — только с частичным ускорением: T14 Gen 2 (Iris Xe без
  QE/CI, нет Ethernet/BT/камеры/яркости/sleep) и i3-10110U (флейр «IT BOOTS»).
- GT 710/1030 работают нативно только до Big Sur — в каталог такое железо
  добавлять не стоит, iGPU у этих сборок фактически нет.

Что делать с этим списком (1.5.0.0 вышел, эти платформы уже в каталоге 1.6.0.0): взять 5–7 платформ с высокой
уверенностью (Z890 + Core Ultra, B460 + i5-10400, B550 + Ryzen 5 5600,
X1 Carbon Gen 8, B760 + i5-12400), собрать EFI, прогнать `ocvalidate` и
матрицу, и только зелёные добавлять в `configs.py`.

## Волна 1 (добавлено, 46 конфигураций, 2026-12-05)

Добавлены: `intel_b460_10400`, `laptop_comet_u_10110u`, `laptop_x1c8`,
`laptop_t14g2` (Tiger Lake, «ограничено»), `amd_b550_5600` (RX 6600 XT / NootRX),
`amd_b650_7600x` (RX 5700 / Navi 10). Отброшены дубли: 14900K/Z790, i7-12700/Z690,
i5-12600K/B660, B760+12400, i3-8300, X1C5 (Kaby), Latitude D630 (ретро до 10.7),
Z890/Core Ultra (официально не поддерживается, только community-EFI — в IDEAS).

## Волна 2 — новые классы из источников (2026, WhateverXe + NootedRed)

Ключевой сдвиг 2026: появились драйверы, которых раньше не было:

- **WhateverXe (b00t0x)** — Lilu-плагин, ускорение Xe-LP для **Tiger Lake
  (9A40/9A49/9A78), Alder Lake-N/S/H (вкл. UHD 770), Raptor Lake-U**;
  macOS **Big Sur 11.7 – Tahoe 26**; бут-арги `-allow3d -disablegfxfirmware`,
  DVMT 96 МБ, нужны патчи OCLP; Xe-LPG (Meteor Lake) НЕ планируется.
  Источник: github.com/b00t0x/WhateverXe + Olarila. Меняет статус 11–13 gen
  с «не работает» на «экспериментально работает».
- **NootedRed** — покрывает **Vega (Raven…Renoir/Cezanne/Barcelo)**, Ryzen
  1xxx–5xxx и 7x30, macOS **Catalina – Tahoe**; НЕ покрывает **RDNA1/2/3**
  (официально закрыто, issue #92; репозиторий заархивирован). Для RDNA2
  (Radeon 680M) есть экспериментальный **Radeonized** (Rembrandt, Sequoia/Tahoe,
  USB-C DP не работает, только iGPU-only/Eco в BIOS).
- Реальные кейсы: **Beelink SER5 Pro/MAX (R5-5800H, Vega 8)** — готовый EFI
  (daliansky), Catalina–Sonoma (Tahoe достижим), i225-V + BCM94360Z3.
  **ThinkPad E15 Gen3 (R5-5600U, Vega)** — EFI на Sonoma (Seymour-Nguyen).

### Кандидаты волны 2 (сверять с матрицей и `select_kexts`)
- `mini_beelink_ser5` — R5-5800H, Vega 8, NootedRed, i225-V, Catalina–Tahoe.
- `mini_*` на Tiger Lake / UHD 770 через WhateverXe (NUC11/Tiger Lake mini PC,
  Alder Lake-S) — экспериментально, статус «ограничено», Xe-LPG нет.
- `laptop_thinkpad_e15g3` — R5-5600U, Vega 7, NootedRed, до Tahoe.
- `laptop_*` RDNA2 680M через Radeonized — ранний этап, пометить «ограничено»,
  только Sequoia/Tahoe, iGPU-only/Eco.
- НЕ подтверждено: Beelink SER6/SER7 (RDNA2), DeskMini X600 (RDNA3) — в каталог
  «из коробки» не добавлять, до отдельно подтверждённого кейса.



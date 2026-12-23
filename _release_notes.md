# HackicLab 1.7.0.0 — база железа, Thunderbolt и каталог материнских плат

Обновление базы знаний о железе: современные чипсеты, платформы AMD
Threadripper, Thunderbolt-контроллеры и платы, каталог материнских плат с
встроенным Thunderbolt, пробелы по Ethernet и накопителям. Каталог
сборок не менялся (85 записей), изменения касаются справочных данных для
сканирования, ручной сборки и проверки выбора.

## Thunderbolt

- **Контроллеры Thunderbolt 1–5** (`knowledge/thunderbolt.py`) с PCI Device ID
  Intel: Light Ridge (TB1), Cactus Ridge DSL3510/DSL3310 (TB1), Falcon Ridge
  DSL5520 (TB2), Alpine Ridge JHL6540/JHL6340/JHL6240 (TB3), Titan Ridge
  JHL7540/JHL7440/JHL7340 (TB3), Maple Ridge JHL8540 (TB4), Goshen Ridge
  JHL8440 (TB4), Barlow Ridge JHL9580/JHL9540/JHL9480/JHL9440 (TB5).
- Исправлена ошибка прежней базы: `15c0/15c1` — это Alpine Ridge LP
  (JHL6240), а не Goshen Ridge; у Goshen Ridge `0b26`. Дополнены ID
  Titan Ridge (`15e7`/`15e8`/`15e9`/`15ec`), Alpine Ridge (`15bf`/`15da`),
  Maple Ridge 2C (`1133`/`1134`/`1135`).
- **Платы расширения PCIe:** Gigabyte GC-TITAN RIDGE (Rev. 2.0), GC-ALPINE
  RIDGE, ASUS ThunderboltEX 3, ASRock Thunderbolt 3 AIC R2.0, Gigabyte
  GC-MAPLE RIDGE — контроллер, статус и требования.
- **Требования:** Thunderbolt header (THB_C/TBT) для карт, DP IN от
  видеокарты, слот PCIe x4, BIOS Security Level = Disabled и GPIO Force
  PWR = On, SSDT под root port, компромисс hot-plug/сон.
- В карточке железа появилась строка Thunderbolt со статусом контроллера.

## Каталог материнских плат с Thunderbolt

Добавлен `knowledge/motherboards.py` (статусы «Проверено / Совместимо /
Экспериментально / Не поддерживается») и уточнение в карточке железа по
строке DMI:

- Gigabyte Z390 DESIGNARE (Titan Ridge JHL7540, TB3, проверено);
- Gigabyte Z490 VISION D (Titan Ridge, TB3, проверено);
- Gigabyte B550 VISION D (Titan Ridge, TB3, проверено);
- Gigabyte X299X DESIGNARE 10G (TB3, совместимо);
- ASRock Z390 Phantom Gaming-ITX/ac (TB3, совместимо);
- ASRock Z490 Phantom Gaming-ITX/TB3 (Titan Ridge LP 15e7, совместимо);
- ASUS ProArt Z490-CREATOR 10G (TB3, совместимо);
- Gigabyte Z390 AORUS XTREME (Titan Ridge, TB3, совместимо).

Для плат указаны готовые SSDT из `utopia-team/Thunderbolt` и источник.

## Чипсеты и процессоры

- **AMD AM5:** B840, B850 — Ryzen 7000/8000/9000 (Zen 4/Zen 5).
- **AMD HEDT/рабочие станции:** WRX90, SP3 (EPYC 7001–7003), SP5 (EPYC
  9004/9005), TRX40/TRX50/WRX80.
- **Intel LGA1851:** B860, H810; **LGA2011:** X79; **LGA1151/1151v2:**
  H170, H270, C232, C236, C242, C246; **LGA3647/4189:** C621, C622, C624.
- **Ручной выбор CPU:** AMD Threadripper 1xxx (Zen), 2xxx (Zen+) и
  Threadripper PRO 3000/5000 (WRX80). Синхронизировано VK Mini App.

## Ethernet и накопители

- **Ethernet:** I350 → `AppleIGB`, X520/X540/X550/82599 → `IntelLucy`,
  RTL8100/PCIe FE → `RealtekRTL8100`; ручной список пополнен I210, I350,
  Intel 10GbE, RTL8100.
- **Накопители:** предупреждения по eMMC/MMC (только экспериментальный
  EmeraldSDHC) и RAID/SAS-контроллерам (MegaRAID, Adaptec, HighPoint, LSI SAS).

## Документация и GitHub

- `docs/backlog-bios-legacy.md` дополнен заделом по легаси-железу из плана
  расширения базы; в инструмент это не добавлено (зона BIOS/CSM-загрузки).
- Исправлены падения CI на GitHub: тест ручной формы больше не зависит от
  языка системы (английская локаль раннера), Pages-workflow переведён на
  совместимую пару `upload-pages-artifact@v5` + `deploy-pages@v5`;
  обновлены `checkout@v7`, `setup-python@v7`, `configure-pages@v6`.
- В `AGENTS.md` описан порядок подготовки GitHub-релиза без публикации;
  в README добавлены Thunderbolt и каталог плат, устаревший исторический
  инвентарь помечен как справка.

## Проверено

- Ruff и smoke/knowledge/builder-блоки тестов (включая новые тесты
  Thunderbolt, материнских плат, Ethernet и накопителей) — зелёные.
- Сборки `HackicLab_1.7.0.0_windows_x64.zip` и
  `HackicLab_1.7.0.0_windows_x64_setup.exe` собраны локально, проверены
  `--check-i18n` и сверены по SHA-256; установщик проверен тихой установкой,
  записью в панели управления и полным удалением.

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы:
ВКонтакте https://vk.ru/hackiclab и Telegram https://t.me/+1i2afjeSEoxMTEy.

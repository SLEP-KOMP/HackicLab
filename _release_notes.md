# HackicLab 1.7.0.0 — расширенная база совместимости железа

Обновление базы знаний о железе: добавлены современные чипсеты, платформы
AMD Threadripper, пробелы по Ethernet-контроллерам и накопителям. Каталог
конфигураций не менялся (85 записей), изменения касаются справочных данных
для сканирования, ручной сборки и проверки выбора.

## Чипсеты

Добавлены в базу (`hackiclab/knowledge/chipsets.py`):
- **AMD AM5:** B840, B850 — Ryzen 7000/8000/9000 (Zen 4/Zen 5), AMD-патчи.
- **AMD HEDT/рабочие станции:** WRX90 (Threadripper PRO 7000/9000, Zen 4/5),
  SP5 (EPYC 9004/9005) — помечены как не подтверждённые под macOS.
- **Intel LGA1851:** B860, H810 (Arrow Lake) — только экспериментально,
  iGPU без драйвера.
- **Intel LGA2011:** X79 (Sandy/Ivy Bridge-E) — потолок Monterey 12,
  без AVX2.
- **Intel LGA1151/LGA1151v2/LGA3647:** C232, C236, C242, C622 (Xeon
  E3/E-2100/Cascade Lake-SP).

## Процессоры (ручной выбор)

- **AMD Threadripper 1xxx (Zen)** и **2xxx (Zen+)** — платформа X399.
- **AMD Threadripper PRO 3000/5000 (Zen 2/Zen 3)** — WRX80.

## Ethernet

Добавлены правила выбора кекстов и классификация по имени адаптера:
- **Intel I350** → `AppleIGB` (I210/I211/I350);
- **Intel 10GbE X520/X540/X550/82599** → `IntelLucy`;
- **Realtek RTL8100 / PCIe FE** → `RealtekRTL8100`;
- ручной список Ethernet пополнен I210, I350, Intel 10GbE, RTL8100.

## Накопители

- Добавлены предупреждения по **eMMC/MMC** (только экспериментальный
  EmeraldSDHC) и **аппаратным RAID/SAS-контроллерам** (MegaRAID, Adaptec,
  HighPoint, LSI SAS) — они не поддерживаются macOS.

## Документация

- `docs/backlog-bios-legacy.md` дополнен заделом по легаси-железу из плана
  расширения базы (LGA775/LGA1156/AM2/AM3/FM1/FM2, Core 2, Nehalem/Westmere,
  K10/Bulldozer/Piledriver/Excavator, старые iGPU/dGPU, сеть, Wi-Fi).
  В активный инструмент это не добавлено: зона BIOS/CSM-загрузки.

## Проверено

- Smoke- и knowledge-блоки тестов, тесты Ethernet-классификатора, кекстов,
  чипсетов и накопителей — зелёные.
- `version_info.txt` соответствует версии `1.7.0.0` (BUILD 0).

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы:
ВКонтакте https://vk.ru/hackiclab и Telegram https://t.me/+1i2afjeSEoxMTEy.

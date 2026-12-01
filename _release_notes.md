## Что нового в 1.4.0.4

- Актуализированы потолки macOS: Alder/Raptor Lake собираются под Tahoe 26, Arrow Lake — под Sequoia 15; исправлены диапазоны Coffee Lake, Comet Lake, Ryzen 3000/5000, Threadripper и X299.
- Уточнена совместимость GPU: Navi 24 (RX 6400/6500 XT) отмечена как неподдерживаемая, исправлены device-id Navi 21/22/23, добавлены RX 6700/6800/6900.
- SSDT-AWAC заменена на рабочую таблицу с `STAS = One`; готовый AML встроен в сборку и добавляется только при наличии AWAC в DSDT.
- Сборка больше не теряет предупреждение об отсутствующих кекстах: EFI без обязательного кекста не считается полностью успешным.
- NootRX для Navi 22/23 подхватывается из папки «Загрузки», если официальный сайт ChefKiss блокирует автоматическую загрузку.
- Проверены полные сборки Coffee Lake, Z790 и Ryzen 5800X: `ocvalidate` без ошибок, аудит целостности EFI и запись на USB пройдены.
- Новая вкладка «Установщики»: Recovery и полный `InstallAssistant.pkg` из каталога Apple, докачка, проверка размера и общий кэш.
- В «Запись на USB» добавлен тип установщика: Recovery или готовый bootable ISO. ISO пишется raw-образом; EFI/OpenCore должен быть внутри ISO.
- Полный `InstallAssistant.pkg` на Windows скачивается, но загрузочную флешку из него создаёт macOS `createinstallmedia`; для Windows используйте готовый ISO.

Файлы релиза: `HackicLab_1.4.0.4_windows_x64.exe`, `HackicLab_1.4.0.4_macos_apple_silicon.zip`, `HackicLab_1.4.0.4_macos_intel.zip` (+ `.sha256`).

### Базовые изменения

- Объём видеопамяти больше не обрезается до 4 ГБ: WMI `AdapterRAM` — 32-битное поле, поэтому карты на 6/8/16 ГБ показывали 4096 МБ или 0. Сканер берёт реальный размер из реестра драйвера (`HardwareInformation.qwMemorySize`, старые драйверы — `MemorySize`), с откатом на WMI, если ключа нет.
- Исправление общее для всех видеокарт (AMD, NVIDIA, Intel), а не только для RX 580 2048SP.

- Проверена база реальных конфигураций hackmate-hwdb: 64 лога, 45 конфигураций, автосборка EFI проходит для всех.
- Intel Core Ultra (Meteor Lake, Arrow Lake): «Core(TM) Ultra» в имени Windows больше не сбивает разбор — раньше такой CPU определялся как Core 2 с потолком High Sierra.
- Intel 12-го поколения и новее: автоматически включается ProvideCurrentCpuInfo — без него ядро не видит P- и E-ядра.
- CpuTopologyRebuild больше не добавляется для Meteor Lake: кекст поддерживает Alder/Raptor/Arrow Lake, а не Meteor.
- NootedRed ставится только для Vega APU (Ryzen 2000–5000, 7030/7035/7330/7430/7530): RDNA2/RDNA3 iGPU (Ryzen 6000/7000/8000) больше не получают ложной надежды.
- Новые предупреждения: Ryzen 9000 (Zen 5) без патчей AMD Vanilla; AMD вне Zen (Excavator/Jaguar) и iGPU R4/R5; Meteor/Arrow Lake как экспериментальные; AMD RDNA3/RDNA4 (RX 7000/9000) и старый GCN; отсутствие GPU с драйвером macOS; Wi-Fi Realtek/MediaTek без драйвера.
- По базе: 28 из 45 конфигураций собираются с графическим ускорением, 17 — без (iGPU Xe, NVIDIA, RDNA3/RDNA4).

## Что нового в 1.3.0.2

- Определение процессоров Intel Core Ultra (Meteor Lake, Arrow Lake) и Xeon W; поколения 11–15 больше не схлопываются в старые ключи.
- Встроенная графика подставляется автоматически; Broadwell (5-е поколение) получил ig-platform-id.
- Новые варианты дискретных карт: Navi 10/14/24/31/33 и Vega 20 — с пометками о поддержке.
- SIP, SecureBootModel и boot-args считаются автоматически по железу, macOS и набору патчей.
- Wi-Fi/Bluetooth: база адаптеров с поддерживаемыми и неподдерживаемыми моделями; учитываются только включённые адаптеры, выбирается поддерживаемый.
- Intel Wi-Fi: режим выбирается сам (itlwm + HeliPort), галочка «нативный AirportItlwm» доступна только для Intel и macOS 14.4 и старше.
- Звук в меню загрузчика (AudioDxe) включается сам при найденном HDA-кодеке и без Windows в мультизагрузке.
- Thunderbolt: в шаге «Железо» рядом с галочкой появился список моделей (Titan Ridge / Alpine Ridge / Maple Ridge / Goshen Ridge) с подсказкой; «Взять из сканирования» подставляет найденный контроллер. Отдельной опции в шаге 2 больше нет.
- SMBIOS: по умолчанию OpenCore-режим Create — Windows и macOS видят одинаковый SMBIOS, Boot Camp работает.
- Исправлен BuildPlan: список кекстов, SSDT и SMBIOS снова заполняется при создании плана сборки.
- Проверка: EFI собирается для всех актуальных версий macOS (High Sierra — Tahoe), AMD и ноутбуков; тестовая флешка записана с OpenCore и recovery macOS Tahoe.
- Golden Gate (27) выходит только для Apple Silicon: в списке целей сборки её больше нет, а SMBIOS-диапазоны не засчитывают разрыв версий.
- Broadcom Wi-Fi на Tahoe: набор OCLP и его root-патч драйвер не возвращают — в EFI он больше не кладётся, вместо него отдельное предупреждение и патч.

Файлы релиза: `HackicLab_1.3.0.2_windows_x64.exe`, `HackicLab_1.3.0.2_macos_apple_silicon.zip`, `HackicLab_1.3.0.2_macos_intel.zip` (+ `.sha256`).




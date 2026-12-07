# HackicLab 1.6.0 — каталог 56 конфигураций: Comet Lake без дискретки, Tiger Lake, Zen 3/4, Xe и RDNA2/RDNA3

Обновление про железо: каталог вырос с 40 до 56 записей, все новые сборки
проверены матрицей — авто и ручная, для всех поддерживаемых версий macOS.
Дополнительно весь каталог прогнан целиком: 112 сборок (56 конфигураций ×
2 режима) и 20 сборок на искусственно смешанном железе.

## Новые конфигурации (16)

**Intel, настольные**
- B460 + i5-10400 + UHD 630 — Comet Lake без дискретной карты, iGPU тянет
  интерфейс до Tahoe; обязателен SSDT-AWAC.
- Gigabyte Z890 AORUS + Core Ultra 9 285K + RX 6950 XT — Arrow Lake только с
  дискретной картой, iGPU Core Ultra не поддерживается.

**Intel, ноутбуки**
- Comet Lake-U i3-10110U + UHD 620, NVIDIA MX250 отключена (`-wegnoegpu`).
- ThinkPad X1 Carbon Gen 8 · i7-10610U, UHD 620, Wi-Fi AX201 через itlwm.
- ThinkPad T14 Gen 2 · i5-1145G7 — Tiger Lake со статусом «ограничено»:
  Iris Xe без аппаратного ускорения.

**AMD, настольные**
- B550 + Ryzen 5 5600 + RX 6600 XT — Navi 23 на NootRX (не WhateverGreen).
- B650 + Ryzen 5 7600X + RX 5700 — Zen 4 с патчем IOPCIFamily и
  ProvideCurrentCpuInfo.

**Мини-ПК**
- Beelink SER5 Pro + Ryzen 5 5800H, Vega 8 — ускорение через NootedRed.
- Intel NUC11 + i5-1135G7, Iris Xe — экспериментальный WhateverXe
  (статус «ограничено»).
- Alder Lake-S мини-ПК + i7-12700, UHD 770 — WhateverXe, до трёх дисплеев.
- Minisforum UM790 Pro + Ryzen 9 7940HS, Radeon 780M — experimental nullarc,
  внешние дисплеи не работают (статус «ограничено»).
- Dell OptiPlex 7080 MFF + i5-10500T, UHD 630 — Comet Lake-S в корпусе mini.
- Lenovo ThinkCentre M720q Tiny + i5-9400T, UHD 630 — компактный офисный ПК.
- Minisforum MS-01 + i9-13900H и Radeon RX 550 (Lexa) — Raptor Lake с
  дискретной картой через OCLP.

**AMD, ноутбуки**
- ThinkPad E15 Gen 3 + Ryzen 5 5600U, Vega 7 — NootedRed, до Tahoe.
- RDNA2-ноутбук + Ryzen 7 6800HS, Radeon 680M — Radeonized: только внутренняя
  панель, USB-C DP не работает (статус «ограничено»).

## Исправлено после полной проверки

- **Сон ноутбуков:** `SSDT-GPRW` вызывал метод `XGPR`, а патч переименовывал
  `_PRW` в `XPRW` — вызов падал с `AE_NOT_FOUND`. Таблица пересобрана, имя
  теперь совпадает с патчем.
- **`SSDT-XOSI`** клался без переименования `_OSI` в `XOSI`, поэтому подмена
  версии macOS не работала. Теперь патч добавляется вместе с таблицей.
- **Broadcom Wi-Fi:** набор OCLP (`IOSkywalkFamily`, `IO80211FamilyLegacy`,
  `AMFIPass`) попадал в EFI и на Ventura/Catalina, где Wi-Fi работает нативно.
  Теперь набор только для Sonoma и Sequoia.
- **Отчёт и галочки патчей** совпадают с тем, что реально попадает в EFI:
  подмена `device-id` для RX 580 2048SP включена по умолчанию, альтернативный
  `AppleBCMWLANCompanion` помечен выключенным, `revpatch=sbvmm` и
  `OCLP-Settings` показаны как применённые.
- **`alcid` на Tahoe** больше не добавляется сам (AppleHDA в macOS 26 нет), но
  остаётся доступен вручную — если возвращать AppleHDA root-патчем.
- **Intel Bluetooth на Tahoe:** если сканер не назвал вендор BT, комбо-карта
  Intel считается Intel, и `-ibtcompatbeta` не пропадает.
- **RX 580 2048SP без PCI-пути** (ручная сборка без сканирования) получает
  подмену на стандартный слот x16 вместо пустой записи.
- **Неполный EFI не отдаётся как готовый:** если не скачался `Lilu` или
  `VirtualSMC`, сборка повторяет загрузку и завершается ошибкой, а не
  «успехом с предупреждением».
- **Реестр железа** сверяет класс платформы: EFI ноутбука не предлагается
  настольной плате того же поколения.

## Что проверено

- 112 сборок каталога (56 конфигураций × авто/ручная, максимум macOS для
  железа) и 20 сборок на 10 миксах железа.
- В каждой сборке: `ocvalidate` без ошибок и предупреждений, аудит EFI без
  замечаний, OpenCanopy с иконками, `AudioDxe`, `BOOTx64`, SMBIOS подходящей
  модели Mac.
- Recovery: `com.apple.recovery.boot` с `BaseSystem.dmg` проверен на Sequoia
  и Tahoe.
- Тесты: smoke, knowledge, platform, ui, builder, usb — зелёные; `ruff` чисто.

## Каталог по категориям

- Настольные Intel — 17, настольные AMD — 11, ноутбуки — 12, мини-ПК — 11,
  рабочие станции — 5. Всего 56.

## Как получить

- Windows: `HackicLab_1.6.0.0_windows_x64.exe`
- macOS: архивы в GitHub Actions (Apple Silicon и Intel).

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы.

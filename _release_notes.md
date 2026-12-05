# HackicLab 1.6.0 — каталог 53 конфигурации: Comet Lake без дискретки, Tiger Lake, Zen 3/4, Xe и RDNA2/RDNA3

Обновление про железо: каталог вырос с 40 до 53 записей, все новые сборки
проверены матрицей — авто и ручная, для всех поддерживаемых версий macOS.

## Новые конфигурации (13)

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

**AMD, ноутбуки**
- ThinkPad E15 Gen 3 + Ryzen 5 5600U, Vega 7 — NootedRed, до Tahoe.
- RDNA2-ноутбук + Ryzen 7 6800HS, Radeon 680M — Radeonized: только внутренняя
  панель, USB-C DP не работает (статус «ограничено»).

## Что проверено
- 13 новых конфигураций × 2 режима × все версии macOS: 210 сборок, 0 падений,
  `ocvalidate` без ошибок.
- В каждой сборке: OpenCanopy с иконками, раздел Recovery, SMBIOS подходящей
  модели Mac.
- Отдельно проверены тесты каталога и smoke-блок.

## Каталог по категориям
- Настольные Intel — 17, настольные AMD — 11, ноутбуки — 12, рабочие станции — 5,
  мини-ПК — 8.

## Как получить
- Windows: `HackicLab_1.6.0.0_windows_x64.exe`
- macOS: архивы в GitHub Actions (Apple Silicon и Intel).

Лицензия MIT. Вопросы и железо для каталога — в обсуждениях группы.

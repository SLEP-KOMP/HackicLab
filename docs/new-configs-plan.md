# Новые конфигурации: план и данные по поддержке (05.12.2026)

Каталог сейчас — 40 конфигураций. Ниже разбор вчерашних находок: что реально
даёт новую платформу, а что дублирует уже имеющееся. Данные сверены с нашим
кодом (`MAX_MACOS_BY_GEN`, `gpu_support`, `amd_patches`) и с официальной
документацией Dortania / Apple.

## Берём в работу (6 конфигураций)

### 1. `intel_b460_10400` — B460 + i5-10400, UHD 630
- Поколение 10 (Comet Lake), десктоп, iGPU **работает с ускорением** (QE/CI).
- macOS: Catalina 10.15 – Tahoe 26 (наш `MAX_MACOS_BY_GEN[10] = Tahoe`).
- Кексты/патчи: Lilu, WhateverGreen (platform-id 3E9B0007), SSDT-PLUG,
  SSDT-EC-USBX, **SSDT-AWAC** (обязателен для 400-й серии), SMBIOS iMac20,1.
- Новизна: у нас Comet Lake есть только как `intel_comet_lake` с дискретной
  RX 6600; конфигурации «только iGPU на B460» нет. Источник: reddit `1g1jx4s`
  (Sequoia, RX 580) + гайд Dortania Comet Lake.

### 2. `laptop_comet_u_10110u` — Comet Lake-U i3-10110U, MX250 отключена
- Поколение 10, ноутбук, iGPU **с ускорением**; NVIDIA MX250 не поддерживается
  → `-wegnoegpu`.
- macOS: Catalina 10.15 – Tahoe 26.
- Кексты: Lilu, WhateverGreen (3EA50009), SMCBatteryManager, CPUFriend,
  SSDT-PLUG/EC-USBX/PNLF.
- Новизна: первый ноутбук на Comet-U с отключённой NVIDIA. Источник: reddit
  `vqzpte` (флейр «IT BOOTS», Ventura beta) — статус стоит помечать как
  проверенный частично.

### 3. `laptop_x1c8` — ThinkPad X1 Carbon Gen 8, i7-10610U
- Поколение 10, ноутбук, UHD 620 (Gen9.5) с ускорением.
- macOS: Catalina 10.15 – Tahoe 26.
- Кексты: как выше + CustomSMBIOSGuid / UpdateSMBIOSMode Custom (ThinkPad),
  Wi-Fi Intel AX201 → itlwm.
- Новизна: у нас есть X1 Carbon 6 (Kaby) — Gen 8 это Comet-U, другой набор
  SSDT и Wi-Fi. Источник: reddit `184ogb7` (Sonoma 14.1.1).

### 4. `laptop_t14g2` — ThinkPad T14 Gen 2, i5-1145G7 (Tiger Lake)
- Поколение 11 (Tiger Lake), ноутбук. iGPU Iris Xe: **официально без
  поддержки**; ускорение только через экспериментальный WhateverXe (Big Sur –
  Tahoe), в остальных случаях — без QE/CI.
- Наш код: `MAX_MACOS_BY_GEN[11] = Sequoia`.
- Кексты: Lilu, WhateverGreen/WhateverXe (не вместе), SSDT-PNLF, CPUFriend;
  Wi-Fi AX201 → itlwm.
- **Решение: добавляем со статусом «ограничено»** (как `laptop_ideapad_3`):
  конфигурация полезна для тех, у кого этот ноутбук, но надо честно писать,
  что без аппаратного ускорения графики. Источники: reddit `1nai932`,
  репозиторий BrunoBBS/thinkpad-T14-Gen2-hackintosh.

### 5. `amd_b550_5600` — B550 + Ryzen 5 5600 + RX 6600 XT
- Поколение AMD Zen 3, десктоп. RX 6600 XT = Navi 23 → **нужен NootRX**
  (и `agdpmod=pikera`), WhateverGreen вместе с ним не ставится.
- macOS: High Sierra 10.13 – Tahoe 26 (`MAX_MACOS_AMD = Tahoe`).
- Новизна: у нас B550 есть с 5600X, но без NootRX-связки; это первый
  AMD-конфиг «Zen 3 + Navi 23», где кнопка «Скачать NootRX…» обязательна.
  Источник: reddit `zvcmoy`, `13on0za`.

### 6. `amd_b650_7600x` — B650 + Ryzen 5 7600X + RX 5700 (Navi 10)
- Поколение Zen 4, десктоп. RX 5700 — нативно, NootRX не нужен.
- macOS: Ventura 13 – Tahoe 26. Zen 4 требует патча IOPCIFamily (в AMD Vanilla
  он включён по умолчанию) и `ProvideCurrentCpuInfo`.
- Новизна: у нас B650 только с 7600 + RX 6600; здесь другой CPU и Navi 10.
  Источник: reddit `1iult7r`, AMD_Vanilla.

## Не берём (пока) и почему

- **Z890 + Core Ultra (Arrow Lake)** — официально не поддерживается: iGPU Xe
  без драйверов, работает только кастомный EFI с дискретной картой
  (community, репозиторий Hackintosh-Z890M). Держим в IDEAS, в каталог не
  добавляем, пока нет внятного гайда.
- **i9-14900K/Z790, i7-12700/Z690, i5-12600K/Z690 и B660** — это варианты уже
  имеющихся `intel_z790_14700k`, `intel_z690_12900k`, `intel_b660_12400`:
  другой CPU, но тот же набор SSDT и та же история «iGPU Xe не работает».
- **B760 + i5-12400** — дубль `intel_b660_12400` по всем решениям, кроме
  чипсета.
- **i3-8300 (Coffee Lake-UHD 630)** — полный дубль `intel_coffee_lake`
  (i5-9400, тот же UHD 630).
- **ThinkPad X1 Carbon Gen 5** — Kaby Lake, у нас есть X1C6 и T480 на том же
  наборе; ценности мало.
- **Dell Latitude D630** — ретро, максимум 10.7 Lion; каталог начинается с
  10.13, отдельная ветка legacy не окупается.

## Общие ограничения Tahoe (важно для всех новых конфигураций)

- AppleHDA удалён → AppleALC не работает, нужен VoodooHDA или цифровой выход.
- Broadcom Wi-Fi: AppleBCMWLANCompanion требует VT-d → на AMD недоступно.
- Intel Bluetooth на Tahoe: boot-arg `-ibtcompatbeta`.
- OTA-обновления: RestrictEvents + `revpatch=sbvmm`, SecureBootModel=Disabled.
- WhateverGreen на Tahoe конфликтует с AMD-коннекторами (возможна паника).

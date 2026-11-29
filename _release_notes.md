## Что нового в 1.3.0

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
- Проверка: EFI собирается для всех 10 версий macOS (High Sierra — Golden Gate), AMD и ноутбуков; тестовая флешка записана с OpenCore и recovery macOS Tahoe.

Файлы релиза: `HackicLab_1.3.0_windows_x64.exe`, `HackicLab_1.3.0_macos_apple_silicon.zip`, `HackicLab_1.3.0_macos_intel.zip` (+ `.sha256`).


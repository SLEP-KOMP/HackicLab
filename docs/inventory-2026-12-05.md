# Инвентарь каталога и прогонов — 05.12.2026

Короткая памятка «что у нас есть», чтобы не пересчитывать каждый раз.

## Каталог железа

- **87 конфигураций** (`hackiclab/knowledge/configs.py`, на 12.12.2026):
  - `desktop_intel` — 23
  - `desktop_amd` — 19
  - `laptop` — 23
  - `mini` — 11
  - `workstation` — 11
- Статусы: `patched` — 51, `native` — 18, `limited` — 18.
- Версии macOS в каталоге: 10.7 Lion … 26 Tahoe. Матрица 11.12.2026 покрыла
  70 конфигураций (140 сборок), 17 конфигураций проверены unit-тестами.
- **Обновление 14.12.2026:** каталог — **85 конфигураций**, `desktop_intel`
  — 21: убраны `intel_core2_duo` и `intel_lga775_legacy`, которым требовалась
  легаси-загрузка (BIOS). Подробности и перечень железа —
  `docs/backlog-bios-legacy.md`.

## Волны 1.6.0 (05.12.2026)

| Волна | Конфигурации | Строк матрицы | Падений |
|---|---|---|---|
| 1 | `intel_b460_10400`, `laptop_comet_u_10110u`, `laptop_x1c8`, `laptop_t14g2`, `amd_b550_5600`, `amd_b650_7600x` | 106 | 0 |
| 2 | `mini_beelink_ser5`, `mini_nuc11_tiger`, `laptop_thinkpad_e15g3` | 52 | 0 |
| 3 | `mini_alder_uhd770`, `intel_z890_ultra9_285k`, `laptop_rdna2_680m`, `mini_um790_pro` | 70 | 0 |

Итого по новым: **228 сборок, 0 падений, ocvalidate без ошибок**. Журналы —
`build/audit/batch1.jsonl` (каждая волна перезаписывает файл).


## Проверенные сборки EFI

| Прогон | Строк | Уникальных | Падений | ocvalidate |
|---|---|---|---|---|
| Полный (до 1.5.0.0) | 849 | 660 | 0 | без ошибок |
| Финальный (05.12, после фиксов) | 660 | **603** | **0** | без ошибок |
| Режимы финального | auto 305 / manual 298 | | | |
| Матрица 1.6.0.0 (12.12) | **174** | 87 конфигураций × 2 | **0** | без ошибок |
| Версии macOS (12.12) | **172** | 12 конфигураций × версии | **0** | без ошибок |
| Миксы (12.12) | **66** | 46 CPU × компоненты | **0** | без ошибок |

Результаты лежат в `build/matrix-results/*.jsonl` (`batch1.jsonl`,
`batch2.jsonl`, `old-846.jsonl`, `final.jsonl`). Сами EFI-деревья после
проверки удалены — они занимали 42+ ГБ и восстанавливаются прогоном.

## Что почищено 05.12.2026

Удалено (генерируемое, восстанавливается):

- `build/audit`, `build/audit-batch1` — EFI всех прогонов;
- `build/probe_kext`, `build/try_one`, `build/diag1`, `build/diag2`,
  `build/HackMate-EFI-Fixed` — разовые пробы и чужие EFI;
- `build/macos-artifacts` — скачанные артефакты macOS (есть в релизе);
- `build/HackicLab` — артефакты сборки 1.4.0.4.

Оставлено: `build/matrix-results` (журналы прогонов), `build/vk-assets`
(картинки постов), скрипты `build/*.py`.

## Чего в каталоге нет (кандидаты на добавление)

Из вчерашнего сбора (Reddit r/hackintosh, флейр SUCCESS, + 4PDA):

| Платформа | CPU | Плата / ноутбук | GPU | macOS |
|---|---|---|---|---|
| Z890 | Core Ultra 7 270K Plus | Asus ProArt Z890 Creator | RX 6950 XT | Tahoe 26.7.1 |
| Z790 | i9-14900K | Asus Z790 ProArt Creator | RX 6950 XT | не указано |
| Z690 | i7-12700 | Asus Z690 ProArt Creator | RX 6600 XT | Sonoma 14.5 |
| Z690 | i5-12600K | ASRock Z690 Pro RS | RX 5600 XT | Monterey 12.2 |
| B660 | i5-12600K | MSI PRO B660M-A | GT 710/1030 | Big Sur |
| B760 | i5-12400 | Asus B760M-A D4 | RX 570 | Sonoma 14.4.1 |
| B460 | i5-10400 | Asus B460M-A R2.0 | RX 580 | Sequoia |
| B550 | Ryzen 5 5600 | MSI MAG B550M Mortar | RX 6600 XT | Ventura |
| AM5 | Ryzen 5 7600X | не указано | RX 5700 | Sonoma |
| ноутбук | i7-10610U | ThinkPad X1 Carbon Gen 8 | UHD 620 | Sonoma 14.1.1 |
| ноутбук | i5-1145G7 | ThinkPad T14 Gen 2 (Tiger Lake) | Iris Xe без QE/CI | Ventura |
| ноутбук | — | ThinkPad T480s | — | Sonoma 14.5 |
| ноутбук | — | ThinkPad X1 Carbon Gen 5 | — | не указано |
| ноутбук | i3-10110U | Comet Lake-U, MX250 off | UHD | Ventura beta |
| десктоп | — | Dell Latitude D630 | — | Snow Leopard |
| десктоп | i3-8300 | плата не указана | UHD 630 | не указано |

Приоритет (высокая уверенность источника): Z890 + Core Ultra, B460 + i5-10400,
B550 + Ryzen 5 5600, B760 + i5-12400, X1 Carbon Gen 8.

# HackicLab — заметки для разработки

## Структура UI: только миксины

`hackiclab/ui/` разбит на модули, большой одиночный файл `main_window.py`
(был 240 методов) **не восстанавливать**:

- `_common.py` — константы и модульные хелперы (подписи, release-notes, перевод Qt);
- `_workers.py` — все QThread-воркеры;
- `_core.py` — остов окна: layout, навигация, темы, страницы;
- `_wizard.py`, `_manual.py`, `_validate.py`, `_build.py`, `_usb.py`,
  `_sources.py`, `_analyze.py`, `_donate.py`, `_settings.py` — миксины
  (`CoreMixin`, `WizardMixin`, …), методы распределены по доменам;
- `main_window.py` — тонкий: класс-атрибуты, `__init__`, темы, сборка
  `MainWindow` из миксинов + `i18n_report` + `run_app`.

Если добавляете метод и он не обязан жить именно в `main_window.py`, кладите
его в подходящий миксин по названию. Новые UI-функции — сразу с переводами
в `i18n.py` (RU и EN) и прогоном тестов.

## KEXT_DB, лицензии и офлайн-набор кекстов

- `hackiclab/knowledge/kexts.py` — `KEXT_DB` (v2): `source_type`,
  `selection_mode`, `components`, `dependencies`, `conflicts`, `load_after`,
  `darwin_min/max`, `verified_version`, `verification_status`, `source_commit`.
- Лицензионная модель: `_KEXT_LICENSES` задаёт `(SPDX, URL, статус)`
  (`allowed` / `conditional` / `blocked` / `unverified`), `_apply_licenses()`
  раскладывает это в `license_spdx`, `license_url`, `redistribution`,
  `license_id` и `redistribution_policy` (`allowed_with_notices`,
  `source_required`, `verbatim_only`, `manual_only`, `blocked`, `unknown`).
  Смешанные пакеты описывают лицензию и на уровне `KextComponent`
  (`license_id`, `redistribution_policy`); сторонние компоненты —
  в `third_party_licenses`, исходники для GPL/APSL — в
  `source_archive_url`/`source_archive_sha256`.
- Встроенный набор лежит в `hackiclab/assets/kexts/offline/` и описан
  `manifest.json` (поля: `file`, `sha256`, `version`, `release_tag`,
  `source`, `license`, `license_id`, `redistribution_policy`,
  `license_files`, `notices`, для GPL/APSL — `source_archive`,
  `source_archive_url`, `source_archive_sha256`). Сборщик берёт архив из
  набора раньше сети после сверки SHA-256.
- В наборе только 8 ручных кекстов, которые нельзя скачать автоматически:
  `ACPIBatteryManager` (APSL-2.0), `AppleIntelE1000e` (GPL-2.0),
  `FakePCIID` (GPL-2.0), `NootRX` (ChefKiss OKL, `verbatim_only`),
  `RealtekRTL8100` (GPL-2.0-or-later), `SATA-unsupported`
  (CC-BY-NC-SA-4.0, `bundle_name="AMD-SATA-unsupported"`),
  `Sinetek-rtsx` (ISC), `VoodooTSCSync` (GPL-2.0); для GPL/APSL/ISC рядом
  лежат лицензии и исходники.
- Автоматически скачиваемые кексты (`Lilu`, `VirtualSMC`, `WhateverGreen`,
  `AppleALC`, `NVMeFix`, `RestrictEvents`, `AirportBrcmFixup`,
  `CPUFriend`, `HibernationFixup`, `FeatureUnlock`, `BrightnessKeys`,
  `RTCMemoryFixup`, `WhateverXe`, `Radeonized`, `NullArc`,
  `IntelMausiEthernet`, `VoodooI2C`, `VoodooPS2Controller`) в набор не
  входят и качаются из официальных источников.
- Не входят: `NootedRed` (ChefKiss OKL, `blocked`), `USBToolBox`
  (в репозитории кекста нет файла лицензии, MIT только у
  `USBToolBox/Tool`), `itlwm`/`AirportItlwm` (GPL-2.0 + отдельная
  лицензия Intel iwlwifi firmware, версионные архивы ~15 МБ).
- При добавлении кекста в набор обновить `manifest.json`,
  `_KEXT_V2`/`_KEXT_LICENSES`, описание в `kext_offline.py` и тесты
  `test_kext_offline.py`, `test_kext_v2.py`, `test_ocboot_hw.py`.
  Сборщик пишет `EFI/OC/kext-install-manifest.json` (`schema_version: 2`).

## Тесты

Тесты запускаются блоками, каждый модуль — в отдельном процессе. Это
изолирует побочные эффекты и не скрывает падения остальных модулей:

```
python tests/run_blocks.py --list
python tests/run_blocks.py --block smoke
python tests/run_blocks.py --block knowledge
python tests/run_blocks.py --block builder
python tests/run_blocks.py --block ui
python tests/run_blocks.py --block usb
python tests/run_blocks.py --block platform
python tests/run_blocks.py --block all
```

`smoke` — быстрый обязательный блок перед любым коммитом; `all` — перед
релизом. В CI на каждый push в `master` и pull request запускается `smoke`.
Полный прогон из корня (медленный, ~110 минут, 680+ тестов):

```
python -m unittest discover -s tests -t tests
```

Точечно: `python -m unittest discover -s tests -t tests -p "test_<имя>.py"`.
Новый тестовый файл должен быть добавлен хотя бы в один блок `BLOCKS` в
`tests/run_blocks.py`; иначе `--list` сообщит об этом.

Тесты `test_i18n.py` сканируют весь пакет `hackiclab/ui/`, а не один
`main_window.py`.

## Матричная проверка перед изменениями и релизом

Полная процедура и разбор полей отчёта — в `docs/matrix-verification.md`.
Коротко:

- едный инструмент — `tools/matrix_check.py` (логика в `tools/matrix_lib.py`,
  GUI-аудит в `tools/ui_check.py`, QEMU-прогон в `tools/vm_boot_test.py`);
- `python tools/matrix_check.py --quick` — быстрый срез (94 кейса + GUI-аудит,
  ~3–4 мин): каталог (первая и последняя карточка каждого семейства),
  стратифицированные ручные наборы, миксы, extras;
- `python tools/matrix_check.py --full --workers 3` — вся база (871 карточка,
  авто и ручная), ручные наборы, миксы и extras; запускать перед релизом;
- стадии отдельно: `--stage base|mixes|extras|ui|usb|pack|qemu`, один кейс —
  `--case <имя>`, перезапуск упавших — `--only-failed <report.json>`;
- каждый кейс проверяет: `config.plist` и ссылки на файлы, `ocvalidate`,
  аудит EFI, анализатор, манифест, графическое меню OpenCanopy и Resources,
  звук загрузчика (`AudioDxe`, `AudioSupport`, `Resources/Audio`), recovery-
  версию для целевой macOS, USB-карту (`UTBMap.kext`, 1–15 портов, запись в
  `Kernel/Add`);
- GUI-аудит: все встроенные темы применяются, QSS-состояния кнопок и
  контраст, у кнопок подпись/подсказка, нет горизонтальной прокрутки на
  1024×768, переключение RU/EN;
- ручные кексты `build/matrix/kexts_manual/` (NootRX, RealtekRTL8100) матрица
  подключает автоматически; без них кейсы с этими кекстами упадут по
  `kexts_missing`;
- QEMU: текстовое меню проверяется штатно, OpenCanopy в OVMF показывает
  чёрный экран (ограничение виртуалки) — провал QEMU для OpenCanopy не
  считать дефектом GUI-сборки;
- отчёты: `build/matrix-check/report.json`, `summary.md`, `build/ui-check.json`;
- приём чужих конфигов/отчётов — `tools/intake.py`: разбирает report.json или
  config.plist/папку EFI, находит точные и похожие карточки каталога,
  проверяет целевую macOS и по `--build` собирает/валидирует EFI для железа
  вне базы; результаты — `build/intake/report.json` и `summary.md`.

Новый тестовый файл `tests/test_matrix_suite.py` закрепляет структуру кейсов
и сводки; блок `matrix` (плюс `test_intake.py`) добавлен в `tests/run_blocks.py`.

## Версии и пересборки релиза

- Публичная версия — четыре числа (`hackiclab.__version__`, например
  `1.7.0.0`): заголовок релиза, имена файлов, «О программе», апдейтер.
- Четвёртое число — номер пересборки (`hackiclab.BUILD` повторяет его).
  Оно растёт при перезаливке файлов в уже вышедший релиз, а не при новой
  версии. Все релизы, включая исторические, используют четыре числа.
- Тег GitHub-релиза — `v` + полная четырёхзначная версия, например
  `v1.7.0.0`. Трёхзначные теги создавать нельзя: релиз, его тег и имена
  файлов должны совпадать.
- `version_info.txt` генерируется `hackiclab.versioning.version_info_text()`
  от `__version__` и `BUILD`; `tests/test_version_info.py` ловит расхождение.
  Числа в `filevers`/`prodvers` и строки `FileVersion`/`ProductVersion`
  обязаны совпадать.

## Правки экшенов GitHub Actions

Инструмент собирается только под Windows. `.github/workflows/tests.yml`
запускает smoke-блок на каждый push/PR, `.github/workflows/pages.yml` —
страницу проекта. macOS-сборку больше не делаем: платформа инструмента
только Windows x64. Релиз состоит из двух вариантов (onefile EXE убран):
`HackicLab_<версия>_windows_x64.zip` (onedir, папка с EXE и `_internal/`,
портативный) и `HackicLab_<версия>_windows_x64_setup.exe` (установщик Inno
Setup, `installer/HackicLab.iss`); версия берётся из `hackiclab/__init__.py`.
Установщик спрашивает язык (русский/английский), ставит папку в
`Program Files\HackicLab`, пишет `InstallDir` в `HKLM\Software\HackicLab`,
создаёт ярлыки в меню «Пуск» и на рабочем столе (галочка), регистрируется в
«Установке и удалении программ» и при удалении чистит `%USERPROFILE%\.hackiclab`,
`%LOCALAPPDATA%\HackicLab` и `%APPDATA%\HackicLab`.
`HackicLab.spec` собирает только onedir; `tools/build_release.py` делает ZIP,
Setup.exe и `.sha256` (для установщика нужен Inno Setup 6 / `ISCC.exe` или
`INNO_SETUP_ISCC`).
`.github/workflows/build-release.yml` по push тега `v<4 числа>`, по
опубликованному релизу (`release: published`) или вручную
(`workflow_dispatch` с тегом) проверяет версию, ставит Inno Setup через
choco, собирает ZIP и установщик, проверяет headless `--check-i18n`,
сохраняет артефакт workflow и создаёт/дополняет GitHub-релиз четырьмя файлами
(ZIP, Setup.exe и их `.sha256`). Если релиз уже есть, файлы перезаливаются
(`gh release upload --clobber`).
Апдейтер (`hackiclab/updater.py`) понимает оба режима: установленная копия
(`HKLM\Software\HackicLab\InstallDir` совпадает с папкой EXE) скачивает
`Setup.exe` и запускает его тихо `/VERYSILENT`, портативная — скачивает ZIP,
проверяет sha256, заменяет свою папку и перезапускается. Обе схемы делают
PowerShell-помощник после выхода приложения, с откатом при ошибке. Для запуска
из исходников и других ОС кнопка обновления открывает страницу релиза.
Версии actions держим совместимыми парой: `upload-pages-artifact` и
`deploy-pages` только из одного поколения (v5 + v5; `upload-pages-artifact@v3`
с `deploy-pages@v4` даёт «No artifacts named github-pages»).

## Подготовка релиза на GitHub (без публикации)

Репозиторий: `slep-komp-labs/HackicLab`, ветка `master`. Релиз на GitHub — это
тег `v<версия>`, страница релиза и четыре файла-ассета (ZIP, Setup.exe
и их `.sha256`); обложка лежит в репозитории `docs/releases/<версия>-cover.png`
и вставляется в текст релиза ссылкой на `raw.githubusercontent.com`.

1. Поднять версию в `hackiclab/__init__.py` (`__version__`, `BUILD = 0`).
2. Обновить `version_info.txt`: `hackiclab.versioning.version_info_text()`
   (проверяет `tests/test_version_info.py`).
3. Написать `_release_notes.md` — это тело GitHub-релиза (упомянуть
   варианты: `setup.exe` — установка, `.zip` — портативная папка).
4. Закоммитить и запушить `master`, дождаться зелёных Actions на `master`.
5. Поставить и запушить тег `v<версия>` (`git tag v<версия>`,
   `git push origin v<версия>`). Workflow `build-release` соберёт
   `HackicLab_<версия>_windows_x64.zip`, `_setup.exe` и их `.sha256`,
   проверит headless `--check-i18n` и создаст релиз (или перезальёт файлы в
   существующий) с `_release_notes.md`. Если релиз создан вручную без
   файлов, его публикация тоже запускает сборку. Повторить сборку для
   тега можно через `workflow_dispatch` с полем `tag`.
6. При желании проверить локально: `python tools/build_release.py`, затем
   `--check-i18n` у EXE внутри onedir-папки и состав ZIP (внутри папка
   `HackicLab_<версия>_windows_x64/` с EXE и `_internal/`), а также
   установку/удаление `Setup.exe` (выбор языка, ярлык в меню «Пуск», запись
   в панели управления, удаление `.hackiclab` и `LocalAppData\HackicLab`).
   Локальный бэкап-бандл `dist/release-<версия>/` (ZIP, Setup.exe, `.sha256`,
   копия `_release_notes.md` и памятка) — в `dist/` он не в git.
7. Ручная заливка нужна только если Actions недоступны:
   `gh release create v<версия> <4 файла> --title "HackicLab <версия>"
   --notes-file _release_notes.md` (или `gh release upload --clobber`).
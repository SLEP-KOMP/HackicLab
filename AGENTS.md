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

## QML-интерфейс (Qt Quick) — второй фронтенд

Логика одна, представлений два. Классические виджеты остаются по умолчанию,
QML включается флагом `python main.py --qml` (`HACKICLAB_UI=qml`):

- `hackiclab/ui_qml.py` — мост: `Bridge` (свойства `strings`, `navItems`,
  `theme`, `profile`, `macosList`, `issueCounts`; слоты `scan`, `build`,
  `check`, `reveal`), `CheckWorker` (аудит + ocvalidate в фоне),
  `run_qml_app`. `STRING_KEYS` — явный список ключей для QML, его проверяет
  тест.
- `hackiclab/qml/Main.qml` — окно: сайдбар с группами, шапка, `StackLayout`
  со страницами, тост, строка состояния.
- `hackiclab/qml/components/` — `Card`, `AppButton`, `AppField`, `NavItem`,
  `StepChip`, `IssueRow`, `Toast`.
- `hackiclab/qml/pages/` — `WizardPage` (7 шагов), `ValidationPage`,
  `PlaceholderPage` для ещё не перенесённых разделов.

Правила: индекс страницы в `StackLayout` совпадает с индексом пункта меню
(мастер — 0, проверка — 2, дальше заглушки, затем «Настройки» и
«О программе»), поэтому новые страницы вставляются строго на своё место.
Любой используемый в QML ключ обязан быть в `STRING_KEYS` и в обоих языках
`i18n.py`; `theme.*` — только из `theme_map()`. Оба инварианта и загрузку
окна в offscreen-процессе проверяет `tests/test_qml_ui.py`. Сквозной прогон
мастера со снимками: `python build/qml_shots.py`.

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

## Версии и пересборки релиза

- Публичная версия — четыре числа (`hackiclab.__version__`, например
  `1.6.0.0`): заголовок релиза, имена файлов, «О программе», апдейтер.
- Четвёртое число — номер пересборки (`hackiclab.BUILD` повторяет его).
  Оно растёт при перезаливке файлов в уже вышедший релиз, а не при новой
  версии. Все релизы, включая исторические, используют четыре числа.
- Тег GitHub-релиза — `v` + полная четырёхзначная версия, например
  `v1.6.0.0`. Трёхзначные теги создавать нельзя: релиз, его тег и имена
  файлов должны совпадать.
- `version_info.txt` генерируется `hackiclab.versioning.version_info_text()`
  от `__version__` и `BUILD`; `tests/test_version_info.py` ловит расхождение.
  Числа в `filevers`/`prodvers` и строки `FileVersion`/`ProductVersion`
  обязаны совпадать.
- macOS: workflow пишет `CFBundleShortVersionString`/`CFBundleVersion` из
  `__version__` через PlistBuddy — без этого PyInstaller оставлял `0.0.0`.

## Правки экшенов GitHub Actions

`.github/workflows/build-macos.yml` собирает macOS в CI при пуше в `master`.
Имена файлов релиза: `HackicLab_<версия>_windows_x64.exe`,
`HackicLab_<версия>_macos_apple_silicon.zip` (arm64) и
`HackicLab_<версия>_macos_intel.zip` (x86_64). Версия берётся из
`hackiclab/__init__.py`; macOS-архивы собирает workflow, Windows EXE
загружается в релиз вручную.
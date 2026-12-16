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
только Windows x64. Имя файла релиза — `HackicLab_<версия>_windows_x64.exe`,
версия берётся из `hackiclab/__init__.py`; EXE загружается в релиз вручную.
Версии actions держим совместимыми парой: `upload-pages-artifact` и
`deploy-pages` только из одного поколения (v5 + v5; `upload-pages-artifact@v3`
с `deploy-pages@v4` даёт «No artifacts named github-pages»).

## Подготовка релиза на GitHub (без публикации)

Репозиторий: `SLEP-KOMP/HackicLab`, ветка `master`. Релиз на GitHub — это
тег `v<версия>`, страница релиза и два файла-ассета (EXE и его `.sha256`);
обложка лежит в репозитории `docs/releases/<версия>-cover.png` и вставляется
в текст релиза ссылкой на `raw.githubusercontent.com`.

1. Поднять версию в `hackiclab/__init__.py` (`__version__`, `BUILD = 0`).
2. Обновить `version_info.txt`: `hackiclab.versioning.version_info_text()`
   (проверяет `tests/test_version_info.py`).
3. Написать `_release_notes.md` — это тело GitHub-релиза.
4. Собрать EXE: `python -m PyInstaller --noconfirm --clean HackicLab.spec`
   → `dist/HackicLab_<версия>_windows_x64.exe`.
5. Посчитать `.sha256` в формате `hash  имя_файла` (как у прошлых релизов) →
   `dist/HackicLab_<версия>_windows_x64.exe.sha256`.
6. Проверить EXE headless: `<exe> --check-i18n=build/exe_i18n_<версия>.json`
   (код выхода 0, файл создан).
7. Собрать локальный бэкап-бандл `dist/release-<версия>/` (EXE, `.sha256`,
   копия `_release_notes.md` и памятка с командами) — в `dist/` он не в git.
8. Когда решено публиковать (сейчас НЕ публикуем): закоммитить и запушить
   `master`, поставить тег `git tag v<версия>` и выполнить:
   `gh release create v<версия> HackicLab_<версия>_windows_x64.exe
   HackicLab_<версия>_windows_x64.exe.sha256 --title "HackicLab <версия>"
   --notes-file _release_notes.md` (или `--draft`, если сначала черновик).
   Перед публикацией проверить, что Actions на `master` зелёные.
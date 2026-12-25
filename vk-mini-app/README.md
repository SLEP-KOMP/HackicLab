# HackicLab — VK Mini App

Мини-приложение для сообщества HackicLab: предварительная проверка совместимости ПК с Hackintosh по базе знаний Windows-сборщика.

## Что проверяется

- процессор и потолок macOS по поколению;
- видеокарта и аппаратное ускорение: Intel iGPU, AMD Polaris/Vega/Navi, APU и NVIDIA;
- рекомендуемый SMBIOS и его диапазон поддержки;
- базовый набор kext: графика, сеть, звук, NVMe, AMD и ноутбуки;
- ACPI/SSDT: PLUG, EC, USBX, PNLF, AWPR, GPI0;
- Wi-Fi, Ethernet, аудиокодек, Thunderbolt и тачпад;
- блокеры, предупреждения и следующие шаги.

Данные синхронизированы с `hackiclab/knowledge/manual_hw.py`, `oc_platforms.py`, `kexts.py`, `smbios_support.py` и `ssdt_logics.py`.

## Проверенная база

- 49 профилей CPU и 16 семейств GPU.
- 871 конфигурация железа из `knowledge/configs.py` (версия 1.7.0.0).
- 4079 проверенных сборок EFI: авто и ручная сборка, миксы железа, все поддерживаемые версии macOS от High Sierra до Tahoe, звук, графическое меню OpenCanopy, USB-карта и привязанный recovery.
- Каждая EFI проверена `ocvalidate`, аудитом целостности и анализом профиля — без ошибок.
- Учтены изменения 1.7.0.0: встроенные ручные кексты, диагностика, новые темы OpenCanopy, экспериментальные APU RDNA2 (Radeonized) и RDNA3 (NullArc), Intel iGPU 11+ через WhateverXe.
- Ссылки ведут на релизы `https://github.com/slep-komp-labs/HackicLab/releases`; актуальная опубликованная версия — 1.7.0.0.

## Файлы

- `index.html` — интерфейс и информационные блоки.
- `styles.css` — тёмная тема, адаптив от 360 px.
- `app.js` — справочники CPU/GPU/macOS/сетей и логика отчёта.
- `assets/logo.png` — логотип.
- `vk-assets/` — иконки, сниппет и скриншоты для карточки VK.

## Локальный запуск

Из папки `vk-mini-app`:

```powershell
python -m http.server 8765
```

Открыть `http://127.0.0.1:8765/`.

## Публикация

GitHub Pages собирается workflow `.github/workflows/pages.yml` из папки `vk-mini-app` при пуше в `master`.

Ожидаемый адрес: `https://slep-komp.github.io/HackicLab/`.

После первого деплоя включить GitHub Pages в настройках репозитория: **Settings → Pages → Source: GitHub Actions**.

## Подключение к VK

1. Указать URL GitHub Pages в «Размещение» приложения `54934688` для desktop, mobile и mobile web.
2. Включить «Состояние для пользователей».
3. Отправить приложение на модерацию.

VK Bridge подключается с CDN. Вне ВКонтакте приложение работает как обычная веб-страница, кнопка «Поделиться» использует `navigator.share` или буфер обмена.

## Ограничения

- Оценка предварительная и не заменяет сборку/проверку HackicLab.
- Нет загрузки `config.plist`/EFI: для этого нужен бэкенд и политика удаления файлов.
- Нет сохранения профилей и авторизации.
- Список поддерживаемого железа будет расширяться по обратной связи.

# HackicLab — VK Mini App

Мини-приложение для сообщества HackicLab: предварительная проверка совместимости ПК с Hackintosh по базе знаний Windows-сборщика.

## Что проверяется

- процессор и потолок macOS по поколению;
- видеокарта и аппаратное ускорение: Intel iGPU, AMD Polaris/Vega/Navi, AMD APU Vega/RDNA2/RDNA3 (NootedRed, Radeonized, NullArc), NVIDIA;
- рекомендуемый SMBIOS и его диапазон поддержки;
- базовый набор kext: графика, сеть, звук, NVMe, AMD и ноутбуки;
- ACPI/SSDT: PLUG/PLUG-ALT/CPUR, EC, USBX, PNLF, AWAC, PMC, GPRW, HPET, XOSI, GPI0, USB-Reset;
- Wi-Fi (40 моделей Intel/Broadcom/Atheros + неподдерживаемые семейства), Ethernet, аудиокодек (122 кодека с layout-id), Thunderbolt и тачпад;
- чипсет и сокет (79 чипсетов Intel/AMD) с особенностями и предупреждениями;
- накопитель: NVMe (NVMeFix), SATA/AHCI, неподдерживаемый SATA-контроллер (CtlnaAHCIPort), eMMC/MMC, RAID/SAS;
- Thunderbolt: 8 контроллеров, 5 карт расширения и 8 материнских плат со встроенным Thunderbolt;
- блокеры, предупреждения и следующие шаги.

Данные синхронизированы с базой знаний `hackiclab/knowledge`: `manual_hw.py`, `oc_platforms.py`, `kexts.py`, `smbios_support.py`, `ssdt_logics.py`, `chipsets.py`, `motherboards.py`, `thunderbolt.py`, `wifi_bt.py`, `audio_layouts.py`, `storage_support.py`.

## Проверенная база

- 49 профилей CPU, 38 вариантов графики, 40 моделей Wi-Fi и 12 вариантов Ethernet.
- 122 аудиокодека с layout-id из AppleALC, 79 чипсетов, 8 плат с Thunderbolt, 8 контроллеров и 5 карт Thunderbolt.
- 85 конфигураций железа из `knowledge/configs.py`.
- 718 проверенных сборок EFI: авто и ручная сборка, все поддерживаемые версии macOS от High Sierra до Tahoe, графическое меню OpenCanopy и привязанный recovery.
- Каждая EFI проверена `ocvalidate`, аудитом целостности и анализом профиля — без ошибок.
- Ссылки ведут на релизы `https://github.com/SLEP-KOMP/HackicLab/releases` (без привязки к конкретному номеру: будущий релиз готовится локально и в мини-приложении не упоминается).

## Файлы

- `index.html` — интерфейс и информационные блоки.
- `styles.css` — тёмная тема, адаптив от 360 px.
- `data.js` — **генерируется** из базы знаний (`python tools/build_vk_mini_data.py`), вручную не править.
- `app.js` — логика проверки и отчёта.
- `assets/logo.png` — логотип.
- `vk-assets/` — иконки, сниппет и скриншоты для карточки VK.

## Локальный запуск

Из папки `vk-mini-app`:

```powershell
python -m http.server 8765
```

Открыть `http://127.0.0.1:8765/`.

## Обновление данных

После изменения базы знаний в `hackiclab/knowledge` пересобрать `data.js` и проверить паритет из корня репозитория:

```powershell
python tools/build_vk_mini_data.py
python tools/check_vk_mini.py
```

## Публикация

GitHub Pages собирается workflow `.github/workflows/pages.yml` из папки `vk-mini-app` при пуше в `master`.

Адрес приложения: `https://slep-komp.github.io/HackicLab/`.

VK-приложение `54934688` подключено к этой странице; после деплоя Pages новая версия подхватывается по «Запустить» в сообществе. Если страница закешировалась, помогает обновление приложения или повторный запуск через `https://vk.com/app54934688`.

VK Bridge подключается с CDN. Вне ВКонтакте приложение работает как обычная веб-страница, кнопка «Поделиться» использует `navigator.share` или буфер обмена.

## Ограничения

- Оценка предварительная и не заменяет сборку/проверку HackicLab.
- Нет загрузки `config.plist`/EFI: для этого нужен бэкенд и политика удаления файлов.
- Нет сохранения профилей и авторизации.
- Список поддерживаемого железа будет расширяться по обратной связи.

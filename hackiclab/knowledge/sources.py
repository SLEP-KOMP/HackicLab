"""Каталог внешних источников и правила их релевантности железу.

Модуль не делает сетевых запросов: здесь только ссылки, которые реально
использовались при разработке правил (Dortania, AMD-OSX, репозитории
сообщества), и функция подбора подсказок под конкретный профиль.

Ссылка попадает в каталог, только если она проверена. Тексты даны на двух
языках, чтобы страница «Источники» пересобиралась вместе с остальным UI.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

GROUP_GUIDES = "guides"
GROUP_HARDWARE = "hardware"
GROUP_EFI = "efi"
GROUP_COMMUNITY = "community"

GROUPS: tuple[str, ...] = (
    GROUP_GUIDES, GROUP_HARDWARE, GROUP_EFI, GROUP_COMMUNITY,
)


@dataclass(frozen=True)
class Source:
    key: str
    url: str
    group: str
    title: str
    title_en: str
    note: str = ""
    note_en: str = ""


SOURCES: dict[str, Source] = {
    # --- официальные гайды OpenCore ---
    "oc_guide": Source(
        "oc_guide",
        "https://dortania.github.io/OpenCore-Install-Guide/",
        GROUP_GUIDES,
        "OpenCore Install Guide (Dortania)",
        "OpenCore Install Guide (Dortania)",
        "Основной гайд: структура EFI, config.plist, порядок установки",
        "The main guide: EFI layout, config.plist, install order",
    ),
    "mist": Source(
        "mist",
        "https://github.com/ninxsoft/Mist",
        GROUP_COMMUNITY,
        "Mist — загрузка образов macOS",
        "Mist — macOS installer downloader",
        "Альтернатива macrecovery: скачивает полные установщики macOS",
        "An alternative to macrecovery: downloads full macOS installers",
    ),
    "whatevergreen_docs": Source(
        "whatevergreen_docs",
        "https://github.com/acidanthera/WhateverGreen/blob/master/README.md",
        GROUP_GUIDES,
        "WhateverGreen: поддержка GPU и параметры",
        "WhateverGreen: GPU support and parameters",
        "Таблицы поддерживаемых видеокарт и boot-args",
        "Supported GPU tables and boot-args",
    ),
    "oc_config_docs": Source(
        "oc_config_docs",
        "https://github.com/acidanthera/OpenCorePkg/blob/master/Docs/Configuration.pdf",
        GROUP_GUIDES,
        "OpenCore Configuration.pdf",
        "OpenCore Configuration.pdf",
        "Официальная документация по всем ключам config.plist",
        "Official reference for every config.plist key",
    ),
    "oc_amd": Source(
        "oc_amd",
        "https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        GROUP_GUIDES,
        "Гайд для AMD Ryzen (Zen/Zen 2/Zen 3)",
        "AMD Ryzen guide (Zen/Zen 2/Zen 3)",
        "Патчи ядра AMD Vanilla, quirks и SSDT для платформы AMD",
        "AMD Vanilla kernel patches, quirks and SSDTs for AMD",
    ),
    "oc_kexts": Source(
        "oc_kexts",
        "https://dortania.github.io/OpenCore-Install-Guide/ktext.html",
        GROUP_GUIDES,
        "Кексты: что и зачем нужно",
        "Kexts: what is required and why",
        "Список обязательных и опциональных кекстов, включая сетевые",
        "Required and optional kexts, network drivers included",
    ),
    "laptop_guide": Source(
        "laptop_guide",
        "https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        GROUP_GUIDES,
        "Гайд для ноутбуков",
        "Laptop guide",
        "Тачпад, яркость, батарея, сон и патчи для мобильных платформ",
        "Touchpad, brightness, battery, sleep and mobile-platform patches",
    ),

    # --- совместимость железа ---
    "gpu_guide": Source(
        "gpu_guide",
        "https://dortania.github.io/GPU-Buyers-Guide/",
        GROUP_HARDWARE,
        "GPU Buyers Guide",
        "GPU Buyers Guide",
        "Какие видеокарты работают нативно, какие требуют патчей",
        "Which GPUs work natively and which need patches",
    ),
    "gpu_amd": Source(
        "gpu_amd",
        "https://github.com/dortania/GPU-Buyers-Guide/blob/master/modern-gpus/amd-gpu.md",
        GROUP_HARDWARE,
        "AMD GPU: таблица device-id и статусов",
        "AMD GPUs: device-id and status table",
        "Polaris, Navi и Vega: точные device-id и отметки поддержи",
        "Polaris, Navi and Vega: exact device-ids and support marks",
    ),
    "wireless_guide": Source(
        "wireless_guide",
        "https://github.com/dortania/Wireless-Buyers-Guide",
        GROUP_HARDWARE,
        "Wireless Buyers Guide",
        "Wireless Buyers Guide",
        "Wi-Fi и Bluetooth: поддерживаемые чипсеты и ограничения по версиям",
        "Wi-Fi and Bluetooth: supported chipsets and version limits",
    ),
    "anti_hackintosh_net": Source(
        "anti_hackintosh_net",
        "https://dortania.github.io/Anti-Hackintosh-Buyers-Guide/Networking.html",
        GROUP_HARDWARE,
        "Anti-Hackintosh: проблемная сеть",
        "Anti-Hackintosh: networking",
        "Железо, с которым macOS не работает или работает плохо",
        "Hardware that macOS does not support or supports poorly",
    ),
    "appleigb": Source(
        "appleigb",
        "https://github.com/ayushere/AppleIGB",
        GROUP_HARDWARE,
        "AppleIGB: Intel I210/I211/I350",
        "AppleIGB: Intel I210/I211/I350",
        "Драйвер для I211 на Monterey и новее (IntelMausi её не покрывает)",
        "Driver for I211 on Monterey and newer (IntelMausi does not cover it)",
    ),
    "itlwm_compat": Source(
        "itlwm_compat",
        "https://openintelwireless.github.io/itlwm/Compat.html",
        GROUP_HARDWARE,
        "itlwm: список поддерживаемых Wi-Fi",
        "itlwm: supported Wi-Fi list",
        "Только Intel; MediaTek и Realtek в списке отсутствуют",
        "Intel only; MediaTek and Realtek are absent from the list",
    ),
    "oclp_wifi": Source(
        "oclp_wifi",
        "https://github.com/perez987/Fenvi-wifi-back-on-Sonoma-Sequoia-Tahoe",
        GROUP_HARDWARE,
        "Broadcom в Sonoma+: root patch OCLP",
        "Broadcom on Sonoma+: OCLP root patch",
        "BCM4360/BCM43602 потеряли поддержку в Sonoma, нужен патч OCLP",
        "BCM4360/BCM43602 lost support in Sonoma, an OCLP patch is required",
    ),
    "airportbrcmfixup": Source(
        "airportbrcmfixup",
        "https://github.com/acidanthera/AirportBrcmFixup",
        GROUP_HARDWARE,
        "AirportBrcmFixup: Broadcom BCM94352/94350",
        "AirportBrcmFixup: Broadcom BCM94352/94350",
        "Патчи и инжекторы Broadcom, не входящие в нативный набор Apple",
        "Patches and injectors for non-Apple Broadcom cards",
    ),
    "gpu_intel": Source(
        "gpu_intel",
        "https://dortania.github.io/GPU-Buyers-Guide/modern-gpus/intel-gpu.html",
        GROUP_HARDWARE,
        "Intel iGPU: поколения и поддержка",
        "Intel iGPU: generations and support",
        "Работают до Comet Lake; 11-е поколение и новее (Xe/Arc) — без драйвера",
        "Work up to Comet Lake; 11th gen and newer (Xe/Arc) have no driver",
    ),
    "gpu_nvidia": Source(
        "gpu_nvidia",
        "https://dortania.github.io/GPU-Buyers-Guide/modern-gpus/nvidia-gpu.html",
        GROUP_HARDWARE,
        "NVIDIA: что не поддерживается",
        "NVIDIA: what is unsupported",
        "Turing/Ampere/Ada/Blackwell — драйверов нет; Maxwell/Pascal — до High Sierra",
        "Turing/Ampere/Ada/Blackwell have no drivers; Maxwell/Pascal up to High Sierra",
    ),
    "intel_mausi": Source(
        "intel_mausi",
        "https://github.com/acidanthera/IntelMausi",
        GROUP_HARDWARE,
        "IntelMausi: I219/I218/I217",
        "IntelMausi: I219/I218/I217",
        "Основной драйвер встроенной сети Intel",
        "The main driver for onboard Intel Ethernet",
    ),
    "appleigc": Source(
        "appleigc",
        "https://github.com/SongXiaoXi/AppleIGC",
        GROUP_HARDWARE,
        "AppleIGC: I225/I226",
        "AppleIGC: I225/I226",
        "Альтернатива нативному DEXT для I225/I226, особенно на AMD",
        "Alternative to the native DEXT for I225/I226, especially on AMD",
    ),
    "rtl812xlucy": Source(
        "rtl812xlucy",
        "https://github.com/Mieze/RTL812xLucy",
        GROUP_HARDWARE,
        "RTL812xLucy: Realtek 2.5G/5G",
        "RTL812xLucy: Realtek 2.5G/5G",
        "Актуальная замена LucyRTL8125Ethernet (RTL8125/8126)",
        "Current replacement for LucyRTL8125Ethernet (RTL8125/8126)",
    ),
    "atheros_e2200": Source(
        "atheros_e2200",
        "https://github.com/Mieze/AtherosE2200Ethernet",
        GROUP_HARDWARE,
        "AtherosE2200Ethernet: Killer/Atheros",
        "AtherosE2200Ethernet: Killer/Atheros",
        "Killer E2200/E2400/E2500 и AR816x/817x",
        "Killer E2200/E2400/E2500 and AR816x/817x",
    ),

    # --- готовые EFI и примеры ---
    "efi_mikigal": Source(
        "efi_mikigal",
        "https://github.com/mikigal/ryzen-hackintosh",
        GROUP_EFI,
        "EFI: mikigal (Ryzen)",
        "EFI: mikigal (Ryzen)",
        "Рабочий пример EFI для Ryzen: сверять порядок кекстов и quirks",
        "Working Ryzen EFI example: compare kext order and quirks",
    ),
    "oclp": Source(
        "oclp",
        "https://github.com/dortania/OpenCore-Legacy-Patcher",
        GROUP_EFI,
        "OpenCore Legacy Patcher",
        "OpenCore Legacy Patcher",
        "Запуск новых macOS на снятом с поддержки железе (Ivy Bridge, Skylake, BCM4360)",
        "Running newer macOS on dropped hardware (Ivy Bridge, Skylake, BCM4360)",
    ),
    "efi_subhead": Source(
        "efi_subhead",
        "https://github.com/subhead/opencore-ryzen-macos",
        GROUP_EFI,
        "EFI: subhead (Ryzen)",
        "EFI: subhead (Ryzen)",
        "Ещё один пример сборки под AMD, включая патчи ядра",
        "Another AMD build example, kernel patches included",
    ),
    "efi_maxritz": Source(
        "efi_maxritz",
        "https://github.com/topics/hackintosh-ryzen",
        GROUP_EFI,
        "EFI: примеры сборок под AMD Ryzen",
        "EFI: AMD Ryzen build examples",
        "Готовые EFI и конфигурации для Ryzen на GitHub",
        "Ready EFI folders and configs for Ryzen on GitHub",
    ),

    # --- сообщество ---
    "amd_osx": Source(
        "amd_osx",
        "https://forum.amd-osx.com/",
        GROUP_COMMUNITY,
        "AMD OS X — форум",
        "AMD OS X forum",
        "Патчи AMD Vanilla и разбор ошибок загрузки на Ryzen",
        "AMD Vanilla patches and Ryzen boot failures",
    ),
    "insanelymac": Source(
        "insanelymac",
        "https://www.insanelymac.com/",
        GROUP_COMMUNITY,
        "InsanelyMac",
        "InsanelyMac",
        "Обсуждения конкретных моделей карт и адаптеров",
        "Discussions of specific card and adapter models",
    ),
    "tonymacx86": Source(
        "tonymacx86",
        "https://www.tonymacx86.com/",
        GROUP_COMMUNITY,
        "tonymacx86",
        "tonymacx86",
        "Сборки под настольные платформы Intel и AMD",
        "Desktop builds for Intel and AMD platforms",
    ),
    "rx580_2048sp": Source(
        "rx580_2048sp",
        "https://www.insanelymac.com/forum/topic/356702-getting-a-chinese-rx580-2048sp-working-on-macos",
        GROUP_COMMUNITY,
        "RX 580 2048SP: почему не заводится",
        "RX 580 2048SP: why it does not work",
        "Подмена device-id на 67DF не даёт ускорения, помогает прошивка VBIOS",
        "Spoofing device-id to 67DF gives no acceleration; a VBIOS flash does",
    ),
    "sonoma_broadcom": Source(
        "sonoma_broadcom",
        "https://forum.amd-osx.com/threads/sonoma-broadcom-network-card-problem.4682",
        GROUP_COMMUNITY,
        "Sonoma и карты Broadcom",
        "Sonoma and Broadcom cards",
        "Разбор потери поддержки BCM4360 и способа вернуть её через OCLP",
        "Why BCM4360 support was dropped and how OCLP restores it",
    ),

    # --- официальные релизы и утилиты ---
    "ocpkg_releases": Source(
        "ocpkg_releases",
        "https://github.com/acidanthera/OpenCorePkg/releases",
        GROUP_EFI,
        "OpenCore: официальные релизы",
        "OpenCore: official releases",
        "Актуальные сборки OpenCore, драйверы и ocvalidate",
        "Current OpenCore builds, drivers and ocvalidate",
    ),
    "usbtoolbox": Source(
        "usbtoolbox",
        "https://github.com/USBToolBox/tool",
        GROUP_EFI,
        "USBToolBox: карта USB-портов",
        "USBToolBox: USB port map",
        "Картирование портов под лимит macOS в 15 портов на контроллер",
        "Port mapping for the macOS 15-port-per-controller limit",
    ),
    "ssdttime": Source(
        "ssdttime",
        "https://github.com/corpnewt/SSDTTime",
        GROUP_EFI,
        "SSDTTime: генерация SSDT по DSDT",
        "SSDTTime: SSDT generation from DSDT",
        "PLUG, EC, USBX, HPET и другие таблицы под конкретную плату",
        "PLUG, EC, USBX, HPET and other tables for a specific board",
    ),
    "proper_tree": Source(
        "proper_tree",
        "https://github.com/corpnewt/ProperTree",
        GROUP_EFI,
        "ProperTree: редактор plist",
        "ProperTree: plist editor",
        "Кроссплатформенный редактор config.plist с проверкой структуры",
        "Cross-platform config.plist editor with structure checks",
    ),
    "gensmbios": Source(
        "gensmbios",
        "https://github.com/corpnewt/GenSMBIOS",
        GROUP_EFI,
        "GenSMBIOS: генерация SMBIOS",
        "GenSMBIOS: SMBIOS generation",
        "Serial, MLB, UUID и ROM для выбранной модели Mac",
        "Serial, MLB, UUID and ROM for the chosen Mac model",
    ),

    # --- официальные справки по кекстам ---
    "applealc_codecs": Source(
        "applealc_codecs",
        "https://github.com/acidanthera/AppleALC/wiki/Supported-codecs",
        GROUP_HARDWARE,
        "AppleALC: поддерживаемые кодеки и layout-id",
        "AppleALC: supported codecs and layout-id",
        "Официальная таблица layout-id; брать значения только отсюда",
        "Official layout-id table; use values only from here",
    ),
    "whatevergreen_faq": Source(
        "whatevergreen_faq",
        "https://github.com/acidanthera/WhateverGreen/blob/master/Manual/FAQ.Chart.md",
        GROUP_HARDWARE,
        "WhateverGreen: FAQ по GPU",
        "WhateverGreen: GPU FAQ",
        "Артефакты, чёрный экран, HDMI-звук и порядок фреймбуферов",
        "Artifacts, black screen, HDMI audio and framebuffer order",
    ),
    "itlwm_repo": Source(
        "itlwm_repo",
        "https://github.com/OpenIntelWireless/itlwm",
        GROUP_HARDWARE,
        "itlwm: драйвер Intel Wi-Fi",
        "itlwm: Intel Wi-Fi driver",
        "Свежие релизы itlwm и HeliPort; AirportItlwm ограничен Sonoma",
        "Latest itlwm and HeliPort releases; AirportItlwm is capped at Sonoma",
    ),

    # --- диагностика ---
    "troubleshooting": Source(
        "troubleshooting",
        "https://dortania.github.io/OpenCore-Install-Guide/troubleshooting/troubleshooting.html",
        GROUP_GUIDES,
        "Dortania: устранение проблем",
        "Dortania: troubleshooting",
        "Разбор зависаний, паник ядра и ошибок загрузки OpenCore",
        "Diagnosing hangs, kernel panics and OpenCore boot failures",
    ),
    # --- добавлено в 1.2.1.0: базы моделей и пост-установка ---
    "appledb": Source(
        "appledb",
        "https://appledb.dev/",
        GROUP_HARDWARE,
        "AppleDB: база моделей и device-id",
        "AppleDB: models and device-ids",
        "Источник данных о SMBIOS и железе, на который ссылается Dortania",
        "The model and hardware database Dortania links to",
    ),
    "everymac": Source(
        "everymac",
        "https://everymac.com/",
        GROUP_HARDWARE,
        "EveryMac: характеристики Mac",
        "EveryMac: Mac specifications",
        "Сверка модели SMBIOS с реальными процессорами и видеокартами Apple",
        "Check an SMBIOS model against Apple's real CPUs and GPUs",
    ),
    "apple_sequoia_models": Source(
        "apple_sequoia_models",
        "https://support.apple.com/en-us/120282",
        GROUP_HARDWARE,
        "Apple: модели для macOS Sequoia",
        "Apple: models supported by macOS Sequoia",
        "Официальный список: iMac Pro (2017) ещё поддерживается, в Tahoe его уже нет",
        "Official list: iMac Pro (2017) is still supported, Tahoe drops it",
    ),
    "gigabyte_a520m_k_v2": Source(
        "gigabyte_a520m_k_v2",
        "https://www.gigabyte.com/Motherboard/A520M-K-V2-rev-10/sp",
        GROUP_HARDWARE,
        "GIGABYTE A520M K V2 — спецификации",
        "GIGABYTE A520M K V2 specifications",
        "AM4/A520, Realtek GbE и Realtek Audio, PCIe 3.0 x4 M.2, 2 DIMM",
        "AM4/A520, Realtek GbE and Realtek Audio, PCIe 3.0 x4 M.2, 2 DIMM",
    ),
    "apple_tahoe_models": Source(
        "apple_tahoe_models",
        "https://support.apple.com/en-us/122867",
        GROUP_HARDWARE,
        "Apple: модели для macOS Tahoe 26",
        "Apple: models supported by macOS Tahoe 26",
        "Официальный список моделей Tahoe; из Intel-десктопов остаётся iMac 2020",
        "Official Tahoe model list; the iMac 2020 is the last Intel desktop",
    ),
    "alder_lake_guide": Source(
        "alder_lake_guide",
        "https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake",
        GROUP_GUIDES,
        "Alder Lake / Raptor Lake в OpenCore",
        "Alder Lake / Raptor Lake with OpenCore",
        "ProvideCurrentCpuInfo, CpuTopologyRebuild и dGPU для 12–14 поколений",
        "ProvideCurrentCpuInfo, CpuTopologyRebuild and a dGPU for 12th–14th gen",
    ),
    "dortania_postinstall": Source(
        "dortania_postinstall",
        "https://dortania.github.io/OpenCore-Post-Install/",
        GROUP_GUIDES,
        "Dortania: после установки",
        "Dortania: post-install",
        "Питание, DRM, USB-питание и iMessage после первой загрузки",
        "Power management, DRM, USB power and iMessage after the first boot",
    ),
    "acpi_guide": Source(
        "acpi_guide",
        "https://dortania.github.io/Getting-Started-With-ACPI/",
        GROUP_GUIDES,
        "Dortania: начало работы с ACPI",
        "Dortania: getting started with ACPI",
        "Как устроены SSDT и хотпатчи, почему нужен SSDT-PLUG",
        "How SSDTs and hotpatches work, and why SSDT-PLUG is needed",
    ),
    "oclp_releases": Source(
        "oclp_releases",
        "https://github.com/dortania/OpenCore-Legacy-Patcher/releases",
        GROUP_EFI,
        "OCLP: релизы",
        "OCLP: releases",
        "Версии утилиты root-патча, которая возвращает Broadcom в Sonoma+",
        "Versions of the root-patch tool that restores Broadcom on Sonoma+",
    ),
    "mountefi": Source(
        "mountefi",
        "https://github.com/corpnewt/MountEFI",
        GROUP_EFI,
        "MountEFI: монтирование EFI-раздела",
        "MountEFI: mounting the EFI partition",
        "Быстро смонтировать ESP и заменить EFI без сторонних утилит",
        "Mount the ESP and replace the EFI without extra tools",
    ),
    "thunderbolt_ssdt": Source(
        "thunderbolt_ssdt",
        "https://github.com/utopia-team/Thunderbolt",
        GROUP_HARDWARE,
        "Utopia Team — SSDT и NVM для Thunderbolt",
        "Utopia Team — Thunderbolt SSDTs and NVM",
        "Готовые SSDT, прошивки NVM и требования для плат и карт Thunderbolt",
        "Ready-made SSDTs, NVM firmware and requirements for Thunderbolt boards and cards",
    ),
    "thunderbolt_compat": Source(
        "thunderbolt_compat",
        "https://elitemacx86.com/threads/thunderbolt-compatibility-list-for-macos.867",
        GROUP_HARDWARE,
        "EliteMacx86 — совместимость Thunderbolt с macOS",
        "EliteMacx86 — Thunderbolt compatibility with macOS",
        "Список контроллеров Thunderbolt и их статус в macOS",
        "Thunderbolt controller list and their macOS status",
    ),

    # --- каталоги готовых конфигураций и EFI (проверено по источникам) ---
    "ocboot": Source(
        "ocboot",
        "https://ocboot.com/",
        GROUP_EFI,
        "OCBoot — каталог проверенных OpenCore EFI",
        "OCBoot — catalog of tested OpenCore EFIs",
        "753 EFI для конкретных моделей ПК и ноутбуков (Intel/AMD), OpenCore 1.0.8; "
        "карточка содержит железо, кодеки, сеть, Wi‑Fi и заявленные функции. "
        "Часть версий macOS не проверялась на устройстве — смотрите примечания",
        "753 EFIs for exact desktop and laptop models (Intel/AMD), OpenCore 1.0.8; "
        "each card lists hardware, codecs, network, Wi-Fi and claimed features. "
        "Some macOS versions were not tested on the unit — read the notes",
    ),
    "ocboot_github": Source(
        "ocboot_github",
        "https://github.com/ocboot",
        GROUP_EFI,
        "OCBoot на GitHub — релизы EFI",
        "OCBoot on GitHub — EFI releases",
        "Организация OCBoot: архивы EFI по семействам устройств (NUC, Mini PC, "
        "HP EliteBook и другие) и их обновления",
        "The OCBoot organisation: EFI archives by device family (NUC, Mini PC, "
        "HP EliteBook and more) and their updates",
    ),
    "github_charlesccc": Source(
        "github_charlesccc",
        "https://github.com/CharlesCCC/OC-Hackintosh-Builds",
        GROUP_EFI,
        "CharlesCCC — сводка сборок OpenCore",
        "CharlesCCC — OpenCore build collection",
        "Каталоги плат X299, Z490, Z390/Z370/B360 и др. по поколениям, включая "
        "Supermicro X11SPL-F (C621); большинство строк — ссылки на чужие сборки",
        "Chipset-based lists for X299, Z490, Z390/Z370/B360 and more, including "
        "Supermicro X11SPL-F (C621); most rows link to third-party builds",
    ),
    "github_alienware_collection": Source(
        "github_alienware_collection",
        "https://github.com/Alienware-Hackintosh/Hackintosh-collection",
        GROUP_EFI,
        "Alienware-Hackintosh: большая коллекция EFI (daliansky)",
        "Alienware-Hackintosh: large EFI collection (daliansky)",
        "Сводный список моделей ноутбуков и ПК (в том числе Alienware, LG gram, "
        "Mechrevo, CLEVO, Huawei, Xiaomi) со ссылками на EFI и гайды; есть Clover",
        "A large mixed list of laptops and desktops (Alienware, LG gram, "
        "Mechrevo, CLEVO, Huawei, Xiaomi) linking EFIs and guides; some use Clover",
    ),
    "github_quynkk5": Source(
        "github_quynkk5",
        "https://github.com/quynkk5/Hackintosh-List",
        GROUP_EFI,
        "quynkk5 — список ноутбуков с EFI",
        "quynkk5 — laptop EFI list",
        "Ноутбуки Dell Latitude/Inspiron/Vostro, Acer Aspire, Sony VAIO и "
        "HP EliteBook; поколения процессоров и загрузчик (Clover/OpenCore)",
        "Dell Latitude/Inspiron/Vostro, Acer Aspire, Sony VAIO and HP EliteBook "
        "laptops; CPU generations and bootloader (Clover/OpenCore)",
    ),
    "github_chriswayg": Source(
        "github_chriswayg",
        "https://github.com/chriswayg/hackintosh-opencore",
        GROUP_EFI,
        "chriswayg — сборки OpenCore и гайд по Alder Lake",
        "chriswayg — OpenCore builds and the Alder Lake guide",
        "Реальные сборки (GA-Z87X-OC Force, Gigabyte B360M/B460M Aorus Pro, "
        "ASUS H81M-D) и визуальный гайд, включая Alder Lake",
        "Real builds (GA-Z87X-OC Force, Gigabyte B360M/B460M Aorus Pro, "
        "ASUS H81M-D) and a visual guide that covers Alder Lake",
    ),
    "github_sebasrock156": Source(
        "github_sebasrock156",
        "https://github.com/sebasrock156/My-Custom-OC-EFIs",
        GROUP_EFI,
        "sebasrock156 — EFI для Intel и AMD",
        "sebasrock156 — EFI builds for Intel and AMD",
        "ASUS H81M-K, Huananzhi X99E-K4, ASRock B365M Pro4, X99 Extreme4, "
        "ASUS B450M-A, MSI A68HM-P33 и ноутбуки Acer/Asus/Huawei; таблица macOS",
        "ASUS H81M-K, Huananzhi X99E-K4, ASRock B365M Pro4, X99 Extreme4, "
        "ASUS B450M-A, MSI A68HM-P33 and Acer/Asus/Huawei laptops; macOS table",
    ),
    "github_rockjesus": Source(
        "github_rockjesus",
        "https://github.com/RockJesus/Alienware-Hackintosh-Apple-MacOS",
        GROUP_EFI,
        "RockJesus — коллекция Alienware Hackintosh",
        "RockJesus — Alienware Hackintosh collection",
        "Alienware 17 R4, 15 R4, m15/m17 и другие модели; Clover и OpenCore, "
        "заметки по Killer Ethernet, Wi‑Fi и dGPU",
        "Alienware 17 R4, 15 R4, m15/m17 and more; Clover and OpenCore, notes "
        "on Killer Ethernet, Wi-Fi and dGPUs",
    ),
    "github_dell7567": Source(
        "github_dell7567",
        "https://github.com/leandroprz/Dell-7567-Laptop-Hackintosh-OpenCore",
        GROUP_EFI,
        "Dell Inspiron 7567 — OpenCore EFI и гайд",
        "Dell Inspiron 7567 — OpenCore EFI and guide",
        "i7-7700HQ, HM175, HD 630, GTX 1050 Ti отключена; OpenCore 1.0.8, "
        "BIOS 1.15.0, проверено до macOS Tahoe 26.7.4",
        "i7-7700HQ, HM175, HD 630, GTX 1050 Ti disabled; OpenCore 1.0.8, "
        "BIOS 1.15.0, tested up to macOS Tahoe 26.7.4",
    ),
    "hp_elitebook_efi": Source(
        "hp_elitebook_efi",
        "https://github.com/ocboot/HP-EliteBook-Intel-Hackintosh-EFI",
        GROUP_EFI,
        "HP EliteBook Intel — OpenCore EFI",
        "HP EliteBook Intel — OpenCore EFI",
        "EliteBook 820/830/840/850 G1–G7, 8470p, Elite x2 1012 G2, x2 G4 Tablet "
        "и x360 1030 G2/G3/G7 — архивы EFI и ссылки на карточки OCBoot",
        "EliteBook 820/830/840/850 G1–G7, 8470p, Elite x2 1012 G2, x2 G4 Tablet "
        "and x360 1030 G2/G3/G7 — EFI archives and OCBoot card links",
    ),
    "anti_hackintosh_guide": Source(
        "anti_hackintosh_guide",
        "https://dortania.github.io/Anti-Hackintosh-Buyers-Guide/",
        GROUP_HARDWARE,
        "Anti-Hackintosh Buyers Guide (Dortania)",
        "Anti-Hackintosh Buyers Guide (Dortania)",
        "Что не стоит покупать для Hackintosh: CPU, GPU, платы, накопители, "
        "RAM, Ethernet и Wi‑Fi",
        "What not to buy for a Hackintosh: CPUs, GPUs, boards, storage, RAM, "
        "Ethernet and Wi‑Fi",
    ),
    "anti_hackintosh_motherboard": Source(
        "anti_hackintosh_motherboard",
        "https://dortania.github.io/Anti-Hackintosh-Buyers-Guide/Motherboard.html",
        GROUP_HARDWARE,
        "Anti-Hackintosh: материнские платы",
        "Anti-Hackintosh: motherboards",
        "Аудиоконтроллеры, Ethernet, USB, NVRAM, RTC/AWAC и ACPI — ограничения "
        "конкретных плат и чипсетов",
        "Audio controllers, Ethernet, USB, NVRAM, RTC/AWAC and ACPI caveats of "
        "specific boards and chipsets",
    ),
    "github_topics_hackintosh": Source(
        "github_topics_hackintosh",
        "https://github.com/topics/hackintosh",
        GROUP_COMMUNITY,
        "GitHub Topics: hackintosh",
        "GitHub Topics: hackintosh",
        "Поиск репозиториев по теме Hackintosh, включая новые сборки",
        "Search Hackintosh repositories, including new builds",
    ),
    "github_topics_opencore": Source(
        "github_topics_opencore",
        "https://github.com/topics/opencore-efi",
        GROUP_COMMUNITY,
        "GitHub Topics: opencore-efi",
        "GitHub Topics: opencore-efi",
        "Репозитории с готовыми EFI для OpenCore",
        "Repositories with ready-made OpenCore EFIs",
    ),
    "github_topics_laptop": Source(
        "github_topics_laptop",
        "https://github.com/topics/hackintosh-laptop",
        GROUP_COMMUNITY,
        "GitHub Topics: hackintosh-laptop",
        "GitHub Topics: hackintosh-laptop",
        "Ноутбуки с OpenCore/Clover EFI",
        "Laptops with OpenCore/Clover EFIs",
    ),
    "github_topics_desktop": Source(
        "github_topics_desktop",
        "https://github.com/topics/hackintosh-desktop",
        GROUP_COMMUNITY,
        "GitHub Topics: hackintosh-desktop",
        "GitHub Topics: hackintosh-desktop",
        "Настольные сборки и платы",
        "Desktop builds and motherboards",
    ),
    "github_topics_amd": Source(
        "github_topics_amd",
        "https://github.com/topics/hackintosh-amd",
        GROUP_COMMUNITY,
        "GitHub Topics: hackintosh-amd",
        "GitHub Topics: hackintosh-amd",
        "Конфигурации на AMD Ryzen/Threadripper",
        "AMD Ryzen/Threadripper configurations",
    ),
    "github_topics_nuc": Source(
        "github_topics_nuc",
        "https://github.com/topics/hackintosh-nuc",
        GROUP_COMMUNITY,
        "GitHub Topics: hackintosh-nuc",
        "GitHub Topics: hackintosh-nuc",
        "Intel NUC и компактные мини-ПК",
        "Intel NUC and compact mini PCs",
    ),

    # --- кексты и утилиты для сборки EFI ---
    "kext_lilu": Source(
        "kext_lilu", "https://github.com/acidanthera/Lilu", GROUP_EFI,
        "Lilu — базовый кекст-патчер",
        "Lilu — base patching kext",
        "Обязательная основа для WhateverGreen, AppleALC и других кекстов",
        "Required foundation for WhateverGreen, AppleALC and other kexts",
    ),
    "kext_virtualsmc": Source(
        "kext_virtualsmc", "https://github.com/acidanthera/VirtualSMC", GROUP_EFI,
        "VirtualSMC — эмуляция SMC",
        "VirtualSMC — SMC emulation",
        "Обязательный SMC-кекст и плагины SMCProcessor/SMCSuperIO",
        "Required SMC kext with SMCProcessor/SMCSuperIO plugins",
    ),
    "kext_whatevergreen": Source(
        "kext_whatevergreen", "https://github.com/acidanthera/WhateverGreen", GROUP_EFI,
        "WhateverGreen — графика и framebuffer",
        "WhateverGreen — graphics and framebuffer",
        "Патчи GPU, ig-platform-id и boot-args для видеокарт",
        "GPU patches, ig-platform-id and boot-args for graphics",
    ),
    "kext_applealc": Source(
        "kext_applealc", "https://github.com/acidanthera/AppleALC", GROUP_EFI,
        "AppleALC — звук",
        "AppleALC — audio",
        "Релизы AppleALC и официальная таблица layout-id",
        "AppleALC releases and the official layout-id table",
    ),
    "kext_restrictevents": Source(
        "kext_restrictevents", "https://github.com/acidanthera/RestrictEvents", GROUP_EFI,
        "RestrictEvents — скрытие CPU/PCI и обновления",
        "RestrictEvents — CPU/PCI hiding and updates",
        "Подавляет лишние предупреждения и включает обновления на неподдерживаемом железе",
        "Suppresses spurious warnings and enables updates on unsupported hardware",
    ),
    "kext_nvmefix": Source(
        "kext_nvmefix", "https://github.com/acidanthera/NVMeFix", GROUP_EFI,
        "NVMeFix — питание и энергосбережение NVMe",
        "NVMeFix — NVMe power management",
        "Активный APST и совместимость нестандартных NVMe-накопителей",
        "Active APST and compatibility for non-standard NVMe drives",
    ),
    "kext_cpufriend": Source(
        "kext_cpufriend", "https://github.com/acidanthera/CPUFriend", GROUP_EFI,
        "CPUFriend — управление частотой CPU",
        "CPUFriend — CPU frequency management",
        "Профили энергопотребления для ноутбуков и десктопов",
        "Power profiles for laptops and desktops",
    ),
    "kext_featureunlock": Source(
        "kext_featureunlock", "https://github.com/acidanthera/FeatureUnlock", GROUP_EFI,
        "FeatureUnlock — функции macOS на старых Mac",
        "FeatureUnlock — macOS features on older Macs",
        "Sidecar, AirPlay и другие функции для неподдерживаемых моделей SMBIOS",
        "Sidecar, AirPlay and other features for unsupported SMBIOS models",
    ),
    "kext_cryptexfixup": Source(
        "kext_cryptexfixup", "https://github.com/acidanthera/CryptexFixup", GROUP_EFI,
        "CryptexFixup — установка на старых поколениях CPU",
        "CryptexFixup — installation on older CPU generations",
        "Нужен для установки macOS при отсутствии AVX2",
        "Required for macOS installation on CPUs without AVX2",
    ),
    "kext_usbtoolbox": Source(
        "kext_usbtoolbox", "https://github.com/USBToolBox/kext", GROUP_EFI,
        "USBToolBox — карта USB-портов",
        "USBToolBox — USB port map",
        "Кекст-приёмник UTBMap и инструмент разметки портов",
        "Kext that loads UTBMap and the port-mapping tool",
    ),
    "kext_voodoops2": Source(
        "kext_voodoops2", "https://github.com/acidanthera/VoodooPS2", GROUP_EFI,
        "VoodooPS2Controller — клавиатура и тачпад PS/2",
        "VoodooPS2Controller — PS/2 keyboard and touchpad",
        "Клавиатура, мышь и PS/2-тачпады ноутбуков",
        "Keyboard, mouse and laptop PS/2 touchpads",
    ),
    "kext_voodooi2c": Source(
        "kext_voodooi2c", "https://github.com/VoodooI2C/VoodooI2C", GROUP_EFI,
        "VoodooI2C — тачпады I2C",
        "VoodooI2C — I2C touchpads",
        "Тачпады и тачскрины через I2C на современных ноутбуках",
        "I2C touchpads and touchscreens on modern laptops",
    ),
    "kext_ecenabler": Source(
        "kext_ecenabler", "https://github.com/1Revenger1/ECEnabler", GROUP_EFI,
        "ECEnabler — батарея и датчики EC",
        "ECEnabler — battery and EC sensors",
        "Чтение батареи на ноутбуках с 8/16-битными полями EC",
        "Battery reading on laptops with 8/16-bit EC fields",
    ),
    "kext_rtl8111": Source(
        "kext_rtl8111", "https://github.com/Mieze/RTL8111_driver_for_OS_X", GROUP_EFI,
        "RealtekRTL8111 — драйвер Ethernet",
        "RealtekRTL8111 — Ethernet driver",
        "Realtek RTL8111/8168 и совместимые сетевые карты",
        "Realtek RTL8111/8168 and compatible Ethernet adapters",
    ),
    "kext_brcmpatchram": Source(
        "kext_brcmpatchram", "https://github.com/acidanthera/BrcmPatchRAM", GROUP_EFI,
        "BrcmPatchRAM и BlueToolFixup — Bluetooth Broadcom",
        "BrcmPatchRAM and BlueToolFixup — Broadcom Bluetooth",
        "Патчи Bluetooth для Broadcom и плагин BlueToolFixup для Monterey+",
        "Bluetooth patches for Broadcom and BlueToolFixup for Monterey+",
    ),
    "kext_amd_vanilla": Source(
        "kext_amd_vanilla", "https://github.com/AMD-OSX/AMD_Vanilla", GROUP_EFI,
        "AMD_Vanilla — патчи ядра AMD",
        "AMD_Vanilla — AMD kernel patches",
        "Патчи для Ryzen и Threadripper под новую macOS",
        "Patches for Ryzen and Threadripper on newer macOS",
    ),
    "tool_ocat": Source(
        "tool_ocat", "https://github.com/ic005k/OCAuxiliaryTools", GROUP_EFI,
        "OCAuxiliaryTools (OCAT) — редактор config.plist",
        "OCAuxiliaryTools (OCAT) — config.plist editor",
        "Графический редактор и валидатор конфигурации OpenCore",
        "GUI editor and validator for OpenCore configuration",
    ),
    "opencore_pkg": Source(
        "opencore_pkg", "https://github.com/acidanthera/OpenCorePkg", GROUP_EFI,
        "OpenCorePkg — исходники и релизы OpenCore",
        "OpenCorePkg — OpenCore sources and releases",
        "Единый репозиторий загрузчика, драйверов и документации",
        "Single repository for the bootloader, drivers and documentation",
    ),
    "kext_nootrx": Source(
        "kext_nootrx", "https://github.com/ChefKissInc/NootRX", GROUP_EFI,
        "NootRX — AMD Navi/RDNA (ручная загрузка)",
        "NootRX — AMD Navi/RDNA (manual download)",
        "Кекст для RDNA без автоматического релиза: положить в «Загрузки»",
        "RDNA kext without automatic releases: place it in Downloads",
    ),
    "kext_nootedred": Source(
        "kext_nootedred", "https://github.com/ChefKissInc/NootedRed", GROUP_EFI,
        "NootedRed — встроенная графика AMD APU",
        "NootedRed — AMD APU integrated graphics",
        "Ускоритель для Vega APU (Ryzen 2000–5000 мобильные)",
        "Accelerator for Vega APUs (Ryzen 2000–5000 mobile)",
    ),

    # --- конкретные ноутбуки ---
    "psref_ideapad_gaming3_15arh05": Source(
        "psref_ideapad_gaming3_15arh05",
        "https://psref.lenovo.com/syspool/Sys/PDF/IdeaPad/"
        "IdeaPad_Gaming_3_15ARH05/IdeaPad_Gaming_3_15ARH05_Spec.html",
        GROUP_HARDWARE,
        "Lenovo PSREF: IdeaPad Gaming 3 15ARH05",
        "Lenovo PSREF: IdeaPad Gaming 3 15ARH05",
        "Официальная спецификация: Ryzen 5 4600H / 7 4800H, GTX 1650 / 1650 Ti, "
        "ALC и 802.11ac 2x2 + BT 5.0",
        "Official spec sheet: Ryzen 5 4600H / 7 4800H, GTX 1650 / 1650 Ti, "
        "audio and 802.11ac 2x2 + BT 5.0",
    ),
    "efi_ideapad_gaming3_15arh05": Source(
        "efi_ideapad_gaming3_15arh05",
        "https://github.com/aman71711/Lenovo-IdeaPad-Gaming-3-15ARH05-Hackintosh-EFI-",
        GROUP_EFI,
        "EFI: Lenovo IdeaPad Gaming 3 15ARH05 (Ryzen)",
        "EFI: Lenovo IdeaPad Gaming 3 15ARH05 (Ryzen)",
        "Рабочая сборка сообщества под Sequoia: NootedRed, AppleALC (ALC257), "
        "VoodooI2C, dGPU NVIDIA отключена; Wi-Fi/BT не работают",
        "Community Sequoia build: NootedRed, AppleALC (ALC257), VoodooI2C, "
        "NVIDIA dGPU disabled; Wi-Fi/BT unsupported",
    ),

    # --- компоненты сборки EFI -------------------------------------------------
    "ocbinarydata": Source(
        "ocbinarydata",
        "https://github.com/acidanthera/OcBinaryData",
        GROUP_EFI,
        "OcBinaryData — иконки и шрифты OpenCanopy",
        "OcBinaryData — OpenCanopy icons and fonts",
        "Официальные Resources (Font, Image, Label, Audio) для графического меню OpenCore",
        "Official Resources (Font, Image, Label, Audio) for the OpenCore graphical picker",
    ),
    "macrecovery": Source(
        "macrecovery",
        "https://github.com/acidanthera/OpenCorePkg/tree/master/Utilities/macrecovery",
        GROUP_EFI,
        "macrecovery — загрузка macOS Recovery",
        "macrecovery — macOS Recovery downloader",
        "Скрипт OpenCorePkg для скачивания BaseSystem.dmg и recovery-файлов Apple",
        "OpenCorePkg script that downloads BaseSystem.dmg and Apple recovery files",
    ),
    "iasl_legacy": Source(
        "iasl_legacy",
        "https://github.com/corpnewt/iasl-legacy",
        GROUP_EFI,
        "iasl-legacy — компилятор ACPI для Windows",
        "iasl-legacy — ACPI compiler for Windows",
        "Компилятор ACPI для сборки SSDT/DSDT при создании EFI",
        "ACPI compiler used to build SSDT/DSDT tables for EFI",
    ),
    "apple_sucatalog": Source(
        "apple_sucatalog",
        "https://swscan.apple.com/content/catalogs/others/"
        "index-27-26-15-14-13-12-10.16-10.15-10.14-10.13-10.12-10.11-"
        "10.10-10.9-mountainlion-lion-snowleopard-leopard.merged-1.sucatalog",
        GROUP_EFI,
        "Apple Software Update — каталог установщиков macOS",
        "Apple Software Update — macOS installer catalog",
        "Официальный sucatalog Apple для загрузки полных установщиков macOS",
        "Official Apple sucatalog used to fetch full macOS installers",
    ),
}


def all_sources() -> tuple[Source, ...]:
    """Все источники в порядке групп."""
    order = {g: i for i, g in enumerate(GROUPS)}
    return tuple(sorted(SOURCES.values(), key=lambda s: (order.get(s.group, 99), s.title)))


def sources_by_group(group: str, lang: str = "ru") -> list[Source]:
    items = [s for s in all_sources() if s.group == group]
    items.sort(key=lambda s: s.title_en if lang == "en" else s.title)
    return items


def title_of(src: Source, lang: str = "ru") -> str:
    return src.title_en if lang == "en" else src.title


def note_of(src: Source, lang: str = "ru") -> str:
    return src.note_en if lang == "en" else src.note


def _wifi_chipset(profile) -> str:
    net = getattr(profile, "net", None)
    return (getattr(net, "wifi_chipset", "") or "").lower() if net else ""


def _cpu_vendor(profile) -> str:
    cpu = getattr(profile, "cpu", None)
    return (getattr(cpu, "vendor", "") or "").lower() if cpu else ""


def relevant_keys(profile: Optional[object]) -> list[str]:
    """Ключи источников под конкретное железо, без повторов, по смыслу."""
    keys: list[str] = ["oc_guide"]
    if profile is None:
        keys += ["gpu_guide", "wireless_guide", "insanelymac"]
        return keys

    vendor = _cpu_vendor(profile)
    dgpu = getattr(profile, "dgpu", None)
    device_id = (getattr(dgpu, "device_id", "") or "").lower() if dgpu else ""

    if vendor == "amd":
        keys += ["oc_amd", "amd_osx"]
    if dgpu is not None and (getattr(dgpu, "vendor", "") or "").lower() == "amd":
        keys += ["gpu_guide", "gpu_amd"]
    if device_id == "6fdf":
        keys += ["rx580_2048sp"]

    net = getattr(profile, "net", None)
    eth = (getattr(net, "eth_name", "") or "").lower() if net else ""
    if "i211" in eth or "i210" in eth:
        keys += ["oc_kexts", "appleigb"]
    elif "intel" in eth:
        keys += ["oc_kexts"]

    wifi = _wifi_chipset(profile)
    if wifi == "intel":
        keys += ["itlwm_compat"]
    elif wifi == "mediatek":
        keys += ["itlwm_compat", "wireless_guide"]
    elif wifi == "broadcom":
        keys += ["wireless_guide", "oclp_wifi", "sonoma_broadcom"]
    elif wifi in ("realtek", "atheros"):
        keys += ["wireless_guide", "anti_hackintosh_net"]

    if vendor == "amd":
        keys += ["efi_mikigal", "efi_subhead", "efi_maxritz"]

    if getattr(profile, "has_thunderbolt", False):
        keys += ["thunderbolt_ssdt", "thunderbolt_compat"]

    keys += ["insanelymac", "tonymacx86"]
    seen: set[str] = set()
    result: list[str] = []
    for k in keys:
        if k in SOURCES and k not in seen:
            seen.add(k)
            result.append(k)
    return result


def sources_for(profile: Optional[object]) -> list[Source]:
    """Источники, релевантные профилю, в порядке приоритета."""
    return [SOURCES[k] for k in relevant_keys(profile)]

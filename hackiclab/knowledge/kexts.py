"""Кекст-база и подбор кекстсов под профиль железа.

Данные о кекстах — публичные репозитории acidanthera, OpenIntelWireless,
VoodooI2C, Mieze, ChefKissInc и других проектов. Правила подбора собраны
из открытой документации Dortania и проверены на живом железе; порядок
в списке важен: Lilu и зависимости идут раньше потребителей.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..scanner.models import HardwareProfile


@dataclass
class KextComponent:
    """Отдельный .kext внутри пакета записи (v2)."""

    name: str                                  # имя .kext
    install_target: str = "efi"                # efi / library_extensions / generated / manual / none
    required: bool = True
    internal: bool = False                     # плагин родительского пакета
    bundle_id: str = ""                        # ожидаемый CFBundleIdentifier
    load_after: tuple = ()
    dependencies: tuple = ()
    # Лицензия на уровне компонента: нужна для смешанных пакетов.
    license_id: str = ""
    # redistribution_policy компонента (см. значения у KextEntry).
    redistribution_policy: str = ""


@dataclass
class KextEntry:
    name: str
    repo: str                                  # "owner/repo"
    asset_pattern: str = ""                    # подстрока имени asset в release
    note: str = ""
    bundle_name: str = ""                      # реальное имя .kext если отличается
    internal: bool = False                     # true = архив уже внутри другого (VirtualSMC и т.п.)
    home: str = "github"                       # github / dortania
    os_min: str = ""                           # минимальная macOS (для версии-специфичных)
    os_max: str = ""                           # максимальная macOS, где кекст ещё работает
    # Версии-специфичные сборки в одном релизе: (macOS, подстрока имени ассета).
    macos_assets: tuple = ()
    # Прямая ссылка на архив: для кекстов, которые публикуются не релизами
    # GitHub, а файлами в другом репозитории (payloads OCLP).
    url: str = ""
    # Официальная страница для кекстов без сборок в GitHub-релизах: оттуда
    # пользователь берёт архив, а инструмент подхватывает его из «Загрузок».
    manual_url: str = ""
    # Лицензия и право перераспространения: нужны для офлайн-набора и аудита.
    # redistribution: allowed / conditional / blocked / unverified.
    license_spdx: str = ""
    license_url: str = ""
    redistribution: str = ""
    # --- лицензионная модель: условия поставки и обязательства ---
    license_id: str = ""                       # идентификатор лицензии (SPDX или имя проекта)
    license_files: tuple = ()                  # файлы лицензий рядом с пакетом
    third_party_licenses: tuple = ()           # сторонние компоненты с отдельной лицензией
    # redistribution_policy: allowed_with_notices / source_required /
    # verbatim_only / manual_only / blocked / unknown
    redistribution_policy: str = ""
    source_archive_url: str = ""               # исходники для GPL/APSL-поставки
    source_archive_sha256: str = ""
    # --- KEXT_DB v2: описание компонента и правил выбора ---
    # source_type: github_release / direct_url / offline_bundle / manual /
    # generated / bundled_component
    source_type: str = ""
    # selection_mode: automatic / manual / conditional / internal / disabled
    selection_mode: str = ""
    dependencies: tuple = ()                   # обязательные кексты
    conflicts: tuple = ()                      # несовместимые кексты (по роли/контексту)
    load_after: tuple = ()                     # порядок загрузки (только порядок)
    hardware_match: tuple = ()                 # условия по железу, строки ("pci:1002:1681")
    darwin_min: str = ""                       # минимальный Darwin (например "23.0.0")
    darwin_max: str = ""
    # stability: stable / beta / alpha / experimental / legacy / archived
    stability: str = ""
    # install_target: efi / library_extensions / manual / generated / none
    install_target: str = ""
    components: tuple = ()                     # tuple[KextComponent, ...]
    verified_version: str = ""
    # verification_status: verified / partially_verified / unverified / blocked
    verification_status: str = ""
    source_commit: str = ""


KEXT_DB: dict[str, KextEntry] = {}


def _reg(d):
    KEXT_DB.update(d)


_reg({
    "Lilu": KextEntry("Lilu", "acidanthera/Lilu", "Lilu-", "Базовый патчер, должен загружаться первым"),
    "VirtualSMC": KextEntry("VirtualSMC", "acidanthera/VirtualSMC", "VirtualSMC-", "Эмулятор SMC"),
    "FakeSMC": KextEntry("FakeSMC", "CloverHackyColor/FakeSMC3_with_plugins", "FakeSMC", "SMC для Sandy Bridge и старше (легаси)"),
    "RestrictEvents": KextEntry("RestrictEvents", "acidanthera/RestrictEvents", "RestrictEvents-", "Патчи системных событий"),
    "FeatureUnlock": KextEntry("FeatureUnlock", "acidanthera/FeatureUnlock", "FeatureUnlock-", "Sidecar/AirPlay/Universal Control"),
    "CPUFriend": KextEntry("CPUFriend", "acidanthera/CPUFriend", "CPUFriend-", "Управление мощностью/частотами CPU"),
    "NVMeFix": KextEntry("NVMeFix", "acidanthera/NVMeFix", "NVMeFix-", "Power management NVMe + APST"),
    "DebugEnhancer": KextEntry("DebugEnhancer", "acidanthera/DebugEnhancer", "DebugEnhancer-", "Отладочное логирование"),
    "CryptexFixup": KextEntry("CryptexFixup", "acidanthera/CryptexFixup", "CryptexFixup-", "Криптекс Ventura+ на старом/AMD железе"),
    "AppleMCEReporterDisabler": KextEntry(
        "AppleMCEReporterDisabler", "dortania/OpenCore-Legacy-Patcher",
        "AppleMCEReporterDisabler", "Отключает AppleMCEReporter — обязателен на AMD",
        url="https://github.com/dortania/OpenCore-Legacy-Patcher/raw/main/payloads/"
            "Kexts/Misc/AppleMCEReporterDisabler-v1.0.0.zip",
    ),

    "SMCBatteryManager": KextEntry("SMCBatteryManager", "acidanthera/VirtualSMC", "VirtualSMC-", "Батарея", internal=True),
    "SMCProcessor": KextEntry("SMCProcessor", "acidanthera/VirtualSMC", "VirtualSMC-", "Температуры CPU", internal=True),
    "SMCSuperIO": KextEntry("SMCSuperIO", "acidanthera/VirtualSMC", "VirtualSMC-", "Вентиляторы (desktop)", internal=True),
    "SMCLightSensor": KextEntry("SMCLightSensor", "acidanthera/VirtualSMC", "VirtualSMC-", "Датчик света", internal=True),
    "SMCAMDProcessor": KextEntry("SMCAMDProcessor", "trulyspinach/SMCAMDProcessor", "SMCAMDProcessor", "Датчики AMD CPU"),

    "AppleALC": KextEntry("AppleALC", "acidanthera/AppleALC", "AppleALC-", "Аудио-кодеки через Lilu"),
    "WhateverGreen": KextEntry("WhateverGreen", "acidanthera/WhateverGreen", "WhateverGreen-", "Framebuffer GPU + HDMI/DP audio"),

    # Не internal: приезжает отдельным релизом acidanthera/VoodooPS2, а не
    # внутри чужого архива. Пока стоял internal, сборщик его пропускал, и
    # ноутбуки с PS/2-тачпадом оставались без клавиатуры и тачпада.
    "VoodooPS2Controller": KextEntry(
        "VoodooPS2Controller", "acidanthera/VoodooPS2", "VoodooPS2Controller-",
        "PS/2 клавиатура+мышь+тачпад"),

    "VoodooI2C": KextEntry("VoodooI2C", "VoodooI2C/VoodooI2C", "VoodooI2C-", "I2C тачпад/тачскрин"),
    "VoodooI2CHID": KextEntry("VoodooI2CHID", "VoodooI2C/VoodooI2C", "VoodooI2C-", "I2C-HID сателлит", internal=True),
    "VoodooI2CSynaptics": KextEntry("VoodooI2CSynaptics", "VoodooI2C/VoodooI2C", "VoodooI2C-", "Synaptics I2C", internal=True),
    "VoodooI2CELAN": KextEntry("VoodooI2CELAN", "VoodooI2C/VoodooI2C", "VoodooI2C-", "ELAN I2C", internal=True),
    "VoodooGPIO": KextEntry("VoodooGPIO", "VoodooI2C/VoodooI2C", "VoodooI2C-", "GPIO pinning", internal=True),
    "VoodooInput": KextEntry("VoodooInput", "acidanthera/VoodooInput", "VoodooInput-", "Мультитач input"),

    "IntelMausiEthernet": KextEntry("IntelMausiEthernet", "acidanthera/IntelMausi", "IntelMausi-", "Intel I219/I218/I217", bundle_name="IntelMausi"),
    "AppleIGC": KextEntry("AppleIGC", "SongXiaoXi/AppleIGC", "AppleIGC", "Intel I225-V / I226-V 2.5GbE"),
    # Сборок в GitHub-релизах нет (только исходники), а сам кекст заканчивается на
    # Big Sur: в каталоге он остаётся справочно, но в EFI его взять неоткуда.
    "AppleIntelE1000e": KextEntry("AppleIntelE1000e", "chris1111/AppleIntelE1000e",
                                  "AppleIntelE1000e",
                                  "Intel 82578/82577/82574/82567 (исходники; до Big Sur)",
                                  os_max="big sur",
                                  manual_url="https://github.com/chris1111/"
                                             "AppleIntelE1000e/releases"),
    "AppleIntelI210Ethernet": KextEntry(
        "AppleIntelI210Ethernet", "dortania/OpenCore-Legacy-Patcher",
        "AppleIntelI210-", "Intel I211/I210 (легаси, до Monterey)",
        url="https://github.com/dortania/OpenCore-Legacy-Patcher/raw/main/payloads/"
            "Kexts/Ethernet/CatalinaIntelI210Ethernet-v1.0.0.zip",
        bundle_name="CatalinaIntelI210Ethernet",
    ),
    "AppleIGB": KextEntry("AppleIGB", "ayushere/AppleIGB", "AppleIGB-",
                          "Intel I210/I211/I350 на Monterey+ (сборки форка — под Tahoe 26+)",
                          bundle_name="AppleIGB", os_min="monterey"),
    "RealtekRTL8111": KextEntry("RealtekRTL8111", "Mieze/RTL8111_driver_for_OS_X", "RealtekRTL8111-", "Realtek RTL8111/RTL8168"),
    "RealtekRTL8125": KextEntry(
        "RTL812xLucy", "Mieze/RTL812xLucy", "RTL812xLucy-",
        "Realtek RTL8125 2.5GbE / RTL8126 5GbE (актуальная замена LucyRTL8125)",
        bundle_name="RTL812xLucy"),
    "AtherosE2200Ethernet": KextEntry(
        "AtherosE2200Ethernet", "Mieze/AtherosE2200Ethernet",
        "AtherosE2200Ethernet-", "Killer/Atheros E2200/E2400/E2500, AR816x/817x"),
    "NullEthernet": KextEntry("NullEthernet", "jcreed69/NullEthernet", "NullEthernet", "Заглушка Ethernet для iMessage"),

    "itlwm": KextEntry("itlwm", "OpenIntelWireless/itlwm", "itlwm_", "Intel WiFi (нужен HeliPort)"),
    # AirportItlwm публикуется отдельной сборкой на каждую macOS. Последняя
    # официальная — Sonoma 14.4, на Sequoia/Tahoe кекста нет.
    "AirportItlwm": KextEntry(
        "AirportItlwm", "OpenIntelWireless/itlwm", "AirportItlwm_",
        "Intel WiFi как нативный Airport",
        os_min="big sur", os_max="sonoma",
        macos_assets=(
            ("high sierra", "HighSierra"), ("mojave", "Mojave"),
            ("catalina", "Catalina"), ("big sur", "BigSur"),
            ("monterey", "Monterey"), ("ventura", "Ventura"),
            ("sonoma", "Sonoma"),
        ),
    ),
    "AirportBrcmFixup": KextEntry("AirportBrcmFixup", "acidanthera/AirportBrcmFixup", "AirportBrcmFixup-", "Broadcom WiFi патчи"),
    # Пейлоады OCLP AppleIntelCPUPowerManagement, ASPP-Override,
    # NoAVXFSCompressionTypeZlib*, KDKlessWorkaround, MonteAHCIPort, Innie,
    # SimpleMSR и AppleKeyStore-Tahoe намеренно НЕ добавлены: OCLP ставит их
    # только за пределами наших потолков macOS (gen <= 3 на Ventura+, T1-ноутбуки,
    # SSD MacBookAir6,x). Разбор — docs/local-only/oclp-payloads.md.
    # С macOS 14 (Sonoma) Apple вырезала драйверы Broadcom: нативный модуль
    # работает только с этим набором — блокировкой штатного IOSkywalkFamily.
    "AMFIPass": KextEntry(
        "AMFIPass", "dortania/OpenCore-Legacy-Patcher", "AMFIPass-",
        "Замена amfi=0x80 для патчей OCLP", os_min="big sur",
        url="https://github.com/dortania/OpenCore-Legacy-Patcher/raw/main/payloads/"
            "Kexts/Acidanthera/AMFIPass-v1.4.1-RELEASE.zip",
    ),
    "IOSkywalkFamily": KextEntry(
        "IOSkywalkFamily", "dortania/OpenCore-Legacy-Patcher", "IOSkywalkFamily-",
        "Legacy Wi-Fi: каркас IOSkywalk для Broadcom", os_min="sonoma",
        url="https://github.com/dortania/OpenCore-Legacy-Patcher/raw/main/payloads/"
            "Kexts/Wifi/IOSkywalkFamily-v1.2.1.zip",
    ),
    "IO80211FamilyLegacy": KextEntry(
        "IO80211FamilyLegacy", "dortania/OpenCore-Legacy-Patcher", "IO80211FamilyLegacy",
        "Legacy Wi-Fi: AirPort для Broadcom на Sonoma+", os_min="sonoma",
        url="https://github.com/dortania/OpenCore-Legacy-Patcher/raw/main/payloads/Kexts/Wifi/"
            "IO80211FamilyLegacy-v1.0.1.zip",
    ),
    "ATH9KFixup": KextEntry("ATH9KFixup", "black-dragon74/ATH9KFixup", "release", "Atheros WiFi патчи"),

    "IntelBluetoothFirmware": KextEntry("IntelBluetoothFirmware", "OpenIntelWireless/IntelBluetoothFirmware", "IntelBluetooth", "Intel BT"),
    "IntelBTPatcher": KextEntry("IntelBTPatcher", "OpenIntelWireless/IntelBluetoothFirmware", "IntelBluetooth", "Intel BT патчи", internal=True),
    # Не internal: на Monterey+ BlueToolFixup нужен и Intel BT, а раньше он
    # ехал только внутри архива BrcmPatchRAM, который при Intel не качался.
    "BlueToolFixup": KextEntry("BlueToolFixup", "acidanthera/BrcmPatchRAM", "BrcmPatchRAM-", "BT stack fix 12+"),
    "BrcmPatchRAM3": KextEntry("BrcmPatchRAM3", "acidanthera/BrcmPatchRAM", "BrcmPatchRAM-", "Broadcom BT (12+)", internal=True),
    "BrcmFirmwareData": KextEntry("BrcmFirmwareData", "acidanthera/BrcmPatchRAM", "BrcmPatchRAM-", "Broadcom BT firmware", internal=True),

    # Сборок в GitHub-релизах нет: репозиторий заархивирован, проект переехал
    # на git.chefkiss.dev, а сайт закрыт Cloudflare и из кода не скачивается.
    # Автор против распространения архива отдельно от проекта, поэтому зеркала
    # нет: пользователь скачивает Artifacts.zip на chefkiss.dev, а сборка
    # подхватывает его из «Загрузок».
    "NootRX": KextEntry(
        "NootRX", "ChefKissInc/NootRX", "NootRX-",
        "RDNA2 Navi 22 (RX 6700/6750), а для Navi 23 (RX 6600) — на Tahoe; "
        "вместо WhateverGreen, вместе с ним не ставится",
        manual_url="https://chefkiss.dev/applehax/nootrx/",
    ),
    "NootedRed": KextEntry(
        "NootedRed", "ChefKissInc/NootedRed", "NootedRed",
        "AMD APU iGPU (Raven/Vega на Ryzen) — вместо WhateverGreen", os_min="big sur"),
    "WhateverXe": KextEntry(
        "WhateverXe", "b00t0x/WhateverXe", "WhateverXe",
        "iGPU Xe-LP (Tiger Lake, Alder/Raptor Lake, UHD 770) — вместо WhateverGreen, "
        "экспериментальный", os_min="big sur",
        manual_url="https://github.com/b00t0x/WhateverXe"),
    "Radeonized": KextEntry(
        "Radeonized", "FranciumOS-org/Radeonized", "Radeonized",
        "AMD RDNA2 iGPU (Radeon 660M/680M, Rembrandt) — только внутренняя панель, "
        "экспериментальный", os_min="sequoia",
        manual_url="https://github.com/FranciumOS-org/Radeonized",
        bundle_name="RembrandtGPU"),
    "NullArc": KextEntry(
        "NullArc", "luuumi-dev/nullarc", "nullarc",
        "AMD RDNA3 iGPU (Radeon 760M/780M, Phoenix) — экспериментальный, "
        "внешние дисплеи не работают", os_min="tahoe",
        manual_url="https://github.com/luuumi-dev/nullarc",
        bundle_name="PhxBringup"),
    "RealtekCardReader": KextEntry(
        "RealtekCardReader", "0xFireWolf/RealtekCardReader", "RealtekCardReader",
        "Кардридер Realtek RTS5227/5229/5249 и др."),
    "RadeonSensor": KextEntry("RadeonSensor", "aluveitie/RadeonSensor", "RadeonSensor-", "Температура AMD GPU"),
    "SMCRadeonGPU": KextEntry("SMCRadeonGPU", "aluveitie/RadeonSensor", "RadeonSensor-", "Темп GPU в HWMonitor", internal=True),

    "CpuTopologyRebuild": KextEntry("CpuTopologyRebuild", "b00t0x/CpuTopologyRebuild", "CpuTopologyRebuild-", "Alder/Raptor P+E topology"),
    "HibernationFixup": KextEntry("HibernationFixup", "acidanthera/HibernationFixup", "HibernationFixup-", "Стабильность sleep/wake"),
    "RTCMemoryFixup": KextEntry("RTCMemoryFixup", "acidanthera/RTCMemoryFixup", "RTCMemoryFixup-", "Фикс NVRAM reset loop"),
    "ECEnabler": KextEntry("ECEnabler", "1Revenger1/ECEnabler", "ECEnabler-", "Датчики батареи >8-bit"),
    "USBToolBox": KextEntry("USBToolBox", "USBToolBox/kext", "USBToolBox-", "USB порт-маппинг"),
    "YogaSMC": KextEntry("YogaSMC", "zhen-zen/YogaSMC", "YogaSMC", "ThinkPad/IdeaPad кнопки FN"),
    "BrightnessKeys": KextEntry("BrightnessKeys", "acidanthera/BrightnessKeys", "BrightnessKeys-", "Кнопки яркости F1/F2"),
    "NoTouchID": KextEntry("NoTouchID", "al3xtjames/NoTouchID", "NoTouchID-", "Скрыть Touch ID prompt"),

    # --- контроллеры и TSC: нужны, когда чипсет старше/новее поддержки macOS ---
    "CtlnaAHCIPort": KextEntry(
        "CtlnaAHCIPort", "HeaDragon/CtlnaAHCIPort", "CtlnaAHCIPort",
        "SATA/AHCI на чипсетах без драйвера (AMD A320–X570, Intel 100–500)"),
    "SATA-unsupported": KextEntry(
        "SATA-unsupported", "eason329/AMD-SATA-unsupported", "SATA-unsupported",
        "SATA на старых AMD-чипсетах (SB7xx/8xx)",
        manual_url="https://github.com/eason329/AMD-SATA-unsupported"),
    "XHCI-unsupported": KextEntry(
        "XHCI-unsupported", "daliansky/OS-X-USB-Inject-All", "XHCI-unsupported",
        "USB 3.0 на неподдерживаемых xHCI-контроллерах",
        url="https://github.com/daliansky/OS-X-USB-Inject-All/releases/download/v0.8.0/XHCI-unsupported.kext.zip"),
    "CpuTscSync": KextEntry(
        "CpuTscSync", "acidanthera/CpuTscSync", "CpuTscSync-",
        "TSC-синхронизация: Xeon/HEDT и многосокетные платы"),
    "AmdTscSync": KextEntry(
        "AmdTscSync", "naveenkrdy/AmdTscSync", "AmdTscSync",
        "TSC на AMD (вместо CpuTscSync)"),
    "VoodooTSCSync": KextEntry(
        "VoodooTSCSync", "denskop/VoodooTSCSync", "VoodooTSCSync",
        "TSC для старых сборок без релизов",
        manual_url="https://github.com/denskop/VoodooTSCSync"),
    "AMDRyzenCPUPowerManagement": KextEntry(
        "AMDRyzenCPUPowerManagement", "trulyspinach/SMCAMDProcessor",
        "AMDRyzenCPUPowerManagement",
        "Power management Ryzen (Zen/Zen+/Zen2): частоты и P-states"),
    "USBInjectAll": KextEntry(
        "USBInjectAll", "daliansky/OS-X-USB-Inject-All", "USBInjectAll_v",
        "Легаси-инжект USB-портов до Broadwell; на новых чипсетах не нужен и "
        "мешает USB-маппингу",
        url="https://github.com/daliansky/OS-X-USB-Inject-All/releases/download/"
            "v0.8.1/USBInjectAll_v0.8.1.zip"),
    "CPUFriendDataProvider": KextEntry(
        "CPUFriendDataProvider", "acidanthera/CPUFriend", "",
        "Данные частот для CPUFriend: не скачивается, а генерируется "
        "CPUFriendFriend под конкретный CPU",
        internal=True),

    # --- сеть и звук: альтернативные драйверы ---
    "IntelLucy": KextEntry(
        "IntelLucy", "Mieze/IntelLucy", "IntelLucy",
        "Intel 10GbE (82598/82599/X520/X540/X550)"),
    "RealtekRTL8100": KextEntry(
        "RealtekRTL8100", "Mieze/RealtekRTL8100", "RealtekRTL8100",
        "Realtek RTL810x Fast Ethernet",
        manual_url="https://github.com/Mieze/RealtekRTL8100"),
    "SimpleHDA": KextEntry(
        "SimpleHDA", "laobamac/SimpleHDA", "SimpleHDA",
        "Восстановление AppleHDA на Tahoe (26+), в т.ч. без layout (-shdavd)",
        os_min="tahoe"),
    "SimpleBCM": KextEntry(
        "SimpleBCM", "laobamac/SimpleBCM", "SimpleBCM",
        "Broadcom Wi-Fi на Sonoma+ без OCLP-набора",
        os_min="sonoma"),
    "AirPort_RTW89": KextEntry(
        "AirPort_RTW89", "FranciumOS-org/AirPort_RTW89", "AirPort_RTW89",
        "Realtek RTW88/RTW89 Wi-Fi — экспериментальный драйвер"),
    "ForbiddenItlwm": KextEntry(
        "ForbiddenItlwm", "retropineaple/ForbiddenItlwm", "ForbiddenItlwm",
        "Intel Wi-Fi без HeliPort (форк itlwm)"),
    "AirPortBrcmNIC-Tahoe": KextEntry(
        "AirPortBrcmNIC-Tahoe", "dortania/OpenCore-Legacy-Patcher", "AirPortBrcmNIC",
        "Broadcom AirPort на macOS 26 — payload OCLP",
        url="https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/main/payloads/Kexts/Wifi/AirPortBrcmNIC-Tahoe-v1.0.1.zip",
        os_min="tahoe"),
    "AirPortAtheros40-Tahoe": KextEntry(
        "AirPortAtheros40-Tahoe", "dortania/OpenCore-Legacy-Patcher", "AirPortAtheros40",
        "Atheros AirPort на macOS 26 — payload OCLP",
        url="https://raw.githubusercontent.com/dortania/OpenCore-Legacy-Patcher/main/payloads/Kexts/Wifi/AirPortAtheros40-Tahoe-v1.0.1.zip",
        os_min="tahoe"),

    # --- прочее железо ---
    "Sinetek-rtsx": KextEntry(
        "Sinetek-rtsx", "philmb3487/Sinetek-rtsx", "Sinetek-rtsx",
        "Кардридеры Realtek RTS5xxx",
        manual_url="https://github.com/philmb3487/Sinetek-rtsx"),
    "AsusSMC": KextEntry(
        "AsusSMC", "hieplpvip/AsusSMC", "AsusSMC",
        "ASUS-ноутбуки: клавиши Fn, подсветка"),
    "BigSurface": KextEntry(
        "BigSurface", "Xiashangning/BigSurface", "BigSurface",
        "Surface: тачпад и клавиатура (вместо VoodooPS2)"),
    "SMCDellSensors": KextEntry(
        "SMCDellSensors", "acidanthera/VirtualSMC", "VirtualSMC-",
        "Датчики Dell (плагин VirtualSMC)", internal=True),
    "SMCRadeonSensors": KextEntry(
        "SMCRadeonSensors", "ChefKissInc/SMCRadeonSensors", "SMCRadeonSensors",
        "Датчики AMD GPU для VirtualSMC"),

    # --- легаси-кексты из карточек старых сборок ---------------------------
    "ACPIBatteryManager": KextEntry(
        "ACPIBatteryManager", "RehabMan/OS-X-ACPI-Battery-Driver",
        "ACPIBatteryManager", "Батарея для старых ноутбуков (исходники RehabMan)",
        manual_url="https://github.com/RehabMan/OS-X-ACPI-Battery-Driver"),
    "FakePCIID": KextEntry(
        "FakePCIID", "RehabMan/OS-X-Fake-PCI-ID", "FakePCIID",
        "Подмена PCI ID для старых устройств (исходники RehabMan)",
        manual_url="https://github.com/RehabMan/OS-X-Fake-PCI-ID"),
    "FakePCIID_Intel_HDMI_Audio": KextEntry(
        "FakePCIID_Intel_HDMI_Audio", "RehabMan/OS-X-Fake-PCI-ID", "FakePCIID",
        "HDMI-аудио Intel через FakePCIID (внутри FakePCIID-дистрибутива)",
        internal=True, manual_url="https://github.com/RehabMan/OS-X-Fake-PCI-ID"),
    "BCM5722D": KextEntry(
        "BCM5722D", "chris1111/BCM5722D", "BCM5722D",
        "Broadcom BCM5722/NetXtreme Ethernet (легаси, до Big Sur)"),
    "VoodooHDA": KextEntry(
        "VoodooHDA", "CloverHackyColor/VoodooHDA", "VoodooHDA",
        "Альтернативный аудиодрайвер VoodooHDA (HDA)"),
})

# SMBIOS-модель по (generation, platform)
SMBIOS_MAP: dict[tuple, str] = {
    (1, "laptop"): "MacBookPro8,1", (2, "laptop"): "MacBookPro8,1",
    (3, "laptop"): "MacBookPro9,2", (4, "laptop"): "MacBookPro11,1",
    (5, "laptop"): "MacBookPro12,1", (6, "laptop"): "MacBookPro13,1",
    (7, "laptop"): "MacBookPro14,1", (8, "laptop"): "MacBookPro15,2",
    (9, "laptop"): "MacBookPro16,1", (10, "laptop"): "MacBookPro16,2",
    (11, "laptop"): "MacBookPro16,1", (12, "laptop"): "MacBookPro16,1",
    (13, "laptop"): "MacBookPro16,1", (14, "laptop"): "MacBookPro16,1",
    (15, "laptop"): "MacBookPro16,1",
    (6, "desktop"): "iMac17,1", (7, "desktop"): "iMac18,3",
    (8, "desktop"): "iMac19,1", (9, "desktop"): "iMac19,1",
    (10, "desktop"): "iMac20,1", (11, "desktop"): "MacPro7,1",
    (12, "desktop"): "MacPro7,1", (13, "desktop"): "MacPro7,1",
    (14, "desktop"): "MacPro7,1", (15, "desktop"): "MacPro7,1",
}


# Порядок версий macOS (от старых к новым) для сравнения совместимости SMBIOS.
_MACOS_ORDER = [
    "High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
    "Ventura", "Sonoma", "Sequoia", "Tahoe", "Golden Gate",
]

# Числовые версии macOS в том же порядке: индекс строки — это индекс версии.
_MACOS_NUMBERS = ("10.13", "10.14", "10.15", "11", "12", "13", "14", "15", "26", "27")


def _macos_idx(target: str) -> int:
    t = (target or "").lower()
    for i, name in enumerate(_MACOS_ORDER):
        if name.lower() in t:
            return i
    for i, num in enumerate(_MACOS_NUMBERS):
        if num in t:
            return i
    return len(_MACOS_ORDER) - 1  # неизвестно/авто — последняя (актуальная)


# SMBIOS-модели для AMD desktop с максимальной версией macOS, на которой
# они работают «чисто» (без хаков). MacPro7,1 поддерживается во всех версиях,
# поэтому для актуальных версий это выбор по умолчанию.
_AMD_DESKTOP_SMBIOS = [
    ("iMacPro1,1", 6),      # Sonoma — крайняя «из коробки» без патча
    ("MacPro7,1", 8),       # Sequoia/Tahoe — топовый выбор для AMD
]
# Intel desktop: привязаны к поколению, но если выбранная macOS новее, чем
# поддерживает ближайшая модель — берём более новую модель того же форм-фактора.
_INTEL_DESKTOP_BY_GEN = {
    0: "iMac10,1", 1: "iMac10,1", 2: "iMac12,2", 3: "iMac13,1",
    4: "iMac15,1", 5: "iMac16,2", 6: "iMac17,1", 7: "iMac18,3",
    8: "iMac19,1", 9: "iMac19,1", 10: "iMac20,1",
    11: "MacPro7,1", 12: "MacPro7,1", 13: "MacPro7,1",
    14: "MacPro7,1", 15: "MacPro7,1",
}

# Мини-ПК (NUC, DeskMini, Beelink, M720q) представляются Mac mini: та же
# компоновка без дискретной карты. Ниже 8-го поколения Mac mini новее
# Monterey не держит, поэтому дальше лестница уходит в iMac/MacPro7,1.
_MINI_BY_GEN = {
    2: "Macmini5,3", 3: "Macmini6,2", 4: "Macmini7,1", 5: "Macmini7,1",
    6: "Macmini7,1", 7: "Macmini7,1", 8: "Macmini8,1", 9: "Macmini8,1",
    10: "Macmini8,1",
}
# Для Intel: какой максимальной версии «чисто» хватает каждой модели.
# Числа — индексы _MACOS_ORDER: 0 High Sierra, 2 Catalina, 4 Monterey,
# 5 Ventura, 7 Sequoia, 8 Tahoe.
_INTEL_DESKTOP_MAX = {
    "iMac10,1": 0, "iMac12,2": 0, "iMac13,1": 2, "iMac14,2": 2,
    "iMac15,1": 3, "iMac16,2": 4,
    "iMac17,1": 4, "iMac18,3": 5, "iMac19,1": 7,
    "iMac20,1": 8, "MacPro7,1": 8,
    "Macmini5,3": 0, "Macmini6,2": 2, "Macmini7,1": 4, "Macmini8,1": 7,
}


def _amd_desktop_model(need: int) -> str:
    """Ближайшая AMD-модель, которая держит нужную версию macOS."""
    for model, maxv in _AMD_DESKTOP_SMBIOS:
        if maxv >= need:
            return model
    return _AMD_DESKTOP_SMBIOS[-1][0]


def _intel_desktop_model(generation: int, need: int) -> str:
    """Базовая модель поколения, поднятая вверх, если macOS слишком новая."""
    model = _INTEL_DESKTOP_BY_GEN.get(generation)
    if model is None:
        return "MacPro7,1"
    if _INTEL_DESKTOP_MAX.get(model, 0) >= need:
        return model
    for candidate, maxv in sorted(_INTEL_DESKTOP_MAX.items(), key=lambda x: x[1]):
        if maxv >= need:
            return candidate
    return "MacPro7,1"


def smbios_model_for(profile: HardwareProfile, macos_target: str = "") -> str:
    """Выбирает SMBIOS-модель по железу и (опционально) по версии macOS.

    Версия влияет на доступную модель: если выбранная macOS слишком новая для
    базовой модели поколения, подбирается более новая модель того же
    форм-фактора (ноутбук/десктоп), поддерживающая нужную версию.
    """
    need = _macos_idx(macos_target)
    if not macos_target:
        # Пустая цель — это ещё не выбранная macOS: показываем модель под
        # максимально доступную версию, иначе карточка обещает MacPro7,1,
        # а сборка ставит iMacPro1,1.
        from .oc_platforms import MAX_MACOS_BY_GEN
        need = _macos_idx(MAX_MACOS_BY_GEN.get(profile.cpu.generation, ""))

    if profile.cpu.vendor == "amd":
        if profile.platform == "laptop":
            return _fit_smbios("MacBookPro15,2", macos_target, _LAPTOP_LADDER)
        return _amd_desktop_model(need)

    if profile.platform == "laptop":
        base = SMBIOS_MAP.get((profile.cpu.generation, "laptop"), "MacBookPro15,2")
        return _fit_smbios(base, macos_target, _LAPTOP_LADDER)
    if profile.platform == "mini":
        # Мини-ПК выдают себя за Mac mini; если нужная macOS новее, чем
        # держит мини этого поколения, лестница уводит в iMac/MacPro7,1.
        base = _MINI_BY_GEN.get(profile.cpu.generation, "Macmini8,1")
        return _fit_smbios(base, macos_target, _MINI_LADDER)
    return _fit_smbios(_intel_desktop_model(profile.cpu.generation, need),
                       macos_target, _DESKTOP_LADDER)


#: Лестницы моделей: от старых к новым (первая подходящая по диапазону).
_DESKTOP_LADDER = ("iMac18,3", "iMac19,1", "iMac20,1", "MacPro7,1")
_LAPTOP_LADDER = ("MacBookPro14,1", "MacBookPro15,2", "MacBookPro16,1")
_MINI_LADDER = ("Macmini8,1", "iMac18,3", "iMac19,1", "iMac20,1",
                "MacPro7,1")


def _fit_smbios(model: str, target: str, ladder: tuple[str, ...]) -> str:
    """Не отдаёт модель, которой нет в целевой macOS (диапазон из smbios_support)."""
    from .smbios_support import pick, supports

    if supports(model, target):
        return model
    return pick(list(ladder), target) or model


_BRCM_LEGACY_FROM = _MACOS_ORDER.index("Sonoma")
#: Последняя система, где набор OCLP для Broadcom ещё работает (Sequoia).
_BRCM_LEGACY_TO = _MACOS_ORDER.index("Sequoia")


def _needs_brcm_legacy(target_macos: str = "") -> bool:
    """Нужен ли набор OCLP для Broadcom: драйверы есть только в Sonoma/Sequoia.

    До Sonoma (включая Ventura) BCM4360/43602 работают нативно. На macOS 26
    (Tahoe) набор OCLP из этих кекстов больше не работает — нужен отдельный
    root-патч, поэтому «набор в EFI» в сборку под Tahoe не кладём.
    Пустая цель («Авто») — это максимальная macOS, то есть Tahoe: набор нужен.
    """
    if not target_macos:
        return True
    idx = _macos_idx(target_macos)
    return _BRCM_LEGACY_FROM <= idx <= _BRCM_LEGACY_TO


def macos_in_range(entry: KextEntry, target_macos: str = "") -> bool:
    """Попадает ли целевая macOS в диапазон, где кекст реально работает."""
    if not target_macos:
        return True
    idx = _macos_idx(target_macos)
    if entry.os_min and idx < _macos_idx(entry.os_min):
        return False
    return not (entry.os_max and idx > _macos_idx(entry.os_max))


def asset_variant(entry: KextEntry, target_macos: str = "") -> str:
    """Подстрока имени ассета под целевую macOS (версии-специфичные сборки).

    AirportItlwm публикует в одном релизе отдельные архивы на каждую macOS
    (``AirportItlwm_v2.3.0_stable_Ventura.kext.zip`` и т. д.). Без этой
    подсказки загрузчик брал первый по длине/алфавиту файл и в EFI попадала
    сборка под другую систему — кекст не прелинковывался при загрузке.
    """
    if not entry.macos_assets or not target_macos:
        return ""
    limit = _macos_idx(target_macos)
    best = ""
    for name, fragment in entry.macos_assets:
        if _macos_idx(name) <= limit:
            best = fragment
    # Сборки кончаются раньше: для Sequoia/Tahoe остаётся последняя
    # доступная (Sonoma). Пустую подсказку отдавать нельзя — тогда
    # pick_release_asset брал бы сборку «по алфавиту» (например Ventura).
    return best


def _is_navi2x(gpu, target_macos: str = "") -> bool:
    """NootRX нужен Navi 22 (RX 6700/6750) и Navi 23 на macOS 26+.

    Dortania (GPU Buyers Guide, 12/2025): Navi 23 (RX 6600/6600 XT/6650 XT)
    заводится нативно с WhateverGreen + agdpmod=pikera с Monterey 12.1 и до
    Sequoia 15. NootRX для Navi 23 нужен на Tahoe 26, где нативный драйвер
    падает в WindowServer (подтверждено сборками Tahoe-on-Ryzen). Navi 22
    (RX 6700/6750) нативной поддержки не имеет — NootRX нужен всегда.
    Navi 21 (RX 6800/6900) нативная: WhateverGreen + agdpmod=pikera, а NootRX
    на 21-й серии только мешает. Navi 24 (RX 6400/6500) не заводится вообще.
    """
    name = (getattr(gpu, "name", "") or "").lower()
    dev = (getattr(gpu, "device_id", "") or "").lower().replace("0x", "")
    navi22 = dev in {"73df", "73ef", "73e1"} or any(x in name for x in ("6700", "6750"))
    navi23 = dev in {"73ff", "73e3"} or any(x in name for x in ("6600", "6650"))
    if navi22:
        return True
    if navi23:
        if not target_macos:
            # Цель не задана — считаем максимальную (Tahoe), где NootRX нужен.
            return True
        return _macos_idx(target_macos) >= _macos_idx("Tahoe")
    return False


#: Device-id Navi 10/14/21/22/23 — Dortania: agdpmod=pikera нужен всем Navi.
NAVI_DEVICE_IDS = frozenset({
    "731f", "7340", "7341", "734f",            # Navi 10/14 (RX 5700/5500)
    "73bf", "73a3", "73af", "73a5",            # Navi 21 (RX 6800/6900)
    "73df", "73ef",                            # Navi 22 (RX 6700/6750)
    "73ff", "73e3",                            # Navi 23 (RX 6600)
})


def is_navi_gpu(gpu) -> bool:
    """Navi любой серии: на них без agdpmod=pikera бывает чёрный экран."""
    if gpu is None or getattr(gpu, "vendor", "") != "amd":
        return False
    dev = (getattr(gpu, "device_id", "") or "").lower().replace("0x", "")
    if dev in NAVI_DEVICE_IDS:
        return True
    name = (getattr(gpu, "name", "") or "").lower()
    # только номера Navi-моделей: «rx 5» поймал бы Polaris RX 580
    return any(x in name for x in ("5500", "5600", "5700", "6600", "6650",
                                    "6700", "6750", "6800", "6900", "6950"))


class _KextList:
    """Накопитель подбора: держит порядок и не даёт дубликатов."""

    def __init__(self) -> None:
        self.items: list[KextEntry] = []
        self._seen: set[str] = set()

    def add(self, *names: str) -> None:
        for name in names:
            if name in self._seen:
                continue
            self._seen.add(name)
            entry = KEXT_DB.get(name)
            if entry is not None:
                self.items.append(entry)


def _cpu_kexts(chosen: _KextList, profile: HardwareProfile) -> None:
    if profile.cpu.vendor == "amd":
        # Без AppleMCEReporterDisabler ядро падает на AppleMCEReporter.
        chosen.add("SMCAMDProcessor", "CryptexFixup", "RestrictEvents",
                   "AppleMCEReporterDisabler")
        return
    chosen.add("RestrictEvents", "CPUFriend")
    # CpuTopologyRebuild знает Alder/Raptor/Arrow Lake, но не Meteor Lake.
    if (profile.cpu.generation >= 12
            and "meteor" not in (profile.cpu.codename or "").lower()):
        chosen.add("CpuTopologyRebuild")


def _storage_kexts(chosen: _KextList, profile: HardwareProfile, target_macos: str) -> None:
    # SATA-контроллер без драйвера macOS (по PCI-ID из knowledge/pci_db):
    # без CtlnaAHCIPort диск может не определиться вовсе.
    if getattr(profile, "sata_unsupported", None):
        chosen.add("CtlnaAHCIPort")
    # NVMe: Power management и APST нужны с Monterey на любом железе
    storage = getattr(profile, "storage", None)
    if storage is None or not getattr(storage, "nvme_present", False):
        return
    if macos_in_range(KEXT_DB["NVMeFix"], target_macos):
        chosen.add("NVMeFix")


def _gpu_kexts(chosen: _KextList, profile: HardwareProfile,
               target_macos: str = "") -> None:
    gpu = profile.dgpu or profile.igpu or None
    if gpu is None:
        return
    # NootRX конфликтует с WhateverGreen (так пишут его авторы), поэтому при
    # Navi 22/23 WhateverGreen не ставится даже ради Intel iGPU в связке.
    target = target_macos
    if not target:
        try:
            from .mac_range import mac_range
            target = mac_range(profile).recommended
        except Exception:
            target = ""
    navi = gpu.vendor == "amd" and _is_navi2x(gpu, target)
    # APU без дискретки или с неподдерживаемой NVIDIA: ускорение даёт
    # отдельный кекст под семейство iGPU. NVIDIA в macOS не работает, поэтому
    # её наличие не должно отключать NootedRed у AMD-ноутбука.
    from .gpu_support import apu_kext
    nvidia_dgpu = bool(profile.dgpu
                       and (profile.dgpu.vendor or "").lower() == "nvidia")
    apu = (profile.igpu is not None and profile.igpu.vendor == "amd"
           and (not profile.dgpu or nvidia_dgpu))
    apu_name = apu_kext(profile.cpu.name, getattr(profile.igpu, "device_id", ""),
                        getattr(profile.igpu, "name", "")) if apu else ""
    if (not navi and not apu
            and (gpu.vendor == "intel"
                 or (profile.igpu and profile.igpu.vendor == "intel"))):
        chosen.add("WhateverGreen")
    if nvidia_dgpu and apu_name:
        chosen.add(apu_name, "RadeonSensor", "SMCRadeonGPU")
    if gpu.vendor == "amd":
        if navi:
            chosen.add("NootRX", "RadeonSensor", "SMCRadeonGPU")
        elif apu_name:
            # NootedRed/Radeonized/NullArc заменяют WhateverGreen на APU:
            # они конфликтуют, и в EFI должен остаться только один драйвер.
            chosen.add(apu_name, "RadeonSensor", "SMCRadeonGPU")
        else:
            chosen.add("WhateverGreen", "RadeonSensor", "SMCRadeonGPU")


def _audio_kexts(chosen: _KextList, profile: HardwareProfile) -> None:
    # AppleALC нужен и при неопознанном кодеке — иначе звука нет вовсе
    audio = getattr(profile, "audio", None)
    if audio is None:
        return
    if audio.codec or (audio.name and getattr(audio, "pci_device", -1) >= 0):
        chosen.add("AppleALC")


#: Подстроки в имени Ethernet-устройства -> кекст. Проверяются по порядку.
_ETHERNET_RULES = (
    (("i219", "i218", "i217", "intel-legacy", "82579", "82578", "82577"),
     "IntelMausiEthernet"),
    (("i225", "i226"), "AppleIGC"),
    (("rtl8125",), "RealtekRTL8125"),
    (("killer", "e2200", "e2400", "e2500", "ar816", "ar817", "atheros"),
     "AtherosE2200Ethernet"),
    (("rtl8100", "pcie fe"), "RealtekRTL8100"),
    (("intel-10g", "x520", "x540", "x550", "82599"), "IntelLucy"),
    (("rtl",), "RealtekRTL8111"),
)

#: I210/I211: до Monterey работает старый AppleIntelI210Ethernet, с Monterey —
#: AppleIGB. Выбор зависит от целевой macOS, поэтому вынесен из таблицы.
_LEGACY_ETHERNET_MARKERS = ("i211", "i210")

#: I350: AppleIGB поддерживает I210/I211/I350 и работает с Monterey+.
_I350_MARKERS = ("i350",)


def _ethernet_kexts(chosen: _KextList, profile: HardwareProfile,
                    target_macos: str = "") -> None:
    # Чипсет приходит общим («intel»), модель уточняется по имени устройства
    text = f"{profile.net.eth_chipset or ''} {profile.net.eth_name or ''}".lower()
    if any(marker in text for marker in _I350_MARKERS):
        chosen.add("AppleIGB")
        return
    if any(marker in text for marker in _LEGACY_ETHERNET_MARKERS):
        if macos_in_range(KEXT_DB["AppleIGB"], target_macos):
            chosen.add("AppleIGB")
        else:
            chosen.add("AppleIntelI210Ethernet")
        return
    for markers, name in _ETHERNET_RULES:
        if any(marker in text for marker in markers):
            chosen.add(name)
            return


def _wifi_kexts(chosen: _KextList, profile: HardwareProfile, mode: str,
                target_macos: str) -> None:
    chipset = (profile.net.wifi_chipset or "").lower()
    native = profile.net.bt_native_apple
    if chipset == "intel":
        airport = KEXT_DB["AirportItlwm"]
        if mode != "itlwm" and not macos_in_range(airport, target_macos):
            # AirportItlwm не публикуется для этой macOS — только itlwm+HeliPort
            chosen.add("itlwm")
        else:
            chosen.add("itlwm" if mode == "itlwm" else "AirportItlwm")
        return
    if chipset == "broadcom":
        if not native:
            chosen.add("AirportBrcmFixup")
        # BCM94360/BCM943602 (нативный Apple AirPort): до Ventura включительно
        # работает из коробки, с Sonoma 14+ нужен набор OCLP. Набор — про
        # версию macOS, а не про «нативность»: на Ventura он ломает штатный
        # драйвер, поэтому без разницы, Apple это карта или нет.
        target = target_macos
        if not target:
            # «Авто»: цель не задана, но набор нужен только для Sonoma/Sequoia.
            # Без этого на Tahoe в EFI попадал неработающий OCLP-набор кекстов.
            try:
                from .mac_range import mac_range
                target = mac_range(profile).recommended
            except Exception:
                target = ""
        if not _needs_brcm_legacy(target):
            return
        chosen.add("AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy")
        return
    if chipset == "atheros":
        from .wifi_bt import adapter_for
        ad = adapter_for(getattr(profile.net, "wifi_name", "") or "", "atheros",
                         getattr(profile.net, "wifi_pci_id", "") or "")
        # ATH9KFixup нужен только младшим моделям (AR9462/9485/9565) и для
        # неизвестного Atheros; старые AR92xx работают нативно до High Sierra,
        # а QCA6174/9377 (QCA61x4A) — другой чип, которому ATH9KFixup не помогает.
        if ad is None or ad.key in ("ath9k-fixup", "family-atheros"):
            chosen.add("ATH9KFixup")


def _bluetooth_kexts(chosen: _KextList, profile: HardwareProfile) -> None:
    wifi_chipset = (profile.net.wifi_chipset or "").lower()
    if not profile.net.has_bt or profile.net.bt_native_apple:
        # нативный Apple BT (VID 05AC) — драйвера не требуются
        return
    if wifi_chipset == "intel":
        chosen.add("IntelBluetoothFirmware", "IntelBTPatcher", "BlueToolFixup")
    elif wifi_chipset == "broadcom":
        chosen.add("BlueToolFixup", "BrcmPatchRAM3", "BrcmFirmwareData")


def _input_kexts(chosen: _KextList, profile: HardwareProfile) -> None:
    # Встроенная клавиатура ноутбука — PS/2 даже при I2C-тачпаде, поэтому
    # VoodooPS2Controller нужен всем ноутбукам, а VoodooI2C — дополнением.
    if profile.platform == "laptop":
        chosen.add("VoodooPS2Controller", "VoodooInput")
    if not profile.has_touchpad:
        return
    if profile.touchpad_type == "i2c":
        chosen.add("VoodooI2C", "VoodooI2CHID", "VoodooInput")
    elif profile.touchpad_type == "ps2":
        chosen.add("VoodooPS2Controller", "VoodooInput")


def select_kexts(profile: HardwareProfile, wifi_kext_mode: str = "itlwm",
                 usb_toolbox: bool = False,
                 target_macos: str = "") -> list[KextEntry]:
    """Подбирает нужный набор кекстсов по профилю железа.

    ``target_macos`` учитывает версии-специфичные кексты: AirportItlwm есть
    только до Sonoma, поэтому на Sequoia/Tahoe выбирается itlwm.
    """
    chosen = _KextList()
    # Ядро всегда: Core 2 и Sandy Bridge используют FakeSMC, новый — VirtualSMC
    chosen.add("Lilu")
    use_fakesmc = (profile.cpu.vendor == "intel"
                   and profile.cpu.generation <= 2)
    if use_fakesmc:
        chosen.add("FakeSMC")
    else:
        chosen.add("VirtualSMC")
    # USB-маппинг: USBToolBox.kext — инжектор для UTBMap.kext
    if usb_toolbox:
        chosen.add("USBToolBox")

    _cpu_kexts(chosen, profile)
    _storage_kexts(chosen, profile, target_macos)
    _gpu_kexts(chosen, profile, target_macos)
    _audio_kexts(chosen, profile)
    _ethernet_kexts(chosen, profile, target_macos)

    wifi_quiet = wifi_kext_mode == "none"
    if not wifi_quiet:
        _wifi_kexts(chosen, profile, wifi_kext_mode, target_macos)
        _bluetooth_kexts(chosen, profile)

    _input_kexts(chosen, profile)
    # USB-контроллер без драйвера macOS: нужен XHCI-unsupported
    if getattr(profile, "usb_unsupported", None):
        chosen.add("XHCI-unsupported")
    # Батарея (ноутбук): SMCBatteryManager — плагин VirtualSMC, у FakeSMC
    # его нет; ECEnabler нужен обоим.
    if profile.platform == "laptop":
        if not use_fakesmc:
            chosen.add("SMCBatteryManager")
        chosen.add("ECEnabler")
    return _resolve_dependencies(chosen.items)


def kext_sources_ok() -> dict[str, bool]:
    """Намеренно пустой результат: доступность репозиториев проверяется сетью
    во время сборки.

    Пустой словарь — сетевой опрос при открытии каталога не делается, иначе
    лимит GitHub API тратился бы на каждый кекс в списке.
    """
    return {}


#: Лицензии и право перераспространения, проверенные по первоисточникам.
#: Пустое значение SPDX и статус unverified означают «ещё не проверено».
_KEXT_LICENSES = {
    "Lilu": ("BSD-3-Clause", "https://github.com/acidanthera/Lilu", "allowed"),
    "VirtualSMC": ("BSD-3-Clause", "https://github.com/acidanthera/VirtualSMC", "allowed"),
    "WhateverGreen": ("BSD-3-Clause", "https://github.com/acidanthera/WhateverGreen", "allowed"),
    "AppleALC": ("BSD-3-Clause", "https://github.com/acidanthera/AppleALC", "allowed"),
    "NVMeFix": ("BSD-3-Clause", "https://github.com/acidanthera/NVMeFix", "allowed"),
    "RestrictEvents": ("BSD-3-Clause", "https://github.com/acidanthera/RestrictEvents", "allowed"),
    "AirportBrcmFixup": ("BSD-3-Clause", "https://github.com/acidanthera/AirportBrcmFixup", "allowed"),
    "CPUFriend": ("BSD-3-Clause", "https://github.com/acidanthera/CPUFriend", "allowed"),
    "HibernationFixup": ("BSD-3-Clause", "https://github.com/acidanthera/HibernationFixup",
                         "allowed"),
    "FeatureUnlock": ("BSD-3-Clause", "https://github.com/acidanthera/FeatureUnlock",
                      "allowed"),
    "BrightnessKeys": ("BSD-3-Clause", "https://github.com/acidanthera/BrightnessKeys",
                       "allowed"),
    "RTCMemoryFixup": ("BSD-3-Clause", "https://github.com/acidanthera/RTCMemoryFixup",
                       "allowed"),
    "IntelMausiEthernet": ("GPL-2.0", "https://github.com/acidanthera/IntelMausi",
                           "conditional"),
    "VoodooI2C": ("GPL-3.0", "https://github.com/VoodooI2C/VoodooI2C", "conditional"),
    "VoodooI2CHID": ("GPL-3.0", "https://github.com/VoodooI2C/VoodooI2C", "conditional"),
    "VoodooI2CSynaptics": ("GPL-3.0", "https://github.com/VoodooI2C/VoodooI2C",
                           "conditional"),
    "VoodooI2CELAN": ("GPL-3.0", "https://github.com/VoodooI2C/VoodooI2C", "conditional"),
    "VoodooGPIO": ("GPL-3.0", "https://github.com/VoodooI2C/VoodooI2C", "conditional"),
    "VoodooPS2Controller": ("APSL-2.0", "https://github.com/acidanthera/VoodooPS2",
                            "allowed"),
    "itlwm": ("GPL-2.0", "https://github.com/OpenIntelWireless/itlwm", "conditional"),
    "AirportItlwm": ("GPL-2.0", "https://github.com/OpenIntelWireless/itlwm",
                     "conditional"),
    # В репозитории USBToolBox/kext нет файла лицензии (GitHub license=null);
    # MIT относится к утилите USBToolBox/Tool, а не к самому кексту.
    "USBToolBox": ("", "https://github.com/USBToolBox/kext", "unverified"),
    "WhateverXe": ("BSD-3-Clause", "https://github.com/b00t0x/WhateverXe", "allowed"),
    "Radeonized": ("MIT", "https://github.com/FranciumOS-org/Radeonized", "allowed"),
    "NullArc": ("MIT", "https://github.com/luuumi-dev/nullarc", "allowed"),
    "FakePCIID": ("GPL-2.0", "https://github.com/RehabMan/OS-X-Fake-PCI-ID", "conditional"),
    "FakePCIID_Intel_HDMI_Audio": ("GPL-2.0", "https://github.com/RehabMan/OS-X-Fake-PCI-ID", "conditional"),
    "RealtekRTL8100": ("GPL-2.0-or-later", "https://github.com/Mieze/RealtekRTL8100", "conditional"),
    "RealtekRTL8125": ("GPL-2.0", "https://github.com/Mieze/RTL812xLucy", "conditional"),
    "ACPIBatteryManager": ("APSL-2.0", "https://github.com/RehabMan/OS-X-ACPI-Battery-Driver", "allowed"),
    "SATA-unsupported": ("CC-BY-NC-SA-4.0", "https://github.com/eason329/AMD-SATA-unsupported", "conditional"),
    "NootRX": ("LicenseRef-ChefKiss-OKL", "https://github.com/ChefKissInc/NootRX", "conditional"),
    "NootedRed": ("LicenseRef-ChefKiss-OKL", "https://github.com/ChefKissInc/NootedRed", "blocked"),
    "AppleIntelE1000e": ("GPL-2.0", "https://github.com/chris1111/AppleIntelE1000e", "conditional"),
    "Sinetek-rtsx": ("ISC", "https://github.com/philmb3487/Sinetek-rtsx", "allowed"),
    "VoodooTSCSync": ("GPL-2.0", "https://github.com/RehabMan/VoodooTSCSync", "conditional"),
}


_POLICY_BY_REDISTRIBUTION = {
    "allowed": "allowed_with_notices",
    "conditional": "source_required",
    "blocked": "blocked",
    "unverified": "unknown",
}


def _apply_licenses() -> None:
    for name, (spdx, url, status) in _KEXT_LICENSES.items():
        entry = KEXT_DB.get(name)
        if entry is not None:
            entry.license_spdx = spdx
            entry.license_url = url
            entry.redistribution = status
            if spdx and not entry.license_id:
                entry.license_id = spdx
            if not entry.redistribution_policy:
                if status == "conditional" and entry.manual_url:
                    entry.redistribution_policy = "manual_only"
                else:
                    entry.redistribution_policy = _POLICY_BY_REDISTRIBUTION.get(
                        status, "unknown")


_apply_licenses()

#: macOS → Darwin (включительно; Tahoe 26 = Darwin 25).
_MACOS_DARWIN = {
    "tahoe": "25.0.0",
    "sequoia": "24.0.0",
    "sonoma": "23.0.0",
    "ventura": "22.0.0",
    "monterey": "21.0.0",
    "big sur": "20.0.0",
    "catalina": "19.0.0",
    "mojave": "18.0.0",
    "high sierra": "17.0.0",
    "sierra": "16.0.0",
}


def darwin_for_macos(name: str) -> str:
    """Darwin-диапазон для имени macOS (пустая строка, если не знаем)."""
    return _MACOS_DARWIN.get((name or "").strip().lower(), "")


def _ver_tuple(text: str) -> tuple:
    parts = []
    for part in (text or "").split("."):
        try:
            parts.append(int(part))
        except ValueError:
            parts.append(0)
    return tuple(parts) or (0,)


def darwin_in_range(entry: KextEntry, target_macos: str = "") -> bool:
    """Попадает ли целевая macOS в Darwin-диапазон записи."""
    if not target_macos:
        return True
    target = darwin_for_macos(target_macos)
    if not target:
        return macos_in_range(entry, target_macos)
    cur = _ver_tuple(target)
    if entry.darwin_min and cur < _ver_tuple(entry.darwin_min):
        return False
    return not (entry.darwin_max and cur > _ver_tuple(entry.darwin_max))


def find_kext_conflicts(items) -> list[tuple[str, str]]:
    """Пары конфликтующих записей среди выбранных (по полю conflicts)."""
    names: list[str] = []
    for item in items or ():
        name = item if isinstance(item, str) else getattr(item, "name", "")
        if name:
            names.append(name)
    seen = set(names)
    found: set[tuple[str, str]] = set()
    for name in names:
        entry = KEXT_DB.get(name)
        if entry is None:
            continue
        for other in entry.conflicts:
            if other in seen and other != name:
                found.add(tuple(sorted((name, other))))
    return sorted(found)


def efi_component_names(entry: KextEntry) -> list[str]:
    """Обязательные .kext пакета, которые должны попасть в EFI/OC/Kexts."""
    return [c.name for c in (entry.components or ())
            if getattr(c, "install_target", "efi") == "efi"
            and getattr(c, "required", True)]


def _load_after_order(items, root: str = "Lilu") -> list:
    """Топосортировка записей по load_after; цикл и корень остаются первыми.

    Порядок нужен только для загрузки: Lilu и VirtualSMC идут раньше
    потребителей, а несвязанные записи сохраняют исходный порядок.
    """
    by_name = {getattr(item, "name", item): item for item in items}
    names = list(by_name)
    edges: dict[str, set[str]] = {n: set() for n in names}
    for name in names:
        entry = by_name[name]
        for dep in (getattr(entry, "load_after", ()) or ()):
            if dep in by_name and dep != name:
                edges[name].add(dep)

    def resolve(name: str, seen: tuple[str, ...]) -> list[str]:
        if name in seen:
            return []
        out: list[str] = []
        for dep in sorted(edges[name]):
            out.extend(resolve(dep, (*seen, name)))
        out.append(name)
        return out

    ordered: list[str] = []
    for name in names:
        for item_name in resolve(name, ()):
            if item_name not in ordered:
                ordered.append(item_name)
    if root in ordered:
        ordered.remove(root)
        ordered.insert(0, root)
    return [by_name[n] for n in ordered]


def _resolve_dependencies(items) -> list:
    """Добавляет обязательные зависимости (например, Lilu) и сохраняет порядок."""
    seen = {getattr(item, "name", "") for item in items}
    result = list(items)
    for item in items:
        for dep in (getattr(item, "dependencies", ()) or ()):
            if dep in seen:
                continue
            entry = KEXT_DB.get(dep)
            if entry is not None:
                result.append(entry)
                seen.add(dep)
    # Порядок загрузки: зависимости раньше потребителей.
    return _load_after_order(result)


_LILU_DEPENDENTS = (
    "VirtualSMC", "WhateverGreen", "AppleALC", "RestrictEvents", "NVMeFix",
    "CPUFriend", "CryptexFixup", "FeatureUnlock", "NoTouchID", "BrightnessKeys",
    "AirportBrcmFixup", "HibernationFixup", "RTCMemoryFixup", "WhateverXe",
    "NootedRed", "NootRX", "BlueToolFixup", "BrcmPatchRAM3", "BrcmFirmwareData",
)

_KEXT_V2 = {
    "Lilu": {"verified_version": "1.7.2", "verification_status": "verified"},
    "VirtualSMC": {
        "components": (
            KextComponent("VirtualSMC.kext", "efi"),
            KextComponent("SMCProcessor.kext", "efi", required=False, internal=True),
            KextComponent("SMCSuperIO.kext", "efi", required=False, internal=True),
            KextComponent("SMCBatteryManager.kext", "efi", required=False, internal=True),
            KextComponent("SMCLightSensor.kext", "efi", required=False, internal=True),
            KextComponent("SMCDellSensors.kext", "efi", required=False, internal=True),
        ),
        "stability": "stable", "verified_version": "1.3.8",
        "verification_status": "verified"},
    "FakeSMC": {"conflicts": ("VirtualSMC",), "stability": "legacy",
                    "verification_status": "unverified"},
    "WhateverGreen": {"stability": "stable", "verified_version": "1.7.1",
                      "verification_status": "verified"},
    "AppleALC": {"stability": "stable", "verified_version": "1.9.8",
                 "verification_status": "verified"},
    "NVMeFix": {"verified_version": "1.1.3", "verification_status": "verified"},
    "RestrictEvents": {"verified_version": "1.1.6", "verification_status": "verified"},
    "AirportBrcmFixup": {"verified_version": "2.2.1", "verification_status": "verified"},
    "CPUFriend": {"verified_version": "1.3.0", "verification_status": "verified"},
    "HibernationFixup": {"verified_version": "1.5.4",
                         "verification_status": "verified"},
    "FeatureUnlock": {"verified_version": "1.1.8", "verification_status": "verified"},
    "BrightnessKeys": {"verified_version": "1.0.3", "verification_status": "verified"},
    "RTCMemoryFixup": {"verified_version": "1.0.7", "verification_status": "verified"},
    "SimpleHDA": {"dependencies": ("Lilu", "AppleALC"),
                      "load_after": ("Lilu", "AppleALC"),
                      "stability": "experimental", "verification_status": "unverified"},
    "SimpleBCM": {"conflicts": ("IOSkywalkFamily", "IO80211FamilyLegacy",
                                  "AirPortBrcmNIC-Tahoe"),
                      "stability": "beta", "verification_status": "unverified"},
    "NootRX": {"conflicts": ("WhateverGreen",), "stability": "experimental",
                    "verified_version": "1.0.0",
                    "verification_status": "verified",
                    "license_id": "ChefKiss-Open-Knowledge-License",
                    "redistribution_policy": "verbatim_only",
                    "license_files": ("NootRX-LICENSE.txt",)},
    "NootedRed": {"conflicts": ("WhateverGreen",), "stability": "stable",
                      "verification_status": "unverified",
                      "license_id": "ChefKiss-Open-Knowledge-License",
                      "redistribution_policy": "blocked"},
    "WhateverXe": {"conflicts": ("WhateverGreen",), "stability": "experimental",
                       "verified_version": "0.9.0", "verification_status": "verified",
                       "source_type": "github_release",
                       "license_files": ("WhateverXe-LICENSE.txt",)},
    "Radeonized": {
        "conflicts": ("WhateverGreen",), "stability": "experimental",
        "verified_version": "0.1.1", "verification_status": "verified",
        "source_type": "github_release",
        "third_party_licenses": ("AMD-amdgpu-microcode",),
        "license_files": ("Radeonized-LICENSE.txt",),
        "components": (
            KextComponent("RembrandtGPU.kext", "efi"),
            KextComponent("RBAMDFramebuffer.kext", "library_extensions",
                          required=False),
        )},
    "NullArc": {
        "conflicts": ("WhateverGreen",), "stability": "alpha",
        "verified_version": "0.4.0-alpha", "verification_status": "verified",
        "source_type": "github_release",
        "license_files": ("NullArc-LICENSE-MIT.txt", "NullArc-NOTICE.txt"),
        "components": (
            KextComponent("PhxBringup.kext", "efi",
                          license_id="MIT-or-GPL-2.0-only",
                          redistribution_policy="allowed_with_notices"),
        )},
    "VoodooHDA": {"conflicts": ("AppleALC",), "stability": "legacy",
                      "verification_status": "unverified"},
    "AirportItlwm": {"conflicts": ("itlwm", "ForbiddenItlwm"),
                         "stability": "stable", "verification_status": "unverified",
                         "third_party_licenses": ("Intel-iwlwifi-firmware",)},
    "itlwm": {"conflicts": ("AirportItlwm", "ForbiddenItlwm"),
                  "stability": "stable", "verification_status": "unverified",
                  "third_party_licenses": ("Intel-iwlwifi-firmware",)},
    "ForbiddenItlwm": {"conflicts": ("AirportItlwm", "itlwm"),
                           "stability": "experimental",
                           "verification_status": "unverified"},
    "IOSkywalkFamily": {"conflicts": ("SimpleBCM",)},
    "IO80211FamilyLegacy": {"conflicts": ("SimpleBCM",)},
    "AirPortBrcmNIC-Tahoe": {"conflicts": ("SimpleBCM",)},
    "FakePCIID": {
        "components": (
            KextComponent("FakePCIID.kext", "efi"),
            KextComponent("FakePCIID_Intel_HDMI_Audio.kext", "efi",
                          required=False, internal=True),
        ),
        "stability": "legacy", "verified_version": "1.3.15",
        "verification_status": "verified",
        "redistribution_policy": "source_required",
        "license_files": ("FakePCIID-LICENSE.txt",)},
    "RadeonSensor": {
        "components": (
            KextComponent("RadeonSensor.kext", "efi"),
            KextComponent("SMCRadeonGPU.kext", "efi", required=False, internal=True),
        ),
        "stability": "stable", "verification_status": "unverified"},
    "VoodooI2C": {
        "components": (
            KextComponent("VoodooI2C.kext", "efi"),
            KextComponent("VoodooGPIO.kext", "efi", required=False, internal=True),
            KextComponent("VoodooI2CHID.kext", "efi", required=False, internal=True),
        ),
        "stability": "stable", "verified_version": "2.9.1",
        "verification_status": "verified",
        "license_files": ("VoodooI2C-LICENSE.txt",),
        "source_archive_url": "https://github.com/VoodooI2C/VoodooI2C/archive/"
                              "refs/tags/v2.9.1.tar.gz",
        "source_archive_sha256": "c989ef00c696e00bcb27f0cc93751e1ece9b0ec07a871988ffd2bedab3370caa"},
    "USBInjectAll": {"conflicts": ("USBToolBox",), "stability": "legacy"},
    "USBToolBox": {"conflicts": ("USBInjectAll",), "stability": "stable",
                       "verification_status": "verified"},
    "AppleIGC": {"selection_mode": "manual", "stability": "experimental",
                     "verification_status": "unverified"},
    "CpuTscSync": {"conflicts": ("AmdTscSync", "VoodooTSCSync")},
    "AmdTscSync": {"conflicts": ("CpuTscSync", "VoodooTSCSync")},
    "VoodooTSCSync": {"conflicts": ("CpuTscSync", "AmdTscSync"),
                          "stability": "legacy", "selection_mode": "manual",
                          "verified_version": "2.0",
                          "verification_status": "verified",
                          "redistribution_policy": "source_required",
                          "license_files": ("VoodooTSCSync-LICENSE.txt",)},
    "IntelMausiEthernet": {
        "verified_version": "1.0.8", "verification_status": "verified",
        "license_files": ("IntelMausiEthernet-LICENSE.txt",),
        "source_archive_url": "https://github.com/acidanthera/IntelMausi/archive/"
                              "refs/tags/1.0.8.tar.gz",
        "source_archive_sha256": "ca07832b25f541528f5ead890dc2a28b3a908c9f344a08314e456e811eb3e9ad"},
    "VoodooPS2Controller": {
        "verified_version": "2.3.7", "verification_status": "verified",
        "license_files": ("VoodooPS2Controller-LICENSE.txt",),
        "source_archive_url": "https://github.com/acidanthera/VoodooPS2/archive/"
                              "refs/tags/2.3.7.tar.gz",
        "source_archive_sha256": "80f6d4c349ee9f109485b51e941f1386c9f086358d45b63a0be26a37bda8bb70"},
    "ACPIBatteryManager": {
        "verified_version": "1.90.1", "verification_status": "verified",
        "license_files": ("ACPIBatteryManager-LICENSE.txt",)},
    "AppleIntelE1000e": {
        "verified_version": "3.3.7", "verification_status": "verified",
        "redistribution_policy": "source_required",
        "license_files": ("AppleIntelE1000e-LICENSE.txt",)},
    "RealtekRTL8100": {
        "verified_version": "2.0.1", "verification_status": "verified",
        "redistribution_policy": "source_required",
        "license_files": ("RealtekRTL8100-GPL.txt",
                          "RealtekRTL8100-APPLE_LICENSE.txt")},
    "SATA-unsupported": {
        "verified_version": "1.0.2", "verification_status": "verified",
        "bundle_name": "AMD-SATA-unsupported",
        "redistribution_policy": "allowed_with_notices",
        "license_files": ("SATA-unsupported-LICENSE.txt",)},
    "Sinetek-rtsx": {
        "verified_version": "1.0", "verification_status": "verified",
        "license_files": ("Sinetek-rtsx-LICENSE.txt",)},
}


def _apply_v2() -> None:
    for name in _LILU_DEPENDENTS:
        entry = KEXT_DB.get(name)
        if entry is not None and "Lilu" not in entry.dependencies:
            entry.dependencies = (*entry.dependencies, "Lilu")
            if "Lilu" not in entry.load_after:
                entry.load_after = (*entry.load_after, "Lilu")
    for name, meta in _KEXT_V2.items():
        entry = KEXT_DB.get(name)
        if entry is None:
            continue
        for field, value in meta.items():
            setattr(entry, field, value)
    for entry in KEXT_DB.values():
        if not entry.source_type:
            if entry.name == "CPUFriendDataProvider":
                entry.source_type = "generated"
            elif entry.url:
                entry.source_type = "direct_url"
            elif entry.manual_url:
                entry.source_type = "manual"
            elif entry.internal:
                entry.source_type = "bundled_component"
            else:
                entry.source_type = "github_release"
        if not entry.selection_mode:
            if entry.internal:
                entry.selection_mode = "internal"
            elif entry.source_type == "manual":
                entry.selection_mode = "manual"
            else:
                entry.selection_mode = "automatic"
        if not entry.install_target:
            entry.install_target = "efi"
        if not entry.darwin_min and entry.os_min:
            entry.darwin_min = darwin_for_macos(entry.os_min)
        if not entry.darwin_max and entry.os_max:
            entry.darwin_max = darwin_for_macos(entry.os_max)
        if not entry.stability:
            entry.stability = "stable"
        if not entry.license_id:
            entry.license_id = entry.license_spdx
        if not entry.redistribution_policy:
            entry.redistribution_policy = _POLICY_BY_REDISTRIBUTION.get(
                entry.redistribution, "unknown")


_apply_v2()

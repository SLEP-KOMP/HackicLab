"""Новые сборки из GitHub-источников (вне OCBoot).

Карточки добавлены после сверки с репозиториями:
* chriswayg/hackintosh-opencore — 6 сборок с config.plist и README;
* quynkk5/Hackintosh-List — 8 ноутбуков (README + архив EFI);
* RockJesus/Alienware-Hackintosh-Apple-MacOS — 4 модели (README + OpenCore-архивы).

Параметры (CPU/GPU/звук/сеть/macOS) взяты из README источников и проверены
через ``tools/intake.py``/аудит EFI; диапазоны macOS ограничены потолком
платформы из ``hackiclab.knowledge.oc_platforms``.
"""

from __future__ import annotations


def build_configs(HwConfig):
    return (
        # --- chriswayg/hackintosh-opencore -----------------------------------
        HwConfig(
            key="desktop_asus_h81m_d",
            category="desktop_intel",
            title="ASUS H81M-D · i5-4460 + HD 4600",
            title_en="ASUS H81M-D · i5-4460 + HD 4600",
            cpu="Intel Core i5-4460 (Haswell, 4 ядра)",
            gpu="HD Graphics 4600 (iGPU)",
            macos="Catalina 10.15 – Monterey 12",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC"),
            quirks=("Kernel: AppleCpuPmCfgLock, AppleXcpmCfgLock",),
            note="Сборка chriswayg для ASUS H81M-D (Haswell): i5-4460, HD 4600, "
                 "16 ГБ DDR3, Wi-Fi TP-LINK TL-WDN4800. OpenCore, проверено до "
                 "macOS Catalina 10.15.2; работают звук, видео, Ethernet, USB, "
                 "NVRAM, Messages/iCloud. Haswell штатно поддерживается до Monterey.",
            note_en="chriswayg build for the ASUS H81M-D (Haswell): i5-4460, "
                    "HD 4600, 16 GB DDR3, TP-LINK TL-WDN4800 Wi-Fi. OpenCore, "
                    "tested up to macOS Catalina 10.15.2; audio, video, "
                    "Ethernet, USB, NVRAM and Messages/iCloud work. Haswell is "
                    "officially supported up to Monterey.",
            sources=("github_chriswayg", "oc_guide", "gpu_guide"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=4, platform="desktop",
            igpu="0412", dgpu="",
            macos_min="Catalina", macos_max="Monterey",
        ),
        HwConfig(
            key="desktop_gigabyte_z87x_oc_force",
            category="desktop_intel",
            title="Gigabyte GA-Z87X-OC Force · i7-4770K + HD 7770",
            title_en="Gigabyte GA-Z87X-OC Force · i7-4770K + HD 7770",
            cpu="Intel Core i7-4770K (Haswell, 4 ядра)",
            gpu="HD Graphics 4600 (iGPU) + Radeon HD 7770 (dGPU)",
            macos="Catalina 10.15 – Monterey 12",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC"),
            quirks=("Kernel: AppleCpuPmCfgLock, AppleXcpmCfgLock",),
            note="Сборка chriswayg для Gigabyte GA-Z87X-OC Force: i7-4770K, "
                 "Radeon HD 7770, 32 ГБ DDR3. Автор сообщает о Ventura; штатный "
                 "потолок Haswell — Monterey, более новые версии требуют OCLP. "
                 "Работают звук, видео, USB, NVRAM и один Ethernet; второй порт "
                 "и встроенный Wi-Fi не проверялись.",
            note_en="chriswayg build for the Gigabyte GA-Z87X-OC Force: "
                    "i7-4770K, Radeon HD 7770, 32 GB DDR3. The author reports "
                    "running Ventura; Haswell is officially supported up to "
                    "Monterey, newer versions need OCLP. Audio, video, USB, "
                    "NVRAM and one Ethernet port work; the second port and "
                    "on-board Wi-Fi were not tested.",
            sources=("github_chriswayg", "oc_guide", "gpu_amd"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=4, platform="desktop",
            igpu="0412", dgpu="",
            macos_min="Catalina", macos_max="Monterey",
        ),
        HwConfig(
            key="desktop_gigabyte_ep45_ud3l",
            category="desktop_intel",
            title="Gigabyte GA-EP45-UD3L · Core 2 Quad Q9400 + GTX 660 Ti",
            title_en="Gigabyte GA-EP45-UD3L · Core 2 Quad Q9400 + GTX 660 Ti",
            cpu="Intel Core 2 Quad Q9400 (Yorkfield, 4 ядра)",
            gpu="GeForce GTX 660 Ti (dGPU)",
            macos="High Sierra 10.13 – High Sierra 10.13",
            status="limited",
            kexts=("FakeSMC", "Lilu", "WhateverGreen", "AppleALC", "RealtekRTL8111"),
            ssdts=("SSDT-EC",),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Сборка chriswayg для LGA775: Gigabyte GA-EP45-UD3L, Core 2 Quad "
                 "Q9400, GeForce GTX 660 Ti. OpenCore 0.5.2–0.5.4, macOS High "
                 "Sierra 10.13.6 с Nvidia Web Drivers. Работают звук, видео, "
                 "Ethernet, USB, NVRAM; сон не работает, перезагрузка зависает "
                 "на экране. Wi-Fi нет.",
            note_en="chriswayg build for LGA775: Gigabyte GA-EP45-UD3L, Core 2 "
                    "Quad Q9400, GeForce GTX 660 Ti. OpenCore 0.5.2–0.5.4, "
                    "macOS High Sierra 10.13.6 with Nvidia Web Drivers. Audio, "
                    "video, Ethernet, USB and NVRAM work; sleep is broken and "
                    "reboot gets stuck. No Wi-Fi.",
            sources=("github_chriswayg", "oc_guide", "gpu_nvidia"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=0, platform="desktop",
            igpu="", dgpu="",
            macos_min="High Sierra", macos_max="High Sierra",
        ),
        HwConfig(
            key="desktop_gigabyte_b360m_aorus_pro",
            category="desktop_intel",
            title="Gigabyte B360 M Aorus Pro · i5-9400 + UHD 630 / R9 280X",
            title_en="Gigabyte B360 M Aorus Pro · i5-9400 + UHD 630 / R9 280X",
            cpu="Intel Core i5-9400 (Coffee Lake, 6 ядер)",
            gpu="UHD Graphics 630 (iGPU) + Radeon R9 280X (dGPU)",
            macos="Monterey 12 – Sequoia 15",
            status="native",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "AirportBrcmFixup"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("USB-карта обязательна",),
            note="Сборка chriswayg для Gigabyte B360 M Aorus Pro: i5-9400, iGPU "
                 "UHD 630 и Sapphire Radeon Toxic R9 280X, звук ALC892, Ethernet "
                 "Intel I219-V, Wi-Fi Fenvi FV-T919 (BCM94360CD). Проверено "
                 "обновлением Monterey → Ventura → Sequoia 15.1 с OpenCore 1.0.2; "
                 "работают звук, видео, Wi-Fi/Bluetooth, USB и сон.",
            note_en="chriswayg build for the Gigabyte B360 M Aorus Pro: i5-9400, "
                    "UHD 630 iGPU and Sapphire Radeon Toxic R9 280X, ALC892 "
                    "audio, Intel I219-V Ethernet, Fenvi FV-T919 (BCM94360CD) "
                    "Wi-Fi. Verified through Monterey → Ventura → Sequoia 15.1 "
                    "with OpenCore 1.0.2; audio, video, Wi-Fi/Bluetooth, USB and "
                    "sleep work.",
            sources=("github_chriswayg", "oc_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=9, platform="desktop",
            igpu="3E92", dgpu="",
            macos_min="Monterey", macos_max="Sequoia",
        ),
        HwConfig(
            key="desktop_gigabyte_b460m_aorus_pro",
            category="desktop_intel",
            title="Gigabyte B460 M Aorus Pro · i9-10900 + UHD 630",
            title_en="Gigabyte B460 M Aorus Pro · i9-10900 + UHD 630",
            cpu="Intel Core i9-10900 (Comet Lake, 10 ядер)",
            gpu="UHD Graphics 630 (iGPU), GeForce GTX 1650 Super отключена",
            macos="Big Sur 11 – Sequoia 15",
            status="native",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("USB-карта обязательна", "DeviceProperties: ig-platform-id 0x9BC50003"),
            note="Сборка chriswayg для Gigabyte B460 M Aorus Pro: i9-10900, 16 ГБ, "
                 "iGPU UHD 630, дискретная GTX 1650 Super отключена. Звук ALC1200, "
                 "Ethernet Intel, OpenCore 0.7.8; автор проверял macOS Monterey "
                 "12.2.1, штатно Comet Lake поддерживается до Sequoia (Tahoe в "
                 "источнике не проверялся). Работают два монитора DP/HDMI, звук, "
                 "Ethernet, все USB; буст в Windows — отдельно.",
            note_en="chriswayg build for the Gigabyte B460 M Aorus Pro: i9-10900, "
                    "16 GB, UHD 630 iGPU, GTX 1650 Super disabled. ALC1200 audio, "
                    "Intel Ethernet, OpenCore 0.7.8; the author tested macOS "
                    "Monterey 12.2.1, while Comet Lake is officially supported "
                    "up to Sequoia (Tahoe was not tested in the source). Two "
                    "DP/HDMI monitors, audio, Ethernet and all USB ports work.",
            sources=("github_chriswayg", "oc_guide", "gpu_guide", "applealc_codecs"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="",
            macos_min="Big Sur", macos_max="Sequoia",
        ),
        HwConfig(
            key="laptop_acer_aspire_4741",
            category="laptop",
            title="Acer Aspire 4741 · i3-330M + HD Graphics",
            title_en="Acer Aspire 4741 · i3-330M + HD Graphics",
            cpu="Intel Core i3-330M (Arrandale, 2 ядра)",
            gpu="Intel HD Graphics (Arrandale, 1-е поколение)",
            macos="High Sierra 10.13 – High Sierra 10.13",
            status="limited",
            kexts=("FakeSMC", "VoodooPS2Controller", "VoodooHDA", "BCM5722D",
                   "ACPIBatteryManager"),
            ssdts=("SSDT-EC",),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Старая сборка chriswayg для Acer Aspire 4741-332G25Mn: Core "
                 "i3-330M (Arrandale), Intel HD Graphics, звук ALC272 через "
                 "VoodooHDA, Ethernet Broadcom BCM57780 через BCM5722D, Wi-Fi не "
                 "проверялся. OpenCore, macOS High Sierra 10.13; потолок "
                 "платформы Arrandale — High Sierra.",
            note_en="Legacy chriswayg build for the Acer Aspire 4741-332G25Mn: "
                    "Core i3-330M (Arrandale), Intel HD Graphics, ALC272 audio "
                    "via VoodooHDA, Broadcom BCM57780 Ethernet via BCM5722D, "
                    "Wi-Fi untested. OpenCore, macOS High Sierra 10.13; "
                    "Arrandale is limited to High Sierra.",
            sources=("github_chriswayg", "laptop_guide", "oc_guide"),
            url="https://github.com/chriswayg/hackintosh-opencore",
            vendor="intel", generation=1, platform="laptop",
            igpu="0046", dgpu="",
            macos_min="High Sierra", macos_max="High Sierra",
        ),
        # --- quynkk5/Hackintosh-List -----------------------------------------
        HwConfig(
            key="laptop_acer_aspire_s3_391",
            category="laptop",
            title="Acer Aspire S3-391 · i3-3317U + HD 4000",
            title_en="Acer Aspire S3-391 · i3-3317U + HD 4000",
            cpu="Intel Core i3-3317U (Ivy Bridge, 2 ядра)",
            gpu="HD Graphics 4000 (iGPU)",
            macos="High Sierra 10.13 – Catalina 10.15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Ноутбук Acer Aspire S3-391 (Ivy Bridge): Core i3-3317U, HD "
                 "4000, Wi-Fi AR9462 (Atheros) + Bluetooth AR3xxx, звук ALC296. "
                 "Сборка quynkk5 на Clover; по Readme работают macOS 10.13.6 – "
                 "10.15.7, QE/CI, яркость, звук, микрофон и наушники.",
            note_en="Acer Aspire S3-391 laptop (Ivy Bridge): Core i3-3317U, "
                    "HD 4000, AR9462 (Atheros) Wi-Fi + AR3xxx Bluetooth, "
                    "ALC296 audio. quynkk5 Clover build; the Readme reports "
                    "macOS 10.13.6 – 10.15.7, QE/CI, brightness, audio, mic "
                    "and headphones working.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=3, platform="laptop",
            igpu="0166", dgpu="",
            macos_min="High Sierra", macos_max="Catalina",
        ),
        HwConfig(
            key="laptop_dell_inspiron_3521",
            category="laptop",
            title="Dell Inspiron 3521 · i3-3217U + HD 4000",
            title_en="Dell Inspiron 3521 · i3-3217U + HD 4000",
            cpu="Intel Core i3-3217U (Ivy Bridge, 2 ядра)",
            gpu="HD Graphics 4000 (iGPU)",
            macos="High Sierra 10.13 – Catalina 10.15",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Dell Inspiron 3521: Core i3-3217U, HD 4000, 8 ГБ DDR3L, звук "
                 "ALC282, Ethernet RTL81xx, Wi-Fi DW1704 (автор рекомендует "
                 "замену). Сборка quynkk5 на Clover R5138; работают QE/CI и "
                 "яркость. Конкретная версия macOS в Readme не указана; Ivy "
                 "Bridge поддерживается до Catalina.",
            note_en="Dell Inspiron 3521: Core i3-3217U, HD 4000, 8 GB DDR3L, "
                    "ALC282 audio, RTL81xx Ethernet, DW1704 Wi-Fi (the author "
                    "recommends replacing it). quynkk5 Clover R5138 build; "
                    "QE/CI and brightness work. The exact macOS version is "
                    "not stated in the Readme; Ivy Bridge is supported up to "
                    "Catalina.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=3, platform="laptop",
            igpu="0166", dgpu="",
            macos_min="High Sierra", macos_max="Catalina",
        ),
        HwConfig(
            key="laptop_dell_inspiron_3542",
            category="laptop",
            title="Dell Inspiron 3542 · i3-4010U + HD 4400",
            title_en="Dell Inspiron 3542 · i3-4010U + HD 4400",
            cpu="Intel Core i3-4010U (Haswell, 2 ядра)",
            gpu="HD Graphics 4400 (iGPU)",
            macos="High Sierra 10.13 – Monterey 12",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Dell Inspiron 3542: Core i3-4010U, HD 4400, 8 ГБ DDR3L, звук "
                 "ALC255, Ethernet RTL81xx, Wi-Fi DW1506 (автор отмечает низкую "
                 "скорость и советует замену). Сборка quynkk5 на OpenCore "
                 "0.7.1; аудит EFI: 1 ошибка и 4 предупреждения. Haswell "
                 "поддерживается до Monterey.",
            note_en="Dell Inspiron 3542: Core i3-4010U, HD 4400, 8 GB DDR3L, "
                    "ALC255 audio, RTL81xx Ethernet, DW1506 Wi-Fi (the author "
                    "notes poor speed and suggests a replacement). quynkk5 "
                    "OpenCore 0.7.1 build; EFI audit: 1 error and 4 warnings. "
                    "Haswell is supported up to Monterey.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=4, platform="laptop",
            igpu="0416", dgpu="",
            macos_min="High Sierra", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_dell_latitude_e5540",
            category="laptop",
            title="Dell Latitude E5540 · i3-4010U + HD 4400",
            title_en="Dell Latitude E5540 · i3-4010U + HD 4400",
            cpu="Intel Core i3-4010U (Haswell)",
            gpu="Intel HD Graphics 4400",
            macos="High Sierra 10.13 – Monterey 12",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Dell Latitude E5540: Core i3-4010U, HD 4400, 12 ГБ DDR3L, "
                 "Wi-Fi Intel AC 7260 (нужен itlwm или замена). Сборка quynkk5 "
                 "на Clover R5138; работают QE/CI, дисплей 1366×768 и яркость. "
                 "Haswell поддерживается до Monterey.",
            note_en="Dell Latitude E5540: Core i3-4010U, HD 4400, 12 GB DDR3L, "
                    "Intel AC 7260 Wi-Fi (needs itlwm or replacement). quynkk5 "
                    "Clover R5138 build; QE/CI, 1366×768 display and brightness "
                    "work. Haswell is supported up to Monterey.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=4, platform="laptop",
            igpu="0416", dgpu="",
            macos_min="High Sierra", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_dell_latitude_e5550",
            category="laptop",
            title="Dell Latitude E5550 · i3-5010U + HD 5500",
            title_en="Dell Latitude E5550 · i3-5010U + HD 5500",
            cpu="Intel Core i3-5010U (Broadwell, 2 ядра)",
            gpu="HD Graphics 5500 (iGPU)",
            macos="High Sierra 10.13 – Monterey 12",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Dell Latitude E5550: Core i3-5010U (Broadwell), HD 5500, 8 ГБ "
                 "DDR3L, Wi-Fi Intel AC 7265. В архиве quynkk5 два варианта — "
                 "OpenCore 0.7.3 и Clover 5138; аудит OpenCore-EFI: 2 ошибки и "
                 "3 предупреждения. По Readme работают QE/CI, яркость и сон; "
                 "Broadwell поддерживается до Monterey.",
            note_en="Dell Latitude E5550: Core i3-5010U (Broadwell), HD 5500, "
                    "8 GB DDR3L, Intel AC 7265 Wi-Fi. The quynkk5 archive "
                    "ships both OpenCore 0.7.3 and Clover 5138; the OpenCore "
                    "EFI audit reports 2 errors and 3 warnings. The Readme "
                    "lists QE/CI, brightness and sleep working; Broadwell is "
                    "supported up to Monterey.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=5, platform="laptop",
            igpu="1626", dgpu="",
            macos_min="High Sierra", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_dell_latitude_e6410",
            category="laptop",
            title="Dell Latitude E6410 · i5-540M + NVS 3100M",
            title_en="Dell Latitude E6410 · i5-540M + NVS 3100M",
            cpu="Intel Core i5-540M (Arrandale, 2 ядра)",
            gpu="NVIDIA NVS 3100M (dGPU, не поддерживается macOS)",
            macos="High Sierra 10.13 – High Sierra 10.13",
            status="limited",
            kexts=("FakeSMC", "VoodooPS2Controller", "ACPIBatteryManager"),
            ssdts=("SSDT-EC",),
            quirks=("Kernel: AppleCpuPmCfgLock",),
            note="Dell Latitude E6410: Core i5-540M (Arrandale), NVIDIA NVS "
                 "3100M, 4 ГБ DDR3, Wi-Fi Intel Centrino 6235. Сборка quynkk5 "
                 "на Clover; в Readme прямо сказано, что EFI не завершён, часть "
                 "устройств не работает. Потолок Arrandale — High Sierra.",
            note_en="Dell Latitude E6410: Core i5-540M (Arrandale), NVIDIA NVS "
                    "3100M, 4 GB DDR3, Intel Centrino 6235 Wi-Fi. quynkk5 "
                    "Clover build; the Readme explicitly marks the EFI as "
                    "incomplete with some devices not working. Arrandale is "
                    "limited to High Sierra.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=1, platform="laptop",
            igpu="", dgpu="",
            macos_min="High Sierra", macos_max="High Sierra",
        ),
        HwConfig(
            key="laptop_dell_vostro_3578",
            category="laptop",
            title="Dell Vostro 3578 · i5-8250U + UHD 620",
            title_en="Dell Vostro 3578 · i5-8250U + UHD 620",
            cpu="Intel Core i5-8250U (Kaby Lake-R, 4 ядра)",
            gpu="UHD Graphics 620 (iGPU), Radeon 520 отключена",
            macos="High Sierra 10.13 – Monterey 12",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Dell Vostro 3578: Core i5-8250U, UHD 620, 8 ГБ DDR3L, Wi-Fi "
                 "Intel AC3165, AMD Radeon 520 отключена через SSDT. Сборка "
                 "quynkk5 на OpenCore 0.7.2 (2021); работают QE/CI, дисплей "
                 "1920×1080, яркость и индикатор батареи. Kaby Lake-R штатно "
                 "поддерживается до Sequoia, но в источнике более новые версии "
                 "не проверялись.",
            note_en="Dell Vostro 3578: Core i5-8250U, UHD 620, 8 GB DDR3L, "
                    "Intel AC3165 Wi-Fi, AMD Radeon 520 disabled via SSDT. "
                    "quynkk5 OpenCore 0.7.2 build (2021); QE/CI, the "
                    "1920×1080 display, brightness and battery status work. "
                    "Kaby Lake-R is officially supported up to Sequoia, but "
                    "newer versions were not tested in the source.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide", "itlwm_compat"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=8, platform="laptop",
            igpu="5917", dgpu="",
            macos_min="High Sierra", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_sony_vaio_sve14122cvb",
            category="laptop",
            title="Sony VAIO SVE14122CVB · i3-3110M + HD 4000",
            title_en="Sony VAIO SVE14122CVB · i3-3110M + HD 4000",
            cpu="Intel Core i3-3110M (Ivy Bridge, 2 ядра)",
            gpu="HD Graphics 4000 (iGPU)",
            macos="Mojave 10.14 – Catalina 10.15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Sony VAIO SVE14122CVB: Core i3-3110M, HD 4000, 6 ГБ DDR3, "
                 "Wi-Fi AR9485WEG + Bluetooth AR3012. Сборка quynkk5 на Clover; "
                 "в источнике указаны Mojave и Catalina (10.14–10.15), "
                 "работают QE/CI, яркость и индикатор батареи.",
            note_en="Sony VAIO SVE14122CVB: Core i3-3110M, HD 4000, 6 GB "
                    "DDR3, AR9485WEG Wi-Fi + AR3012 Bluetooth. quynkk5 Clover "
                    "build; the source lists Mojave and Catalina (10.14–10.15), "
                    "with QE/CI, brightness and battery status working.",
            sources=("github_quynkk5", "laptop_guide", "oc_guide"),
            url="https://github.com/quynkk5/Hackintosh-List",
            vendor="intel", generation=3, platform="laptop",
            igpu="0166", dgpu="",
            macos_min="Mojave", macos_max="Catalina",
        ),
        # --- RockJesus/Alienware-Hackintosh-Apple-MacOS ----------------------
        HwConfig(
            key="laptop_alienware_area51m_r2",
            category="laptop",
            title="Alienware Area 51M R2 · i9-10900K + RX 5700M",
            title_en="Alienware Area 51M R2 · i9-10900K + RX 5700M",
            cpu="Intel Core i9-10900K (Comet Lake, 10 ядер)",
            gpu="UHD Graphics 630 (iGPU) + Radeon RX 5700M (dGPU)",
            macos="Big Sur 11 – Big Sur 11",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "RealtekRTL8111", "RealtekCardReader"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("SSDT-PNLF / патч подсветки только для Big Sur",),
            note="Alienware Area 51M R2 по сборке RockJesus: i9-10900K, UHD 630, "
                 "Radeon RX 5700M, звук ALC215, Wi-Fi заменена на BCM94352Z. "
                 "Автор работает на Big Sur 11.5.2 и предупреждает, что Monterey "
                 "ломает патч подсветки экрана; звук, картридер, тачпад и "
                 "большинство функций заведены, сон/Thunderbolt не проверялись.",
            note_en="Alienware Area 51M R2 from the RockJesus collection: "
                    "i9-10900K, UHD 630, Radeon RX 5700M, ALC215 audio, Wi-Fi "
                    "replaced with BCM94352Z. The author runs Big Sur 11.5.2 "
                    "and warns that Monterey breaks the backlight patch; "
                    "audio, card reader, trackpad and most features work, "
                    "sleep/Thunderbolt were not tested.",
            sources=("github_rockjesus", "laptop_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/RockJesus/Alienware-Hackintosh-Apple-MacOS",
            vendor="intel", generation=10, platform="laptop",
            igpu="9BC5", dgpu="",
            macos_min="Big Sur", macos_max="Big Sur",
        ),
        HwConfig(
            key="desktop_alienware_aurora_r11",
            category="desktop_intel",
            title="Alienware Aurora R11 · i9-10900KF + RX 580",
            title_en="Alienware Aurora R11 · i9-10900KF + RX 580",
            cpu="Intel Core i9-10900KF (Comet Lake, 10 ядер)",
            gpu="Radeon RX 580 (dGPU) / UHD 630 (iGPU)",
            macos="Big Sur 11 – Sequoia 15",
            status="native",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "RadeonSensor", "SMCRadeonGPU"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("USB-карта обязательна",),
            note="Alienware Aurora R11 по сборке RockJesus: i9-10900KF, 32 ГБ "
                 "DDR4, Sapphire RX 580 8GB, Wi-Fi BCM94360NG (штатная Killer "
                 "AX1650 не работала). OpenCore; по README всё работает, "
                 "NVMe — Samsung 970 EVO Plus (Hynix не определялся). Comet "
                 "Lake штатно поддерживается до Sequoia.",
            note_en="Alienware Aurora R11 from the RockJesus collection: "
                    "i9-10900KF, 32 GB DDR4, Sapphire RX 580 8GB, BCM94360NG "
                    "Wi-Fi (the stock Killer AX1650 did not work). OpenCore; "
                    "per the README everything works, the NVMe drive is a "
                    "Samsung 970 EVO Plus (Hynix was not detected). Comet "
                    "Lake is officially supported up to Sequoia.",
            sources=("github_rockjesus", "oc_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/RockJesus/Alienware-Hackintosh-Apple-MacOS",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="67DF",
            macos_min="Big Sur", macos_max="Sequoia",
        ),
        HwConfig(
            key="laptop_alienware_m15_r1",
            category="laptop",
            title="Alienware m15 R1 · i7-8750H + UHD 630",
            title_en="Alienware m15 R1 · i7-8750H + UHD 630",
            cpu="Intel Core i7-8750H (Coffee Lake-H, 6 ядер)",
            gpu="UHD Graphics 630 (iGPU), RTX 2060 отключена",
            macos="High Sierra 10.13 – Sequoia 15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "VoodooI2C", "VoodooI2CHID",
                   "SMCBatteryManager", "AtherosE2200Ethernet"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Alienware m15 R1 по сборке RockJesus: i7-8750H, UHD 630, "
                 "RTX 2060 отключена через -wegnoegpu, Killer E2500, звук "
                 "ALC289, Wi-Fi Killer AC-1550 (9260NGW). Автор проверял macOS "
                 "Mojave 10.14.6 с OpenCore 0.7.5; работают Wi-Fi, Bluetooth, "
                 "звук, камера. Платформа Coffee Lake-H поддерживается до Sequoia.",
            note_en="Alienware m15 R1 from the RockJesus collection: i7-8750H, "
                    "UHD 630, RTX 2060 disabled via -wegnoegpu, Killer E2500, "
                    "ALC289 audio, Killer AC-1550 (9260NGW) Wi-Fi. The author "
                    "tested macOS Mojave 10.14.6 with OpenCore 0.7.5; Wi-Fi, "
                    "Bluetooth, audio and camera work. Coffee Lake-H is "
                    "supported up to Sequoia.",
            sources=("github_rockjesus", "laptop_guide", "atheros_e2200", "applealc_codecs"),
            url="https://github.com/RockJesus/Alienware-Hackintosh-Apple-MacOS",
            vendor="intel", generation=8, platform="laptop",
            igpu="3E9B", dgpu="",
            macos_min="High Sierra", macos_max="Sequoia",
        ),
        HwConfig(
            key="desktop_alienware_x51_r2",
            category="desktop_intel",
            title="Alienware X51 R2 · i7-4790 + HD 4600",
            title_en="Alienware X51 R2 · i7-4790 + HD 4600",
            cpu="Intel Core i7-4790 (Haswell, 4 ядра)",
            gpu="HD Graphics 4600 (iGPU)",
            macos="Big Sur 11 – Ventura 13",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "RealtekRTL8111", "AirportItlwm", "IntelBluetoothFirmware",
                   "BlueToolFixup"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("boot-args: -wegnoegpu",),
            note="Alienware X51 R2 по сборке RockJesus (Zemyoro): i7-4790 "
                 "(Haswell), iGPU, Ethernet Realtek RTL8111, Wi-Fi Intel AX210. "
                 "В репозитории есть выпуски с OpenCore 0.8.6 под Ventura и "
                 "iMac18,1, а также под Big Sur и ниже. Штатный потолок "
                 "Haswell — Monterey; Ventura требует OCLP/патчей.",
            note_en="Alienware X51 R2 from the RockJesus collection (Zemyoro): "
                    "i7-4790 (Haswell), iGPU, Realtek RTL8111 Ethernet, Intel "
                    "AX210 Wi-Fi. The repository provides OpenCore 0.8.6 "
                    "releases for Ventura (iMac18,1) and for Big Sur and "
                    "older. Haswell is officially supported up to Monterey; "
                    "Ventura requires OCLP/patches.",
            sources=("github_rockjesus", "oc_guide", "gpu_guide", "itlwm_compat"),
            url="https://github.com/RockJesus/Alienware-Hackintosh-Apple-MacOS",
            vendor="intel", generation=4, platform="desktop",
            igpu="0412", dgpu="",
            macos_min="Big Sur", macos_max="Ventura",
        ),
        # --- CharlesCCC/OC-Hackintosh-Builds --------------------------------
        HwConfig(
            key="desktop_asus_prime_z490_a",
            category="desktop_intel",
            title="ASUS Prime Z490-A · i9-10850K + RX 580 / RX 6600 XT",
            title_en="ASUS Prime Z490-A · i9-10850K + RX 580 / RX 6600 XT",
            cpu="Intel Core i9-10850K (Comet Lake, 10 ядер)",
            gpu="Radeon RX 580 / RX 6600 XT (dGPU) + UHD 630 (iGPU)",
            macos="Big Sur 11 – Monterey 12",
            status="native",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "AirportBrcmFixup"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("SMBIOS: iMac20,2", "iGPU в headless-режиме"),
            note="Сборка CharlesCCC для ASUS Prime Z490-A: i9-10850K, 64 ГБ, "
                 "RX 580 (позже RX 6600 XT), Wi-Fi BCM43602CS. OpenCore 0.8.3, "
                 "обновлено до macOS Monterey 12.3.1; работают iServices, звук "
                 "(3.5 мм и HDMI/DP), Bluetooth/Wi-Fi, ускорение GPU, DRM. "
                 "iGPU переведён в headless-режим, Magic Trackpad 2 по USB "
                 "работает, беспроводной — с задержками.",
            note_en="CharlesCCC build for the ASUS Prime Z490-A: i9-10850K, "
                    "64 GB RAM, RX 580 (later RX 6600 XT), BCM43602CS Wi-Fi. "
                    "OpenCore 0.8.3, updated to macOS Monterey 12.3.1; "
                    "iServices, audio (3.5 mm and HDMI/DP), Bluetooth/Wi-Fi, "
                    "GPU acceleration and DRM work. The iGPU runs headless; "
                    "the Magic Trackpad 2 works over USB but is laggy wirelessly.",
            sources=("github_charlesccc", "oc_guide", "gpu_amd", "wireless_guide"),
            url="https://github.com/CharlesCCC/Asus-Prime-Z490-A-OpenCore-Hackintosh",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="67DF",
            macos_min="Big Sur", macos_max="Monterey",
        ),
        HwConfig(
            key="desktop_gigabyte_z490_vision_g",
            category="desktop_intel",
            title="Gigabyte Z490 Vision G · i9-10900 + RX 580 8GB",
            title_en="Gigabyte Z490 Vision G · i9-10900 + RX 580 8GB",
            cpu="Intel Core i9-10900 (Comet Lake, 10 ядер)",
            gpu="Radeon RX 580 8GB (dGPU) + UHD 630 (iGPU)",
            macos="Catalina 10.15 – Big Sur 11",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "FakePCIID", "FakePCIID_Intel_HDMI_Audio"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("SMBIOS: iMac20,2", "Intel I225-V: device-id 0x15F2 через FakePCIID"),
            note="Сборка samuel21119 для Gigabyte Z490 Vision G: i9-10900 "
                 "(locked), 32 ГБ, MSI RX 580 8GB, Fenvi T919, звук ALC1220-V "
                 "(layout-id 7), Ethernet Intel I225-V 2.5Gb (через FakePCIID), "
                 "SMBIOS iMac20,2. OpenCore 0.6.6; автор проверил Catalina "
                 "10.15.5–10.15.7 и Big Sur (без DRM в Safari). iGPU работает "
                 "в headless-режиме, все USB-порты и HDMI/4K проверены.",
            note_en="samuel21119 build for the Gigabyte Z490 Vision G: "
                    "i9-10900 (locked), 32 GB RAM, MSI RX 580 8GB, Fenvi T919, "
                    "ALC1220-V audio (layout-id 7), Intel I225-V 2.5Gb Ethernet "
                    "(via FakePCIID), SMBIOS iMac20,2. OpenCore 0.6.6; the "
                    "author tested Catalina 10.15.5–10.15.7 and Big Sur (no "
                    "Safari DRM). The iGPU runs headless; all USB ports and "
                    "HDMI/4K output were verified.",
            sources=("github_charlesccc", "oc_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/samuel21119/Intel-i9-10900-Gigabyte-Z490-Vision-G-Hackintosh",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="67DF",
            macos_min="Catalina", macos_max="Big Sur",
        ),
        HwConfig(
            key="desktop_gigabyte_z490_vision_d",
            category="desktop_intel",
            title="Gigabyte Z490 Vision D · i9-10900K + RX 5700 XT / W5500",
            title_en="Gigabyte Z490 Vision D · i9-10900K + RX 5700 XT / W5500",
            cpu="Intel Core i9-10900K (Comet Lake, 10 ядер)",
            gpu="Radeon RX 5700 XT / Radeon Pro W5500 (dGPU) + UHD 630 (iGPU)",
            macos="Catalina 10.15 – Big Sur 11",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "FakePCIID", "FakePCIID_Intel_HDMI_Audio"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("SMBIOS: iMac20,2 или iMacPro1,1", "Thunderbolt 3: hot-plug"),
            note="Сборка SchmockLord для Gigabyte Z490 Vision D: i9-10900K, "
                 "64 ГБ, дискретная графика Radeon VII / RX 5700 XT / Radeon Pro "
                 "W5500 (eGPU через Thunderbolt 3), звук ALC1220-VB (layout-id 7), "
                 "сеть I219-V + I225-V, Wi-Fi Fenvi T919 (BCM94360CD). OpenCore, "
                 "проверено на Catalina 10.15.6 и Big Sur; работают Thunderbolt "
                 "3 с hot-plug, сон/выключение/перезагрузка. Для Broadcom в "
                 "Sonoma автор описал OCLP-патчи.",
            note_en="SchmockLord build for the Gigabyte Z490 Vision D: "
                    "i9-10900K, 64 GB RAM, discrete Radeon VII / RX 5700 XT / "
                    "Radeon Pro W5500 (eGPU over Thunderbolt 3), ALC1220-VB "
                    "audio (layout-id 7), I219-V + I225-V Ethernet, Fenvi T919 "
                    "(BCM94360CD) Wi-Fi. OpenCore, tested on Catalina 10.15.6 "
                    "and Big Sur; Thunderbolt 3 hot-plug, sleep, shutdown and "
                    "reboot work. The README also describes OCLP patches for "
                    "Broadcom Wi-Fi under Sonoma.",
            sources=("github_charlesccc", "oc_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/SchmockLord/Hackintosh-Intel-i9-10900k-Gigabyte-Z490-Vision-D",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="731F",
            macos_min="Catalina", macos_max="Big Sur",
        ),
        HwConfig(
            key="desktop_asus_prime_z390_a",
            category="desktop_intel",
            title="ASUS PRIME Z390-A · i7-8700 + UHD 630 / RX 580",
            title_en="ASUS PRIME Z390-A · i7-8700 + UHD 630 / RX 580",
            cpu="Intel Core i7-8700 (Coffee Lake, 6 ядер)",
            gpu="UHD Graphics 630 (iGPU) + Radeon RX 580 4GB (dGPU)",
            macos="Catalina 10.15 – Big Sur 11",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
                   "AirportBrcmFixup"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("SMBIOS: iMac19,1", "USB-карта: 15 портов (XhciPortLimit нестабилен)"),
            note="Сборка dhckdgjs для ASUS PRIME Z390-A: i7-8700, UHD 630 + "
                 "Sapphire NITRO RX 580 4GB, звук ALC S1220A, сеть Intel I219V, "
                 "Wi-Fi/Bluetooth BCM94360CS2. OpenCore 0.6.8; автор проверил "
                 "Catalina 10.15.6 и Big Sur 11.3. Карта USB ограничена 15 "
                 "портами (XhciPortLimit на Z390-A нестабилен); для BIOS 1105+ "
                 "в README описан ACPI-патч RTC.",
            note_en="dhckdgjs build for the ASUS PRIME Z390-A: i7-8700, UHD 630 "
                    "+ Sapphire NITRO RX 580 4GB, ALC S1220A audio, Intel I219V "
                    "Ethernet, BCM94360CS2 Wi-Fi/Bluetooth. OpenCore 0.6.8; "
                    "the author tested Catalina 10.15.6 and Big Sur 11.3. The "
                    "USB map is limited to 15 ports (XhciPortLimit is unstable "
                    "on the Z390-A); the README includes an ACPI RTC patch for "
                    "BIOS 1105+.",
            sources=("github_charlesccc", "oc_guide", "gpu_amd", "applealc_codecs"),
            url="https://github.com/dhckdgjs/ASUS-PRIME-Z390-A-HACKINTOSH-iGPU-with-dGPU-UHD630-RX580",
            vendor="intel", generation=8, platform="desktop",
            igpu="3E92", dgpu="67DF",
            macos_min="Catalina", macos_max="Big Sur",
        ),
        HwConfig(
            key="desktop_gigabyte_z490m_gaming_x",
            category="desktop_intel",
            title="Gigabyte Z490M Gaming X · i9-10850K + RX 580",
            title_en="Gigabyte Z490M Gaming X · i9-10850K + RX 580",
            cpu="Intel Core i9-10850K (Comet Lake, 10 ядер)",
            gpu="Radeon RX 580 (dGPU) + UHD 630 (iGPU)",
            macos="Big Sur 11 – Big Sur 11",
            status="native",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("USB-карта обязательна",),
            note="Модель из сводки CharlesCCC (ссылка на тему tonymacx86): "
                 "Gigabyte Z490M Gaming X, i9-10850K, RX 580, OpenCore 0.6.6, "
                 "macOS Big Sur, 4K-вывод. Готовый config.plist в источнике не "
                 "публиковался — карточка собрана по заголовку/описанию темы и "
                 "проверена через нашу матрицу; уточняйте USB-карту и SMBIOS "
                 "по своей системе.",
            note_en="A model from the CharlesCCC summary (linking to a "
                    "tonymacx86 thread): Gigabyte Z490M Gaming X, i9-10850K, "
                    "RX 580, OpenCore 0.6.6, macOS Big Sur, 4K output. No "
                    "config.plist was attached to the source, so this card is "
                    "based on the thread title/description and validated "
                    "through our matrix; verify the USB map and SMBIOS for "
                    "your system.",
            sources=("github_charlesccc", "tonymacx86", "oc_guide", "gpu_amd"),
            url="https://www.tonymacx86.com/threads/success-gigabyte-z490m-gaming-x-i9-10850k-rx580-opencore-0-6-6-4k-big-sur-video-editing.310153/",
            vendor="intel", generation=10, platform="desktop",
            igpu="9BC5", dgpu="67DF",
            macos_min="Big Sur", macos_max="Big Sur",
        ),
        # --- Alienware-Hackintosh/Hackintosh-collection ----------------------
        HwConfig(
            key="laptop_hp_pavilion_15_au028ur",
            category="laptop",
            title="HP Pavilion 15-au028ur · i5-6200U + HD 520",
            title_en="HP Pavilion 15-au028ur · i5-6200U + HD 520",
            cpu="Intel Core i5-6200U (Skylake-U, 2 ядра)",
            gpu="HD Graphics 520 (iGPU), GeForce 940MX отключена",
            macos="Mojave 10.14 – Monterey 12",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu", "Патч NVOP для отключения GeForce 940MX"),
            note="HP Pavilion 15-au028ur из коллекции daliansky: i5-6200U, "
                 "HD Graphics 520, звук ALC295, Ethernet Realtek RTL810x, Wi-Fi "
                 "Realtek RTL8723BE (без поддержки macOS), GeForce 940MX "
                 "отключена патчем NVOP. Сборка Drovosek01 на Clover, "
                 "инструкция под Mojave 10.14.6; замена Wi-Fi на совместимый "
                 "модуль нужна для FaceTime/iMessage/Handoff.",
            note_en="HP Pavilion 15-au028ur from the daliansky collection: "
                    "i5-6200U, HD Graphics 520, ALC295 audio, Realtek RTL810x "
                    "Ethernet, Realtek RTL8723BE Wi-Fi (unsupported by macOS), "
                    "GeForce 940MX disabled via the NVOP patch. Drovosek01 "
                    "Clover build with instructions for Mojave 10.14.6; a "
                    "compatible Wi-Fi module is required for FaceTime/iMessage/"
                    "Handoff.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "applealc_codecs"),
            url="https://github.com/Drovosek01/hackintosh_HP_Pavilion_15-au028ur_i5-6200U",
            vendor="intel", generation=6, platform="laptop",
            igpu="1916", dgpu="",
            macos_min="Mojave", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_hp_probook_430_g6",
            category="laptop",
            title="HP ProBook 430 G6 · i5-8265U + UHD 620",
            title_en="HP ProBook 430 G6 · i5-8265U + UHD 620",
            cpu="Intel Core i5-8265U (Whiskey Lake, 4 ядра / 8 потоков)",
            gpu="UHD Graphics 620 (iGPU)",
            macos="Mojave 10.14 – Big Sur 11",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "VoodooI2C", "SMCBatteryManager",
                   "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("SMBIOS: MacBookPro15,2", "USB-карта обязательна"),
            note="HP ProBook 430 G6 из коллекции daliansky: i5-8265U, UHD "
                 "Graphics 620, звук ALC236, Wi-Fi (заменён на совместимый). "
                 "Сборка YGQ8988 с вариантами Clover для Mojave/Catalina и "
                 "OpenCore для macOS 11.1 (Big Sur). Config OpenCore проверен "
                 "через intake (SMBIOS MacBookPro15,2, 23 кекса); в README "
                 "заявлены Mojave 10.14.6 и Catalina 10.15.6.",
            note_en="HP ProBook 430 G6 from the daliansky collection: "
                    "i5-8265U, UHD Graphics 620, ALC236 audio, Wi-Fi replaced "
                    "with a compatible card. YGQ8988 build with Clover "
                    "variants for Mojave/Catalina and an OpenCore variant for "
                    "macOS 11.1 (Big Sur). The OpenCore config was checked "
                    "with intake (SMBIOS MacBookPro15,2, 23 kexts); the README "
                    "lists Mojave 10.14.6 and Catalina 10.15.6.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "itlwm_compat", "applealc_codecs"),
            url="https://github.com/YGQ8988/HP-ProBook430G6",
            vendor="intel", generation=8, platform="laptop",
            igpu="3EA0", dgpu="",
            macos_min="Mojave", macos_max="Big Sur",
        ),
        HwConfig(
            key="laptop_asus_fx504ge",
            category="laptop",
            title="ASUS FX504GE-ES72 · i7-8750H + UHD 630",
            title_en="ASUS FX504GE-ES72 · i7-8750H + UHD 630",
            cpu="Intel Core i7-8750H (Coffee Lake-H, 6 ядер)",
            gpu="UHD Graphics 630 (iGPU)",
            macos="Mojave 10.14 – Sequoia 15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "AirportBrcmFixup", "BrcmFirmwareData", "BrcmPatchRAM3",
                   "VoodooPS2Controller", "SMCBatteryManager"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("SMBIOS: MacBookPro15,2", "SSDT-DDGPU отключает NVIDIA"),
            note="ASUS FX504GE-ES72 из коллекции daliansky: i7-8750H, UHD 630, "
                 "звук ALC255 (AppleALC layout 3), Wi-Fi/Bluetooth DW1560 "
                 "(BCM94352Z), NVIDIA отключается через SSDT-DDGPU. Сборка "
                 "MegaStood; в репозитории есть Clover и OpenCore 0.72/0.75, "
                 "автор проверял Mojave 10.14.6 (BIOS 318). OpenCore-конфиг "
                 "проверен через intake (SMBIOS MacBookPro15,2, 25 кекстов).",
            note_en="ASUS FX504GE-ES72 from the daliansky collection: "
                    "i7-8750H, UHD 630, ALC255 audio (AppleALC layout 3), "
                    "DW1560 (BCM94352Z) Wi-Fi/Bluetooth, NVIDIA disabled via "
                    "SSDT-DDGPU. MegaStood build; the repository contains "
                    "Clover and OpenCore 0.72/0.75 configs, and the author "
                    "tested Mojave 10.14.6 (BIOS 318). The OpenCore config was "
                    "checked with intake (SMBIOS MacBookPro15,2, 25 kexts).",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "applealc_codecs", "wireless_guide"),
            url="https://github.com/MegaStood/Hackintosh-FX504GE-ES72",
            vendor="intel", generation=8, platform="laptop",
            igpu="3E9B", dgpu="",
            macos_min="Mojave", macos_max="Sequoia",
        ),
        HwConfig(
            key="laptop_asus_zenbook_ux330uak",
            category="laptop",
            title="ASUS ZenBook UX330UAK · i5-7200U + HD 620",
            title_en="ASUS ZenBook UX330UAK · i5-7200U + HD 620",
            cpu="Intel Core i5-7200U (Kaby Lake, 2 ядра)",
            gpu="HD Graphics 620 (iGPU)",
            macos="Mojave 10.14 – Ventura 13",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "AirportBrcmFixup", "BrcmFirmwareData", "BrcmPatchRAM3",
                   "VoodooPS2Controller", "SMCBatteryManager"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("SMBIOS: MacBookPro14,1",),
            note="ASUS ZenBook UX330UAK из коллекции daliansky: i5-7200U, "
                 "HD Graphics 620 (0x5916), Wi-Fi заменена на Broadcom DW1560. "
                 "Сборка Rybo713 на Clover, протестирована macOS Mojave "
                 "10.14.3–10.14.6 (BIOS 311); работают звук, Wi-Fi, SD-картридер "
                 "(после замены модуля). В README отмечена проблема с "
                 "Bluetooth после сна.",
            note_en="ASUS ZenBook UX330UAK from the daliansky collection: "
                    "i5-7200U, HD Graphics 620 (0x5916), Wi-Fi replaced with "
                    "Broadcom DW1560. Rybo713 Clover build tested on macOS "
                    "Mojave 10.14.3–10.14.6 (BIOS 311); audio, Wi-Fi and the "
                    "SD card reader work (after replacing the module). The "
                    "README notes a Bluetooth issue after sleep.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "wireless_guide"),
            url="https://github.com/Rybo713/UX330UA-macOS",
            vendor="intel", generation=7, platform="laptop",
            igpu="5916", dgpu="",
            macos_min="Mojave", macos_max="Ventura",
        ),
        HwConfig(
            key="laptop_dell_latitude_e5470",
            category="laptop",
            title="Dell Latitude E5470 · i7-6820HQ + HD 530",
            title_en="Dell Latitude E5470 · i7-6820HQ + HD 530",
            cpu="Intel Core i7-6820HQ (Skylake-H, 4 ядра)",
            gpu="HD Graphics 530 (iGPU)",
            macos="Catalina 10.15 – Monterey 12",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "AirportBrcmFixup",
                   "BrcmFirmwareData", "BrcmPatchRAM3"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("USB-карта обязательна",),
            note="Dell Latitude E5470 из коллекции daliansky: i7-6820HQ, "
                 "HD Graphics 530, Wi-Fi DW1820A, Clover 5103. Автор проверил "
                 "macOS Catalina 10.15.3 (BIOS 1.21.6, BIOS Lock снят, DVMT "
                 "96 МБ). Модель добавлена по Readme/конфигу Clover; "
                 "параметры macOS ограничены потолком Skylake — Monterey.",
            note_en="Dell Latitude E5470 from the daliansky collection: "
                    "i7-6820HQ, HD Graphics 530, DW1820A Wi-Fi, Clover 5103. "
                    "The author tested macOS Catalina 10.15.3 (BIOS 1.21.6, "
                    "BIOS Lock unlocked, DVMT 96 MB). The card follows the "
                    "Readme/Clover config; the macOS range is capped by the "
                    "Skylake platform ceiling at Monterey.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "wireless_guide"),
            url="https://github.com/txt1994/dell_latitude5470_i7-6820hq",
            vendor="intel", generation=6, platform="laptop",
            igpu="1916", dgpu="",
            macos_min="Catalina", macos_max="Monterey",
        ),
        HwConfig(
            key="laptop_dell_latitude_e6430",
            category="laptop",
            title="Dell Latitude E6430 · i5-3320M + HD 4000",
            title_en="Dell Latitude E6430 · i5-3320M + HD 4000",
            cpu="Intel Core i5-3320M (Ivy Bridge, 2 ядра)",
            gpu="HD Graphics 4000 (iGPU)",
            macos="Mojave 10.14 – Catalina 10.15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Dell Latitude E6430 из коллекции daliansky: i5-3320M, "
                 "HD Graphics 4000, 16 ГБ DDR3, без дискретной NVIDIA. Сборка "
                 "kinoute на Clover; автор проверил macOS Mojave 10.14.6 "
                 "(BIOS A12): работают звук, тачпад с жестами, USB 3.0, "
                 "веб-камера, Ethernet, Fn-клавиши, батарея, сон, SD-картридер "
                 "и HDMI. Wi-Fi требует замены внутреннего модуля.",
            note_en="Dell Latitude E6430 from the daliansky collection: "
                    "i5-3320M, HD Graphics 4000, 16 GB DDR3, no discrete "
                    "NVIDIA. kinoute Clover build; the author tested macOS "
                    "Mojave 10.14.6 (BIOS A12): audio, trackpad gestures, "
                    "USB 3.0, webcam, Ethernet, Fn keys, battery, sleep, SD "
                    "card reader and HDMI work. Wi-Fi needs a replacement "
                    "internal module.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "wireless_guide"),
            url="https://github.com/kinoute/Hack-Dell-Latitude-E6430",
            vendor="intel", generation=3, platform="laptop",
            igpu="0166", dgpu="",
            macos_min="Mojave", macos_max="Catalina",
        ),
        HwConfig(
            key="laptop_dell_latitude_e7440",
            category="laptop",
            title="Dell Latitude E7440 · i5-4300U + HD 4400",
            title_en="Dell Latitude E7440 · i5-4300U + HD 4400",
            cpu="Intel Core i5-4300U (Haswell, 2 ядра)",
            gpu="HD Graphics 4400 (iGPU)",
            macos="High Sierra 10.13 – Mojave 10.14",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111",
                   "AirportBrcmFixup", "BrcmFirmwareData", "BrcmPatchRAM3"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("boot-args: -wegnoegpu",),
            note="Dell Latitude E7440 из коллекции daliansky: i5-4300U, "
                 "HD Graphics 4400, 16 ГБ DDR3, Broadcom BCM94352HMB "
                 "(DW1550). Сборка ameeno на Clover для BIOS A25; автор пишет "
                 "«работает всё» и указывает High Sierra или Mojave "
                 "(10.13.5+ / 10.14.0–10.14.3). Звук требует alc_fix и "
                 "пересборки кэша kext; готовый скрипт лежит в репозитории.",
            note_en="Dell Latitude E7440 from the daliansky collection: "
                    "i5-4300U, HD Graphics 4400, 16 GB DDR3, Broadcom "
                    "BCM94352HMB (DW1550). ameeno Clover build for BIOS A25; "
                    "the author reports that everything works and lists High "
                    "Sierra or Mojave (10.13.5+ / 10.14.0–10.14.3). Audio "
                    "needs alc_fix and a kext cache rebuild; the repository "
                    "includes the script.",
            sources=("github_alienware_collection", "laptop_guide", "oc_guide",
                     "wireless_guide", "applealc_codecs"),
            url="https://github.com/ameeno/Dell-E7440-Hackintosh",
            vendor="intel", generation=4, platform="laptop",
            igpu="0416", dgpu="",
            macos_min="High Sierra", macos_max="Mojave",
        ),
        # --- Новые конфигурации по аудиту (GPT, декабрь 2026) ---------------
        HwConfig(
            key="intel_z890_ultra7_265k_rx6800xt",
            category="desktop_intel",
            title="Gigabyte Z890 GAMING X WIFI7 · Core Ultra 7 265K + RX 6800 XT",
            title_en="Gigabyte Z890 GAMING X WIFI7 · Core Ultra 7 265K + RX 6800 XT",
            cpu="Intel Core Ultra 7 265K (Arrow Lake, 20 ядер)",
            gpu="Radeon RX 6800 XT (dGPU)",
            macos="Sequoia 15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
                   "RestrictEvents", "NVMeFix", "USBToolBox"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("Arrow Lake; RX 6800 XT как основная графика",
                    "ALC897, Realtek 2.5GbE", "Fenvi T919 / BCM94360CD"),
            note="Z890 GAMING X WIFI7 с Core Ultra 7 265K и RX 6800 XT: "
                 "подтверждённая сборка на Sequoia 15.3.2 (luchina-gabriel); "
                 "звук ALC897, Realtek 2.5GbE, Fenvi T919. Проверить "
                 "SMBIOS и патчи под Arrow Lake.",
            note_en="Gigabyte Z890 GAMING X WIFI7 with Core Ultra 7 265K and "
                    "RX 6800 XT: published build on Sequoia 15.3.2 "
                    "(luchina-gabriel); ALC897 audio, Realtek 2.5GbE, "
                    "Fenvi T919. Verify SMBIOS and Arrow Lake patches.",
            sources=("oc_guide", "gpu_guide", "kext_whatevergreen",
                     "kext_usbtoolbox"),
            url="https://github.com/luchina-gabriel/EFI-GIGABYTE-Z890-GAMING-X-WIFI7-INTEL-CORE-ULTRA-7-265K-RX-6800-XT-BCM94360CS2-PUBLIC",
            vendor="intel", generation=15, platform="desktop",
            igpu="", dgpu="73BF",
            macos_min="Sequoia", macos_max="Sequoia",
        ),
        HwConfig(
            key="amd_x870_9950x_rx6800",
            category="desktop_amd",
            title="MSI PRO X870-P WIFI · Ryzen 9 9950X + RX 6800",
            title_en="MSI PRO X870-P WIFI · Ryzen 9 9950X + RX 6800",
            cpu="AMD Ryzen 9 9950X (Zen 5, 16 ядер)",
            gpu="Radeon RX 6800 (dGPU)",
            macos="Sequoia 15",
            status="patched",
            kexts=("Lilu", "VirtualSMC", "AppleALC",
                   "AppleMCEReporterDisabler", "NVMeFix", "RestrictEvents",
                   "RealtekRTL8125", "USBToolBox", "WhateverGreen",
                   "AMDRyzenCPUPowerManagement", "SMCAMDProcessor",
                   "SMCRadeonSensors"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("AMD Zen 5: AMD Vanilla kernel patches",
                    "RTL8126 5GbE — проверить RTL812xLucy",
                    "Wi-Fi и Bluetooth в сборке не работают",
                    "SMBIOS MacPro7,1 использован в примере"),
            note="MSI PRO X870-P с Ryzen 9 9950X и RX 6800: сборка на "
                 "Sequoia 15.7.5, GPU acceleration, sleep/wake, Ethernet и "
                 "аудио работают; Wi-Fi/Bluetooth в опубликованном примере "
                 "не работали.",
            note_en="MSI PRO X870-P with Ryzen 9 9950X and RX 6800: "
                    "Sequoia 15.7.5 build; GPU acceleration, sleep/wake, "
                    "Ethernet and audio work; Wi-Fi/Bluetooth did not work "
                    "in the published example.",
            sources=("amd_osx", "oc_amd", "gpu_amd", "kext_applealc",
                     "kext_whatevergreen"),
            url="https://forum.amd-osx.com/threads/success-msi-pro-x870-p-r9-9950x-rx6800-sequoia-15-7-5.6442/",
            vendor="amd", generation=13, platform="desktop",
            igpu="", dgpu="73BF",
            macos_min="Sequoia", macos_max="Sequoia",
        ),
        HwConfig(
            key="laptop_thinkpad_x13_gen3_i7_1260p_wex",
            category="laptop",
            title="ThinkPad X13 Gen 3 Intel · i7-1260P + Iris Xe (WhateverXe)",
            title_en="ThinkPad X13 Gen 3 Intel · i7-1260P + Iris Xe (WhateverXe)",
            cpu="Intel Core i7-1260P (Alder Lake-P, 4P+8E)",
            gpu="Intel Iris Xe Graphics (96 EU, iGPU)",
            macos="Sequoia 15 – Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("WhateverXe проверен на X13 Gen 3 (Sequoia/Tahoe)",
                    "Lilu >= 1.7.2, AMFIAnchor/AMFIAnchorInjector, SIP 0x803",
                    "Wi-Fi AX211 и Bluetooth проверять отдельно"),
            note="ThinkPad X13 Gen 3 Intel (i7-1260P, Iris Xe): "
                 "WhateverXe указывает модель как проверенную на "
                 "Sequoia/Tahoe. PCI ID 46A6/4626 зависит от конфигурации "
                 "памяти — определять сканированием.",
            note_en="ThinkPad X13 Gen 3 Intel (i7-1260P, Iris Xe): "
                    "WhateverXe lists the model as tested on Sequoia/Tahoe. "
                    "PCI ID 46A6/4626 depends on the memory configuration — "
                    "detect it by scanning.",
            sources=("whatevergreen_docs", "laptop_guide", "oc_guide",
                     "wireless_guide"),
            url="https://github.com/b00t0x/WhateverXe",
            vendor="intel", generation=12, platform="laptop",
            igpu="46A6", dgpu="",
            macos_min="Sequoia", macos_max="Tahoe",
        ),
        HwConfig(
            key="laptop_chuwi_minibook_x_u300_wex",
            category="laptop",
            title="CHUWI MiniBook X U300 · Intel U300 + UHD 48 EU (WhateverXe)",
            title_en="CHUWI MiniBook X U300 · Intel U300 + UHD 48 EU (WhateverXe)",
            cpu="Intel Processor U300 (Raptor Lake-U, 1P+4E)",
            gpu="Intel UHD Graphics 48 EU (iGPU)",
            macos="Big Sur 11 – Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("MIPI DSI панель проверена WhateverXe",
                    "USB-C DisplayPort проверен",
                    "Sleep/wake экспериментальны", "PCI ID A7A9"),
            note="CHUWI MiniBook X U300: WhateverXe указывает модель с "
                 "Raptor Lake-U и ID A7A9 как проверенную для внутренней "
                 "MIPI DSI-панели; сон и пробуждение остаются "
                 "экспериментальными.",
            note_en="CHUWI MiniBook X U300: WhateverXe lists the model with "
                    "Raptor Lake-U and ID A7A9 as tested for the internal "
                    "MIPI DSI panel; sleep/wake stays experimental.",
            sources=("whatevergreen_docs", "laptop_guide", "oc_guide"),
            url="https://github.com/b00t0x/WhateverXe",
            vendor="intel", generation=13, platform="laptop",
            igpu="A7A9", dgpu="",
            macos_min="Big Sur", macos_max="Tahoe",
        ),
        HwConfig(
            key="laptop_gpd_micropc2_n250_twinlake",
            category="laptop",
            title="GPD MicroPC 2 · Intel N250 + Twin Lake 32 EU (WhateverXe)",
            title_en="GPD MicroPC 2 · Intel N250 + Twin Lake 32 EU (WhateverXe)",
            cpu="Intel Processor N250 (Twin Lake, 4C/4T)",
            gpu="Intel Graphics 32 EU (iGPU)",
            macos="Big Sur 11 – Sequoia 15",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("MIPI DSI проверен WhateverXe", "HDMI и USB-C проверены",
                    "Sleep/wake экспериментальны",
                    "PCI ID уточнить по факту (46D0–46D4)"),
            note="GPD MicroPC 2 (Intel N250, Twin Lake): WhateverXe "
                 "указывает Twin Lake 32 EU и модель среди проверенных "
                 "MIPI DSI устройств; сон и пробуждение ограничены.",
            note_en="GPD MicroPC 2 (Intel N250, Twin Lake): WhateverXe "
                    "lists Twin Lake 32 EU and the model among tested MIPI "
                    "DSI devices; sleep/wake is limited.",
            sources=("whatevergreen_docs", "laptop_guide", "oc_guide"),
            url="https://github.com/b00t0x/WhateverXe",
            vendor="intel", generation=15, platform="laptop",
            igpu="46D0", dgpu="",
            macos_min="Big Sur", macos_max="Sequoia",
        ),
        HwConfig(
            key="mini_beelink_eq12_n100_wex",
            category="mini",
            title="Beelink Mini S12 Pro / EQ12 · Intel N100 + UHD 24 EU (WhateverXe)",
            title_en="Beelink Mini S12 Pro / EQ12 · Intel N100 + UHD 24 EU (WhateverXe)",
            cpu="Intel Processor N100 (Alder Lake-N, 4C/4T)",
            gpu="Intel UHD Graphics 24 EU (iGPU)",
            macos="Big Sur 11 – Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC",
                   "USBToolBox"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("Alder Lake-N 24 EU поддерживается WhateverXe",
                    "Внешние видеовыходы проверять отдельно",
                    "Wi-Fi модуль зависит от ревизии",
                    "Для Intel I225-V проверить AppleIGC"),
            note="Beelink Mini S12 Pro / EQ12 на Intel N100: WhateverXe "
                 "поддерживает класс Alder Lake-N 24 EU, но конкретная плата "
                 "не протестирована целиком; Wi-Fi и I225-V зависят от "
                 "ревизии.",
            note_en="Beelink Mini S12 Pro / EQ12 with Intel N100: WhateverXe "
                    "supports Alder Lake-N 24 EU, but the exact board is "
                    "not fully tested; Wi-Fi and I225-V depend on the "
                    "revision.",
            sources=("whatevergreen_docs", "oc_guide", "appleigc"),
            url="https://github.com/b00t0x/WhateverXe",
            vendor="intel", generation=12, platform="mini",
            igpu="46D0", dgpu="",
            macos_min="Big Sur", macos_max="Tahoe",
        ),
        HwConfig(
            key="laptop_t14_gen4_amd_7840u_780m_nullarc",
            category="laptop",
            title="ThinkPad T14 Gen 4 AMD · Ryzen 7 PRO 7840U + Radeon 780M (NullArc)",
            title_en="ThinkPad T14 Gen 4 AMD · Ryzen 7 PRO 7840U + Radeon 780M (NullArc)",
            cpu="AMD Ryzen 7 PRO 7840U (Phoenix, Zen 4, 8C/16T)",
            gpu="Radeon 780M (RDNA3, iGPU)",
            macos="Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "NullArc", "AppleALC",
                   "SMCAMDProcessor"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("NullArc 0.4.0-alpha / PhxBringup",
                    "WhateverGreen не добавлять для этой APU",
                    "Внешние дисплеи не обещать",
                    "PCI ID 15BF/1900 уточнить по HardwareProfile"),
            note="ThinkPad T14 Gen 4 AMD с Ryzen 7 PRO 7840U и Radeon 780M: "
                 "исследовательский профиль под NullArc (Phoenix, Tahoe); "
                 "внешние дисплеи не гарантируются.",
            note_en="ThinkPad T14 Gen 4 AMD with Ryzen 7 PRO 7840U and "
                    "Radeon 780M: research profile for NullArc (Phoenix, "
                    "Tahoe); external displays are not guaranteed.",
            sources=("amd_osx", "oc_amd", "gpu_amd"),
            url="https://github.com/luuumi-dev/nullarc",
            vendor="amd", generation=12, platform="laptop",
            igpu="15BF", dgpu="",
            macos_min="Tahoe", macos_max="Tahoe",
        ),
        HwConfig(
            key="laptop_t14_gen4_amd_7540u_740m_nullarc",
            category="laptop",
            title="ThinkPad T14 Gen 4 AMD · Ryzen 5 PRO 7540U + Radeon 740M (NullArc)",
            title_en="ThinkPad T14 Gen 4 AMD · Ryzen 5 PRO 7540U + Radeon 740M (NullArc)",
            cpu="AMD Ryzen 5 PRO 7540U (Phoenix, Zen 4, 6C/12T)",
            gpu="Radeon 740M (RDNA3, iGPU)",
            macos="Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "NullArc", "AppleALC",
                   "SMCAMDProcessor"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
            quirks=("NullArc 0.4.0-alpha / PhxBringup",
                    "WhateverGreen не добавлять для этой APU",
                    "Внешние дисплеи не обещать",
                    "PCI ID 15BF/1900 уточнить по HardwareProfile"),
            note="ThinkPad T14 Gen 4 AMD с Ryzen 5 PRO 7540U и Radeon 740M: "
                 "исследовательский профиль под NullArc (Phoenix, Tahoe); "
                 "внешние дисплеи не гарантируются.",
            note_en="ThinkPad T14 Gen 4 AMD with Ryzen 5 PRO 7540U and "
                    "Radeon 740M: research profile for NullArc (Phoenix, "
                    "Tahoe); external displays are not guaranteed.",
            sources=("amd_osx", "oc_amd", "gpu_amd"),
            url="https://github.com/luuumi-dev/nullarc",
            vendor="amd", generation=12, platform="laptop",
            igpu="15BF", dgpu="",
            macos_min="Tahoe", macos_max="Tahoe",
        ),
        HwConfig(
            key="amd_am5_8700g_780m_nullarc",
            category="desktop_amd",
            title="AM5 B650/X870 · Ryzen 7 8700G + Radeon 780M (NullArc)",
            title_en="AM5 B650/X870 · Ryzen 7 8700G + Radeon 780M (NullArc)",
            cpu="AMD Ryzen 7 8700G (Phoenix, Zen 4, 8C/16T)",
            gpu="Radeon 780M (RDNA3, iGPU)",
            macos="Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "NullArc", "AppleALC",
                   "SMCAMDProcessor"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("NullArc 0.4.0-alpha",
                    "Phoenix desktop APU: экспериментальная совместимость",
                    "Внешние дисплеи не обещать",
                    "PCI ID определить по фактической плате"),
            note="Настольный Phoenix APU Ryzen 7 8700G с Radeon 780M: "
                 "исследовательский профиль под NullArc (Tahoe); внешние "
                 "дисплеи не обещаются.",
            note_en="Desktop Phoenix APU Ryzen 7 8700G with Radeon 780M: "
                    "research profile for NullArc (Tahoe); external "
                    "displays are not guaranteed.",
            sources=("amd_osx", "oc_amd", "gpu_amd"),
            url="https://github.com/luuumi-dev/nullarc",
            vendor="amd", generation=12, platform="desktop",
            igpu="15BF", dgpu="",
            macos_min="Tahoe", macos_max="Tahoe",
        ),
        HwConfig(
            key="amd_am5_8600g_760m_nullarc",
            category="desktop_amd",
            title="AM5 B650/X870 · Ryzen 5 8600G + Radeon 760M (NullArc)",
            title_en="AM5 B650/X870 · Ryzen 5 8600G + Radeon 760M (NullArc)",
            cpu="AMD Ryzen 5 8600G (Phoenix, Zen 4, 6C/12T)",
            gpu="Radeon 760M (RDNA3, iGPU)",
            macos="Tahoe 26",
            status="limited",
            kexts=("Lilu", "VirtualSMC", "NullArc", "AppleALC",
                   "SMCAMDProcessor"),
            ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
            quirks=("NullArc 0.4.0-alpha",
                    "Phoenix desktop APU: экспериментальная совместимость",
                    "Внешние дисплеи не обещать",
                    "PCI ID определить по фактической плате"),
            note="Настольный Phoenix APU Ryzen 5 8600G с Radeon 760M: "
                 "исследовательский профиль под NullArc (Tahoe); внешние "
                 "дисплеи не обещаются.",
            note_en="Desktop Phoenix APU Ryzen 5 8600G with Radeon 760M: "
                    "research profile for NullArc (Tahoe); external "
                    "displays are not guaranteed.",
            sources=("amd_osx", "oc_amd", "gpu_amd"),
            url="https://github.com/luuumi-dev/nullarc",
            vendor="amd", generation=12, platform="desktop",
            igpu="15BF", dgpu="",
            macos_min="Tahoe", macos_max="Tahoe",
        ),
    )

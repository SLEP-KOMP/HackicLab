"""Чипсеты материнских плат: что они значат для macOS.

Потолок версии macOS определяется поколением процессора, платформой и
видеокартой, а не чипсетом. Чипсет задаёт другое: какие квирки нужны
(USB-карта, ACPI, HEDT-патчи), есть ли нативный NVRAM и какие ограничения
ждут на конкретной плате. Эти заметки показываются в карточке железа и
используются при подборе конфигурации.

Данные сверены с Dortania (OpenCore Install Guide: config.plist для поколений)
и спецификациями платформ; коды источников — из ``knowledge.sources``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Chipset:
    key: str
    vendor: str                 # intel / amd
    name: str                   # как показывать пользователю
    socket: str
    platform: str               # desktop / laptop / hedt / workstation
    cpu: str                    # какие процессоры
    macos: str                  # что важно знать про macOS
    quirks: tuple[str, ...] = ()
    sources: tuple[str, ...] = ("oc_guide",)


CHIPSETS: tuple[Chipset, ...] = (
    # --- Intel, старые платформы (Sandy Bridge … Kaby Lake) ---
    Chipset("intel_z68", "intel", "Intel Z68", "LGA1155", "desktop",
            "Core 2xxx/3xxx (Sandy/Ivy Bridge)",
            "HD 3000 без драйвера — нужна дискретная AMD/NVIDIA; NVRAM "
            "эмулируется OpenCore", ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_z77", "intel", "Intel Z77", "LGA1155", "desktop",
            "Core 3xxx (Ivy Bridge)", "HD 4000 работает; NVRAM не нативный — "
            "эмулируется OpenCore", ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_h97", "intel", "Intel H97", "LGA1150", "desktop",
            "Core 4xxx/5xxx (Haswell/Broadwell)", "HD 4600 работает; NVRAM "
            "эмулируется", ("NVRAM: OpenCore", "SSDT-PLUG")),
    Chipset("intel_z97", "intel", "Intel Z97", "LGA1150", "desktop",
            "Core 4xxx/5xxx (Haswell/Broadwell)", "HD 4600 работает; NVRAM "
            "эмулируется, разгон доступен", ("NVRAM: OpenCore", "SSDT-PLUG")),
    Chipset("intel_h110", "intel", "Intel H110", "LGA1151", "desktop",
            "Core 6xxx (Skylake)", "HD 530 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_b150", "intel", "Intel B150", "LGA1151", "desktop",
            "Core 6xxx (Skylake)", "HD 530 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_h170", "intel", "Intel H170", "LGA1151", "desktop",
            "Core 6xxx (Skylake)", "HD 530 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_z170", "intel", "Intel Z170", "LGA1151", "desktop",
            "Core 6xxx (Skylake)", "HD 530 работает; NVRAM нативный, разгон",
            ("USB-карта обязательна",)),
    Chipset("intel_b250", "intel", "Intel B250", "LGA1151", "desktop",
            "Core 7xxx (Kaby Lake)", "HD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_h270", "intel", "Intel H270", "LGA1151", "desktop",
            "Core 7xxx (Kaby Lake)", "HD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_z270", "intel", "Intel Z270", "LGA1151", "desktop",
            "Core 7xxx (Kaby Lake)", "HD 630 работает; NVRAM нативный, разгон",
            ("USB-карта обязательна",)),

    # --- Intel, 300-я серия (Coffee Lake 8–9 gen) ---
    Chipset("intel_h310", "intel", "Intel H310", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный, но на H310 мало "
            "USB-портов и нет разгона — для macOS достаточно",
            ("USB-карта обязательна",)),
    Chipset("intel_b360", "intel", "Intel B360", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_b365", "intel", "Intel B365", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный, удобен для "
            "Windows 7/10 в мультизагрузке", ("USB-карта обязательна",)),
    Chipset("intel_h370", "intel", "Intel H370", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_z370", "intel", "Intel Z370", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный, разгон CPU/RAM",
            ("USB-карта обязательна",)),
    Chipset("intel_z390", "intel", "Intel Z390", "LGA1151v2", "desktop",
            "Core 8–9 gen", "UHD 630 работает; NVRAM нативный, самый "
            "распространённый чипсет для Coffee Lake",
            ("USB-карта обязательна", "NVRAM нативный",)),

    # --- Intel, 400-я серия (Comet Lake 10 gen) ---
    Chipset("intel_h410", "intel", "Intel H410", "LGA1200", "desktop",
            "Core 10 gen", "UHD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_b460", "intel", "Intel B460", "LGA1200", "desktop",
            "Core 10 gen", "UHD 630 работает; NVRAM нативный, памяти выше "
            "2666 MT/s нет — на macOS не мешает",
            ("USB-карта обязательна",)),
    Chipset("intel_h470", "intel", "Intel H470", "LGA1200", "desktop",
            "Core 10 gen", "UHD 630 работает; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_z490", "intel", "Intel Z490", "LGA1200", "desktop",
            "Core 10 gen", "UHD 630 работает; NVRAM нативный, разгон",
            ("USB-карта обязательна", "Resizable BAR выключать",)),

    # --- Intel, 500-я серия (Comet Lake 10 / Rocket Lake 11) ---
    Chipset("intel_h510", "intel", "Intel H510", "LGA1200", "desktop",
            "Core 10–11 gen", "На 11 gen iGPU без драйвера — нужна дискретная "
            "AMD; на 10 gen UHD 630 работает",
            ("USB-карта обязательна",)),
    Chipset("intel_b560", "intel", "Intel B560", "LGA1200", "desktop",
            "Core 10–11 gen", "На 11 gen iGPU без драйвера — нужна дискретная "
            "AMD; Resizable BAR выключать",
            ("Resizable BAR: Disabled",)),
    Chipset("intel_h570", "intel", "Intel H570", "LGA1200", "desktop",
            "Core 10–11 gen", "На 11 gen iGPU без драйвера — нужна дискретная "
            "AMD", ("Resizable BAR: Disabled",)),
    Chipset("intel_z590", "intel", "Intel Z590", "LGA1200", "desktop",
            "Core 10–11 gen", "Rocket Lake: iGPU UHD 750 без драйвера, вывод "
            "только через AMD dGPU; на 10 gen работает UHD 630",
            ("Resizable BAR: Disabled", "agdpmod=pikera для Navi")),

    # --- Intel, 600-я серия (Alder Lake 12 / Raptor Lake 13) ---
    Chipset("intel_h610", "intel", "Intel H610", "LGA1700", "desktop",
            "Core 12–13 gen", "Гибридные ядра: CpuTopologyRebuild обязателен; "
            "iGPU UHD 730/770 без драйвера — нужна дискретная AMD",
            ("Kernel: ProvideCurrentCpuInfo",)),
    Chipset("intel_b660", "intel", "Intel B660", "LGA1700", "desktop",
            "Core 12–13 gen", "Гибридные ядра: CpuTopologyRebuild; iGPU без "
            "драйвера — нужна AMD dGPU",
            ("Kernel: ProvideCurrentCpuInfo",)),
    Chipset("intel_h670", "intel", "Intel H670", "LGA1700", "desktop",
            "Core 12–13 gen", "Гибридные ядра: CpuTopologyRebuild; iGPU без "
            "драйвера", ("Kernel: ProvideCurrentCpuInfo",)),
    Chipset("intel_z690", "intel", "Intel Z690", "LGA1700", "desktop",
            "Core 12–13 gen", "Гибридные ядра: CpuTopologyRebuild; iGPU без "
            "драйвера — нужна AMD dGPU, Resizable BAR выключать",
            ("Kernel: ProvideCurrentCpuInfo", "Resizable BAR: Disabled")),

    # --- Intel, 700-я серия (Raptor Lake 12–14) ---
    Chipset("intel_b760", "intel", "Intel B760", "LGA1700", "desktop",
            "Core 12–14 gen", "Гибридные ядра: CpuTopologyRebuild; iGPU без "
            "драйвера", ("Kernel: ProvideCurrentCpuInfo",)),
    Chipset("intel_z790", "intel", "Intel Z790", "LGA1700", "desktop",
            "Core 12–14 gen", "Гибридные ядра: CpuTopologyRebuild; iGPU без "
            "драйвера — нужна AMD dGPU",
            ("Kernel: ProvideCurrentCpuInfo", "Resizable BAR: Disabled")),

    # --- Intel HEDT / workstation ---
    Chipset("intel_x79", "intel", "Intel X79", "LGA2011", "hedt",
            "Core i7-39xx/49xx (Sandy/Ivy Bridge-E), Xeon E5 v1–v2",
            "Без AVX2: потолок Monterey 12 (Ventura+ не поддерживается); "
            "часто нужен npci=0x2000, SSDT-UNC и CpuTscSync; SMBIOS MacPro6,1",
            ("npci=0x2000", "SSDT-UNC", "CpuTscSync")),
    Chipset("intel_x99", "intel", "Intel X99", "LGA2011-3", "hedt",
            "Core i7 Haswell-E / Broadwell-E, Xeon E5 v3–v4",
            "Нет iGPU; часто нужен npci=0x2000, SSDT-UNC и CPU-PM; "
            "SMBIOS MacPro6,1",
            ("npci=0x2000", "SSDT-UNC", "CPU-PM", "CpuTscSync")),
    Chipset("intel_x299", "intel", "Intel X299", "LGA2066", "hedt",
            "Core i9 Skylake-X / Cascade Lake-X",
            "Нет iGPU; CpuTscSync и SMBIOS iMacPro1,1 или MacPro7,1",
            ("CpuTscSync", "AppleMCEReporterDisabler для двух сокетов")),
    Chipset("intel_w480", "intel", "Intel W480", "LGA1200", "workstation",
            "Xeon W-1200/1300", "Как Z490, но с Xeon: iGPU нет у части "
            "моделей — проверяйте вывод", ("USB-карта обязательна",)),
    Chipset("intel_w580", "intel", "Intel W580", "LGA1200", "workstation",
            "Xeon W-1300", "Rocket Lake-эра: iGPU нет, нужна дискретная AMD",
            ("USB-карта обязательна",)),

    # --- Intel, ноутбуки ---
    Chipset("intel_hm370", "intel", "Intel HM370", "BGA1151", "laptop",
            "Core 8–9 gen U/H", "Тачпад через VoodooI2C, сон — SSDT-GPRW; "
            "Wi-Fi Intel через itlwm", ("SSDT-PNLF", "SSDT-GPRW", "VoodooI2C")),
    Chipset("intel_hm470", "intel", "Intel HM470", "BGA1200", "laptop",
            "Core 10 gen U/H", "Как HM370; на части ноутбуков нужен "
            "XhciPortLimit до Monterey", ("SSDT-PNLF", "USB-карта")),
    Chipset("intel_hm570", "intel", "Intel HM570", "BGA1200", "laptop",
            "Core 11 gen U/H", "Iris Xe без нативного драйвера — WhateverXe; "
            "без него нужна внешняя AMD", ("WhateverXe", "SSDT-PNLF")),
    Chipset("intel_hm670", "intel", "Intel HM670", "BGA1700", "laptop",
            "Core 12–13 gen U/H", "Гибридные ядра и Iris Xe: "
            "CpuTopologyRebuild + WhateverXe", ("CpuTopologyRebuild", "WhateverXe")),

    # --- AMD, AM4 ---
    Chipset("amd_a320", "amd", "AMD A320", "AM4", "desktop",
            "Ryzen 1000–3000", "AMD-патчи ядра обязательны; iGPU APU — только "
            "NootedRed на поддерживаемых APU",
            ("AMD kernel patches",)),
    Chipset("amd_b350", "amd", "AMD B350", "AM4", "desktop",
            "Ryzen 1000–2000", "AMD-патчи; NVRAM зависит от платы — чаще "
            "работает", ("AMD kernel patches",)),
    Chipset("amd_x370", "amd", "AMD X370", "AM4", "desktop",
            "Ryzen 1000–2000", "AMD-патчи; лучший выбор для Zen 1",
            ("AMD kernel patches",)),
    Chipset("amd_b450", "amd", "AMD B450", "AM4", "desktop",
            "Ryzen 2000–5000", "AMD-патчи; на B450 обычно нужен SSDT-CPUR "
            "только для B550/A520 — здесь нет", ("AMD kernel patches",)),
    Chipset("amd_x470", "amd", "AMD X470", "AM4", "desktop",
            "Ryzen 2000–5000", "AMD-патчи; стабильная база для Zen+ и Zen 2",
            ("AMD kernel patches",)),
    Chipset("amd_a520", "amd", "AMD A520", "AM4", "desktop",
            "Ryzen 3000–5000", "AMD-патчи и SSDT-CPUR; без разгона",
            ("AMD kernel patches", "SSDT-CPUR")),
    Chipset("amd_b550", "amd", "AMD B550", "AM4", "desktop",
            "Ryzen 3000–5000", "AMD-патчи и SSDT-CPUR; iGPU APU (5600G/5700G) "
            "через NootedRed", ("AMD kernel patches", "SSDT-CPUR", "NootedRed для APU")),
    Chipset("amd_x570", "amd", "AMD X570", "AM4", "desktop",
            "Ryzen 3000–5000", "AMD-патчи; чипсет с активным охлаждением, "
            "USB-карта обязательна", ("AMD kernel patches", "USB-карта")),

    # --- AMD, AM5 ---
    Chipset("amd_b650", "amd", "AMD B650", "AM5", "desktop",
            "Ryzen 7000–9000", "AMD-патчи; iGPU Raphael без драйвера — нужна "
            "дискретная AMD", ("AMD kernel patches",)),
    Chipset("amd_b650e", "amd", "AMD B650E", "AM5", "desktop",
            "Ryzen 7000–9000", "Как B650, PCIe 5.0 на слот видеокарты",
            ("AMD kernel patches",)),
    Chipset("amd_x670", "amd", "AMD X670", "AM5", "desktop",
            "Ryzen 7000–9000", "AMD-патчи; два чипсета, больше USB-контроллеров "
            "— карта портов важна", ("AMD kernel patches", "USB-карта")),
    Chipset("amd_x670e", "amd", "AMD X670E", "AM5", "desktop",
            "Ryzen 7000–9000", "Как X670, плюс PCIe 5.0 для GPU и SSD",
            ("AMD kernel patches",)),

    # --- AMD, HEDT / workstation ---
    Chipset("amd_trx40", "amd", "AMD TRX40", "sTRX4", "hedt",
            "Ryzen Threadripper 3000", "AMD-патчи; iGPU нет; много USB — карта "
            "портов обязательна", ("AMD kernel patches", "USB-карта")),
    Chipset("amd_wrx80", "amd", "AMD WRX80", "sWRX8", "workstation",
            "Threadripper PRO 3000/5000", "AMD-патчи; iGPU нет; серверные "
            "платы часто требуют npci=0x2000", ("AMD kernel patches", "npci=0x2000")),

    # --- Intel: рабочие станции, серверные и новейшие платформы ---
    Chipset("intel_h770", "intel", "Intel H770", "LGA1700", "desktop",
            "Core 12–14 gen", "UHD 770 работает; NVRAM нативный, разгона ""нет — для macOS достаточно",
            ("USB-карта обязательна",)),
    Chipset("intel_w680", "intel", "Intel W680", "LGA1700", "workstation",
            "Core 12–14 gen, Xeon E-2400", "UHD 770 работает, ECC и vPro; ""хорошая плата для рабочей станции",
            ("USB-карта обязательна", "NVRAM: нативный")),
    Chipset("intel_c232", "intel", "Intel C232", "LGA1151", "workstation",
            "Xeon E3-1200 v5/v6, Core 6–7 gen",
            "Как Z170/Z270, но под Xeon E3: ECC; USB-карта обязательна",
            ("USB-карта обязательна",)),
    Chipset("intel_c236", "intel", "Intel C236", "LGA1151", "workstation",
            "Xeon E3-1200 v5/v6, Core 6–7 gen",
            "Как C232, но с большим числом линий; ECC; USB-карта обязательна",
            ("USB-карта обязательна",)),
    Chipset("intel_c242", "intel", "Intel C242", "LGA1151v2", "workstation",
            "Xeon E-2100/E-2200 (Coffee Lake)",
            "Как C246: UHD 630 у Core, у Xeon iGPU нет — нужна дискретная AMD",
            ("USB-карта обязательна",)),
    Chipset("intel_c246", "intel", "Intel C246", "LGA1151v2", "workstation",
            "Xeon E-2100/2200, Core 8–9 gen", "UHD 630 работает; ECC, но iGPU ""у Xeon отключён — нужна дискретная AMD",
            ("USB-карта обязательна",)),
    Chipset("intel_c621", "intel", "Intel C621", "LGA3647", "workstation",
            "Xeon Scalable 1–2 gen", "iGPU нет; нужны патчи Xeon и ""npci=0x2000, ECC работает",
            ("npci=0x2000", "SSDT-PLUG")),
    Chipset("intel_c622", "intel", "Intel C622", "LGA3647", "workstation",
            "Xeon Scalable 1–2 gen (Cascade Lake-SP)",
            "Как C621: iGPU нет; есть сообщественный опыт на Cascade Lake, "
            "Tahoe не подтверждён; npci=0x2000, ECC",
            ("npci=0x2000", "SSDT-PLUG")),
    Chipset("intel_c624", "intel", "Intel C624", "LGA4189", "workstation",
            "Xeon Scalable 3 gen (Ice Lake-SP / Cooper Lake)",
            "iGPU нет; публичных подтверждённых сборок под macOS нет — "
            "не рекомендуется", ("не рекомендуется",)),
    Chipset("intel_c422", "intel", "Intel C422", "LGA2066", "workstation",
            "Xeon W-2100/2200", "iGPU нет; плата под Xeon W — нужна дискретная ""AMD, ECC",
            ("SSDT-PLUG",)),
    Chipset("intel_w790", "intel", "Intel W790", "LGA4677", "workstation",
            "Xeon W-2400/3400", "macOS не поддерживает Sapphire Rapids — только ""экспериментально; iGPU нет",
            ("не рекомендуется",)),
    Chipset("intel_z890", "intel", "Intel Z890", "LGA1851", "desktop",
            "Core Ultra 200 (Arrow Lake)", "macOS не поддерживает Arrow Lake: ""только экспериментально, iGPU без драйвера",
            ("не рекомендуется",)),
    Chipset("intel_b860", "intel", "Intel B860", "LGA1851", "desktop",
            "Core Ultra 200 (Arrow Lake)",
            "macOS не поддерживает Arrow Lake: только экспериментально, "
            "iGPU без драйвера, нужна дискретная AMD", ("не рекомендуется",)),
    Chipset("intel_h810", "intel", "Intel H810", "LGA1851", "desktop",
            "Core Ultra 200 (Arrow Lake)",
            "macOS не поддерживает Arrow Lake: только экспериментально, "
            "iGPU без драйвера, нужна дискретная AMD", ("не рекомендуется",)),
    Chipset("intel_hm770", "intel", "Intel HM770", "BGA1700", "laptop",
            "Core 13–14 gen HX", "UHD работает, но дискретная NVIDIA в ноутбуках ""без драйвера — нужен режим dGPU off",
            ("USB-карта обязательна",)),

    # --- AMD: AM5 и Threadripper ---
    Chipset("amd_a620", "amd", "AMD A620", "AM5", "desktop",
            "Ryzen 7000/8000/9000", "AMD-патчи; разгона нет, iGPU RDNA2 ""только через NootedRed (не все модели)",
            ("AMD kernel patches",)),
    Chipset("amd_b840", "amd", "AMD B840", "AM5", "desktop",
            "Ryzen 7000/9000", "AMD-патчи; PCIe 3.0 и без разгона CPU — "
            "публичных подтверждённых сборок нет, гарантий нет",
            ("AMD kernel patches",)),
    Chipset("amd_b850", "amd", "AMD B850", "AM5", "desktop",
            "Ryzen 7000/8000/9000 (Zen 4/Zen 5)",
            "AMD-патчи; подтверждено сборками Ryzen 9000 (Sequoia); при "
            "USB4/Thunderbolt проверьте карту портов",
            ("AMD kernel patches", "USB-карта обязательна")),
    Chipset("amd_x870", "amd", "AMD X870", "AM5", "desktop",
            "Ryzen 7000/8000/9000", "AMD-патчи; USB4 обязателен — проверьте ""USB-карту после сборки",
            ("AMD kernel patches", "USB-карта обязательна")),
    Chipset("amd_x870e", "amd", "AMD X870E", "AM5", "desktop",
            "Ryzen 7000/8000/9000", "AMD-патчи; два чипсета и USB4 — больше ""контроллеров, чем драйверов macOS",
            ("AMD kernel patches", "USB-карта обязательна")),
    Chipset("amd_x399", "amd", "AMD X399", "sTR4", "hedt",
            "Threadripper 1000/2000", "AMD-патчи для HEDT; iGPU нет, часто ""нужен npci=0x2000",
            ("AMD kernel patches", "npci=0x2000")),
    Chipset("amd_trx50", "amd", "AMD TRX50", "sTR5", "hedt",
            "Threadripper 7000", "Zen 4 вне поддержки AMD Vanilla (до Zen 3) — ""загрузка не гарантирована",
            ("не рекомендуется",)),
    Chipset("amd_wrx90", "amd", "AMD WRX90", "sTR5", "workstation",
            "Threadripper PRO 7000/9000 (Zen 4/Zen 5)",
            "iGPU нет; подтверждённых сборок под macOS нет — не рекомендуется",
            ("не рекомендуется",)),
    Chipset("amd_sp3", "amd", "AMD SP3", "SP3", "workstation",
            "EPYC 7001/7002/7003 (Naples/Rome/Milan, Zen 1–3)",
            "iGPU нет; публичных подтверждённых сборок под macOS нет — "
            "не рекомендуется", ("не рекомендуется",)),
    Chipset("amd_sp5", "amd", "AMD SP5", "SP5", "workstation",
            "EPYC 9004/9005 (Genoa/Turin, Zen 4/Zen 5)",
            "iGPU нет; публичных подтверждённых сборок под macOS нет — "
            "не рекомендуется", ("не рекомендуется",)),

    # --- Intel, старые и офисные платформы из каталогов OCBoot/CharlesCCC ---
    Chipset("intel_h61", "intel", "Intel H61", "LGA1155", "desktop",
            "Core 2xxx/3xxx (Sandy/Ivy Bridge)",
            "HD 3000 без драйвера; HD 4000 работает; NVRAM эмулируется OpenCore",
            ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_b75", "intel", "Intel B75", "LGA1155", "desktop",
            "Core 2xxx/3xxx (Sandy/Ivy Bridge)",
            "HD 4000 работает; NVRAM эмулируется; частые офисные платы "
            "семейства B75 (OCBoot)",
            ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_h77", "intel", "Intel H77", "LGA1155", "desktop",
            "Core 2xxx/3xxx (Sandy/Ivy Bridge)",
            "HD 4000 работает; NVRAM эмулируется OpenCore",
            ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_z87", "intel", "Intel Z87", "LGA1150", "desktop",
            "Core 4xxx (Haswell)",
            "HD 4600 работает; NVRAM эмулируется, разгон доступен",
            ("NVRAM: OpenCore", "SSDT-PLUG")),
    Chipset("intel_b85", "intel", "Intel B85", "LGA1150", "desktop",
            "Core 4xxx (Haswell)",
            "HD 4600 работает; NVRAM эмулируется; распространённые платы B85",
            ("NVRAM: OpenCore", "SSDT-PLUG")),
    Chipset("intel_h81", "intel", "Intel H81", "LGA1150", "desktop",
            "Core 4xxx (Haswell)",
            "HD 4600 работает; NVRAM эмулируется; бюджетные офисные платы",
            ("NVRAM: OpenCore", "SSDT-PLUG")),

    # --- Intel Q-серия: офисные ПК Dell/HP/Lenovo ---
    Chipset("intel_q270", "intel", "Intel Q270", "LGA1151", "desktop",
            "Core 6–7xxx (Skylake/Kaby Lake)",
            "vPro/офисные платы; HD 530/630 работают; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_q370", "intel", "Intel Q370", "LGA1151v2", "desktop",
            "Core 8–9 gen",
            "Dell OptiPlex 7060/7070, HP EliteDesk 800 G4/G5, Lenovo "
            "ThinkCentre M720q; UHD 630 работает",
            ("USB-карта обязательна",)),
    Chipset("intel_q470", "intel", "Intel Q470", "LGA1200", "desktop",
            "Core 10–11 gen",
            "Dell OptiPlex 7080, HP EliteDesk 800 G6; на 10 gen UHD 630, "
            "на 11 gen iGPU без драйвера — нужна dGPU",
            ("USB-карта обязательна",)),
    Chipset("intel_q570", "intel", "Intel Q570", "LGA1200", "desktop",
            "Core 10–11 gen",
            "Dell OptiPlex 7090; на 10 gen UHD 630, на 11 gen iGPU без "
            "драйвера — нужна dGPU",
            ("USB-карта обязательна",)),

    # --- Intel, рабочие станции и ноутбуки ---
    Chipset("intel_x150", "intel", "Intel X150", "LGA1151", "workstation",
            "Xeon E3-1200 v5 (Skylake)",
            "Серверный чипсет для Xeon E3 v5 (Lenovo ThinkStation P310, "
            "HP Z240); iGPU нет, нужна dGPU; официально до Monterey, новее — "
            "с OCLP",
            ("SSDT-PLUG", "Kernel: AppleXcpmCfgLock")),
    Chipset("intel_c612", "intel", "Intel C612", "LGA2011-3", "workstation",
            "Xeon E5-1600/2600 v3/v4 (Haswell/Broadwell-EP)",
            "Серверная платформа без iGPU; нужны XCPM-патчи и dGPU; "
            "подтверждённые сборки единичны",
            ("SSDT-PLUG", "Kernel: AppleXcpmCfgLock")),
    Chipset("intel_hm65", "intel", "Intel HM65", "BGA1023", "laptop",
            "Core i3/i5/i7-2xxx (Sandy Bridge, ноутбук)",
            "HD 3000 без драйвера — максимум High Sierra",
            ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_hm76", "intel", "Intel HM76", "BGA1023", "laptop",
            "Core i3/i5/i7-3xxx (Ivy Bridge, ноутбук)",
            "HD 4000 работает до Catalina; NVRAM эмулируется",
            ("NVRAM: OpenCore", "SSDT-EC")),
    Chipset("intel_hm86", "intel", "Intel HM86", "BGA1364", "laptop",
            "Core i3/i5/i7-4xxx (Haswell, ноутбук)",
            "HD 4600 работает до Monterey; NVRAM эмулируется",
            ("NVRAM: OpenCore", "SSDT-PLUG")),
    Chipset("intel_hm170", "intel", "Intel HM170", "BGA1440", "laptop",
            "Core i3/i5/i7-6xxx (Skylake, ноутбук)",
            "HD 520/530 работают до Monterey; NVRAM нативный",
            ("USB-карта обязательна",)),
    Chipset("intel_hm175", "intel", "Intel HM175", "BGA1440", "laptop",
            "Core i5/i7-7xxx H (Kaby Lake, ноутбук)",
            "HD 630 работает до Ventura; NVRAM нативный; чипсет Dell "
            "Inspiron 7567 (HM175)",
            ("USB-карта обязательна",)),

    # --- AMD, старые и STX-платформы ---
    Chipset("amd_a300", "amd", "AMD A300", "AM4", "desktop",
            "Ryzen 1000–5000 (APU)",
            "Мини-ПК на A300; AMD-патчи, графика APU только через NootedRed",
            ("AMD kernel patches",)),
    Chipset("amd_x300", "amd", "AMD X300", "AM4", "desktop",
            "Ryzen 4000/5000 (APU)",
            "STX-платформы (ASRock X300M-STX); графика APU только через "
            "NootedRed, аппаратного декодирования видео нет",
            ("AMD kernel patches",)),
    Chipset("amd_a68h", "amd", "AMD A68H", "FM2+", "desktop",
            "Athlon X4 / A-series (Kaveri/Godavari)",
            "Bulldozer/Piledriver не поддерживается AMD Vanilla — не "
            "рекомендуется", ("не рекомендуется",)),
)


BY_KEY: dict[str, Chipset] = {chip.key: chip for chip in CHIPSETS}
BY_NAME: dict[str, Chipset] = {chip.name.lower(): chip for chip in CHIPSETS}


def find(text: str) -> Optional[Chipset]:
    """Чипсет по строке из DMI/WMI («B550», «Intel Z390», «X570»).

    Из нескольких совпадений выигрывает самое длинное имя: иначе «X670E»
    находил бы «X670», а «B650E» — «B650».
    """
    value = (text or "").strip().lower()
    if not value:
        return None
    exact = BY_NAME.get(value)
    if exact is not None:
        return exact
    best: Optional[Chipset] = None
    best_len = 0
    for chip in CHIPSETS:
        short = chip.name.lower().replace("intel ", "").replace("amd ", "")
        if short and short in value and len(short) > best_len:
            best, best_len = chip, len(short)
    return best


def _by_family(vendor: str, generation: int, platform: str) -> Optional[Chipset]:
    """Осторожная догадка по поколению, когда DMI не дал модель чипсета."""
    if vendor == "intel":
        if platform == "laptop":
            table = {8: "intel_hm370", 9: "intel_hm370", 10: "intel_hm470",
                     11: "intel_hm570", 12: "intel_hm670", 13: "intel_hm670"}
            return BY_KEY.get(table.get(generation, ""))
        if platform == "hedt":
            return BY_KEY.get("intel_x99" if generation <= 5 else "intel_x299")
        table = {4: "intel_z97", 5: "intel_z97", 6: "intel_z170", 7: "intel_z270", 8: "intel_z370",
                 9: "intel_z390", 10: "intel_z490", 11: "intel_z590",
                 12: "intel_z690", 13: "intel_z690", 14: "intel_z790"}
        return BY_KEY.get(table.get(generation, ""))
    if vendor == "amd":
        if platform == "hedt":
            return BY_KEY.get("amd_trx40")
        if platform == "laptop":
            # У мобильных Ryzen чипсет встроен в SoC: отдельной модели платы
            # нет, и подставлять настольный B450/B550 нельзя.
            return None
        # Поколение — это семейство Zen: 8 = Zen 1, 9 = Zen+, 10 = Zen 2,
        # 11 = Zen 3, 12 = Zen 4, 13 = Zen 5. Ставить B550 владельцу 3600
        # (Zen 2, X470) нельзя — плата не та.
        table = {8: "amd_x370", 9: "amd_b450", 10: "amd_b450",
                 11: "amd_b550", 12: "amd_b650", 13: "amd_x870"}
        return BY_KEY.get(table.get(generation, "amd_b550"))
    return None


def for_profile(profile) -> Optional[Chipset]:
    """Чипсет профиля: по DMI-строке, по имени платы, затем по поколению."""
    if profile is None:
        return None
    found = find(str(getattr(profile, "chipset", "") or ""))
    if found is not None:
        return found
    # Windows редко отдаёт модель чипсета отдельно: X470 AORUS и подобные
    # платы называют чипсет прямо в BaseBoardProduct, поэтому ищем и там.
    board = f"{getattr(profile, 'board_vendor', '')} " \
            f"{getattr(profile, 'board_name', '')}".strip()
    found = find(board)
    if found is not None:
        return found
    cpu = getattr(profile, "cpu", None)
    return _by_family(str(getattr(cpu, "vendor", "") or "").lower(),
                      int(getattr(cpu, "generation", 0) or 0),
                      str(getattr(profile, "platform", "") or "").lower())


def note_for(profile) -> str:
    """Короткая заметка для карточки железа (пусто, если чипсет неизвестен)."""
    chip = for_profile(profile)
    if chip is None:
        return ""
    quirks = ", ".join(chip.quirks[:2])
    return f"{chip.macos}" + (f" · {quirks}" if quirks else "")


def keys() -> tuple[str, ...]:
    return tuple(chip.key for chip in CHIPSETS)

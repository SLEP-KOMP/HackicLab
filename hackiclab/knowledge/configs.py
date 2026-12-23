"""Каталог типовых конфигураций для Hackintosh.

Здесь собраны не «чужие EFI», а описания связок «платформа + CPU + GPU + macOS»,
которые сообщество считает рабочими: настольные Intel и AMD, ноутбуки, мини-ПК
и рабочие станции. Для каждой связки указано, какие kext/SSDT нужны, какой это
тип поддержки (нативная / с патчами / с ограничениями) и где сверяться.

Данные не скачаны из чужого репозитория: это собранная вручную сводка по
публичным гайдам Dortania, AMD OS X, OpenCore Legacy Patcher и темам сообщества.
Ссылки на первоисточники лежат в поле ``sources`` и в ``knowledge.sources``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

# --- категории ---
CAT_DESKTOP_INTEL = "desktop_intel"
CAT_DESKTOP_AMD = "desktop_amd"
CAT_LAPTOP = "laptop"
CAT_MINI = "mini"
CAT_WORKSTATION = "workstation"

CATEGORIES: tuple[str, ...] = (
    CAT_DESKTOP_INTEL, CAT_DESKTOP_AMD, CAT_LAPTOP, CAT_MINI, CAT_WORKSTATION,
)

# --- тип поддержки ---
STATUS_NATIVE = "native"       # работает нативно, без патчей ядра
STATUS_PATCHED = "patched"     # нужны AMD-патчи, OCLP или USB-map
STATUS_LIMITED = "limited"     # работает частично (нет Wi-Fi, нет сна и т.п.)

STATUSES: tuple[str, ...] = (STATUS_NATIVE, STATUS_PATCHED, STATUS_LIMITED)

# Русские пометки внутри технических полей конфигураций. Поля общие для
# обоих языков, поэтому в английском интерфейсе эти фрагменты переводятся
# на месте — иначе в EN-версии карточек остаётся русский текст.
_EN_PHRASES = (
    ("SSDT-PNLF не нужен", "SSDT-PNLF not needed"),
    ("iGPU отключена", "iGPU disabled"),
    ("Radeon Vega 7 (интегрированная)", "Radeon Vega 7 (integrated)"),
    ("Radeon Vega 8 (интегрированная)", "Radeon Vega 8 (integrated)"),
    ("только для Catalina", "Catalina only"),
    ("не рекомендуется", "not recommended"),
    ("не ускоряется", "no acceleration"),
    ("ускорение работает", "acceleration works"),
    ("не поддерживаются", "not supported"),
    ("не поддерживается", "not supported"),
    ("на плате", "on board"),
    ("для Thunderbolt 4", "for Thunderbolt 4"),
    ("отключена", "disabled"),
    ("МБ", "MB"),
)

# Числительные и служебные слова: «6 ядер», «2 ядра / 4 потока» → cores/threads.
_EN_PATTERNS = (
    (re.compile(r"(\d+)\s*ядер"), r"\1 cores"),
    (re.compile(r"(\d+)\s*ядра"), r"\1 cores"),
    (re.compile(r"(\d+)\s*потоков"), r"\1 threads"),
    (re.compile(r"(\d+)\s*потока"), r"\1 threads"),
    (re.compile(r"и\b"), "and"),
)


def localize(value, lang: str = "ru") -> str:
    """Переводит служебные фрагменты полей конфигурации для английского UI."""
    text = str(value)
    if lang != "en":
        return text
    for ru, en in _EN_PHRASES:
        text = text.replace(ru, en)
    for pattern, repl in _EN_PATTERNS:
        text = pattern.sub(repl, text)
    return text


@dataclass(frozen=True)
class HwConfig:
    """Одна типовая связка железа."""

    key: str
    category: str
    title: str
    title_en: str
    cpu: str
    gpu: str
    macos: str                    # «Ventura – Sonoma»
    status: str
    kexts: tuple[str, ...] = ()
    ssdts: tuple[str, ...] = ()
    quirks: tuple[str, ...] = ()
    note: str = ""
    note_en: str = ""
    sources: tuple[str, ...] = ()
    url: str = ""
    # --- структурированные данные: нужны проверке поддержки и подбору ---
    vendor: str = "intel"          # intel / amd
    generation: int = 0            # поколение Intel или семейство Zen
    platform: str = "desktop"      # desktop / laptop / mini / workstation
    igpu: str = ""                 # device-id iGPU, hex
    dgpu: str = ""                 # device-id dGPU, hex
    macos_min: str = ""            # самая старая рабочая версия
    macos_max: str = ""            # потолок платформы

    def text(self, lang: str = "ru") -> str:
        return self.note_en if lang == "en" else self.note

    def heading(self, lang: str = "ru") -> str:
        return self.title_en if lang == "en" else self.title


CONFIGS: tuple[HwConfig, ...] = (
    # ---------------- настольные Intel ----------------
    HwConfig(
        "intel_coffee_lake",
        CAT_DESKTOP_INTEL,
        "Intel Coffee Lake · i5-9400 + UHD 630 + RX 580",
        "Intel Coffee Lake · i5-9400 + UHD 630 + RX 580",
        cpu="Intel Core i5-9400 / i5-9600K",
        gpu="UHD 630 (iGPU) + Radeon RX 580",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF не нужен"),
        quirks=("SATA: AhciPortHotPlug", "Booter: AvoidRuntimeDefrag, EnableSafeModeSlide"),
        note="Самый предсказуемый десктопный вариант: iGPU выводит картинку, RX 580 "
             "даёт аппаратное ускорение. SMBIOS — iMac19,1 или iMacPro1,1 при "
             "headless-режиме iGPU.",
        note_en="The most predictable desktop mix: iGPU drives the display, RX 580 "
                "provides acceleration. Use SMBIOS iMac19,1 or iMacPro1,1 with a "
                "headless iGPU.",
        sources=("oc_guide", "gpu_amd", "efi_subhead"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/coffee-lake.html",
    ),
    HwConfig(
        "intel_skylake",
        CAT_DESKTOP_INTEL,
        "Intel Skylake · i5-6600K + HD 530",
        "Intel Skylake · i5-6600K + HD 530",
        cpu="Intel Core i5-6600K / i7-6700K",
        gpu="HD Graphics 530",
        macos="Big Sur 11 – Monterey 12",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: AAPL,ig-platform-id 0x19120000",),
        note="Новые macOS требуют OCLP: Skylake нет в списке поддерживаемых Intel-маков "
             "начиная с Ventura. На Monterey работает штатно.",
        note_en="Newer macOS needs OCLP: Skylake Macs are unsupported from Ventura on. "
                "Works natively on Monterey.",
        sources=("oc_guide", "gpu_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/skylake.html",
    ),
    HwConfig(
        "intel_comet_lake",
        CAT_DESKTOP_INTEL,
        "Intel Comet Lake · i5-10400 + UHD 630 + RX 6600",
        "Intel Comet Lake · i5-10400 + UHD 630 + RX 6600",
        cpu="Intel Core i5-10400 / i7-10700",
        gpu="UHD 630 + Radeon RX 6600 (Navi 23)",
        macos="Monterey 12 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Booter: ResizeAppleGpuBars=0",),
        note="Navi 23 (RX 6600) требует macOS 12.1+ и SMBIOS MacPro7,1. iGPU лучше "
             "перевести в headless, иначе возможны артефакты при выводе через dGPU.",
        note_en="Navi 23 (RX 6600) needs macOS 12.1+ and MacPro7,1 SMBIOS. Keep the "
                "iGPU headless to avoid artefacts when driving displays from the dGPU.",
        sources=("oc_guide", "gpu_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/comet-lake.html",
    ),
    HwConfig(
        "intel_haswell",
        CAT_DESKTOP_INTEL,
        "Intel Haswell · i5-4690 + HD 4600",
        "Intel Haswell · i5-4690 + HD 4600",
        cpu="Intel Core i5-4690 / i7-4790K",
        gpu="HD Graphics 4600",
        macos="Catalina 10.15 – Monterey 12",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC"),
        quirks=("Kernel: AppleCpuPmCfgLock, AppleXcpmCfgLock",),
        note="Стабильная сборка для старых плат, но Ventura+ только через OCLP. "
             "Для ускорения лучше поставить Polaris-карту.",
        note_en="A stable build for older boards, but Ventura+ only via OCLP. Add a "
                "Polaris GPU for acceleration.",
        sources=("oc_guide", "gpu_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/haswell.html",
    ),

    # ---------------- настольные AMD ----------------
    HwConfig(
        "amd_ryzen_3600",
        CAT_DESKTOP_AMD,
        "AMD Ryzen 5 3600 · B450 + RX 6600",
        "AMD Ryzen 5 3600 · B450 + RX 6600",
        cpu="AMD Ryzen 5 3600 (Zen 2)",
        gpu="Radeon RX 6600",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla patches", "Booter: RebuildAppleMemoryMap"),
        note="Обязательны патчи AMD Vanilla под конкретное число ядер. SMBIOS — "
             "MacPro7,1. USB-порты нужно картировать, иначе часть портов не работает.",
        note_en="AMD Vanilla patches are mandatory and must match the core count. Use "
                "MacPro7,1 SMBIOS and map USB ports, otherwise some ports stay dead.",
        sources=("oc_amd", "amd_osx", "efi_mikigal", "efi_maxritz"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
    ),
    HwConfig(
        "amd_ryzen_5800x",
        CAT_DESKTOP_AMD,
        "AMD Ryzen 7 5800X · B550 + RX 6800",
        "AMD Ryzen 7 5800X · B550 + RX 6800",
        cpu="AMD Ryzen 7 5800X (Zen 3)",
        gpu="Radeon RX 6800 (Navi 21)",
        macos="Monterey 12.1 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla (Zen 3)", "Booter: ResizeAppleGpuBars=0"),
        note="Navi 21 требует macOS 12.1+; на 12.0 ускорения не будет. Патчи Zen 3 "
             "отличаются от Zen 2 — не смешивайте наборы.",
        note_en="Navi 21 needs macOS 12.1+; no acceleration on 12.0. Zen 3 patches "
                "differ from Zen 2 — do not mix the sets.",
        sources=("oc_amd", "amd_osx", "gpu_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
    ),
    HwConfig(
        "amd_ryzen_2600",
        CAT_DESKTOP_AMD,
        "AMD Ryzen 5 2600 · B450 + RX 580",
        "AMD Ryzen 5 2600 · B450 + RX 580",
        cpu="AMD Ryzen 5 2600 (Zen+)",
        gpu="Radeon RX 580 (Polaris)",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla (Zen+)",),
        note="Дешёвая рабочая связка. Осторожно с китайскими RX 580 2048SP: у них "
             "другой device-id и ускорение не включается без прошивки VBIOS.",
        note_en="A cheap working combo. Beware of Chinese RX 580 2048SP cards: a "
                "different device-id means no acceleration without a VBIOS flash.",
        sources=("oc_amd", "rx580_2048sp", "efi_subhead"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
    ),

    # ---------------- ноутбуки ----------------
    HwConfig(
        "laptop_thinkpad_t480",
        CAT_LAPTOP,
        "Lenovo ThinkPad T480 · i5-8250U + UHD 620",
        "Lenovo ThinkPad T480 · i5-8250U + UHD 620",
        cpu="Intel Core i5-8250U (Kaby Lake-R)",
        gpu="UHD Graphics 620",
        macos="Catalina 10.15 – Sonoma 14",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "VoodooPS2Controller",
               "SMCBatteryManager", "USBToolBox/UTBMap"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-GPRW", "SSDT-XOSI"),
        quirks=("Kernel: XhciPortLimit только для Catalina", "Booter: RebuildAppleMemoryMap"),
        note="Классика для хакintosh-ноутбуков: работают тачпад, яркость, батарея. "
             "Патч сна GPRW и USB-map обязательны, иначе ноутбук не просыпается.",
        note_en="The classic hackintosh laptop: touchpad, brightness and battery work. "
                "The GPRW sleep patch and a USB map are required for reliable wake.",
        sources=("oc_guide", "laptop_guide", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/kaby-lake.html",
    ),
    HwConfig(
        "laptop_xps_9360",
        CAT_LAPTOP,
        "Dell XPS 13 9360 · i7-7500U + HD 620",
        "Dell XPS 13 9360 · i7-7500U + HD 620",
        cpu="Intel Core i7-7500U (Kaby Lake)",
        gpu="HD Graphics 620",
        macos="Big Sur 11 – Ventura 13",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "VoodooPS2Controller",
               "SMCBatteryManager"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleCpuPmCfgLock", "Booter: ProtectMemoryRegions"),
        note="Wi-Fi зависит от модуля: с Killer/Qualcomm нужен USB-адаптер, с "
             "заменённым BCM94360 — работает нативно, но на Sonoma нужен OCLP.",
        note_en="Wi-Fi depends on the module: Killer/Qualcomm needs a USB dongle, a "
                "swapped BCM94360 works natively but needs OCLP on Sonoma.",
        sources=("oc_guide", "laptop_guide", "wireless_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/kaby-lake.html",
    ),
    HwConfig(
        "laptop_thinkpad_x230",
        CAT_LAPTOP,
        "Lenovo ThinkPad X230 · i5-3320M + HD 4000",
        "Lenovo ThinkPad X230 · i5-3320M + HD 4000",
        cpu="Intel Core i5-3320M (Ivy Bridge)",
        gpu="HD Graphics 4000",
        macos="Catalina 10.15 – Big Sur 11",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "VoodooPS2Controller",
               "SMCBatteryManager"),
        ssdts=("SSDT-PLUG", "SSDT-EC", "SSDT-PNLF"),
        quirks=("Kernel: AppleCpuPmCfgLock",),
        note="Старый, но очень популярный ноутбук. Monterey+ только с OCLP: "
             "Ivy Bridge исключён из поддерживаемых моделей.",
        note_en="Old but very popular. Monterey+ only with OCLP: Ivy Bridge was dropped "
                "from the supported model list.",
        sources=("oc_guide", "laptop_guide", "oclp"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/ivy-bridge.html",
    ),
    HwConfig(
        "laptop_ideapad_3",
        CAT_LAPTOP,
        "Lenovo IdeaPad 3 · Ryzen 5 3500U + Vega 8",
        "Lenovo IdeaPad 3 · Ryzen 5 3500U + Vega 8",
        cpu="AMD Ryzen 5 3500U (Zen+)",
        gpu="Radeon Vega 8 (интегрированная)",
        macos="не рекомендуется",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla",),
        note="Мобильные AMD APU поддерживаются крайне ограниченно: нет ускорения "
             "графики, часто не работают сон и тачпад. Как учебный кейс — да, как "
             "рабочая машина — нет.",
        note_en="Mobile AMD APUs are barely supported: no GPU acceleration, sleep and "
                "touchpad often fail. Fine as a learning case, not as a daily driver.",
        sources=("oc_amd", "anti_hackintosh_net"),
        url="https://dortania.github.io/Anti-Hackintosh-Buyers-Guide/",
    ),

    # ---------------- мини-ПК ----------------
    HwConfig(
        "mini_nuc8",
        CAT_MINI,
        "Intel NUC8i5BEH · i5-8259U + Iris Plus 655",
        "Intel NUC8i5BEH · i5-8259U + Iris Plus 655",
        cpu="Intel Core i5-8259U (Coffee Lake-U)",
        gpu="Iris Plus 655",
        macos="Catalina 10.15 – Sonoma 14",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "itlwm", "AirportItlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF не нужен"),
        quirks=("DeviceProperties: ig-platform-id 0x3EA50009",),
        note="Популярный «маленький мак». Слот M.2 освобождается под второй диск с "
             "macOS; встроенный Wi-Fi Intel требует itlwm или замены на BCM.",
        note_en="A popular 'little Mac'. The M.2 slot is free for a second macOS disk; "
                "the onboard Intel Wi-Fi needs itlwm or a BCM swap.",
        sources=("oc_guide", "itlwm_compat", "efi_subhead"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/coffee-lake.html",
    ),
    HwConfig(
        "mini_nuc10",
        CAT_MINI,
        "Intel NUC10i7FNH · i7-10710U + UHD 620",
        "Intel NUC10i7FNH · i7-10710U + UHD 620",
        cpu="Intel Core i7-10710U (Comet Lake-U)",
        gpu="UHD Graphics 620",
        macos="Big Sur 11 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: ig-platform-id 0x9BC80003",),
        note="Часть экземпляров требует USB-map из-за нестандартного контроллера. "
             "Проверьте, что у вас не Comet Lake-H с другим id.",
        note_en="Some units need a USB map because of a non-standard controller. Make "
                "sure you have Comet Lake-U and not the -H variant.",
        sources=("oc_guide", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/comet-lake.html",
    ),

    # ---------------- рабочие станции ----------------
    HwConfig(
        "ws_xeon_e5_v3",
        CAT_WORKSTATION,
        "Xeon E5-2670 v3 · X99 + RX 6600",
        "Xeon E5-2670 v3 · X99 + RX 6600",
        cpu="Intel Xeon E5-2670 v3 (Haswell-EP)",
        gpu="Radeon RX 6600",
        macos="Monterey 12 – Ventura 13",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausiEthernet"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AppleXcpmCfgLock, X86PlatformPlugin", "Booter: AvoidRuntimeDefrag"),
        note="Нет iGPU и часто нет AVX2-зависимых путей: SMBIOS MacPro7,1, "
             "аппаратное ускорение только через dGPU. Патч PLUG обязателен.",
        note_en="No iGPU and often no AVX2 paths: use MacPro7,1 SMBIOS, acceleration "
                "only via the dGPU. The PLUG patch is mandatory.",
        sources=("oc_guide", "gpu_guide", "tonymacx86"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/haswell.html",
    ),
    HwConfig(
        "ws_threadripper",
        CAT_WORKSTATION,
        "Threadripper 1950X · X399 + RX 580",
        "Threadripper 1950X · X399 + RX 580",
        cpu="AMD Ryzen Threadripper 1950X (Zen)",
        gpu="Radeon RX 580",
        macos="Catalina 10.15 – Ventura 13",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla (Zen, 16 ядер)", "Booter: ResizeAppleGpuBars=0"),
        note="Многопоточность ограничена: патчи ядра рассчитаны на 8–16 потоков, "
             "на 32 потоках возможны зависания. Для работы нужен тщательный тюнинг.",
        note_en="Multithreading is limited: kernel patches target 8–16 threads and may "
                "hang on 32. Expect heavy tuning.",
        sources=("oc_amd", "amd_osx", "tonymacx86"),
        url="https://forum.amd-osx.com/",
    ),
)


# Структурированные поля для уже описанных связок: нужны проверке поддержки.
# Значения сверены с официальным списком Mac и потолками из oc_platforms.
_STRUCT: dict[str, dict] = {
    "intel_coffee_lake": {"vendor": "intel", "generation": 9, "platform": "desktop",
                              "igpu": "3E92", "dgpu": "67DF", "macos_min": "Ventura",
                              "macos_max": "Sequoia"},
    "intel_skylake": {"vendor": "intel", "generation": 6, "platform": "desktop",
                          "igpu": "1912", "macos_min": "Big Sur", "macos_max": "Monterey"},
    "intel_comet_lake": {"vendor": "intel", "generation": 10, "platform": "desktop",
                             "igpu": "9BC5", "dgpu": "73FF", "macos_min": "Monterey",
                             "macos_max": "Tahoe"},
    "intel_haswell": {"vendor": "intel", "generation": 4, "platform": "desktop",
                          "igpu": "0412", "macos_min": "Catalina", "macos_max": "Monterey"},
    "amd_ryzen_3600": {"vendor": "amd", "generation": 10, "platform": "desktop",
                           "dgpu": "73FF", "macos_min": "Ventura", "macos_max": "Sequoia"},
    "amd_ryzen_5800x": {"vendor": "amd", "generation": 12, "platform": "desktop",
                            "dgpu": "73BF", "macos_min": "Monterey", "macos_max": "Sequoia"},
    "amd_ryzen_2600": {"vendor": "amd", "generation": 9, "platform": "desktop",
                           "dgpu": "67DF", "macos_min": "Catalina", "macos_max": "Sequoia"},
    "laptop_thinkpad_t480": {"vendor": "intel", "generation": 8, "platform": "laptop",
                                 "igpu": "5916", "macos_min": "Catalina",
                                 "macos_max": "Sonoma"},
    "laptop_xps_9360": {"vendor": "intel", "generation": 7, "platform": "laptop",
                            "igpu": "5916", "macos_min": "Big Sur", "macos_max": "Ventura"},
    "laptop_thinkpad_x230": {"vendor": "intel", "generation": 3, "platform": "laptop",
                                 "igpu": "0166", "macos_min": "Catalina",
                                 "macos_max": "Catalina"},
    "laptop_ideapad_3": {"vendor": "amd", "generation": 9, "platform": "laptop",
                             "macos_min": "", "macos_max": ""},
    "mini_nuc8": {"vendor": "intel", "generation": 8, "platform": "mini",
                      "igpu": "3EA5", "macos_min": "Catalina", "macos_max": "Sonoma"},
    "mini_nuc10": {"vendor": "intel", "generation": 10, "platform": "mini",
                       "igpu": "9BC8", "macos_min": "Big Sur", "macos_max": "Sequoia"},
    "ws_xeon_e5_v3": {"vendor": "intel", "generation": 4, "platform": "workstation",
                          "dgpu": "73FF", "macos_min": "Monterey", "macos_max": "Monterey"},
    "ws_threadripper": {"vendor": "amd", "generation": 8, "platform": "workstation",
                            "dgpu": "67DF", "macos_min": "Catalina", "macos_max": "Ventura"},
}

CONFIGS = tuple(replace(c, **_STRUCT[c.key]) for c in CONFIGS if c.key in _STRUCT) + tuple(
    c for c in CONFIGS if c.key not in _STRUCT
)

# Новые записи каталога: старые платформы, свежие десктопы и ещё ноутбуки.
CONFIGS = (*CONFIGS, HwConfig("intel_sandy_desktop", CAT_DESKTOP_INTEL, "Intel Sandy Bridge · i5-2500K + HD 3000", "Intel Sandy Bridge · i5-2500K + HD 3000", cpu="Intel Core i5-2500K / i7-2600K", gpu="HD Graphics 3000", macos="High Sierra 10.13", status=STATUS_LIMITED, kexts=("FakeSMC", "WhateverGreen", "AppleALC", "IntelMausiEthernet"), ssdts=("SSDT-EC",), quirks=("Kernel: AppleCpuPmCfgLock, AppleXcpmCfgLock",), note="Только High Sierra: драйвер HD 3000 в более новых системах удалён. " "Для Sandy Bridge используется FakeSMC, а не VirtualSMC.", note_en="High Sierra only: the HD 3000 driver was removed later. Sandy Bridge " "uses FakeSMC instead of VirtualSMC.", sources=("oc_guide", "gpu_guide"), url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/sandy-bridge.html", vendor="intel", generation=2, platform="desktop", igpu="0126", macos_min="High Sierra", macos_max="High Sierra"), HwConfig("intel_ivy_desktop", CAT_DESKTOP_INTEL, "Intel Ivy Bridge · i5-3570K + HD 4000", "Intel Ivy Bridge · i5-3570K + HD 4000", cpu="Intel Core i5-3570K / i7-3770K", gpu="HD Graphics 4000", macos="Mojave 10.14 – Catalina 10.15", status=STATUS_LIMITED, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausiEthernet"), ssdts=("SSDT-EC", "SSDT-PLUG"), quirks=("Kernel: AppleCpuPmCfgLock",), note="Catalina — последняя система с драйвером HD 4000. Big Sur и новее " "только через OCLP и без аппаратного ускорения графики.", note_en="Catalina is the last release with an HD 4000 driver. Big Sur and " "newer only via OCLP and without graphics acceleration.", sources=("oc_guide", "gpu_guide", "oclp"), url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/ivy-bridge.html", vendor="intel", generation=3, platform="desktop", igpu="0162", macos_min="Mojave", macos_max="Catalina"), HwConfig("intel_kaby_desktop", CAT_DESKTOP_INTEL, "Intel Kaby Lake · i5-7600K + HD 630", "Intel Kaby Lake · i5-7600K + HD 630", cpu="Intel Core i5-7600K / i7-7700K", gpu="HD Graphics 630", macos="Big Sur 11 – Ventura 13", status=STATUS_NATIVE, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"), ssdts=("SSDT-PLUG", "SSDT-EC-USBX"), quirks=("DeviceProperties: AAPL,ig-platform-id 0x59120000",), note="Стабильный десктоп без дискретной карты: HD 630 тянет интерфейс, " "SMBIOS — iMac18,3. Sonoma требует OCLP из-за платформы 2017 года.", note_en="A stable desktop without a dGPU: HD 630 drives the UI, SMBIOS " "iMac18,3. Sonoma needs OCLP because the platform is 2017-era.", sources=("oc_guide", "gpu_guide", "oclp"), url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/kaby-lake.html", vendor="intel", generation=7, platform="desktop", igpu="5912", macos_min="Big Sur", macos_max="Ventura"), HwConfig("intel_raptor_desktop", CAT_DESKTOP_INTEL, "Intel Raptor Lake · i5-13600K + RX 6600", "Intel Raptor Lake · i5-13600K + RX 6600", cpu="Intel Core i5-13600K / i7-13700K", gpu="Radeon RX 6600 (iGPU не поддерживается)", macos="Ventura 13 – Tahoe 26", status=STATUS_PATCHED, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi", "CpuTopologyRebuild", "RestrictEvents"), ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"), quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"), note="Нужны патчи топологии P+E ядер (CpuTopologyRebuild) и dGPU: iGPU " "Alder/Raptor не имеет драйвера. SMBIOS — MacPro7,1; на Tahoe сборка идёт с теми же патчами.", note_en="P+E core topology patches (CpuTopologyRebuild) and a dGPU are " "required: Alder/Raptor iGPUs have no driver. Use MacPro7,1 SMBIOS; Tahoe builds use the same patches.", sources=("oc_guide", "gpu_amd", "alder_lake_guide"), url="https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake", vendor="intel", generation=13, platform="desktop", dgpu="73FF", macos_min="Ventura", macos_max="Tahoe"), HwConfig("amd_zen1_1600", CAT_DESKTOP_AMD, "AMD Ryzen 5 1600 · B350 + RX 570", "AMD Ryzen 5 1600 · B350 + RX 570", cpu="AMD Ryzen 5 1600 (Zen)", gpu="Radeon RX 570 (Polaris)", macos="Catalina 10.15 – Ventura 13", status=STATUS_PATCHED, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleMCEReporterDisabler"), ssdts=("SSDT-EC-USBX", "SSDT-PLUG"), quirks=("Kernel: AMD Vanilla (Zen)",), note="Zen первого поколения капризнее Zen 2/3: патчи подбираются под " "конкретное число ядер, а часть плат требует RebuildAppleMemoryMap.", note_en="First-gen Zen is pickier than Zen 2/3: patches depend on the core " "count and some boards need RebuildAppleMemoryMap.", sources=("oc_amd", "amd_osx", "efi_subhead"), url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html", vendor="amd", generation=8, platform="desktop", dgpu="67DF", macos_min="Catalina", macos_max="Ventura"), HwConfig("laptop_thinkpad_t440p", CAT_LAPTOP, "Lenovo ThinkPad T440p · i5-4300M + HD 4600", "Lenovo ThinkPad T440p · i5-4300M + HD 4600", cpu="Intel Core i5-4300M (Haswell)", gpu="HD Graphics 4600", macos="Catalina 10.15 – Monterey 12", status=STATUS_PATCHED, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "VoodooPS2Controller", "SMCBatteryManager"), ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"), quirks=("Kernel: AppleCpuPmCfgLock",), note="Классический Haswell-ноутбук: работает до Monterey, дальше нужен OCLP. " "Аккуратно с Wi-Fi: штатный Intel 7260 требует itlwm.", note_en="A classic Haswell laptop: works up to Monterey, then OCLP. Mind the " "Wi-Fi: the stock Intel 7260 needs itlwm.", sources=("oc_guide", "laptop_guide", "itlwm_compat"), url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/haswell.html", vendor="intel", generation=4, platform="laptop", igpu="0416", macos_min="Catalina", macos_max="Monterey"), HwConfig("mini_nuc7", CAT_MINI, "Intel NUC7i5BNH · i5-7260U + Iris Plus 640", "Intel NUC7i5BNH · i5-7260U + Iris Plus 640", cpu="Intel Core i5-7260U (Kaby Lake-U)", gpu="Iris Plus 640", macos="Big Sur 11 – Ventura 13", status=STATUS_PATCHED, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi", "itlwm"), ssdts=("SSDT-PLUG", "SSDT-EC-USBX"), quirks=("DeviceProperties: ig-platform-id 0x59260000",), note="Компактный вариант под macOS без дискретной карты. Wi-Fi Intel 8265 " "работает через itlwm + HeliPort, Bluetooth — через IntelBluetoothFirmware.", note_en="A compact macOS box without a dGPU. The Intel 8265 Wi-Fi works via " "itlwm + HeliPort, Bluetooth via IntelBluetoothFirmware.", sources=("oc_guide", "itlwm_compat"), url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/kaby-lake.html", vendor="intel", generation=7, platform="mini", igpu="5926", macos_min="Big Sur", macos_max="Ventura"), HwConfig("ws_x299_skylake_x", CAT_WORKSTATION, "Intel Core i9-7900X · X299 + RX 580", "Intel Core i9-7900X · X299 + RX 580", cpu="Intel Core i9-7900X (Skylake-X)", gpu="Radeon RX 580", macos="Monterey 12 – Sequoia 15", status=STATUS_NATIVE, kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"), ssdts=("SSDT-PLUG", "SSDT-EC-USBX"), quirks=("Kernel: AppleXcpmCfgLock",), note="Skylake-X поддерживается iMac Pro 2017 вплоть до Sonoma/Sequoia: " "SMBIOS iMacPro1,1, ускорение только через dGPU.", note_en="Skylake-X is covered by the 2017 iMac Pro up to Sonoma/Sequoia: use " "iMacPro1,1 SMBIOS, acceleration only via the dGPU.", sources=("oc_guide", "gpu_guide", "tonymacx86"), url="https://dortania.github.io/OpenCore-Install-Guide/config-HEDT/skylake-x.html", vendor="intel", generation=6, platform="workstation", dgpu="67DF", macos_min="Monterey", macos_max="Sequoia"))


# Pentium/Celeron и APU Cezanne: то, чего не хватало по итогам сообщество.
CONFIGS = (*CONFIGS,
    HwConfig(
        "intel_z790_14600k",
        CAT_DESKTOP_INTEL,
        "Intel Z790 · i5-14600K + RX 6600/6800",
        "Intel Z790 · i5-14600K + RX 6600/6800",
        cpu="Intel Core i5-14600K (6P+8E, Raptor Lake Refresh)",
        gpu="Radeon RX 6600 / RX 6800 (RTX 5060 Ti и UHD 770 не поддерживаются)",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "RealtekRTL8125",
               "CpuTopologyRebuild", "RestrictEvents", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Своей видеокарты у платформы нет: RTX 5060 Ti (Blackwell) не имеет "
             "драйверов ни в одной macOS, а UHD 770 — Xe без драйвера, поэтому нужна "
             "дискретная AMD (RX 6600 для 1080p или RX 6800/6900 XT). Wi-Fi AX211 "
             "(CNVi) работает через itlwm, на Sequoia и Tahoe — только с OCLP-патчем, "
             "AirDrop не будет. Звук ALC1200 — AppleALC, layout-id из набора "
             "1,2,3,4,5,7,11,27,28,29 (начните с alcid=11); в macOS 26 AppleHDA "
             "вырезан, аналоговый звук не заведётся. Сеть — Realtek 2.5G через "
             "RTL812xLucy. Нужны CpuTopologyRebuild + ProvideCurrentCpuInfo, "
             "SMBIOS MacPro7,1 (на Tahoe — iMac20,1 или MacPro7,1).",
        note_en="The platform has no usable GPU of its own: the RTX 5060 Ti (Blackwell) "
                "has no driver in any macOS, and the UHD 770 is Xe-based with no driver, "
                "so a discrete AMD card is required (RX 6600 for 1080p or RX 6800/6900 "
                "XT). AX211 (CNVi) Wi-Fi works via itlwm, on Sequoia and Tahoe only "
                "with an OCLP patch, and AirDrop is unavailable. ALC1200 audio uses "
                "AppleALC layouts 1,2,3,4,5,7,11,27,28,29 (start with alcid=11); macOS "
                "26 dropped AppleHDA, so analog audio will not work there. Networking "
                "is Realtek 2.5G via RTL812xLucy. CpuTopologyRebuild plus "
                "ProvideCurrentCpuInfo are required; SMBIOS MacPro7,1 (iMac20,1 or "
                "MacPro7,1 on Tahoe).",
        sources=("oc_guide", "gpu_guide", "itlwm_compat", "applealc_codecs",
                 "alder_lake_guide"),
        url="https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake",
        vendor="intel", generation=14, platform="desktop", dgpu="73FF",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "intel_z790_hero_14700k",
        CAT_DESKTOP_INTEL,
        "ASUS ROG Maximus Z790 Hero · i7-14700K + RX 6900 XT",
        "ASUS ROG Maximus Z790 Hero · i7-14700K + RX 6900 XT",
        cpu="Intel Core i7-14700K (8P+12E, Raptor Lake Refresh)",
        gpu="Radeon RX 6900 XT (Navi 21) + Thunderbolt 4 на плате",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AppleIGC",
               "CpuTopologyRebuild", "RestrictEvents", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX", "SSDT-USB-Reset"),
        quirks=("Kernel: ProvideCurrentCpuInfo",
                "Kernel: DisableIoMapper=false (AppleVTD для Thunderbolt 4)",
                "Booter: ResizeAppleGpuBars=0"),
        note="Плата с распаянным Thunderbolt 4 (Intel JHL8540 Maple Ridge): для TB "
             "нужен VT-d в BIOS и AppleVTD в OpenCore (DisableIoMapper=false). Без "
             "SSDT-DTBT устройства видны только после холодной загрузки, а сон и TB "
             "обычно конфликтуют — это ограничение macOS, а не сборки. Звук ALC4082 "
             "подключён по USB, а не по HDA: macOS видит его как обычное USB-аудио, "
             "AppleALC и alcid для него не нужны и не работают. Сеть I226-V "
             "заводится AppleIGC (IntelMausi её не поддерживает). Wi-Fi AX211 — через "
             "itlwm, на Sequoia — с OCLP-патчем. RX 6900 XT: agdpmod=pikera, версии "
             "XTXH (0x73AF) требуют спуфа на 6900 XT. Нужны CpuTopologyRebuild и "
             "ProvideCurrentCpuInfo, SMBIOS MacPro7,1.",
        note_en="This board has Thunderbolt 4 soldered on (Intel JHL8540 Maple Ridge): "
                "TB needs VT-d in BIOS and AppleVTD in OpenCore (DisableIoMapper=false). "
                "Without SSDT-DTBT devices only appear after a cold boot, and sleep plus "
                "TB usually conflict — that is a macOS limitation, not a build error. "
                "ALC4082 audio is USB-attached rather than HDA, so macOS sees it as "
                "ordinary USB audio; AppleALC and alcid neither help nor apply. I226-V "
                "networking uses AppleIGC (IntelMausi does not "
                "support it). AX211 Wi-Fi goes through itlwm, with an OCLP patch on "
                "Sequoia. RX 6900 XT needs agdpmod=pikera; XTXH variants (0x73AF) must "
                "be spoofed to 6900 XT. CpuTopologyRebuild and ProvideCurrentCpuInfo are "
                "required; SMBIOS MacPro7,1.",
        sources=("oc_guide", "gpu_amd", "itlwm_compat", "applealc_codecs",
                 "alder_lake_guide"),
        url="https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake",
        vendor="intel", generation=14, platform="desktop", dgpu="73BF",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "intel_pentium_g5400",
        CAT_DESKTOP_INTEL,
        "Intel Pentium Gold G5400 / Celeron + RX 580",
        "Intel Pentium Gold G5400 / Celeron + RX 580",
        cpu="Intel Pentium Gold G5400 / Celeron G5905",
        gpu="iGPU отключена + Radeon RX 580",
        macos="Ventura 13 – Sonoma 14",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC"),
        quirks=("Kernel: Emulate Cpuid1Data A0060300…, DummyPowerManagement",),
        note="Pentium/Celeron 7–12 поколений: встроенная графика не поддерживается, "
             "нужна дискретная карта. macOS запускается с подменой CPUID и "
             "DummyPowerManagement, иначе паника AppleIntelCPUPowerManagement.",
        note_en="Pentium/Celeron 7th–12th gen: the iGPU is unsupported, a discrete GPU "
                "is required. Boot needs CPUID spoofing and DummyPowerManagement, "
                "otherwise AppleIntelCPUPowerManagement panics.",
        sources=("oc_guide", "gpu_amd"),
        url="",
        vendor="intel", generation=10, platform="desktop", igpu="9BC8", dgpu="67DF",
        macos_min="Ventura", macos_max="Sonoma",
    ),
    HwConfig(
        "amd_ryzen_5600g",
        CAT_DESKTOP_AMD,
        "AMD Ryzen 5 5600G (Cezanne) + Vega 7",
        "AMD Ryzen 5 5600G (Cezanne) + Vega 7",
        cpu="AMD Ryzen 5 5600G / 5700G (Zen 3)",
        gpu="Radeon Vega 7 (NootedRed)",
        macos="Big Sur 11 – Sonoma 14",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla",),
        note="APU Cezanne: графику поднимает NootedRed вместо WhateverGreen. "
             "Нужны AMD-патчи ядра и проверка сна/USB — как на других Ryzen.",
        note_en="Cezanne APU: NootedRed provides graphics instead of WhateverGreen. "
                "AMD kernel patches and sleep/USB checks are required as on other Ryzen.",
        sources=("oc_amd", "amd_osx"),
        url="https://github.com/ChefKissInc/NootedRed",
        vendor="amd", generation=11, platform="desktop", igpu="1638",
        macos_min="Big Sur", macos_max="Sonoma",
    ),
    HwConfig(
        "intel_z690_12900k",
        CAT_DESKTOP_INTEL,
        "Gigabyte Z690 Aorus Elite DDR4 · i9-12900K + RX 580",
        "Gigabyte Z690 Aorus Elite DDR4 · i9-12900K + RX 580",
        cpu="Intel Core i9-12900K (8P+8E, Alder Lake)",
        gpu="Radeon RX 580 (Polaris 20)",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "CpuTopologyRebuild", "RestrictEvents", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Первый массовый вариант Alder Lake: гибридные ядра требуют "
             "CpuTopologyRebuild и ProvideCurrentCpuInfo, иначе система видит "
             "только P-ядра. UHD 770 (Xe) драйвера не имеет, картинку даёт RX 580. "
             "Wi-Fi BRCM20702 нативный, Bluetooth иногда отваливается после сна — "
             "лечится acpi-wake-type. SMBIOS MacPro7,1.",
        note_en="The mainstream Alder Lake build: hybrid cores need "
                "CpuTopologyRebuild and ProvideCurrentCpuInfo, otherwise only P-cores "
                "are visible. UHD 770 (Xe) has no driver, so the RX 580 drives the "
                "display. BRCM20702 Wi-Fi is native; Bluetooth occasionally drops after "
                "sleep, fixed with acpi-wake-type. SMBIOS MacPro7,1.",
        sources=("alder_lake_guide", "oc_guide", "gpu_amd", "wireless_guide"),
        url="https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake",
        vendor="intel", generation=12, platform="desktop", dgpu="67DF",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "intel_b660_12400",
        CAT_DESKTOP_INTEL,
        "Gigabyte B660M DS3H DDR4 · i5-12400 + RX 6600",
        "Gigabyte B660M DS3H DDR4 · i5-12400 + RX 6600",
        cpu="Intel Core i5-12400 (6P, Alder Lake)",
        gpu="Radeon RX 6600 (Navi 23)",
        macos="Ventura 13 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "CpuTopologyRebuild", "RestrictEvents", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Народная бюджетная связка: i5-12400 без E-ядер, поэтому "
             "CpuTopologyRebuild не обязателен, но с ним стабильнее отображение "
             "ядер. Звук ALC897 — AppleALC, начните с alcid=11. AX210 работает "
             "через itlwm, AirDrop и Handoff недоступны. SMBIOS MacPro7,1.",
        note_en="The affordable favourite: the i5-12400 has no E-cores, so "
                "CpuTopologyRebuild is optional but keeps core reporting tidy. "
                "ALC897 audio works with AppleALC, start at alcid=11. AX210 runs via "
                "itlwm; AirDrop and Handoff are unavailable. SMBIOS MacPro7,1.",
        sources=("alder_lake_guide", "oc_guide", "itlwm_compat", "applealc_codecs"),
        url="https://chriswayg.gitbook.io/opencore-visual-beginners-guide/advanced-topics/using-alder-lake",
        vendor="intel", generation=12, platform="desktop", dgpu="73FF",
        macos_min="Ventura", macos_max="Tahoe",
    ),
    HwConfig(
        "intel_b660_i3_12100",
        CAT_DESKTOP_INTEL,
        "ASUS TUF B660M-PLUS D4 · i3-12100 + RX 580",
        "ASUS TUF B660M-PLUS D4 · i3-12100 + RX 580",
        cpu="Intel Core i3-12100 (4P, Alder Lake)",
        gpu="Radeon RX 580 (Polaris 20)",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "RestrictEvents"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Booter: ResizeAppleGpuBars=0",),
        note="Самый дешёвый вход в Alder Lake: четыре P-ядра без гибридной "
             "топологии, поэтому лишних патчей не нужно. BCM943602CS даёт "
             "нативный Wi-Fi и AirDrop, ALC897 — AppleALC (alcid=11). "
             "SMBIOS iMac20,1 или MacPro7,1.",
        note_en="The cheapest way into Alder Lake: four P-cores without hybrid "
                "topology, so no extra patches are needed. BCM943602CS provides "
                "native Wi-Fi and AirDrop, ALC897 uses AppleALC (alcid=11). "
                "SMBIOS iMac20,1 or MacPro7,1.",
        sources=("oc_guide", "gpu_amd", "wireless_guide", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/alder-lake.html",
        vendor="intel", generation=12, platform="desktop", dgpu="67DF",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_b550_5600x",
        CAT_DESKTOP_AMD,
        "MSI MAG B550 Tomahawk · Ryzen 5 5600X + RX 580",
        "MSI MAG B550 Tomahawk · Ryzen 5 5600X + RX 580",
        cpu="AMD Ryzen 5 5600X (Zen 3, 6 ядер)",
        gpu="Radeon RX 580 (Polaris 20)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Классика AM4: AMD-патчи ядра обязательны, иначе система не "
             "стартует. Сеть 2.5G — RTL812xLucy, звук ALC1200 — AppleALC "
             "(alcid=11). BCM94360CD нативный до Ventura, на Sonoma и новее нужен "
             "OCLP. SMBIOS MacPro7,1.",
        note_en="AM4 classic: AMD kernel patches are mandatory or the system will "
                "not boot. 2.5G networking uses RTL812xLucy, ALC1200 audio "
                "uses AppleALC (alcid=11). BCM94360CD is native up to Ventura and "
                "needs OCLP on Sonoma and newer. SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx", "itlwm_compat", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="67DF",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_x570_5950x",
        CAT_DESKTOP_AMD,
        "ASUS ROG Strix X570-E Gaming · Ryzen 9 5950X + RX 5700 XT",
        "ASUS ROG Strix X570-E Gaming · Ryzen 9 5950X + RX 5700 XT",
        cpu="AMD Ryzen 9 5950X (Zen 3, 16 ядер)",
        gpu="Radeon RX 5700 XT (Navi 10)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Шестнадцать ядер Zen 3: AMD Vanilla, SMCAMDProcessor для "
             "мониторинга, Navi 10 требует agdpmod=pikera в boot-args. "
             "Wi-Fi на плате Intel — через itlwm, AirDrop не будет. "
             "SMBIOS MacPro7,1.",
        note_en="Sixteen Zen 3 cores: AMD Vanilla plus SMCAMDProcessor for "
                "monitoring, and Navi 10 needs agdpmod=pikera in boot-args. "
                "On-board Intel Wi-Fi goes through itlwm, so no AirDrop. "
                "SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="731F",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_x570_5900x",
        CAT_DESKTOP_AMD,
        "ASUS ROG Crosshair VIII Hero WiFi · Ryzen 9 5900X + RX 6800",
        "ASUS ROG Crosshair VIII Hero WiFi · Ryzen 9 5900X + RX 6800",
        cpu="AMD Ryzen 9 5900X (Zen 3, 12 ядер)",
        gpu="Radeon RX 6800 (Navi 21)",
        macos="Monterey 12 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor", "itlwm"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="RDNA2 на X570: agdpmod=pikera обязателен, иначе чёрный экран "
             "после загрузки драйвера. Wi-Fi платы (Intel AX200) — через itlwm, "
             "Bluetooth через IntelBluetoothFirmware. SMBIOS MacPro7,1.",
        note_en="RDNA2 on X570: agdpmod=pikera is required, otherwise a black "
                "screen after the driver loads. Board Wi-Fi (Intel AX200) runs via "
                "itlwm, Bluetooth via IntelBluetoothFirmware. SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="73BF",
        macos_min="Monterey", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_b650_7600",
        CAT_DESKTOP_AMD,
        "ASRock B650M Pro RS WiFi · Ryzen 5 7600 + RX 6600",
        "ASRock B650M Pro RS WiFi · Ryzen 5 7600 + RX 6600",
        cpu="AMD Ryzen 5 7600 (Zen 4, 6 ядер)",
        gpu="Radeon RX 6600 (Navi 23)",
        macos="Ventura 13 – Tahoe 26",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Первая AM5-платформа в каталоге: DDR5, PCIe 5.0 и Zen 4 работают, "
             "но MediaTek MT7922 (штатный Wi-Fi) в macOS не поддерживается — "
             "только Ethernet. Выключение и сон нестабильны, помогает "
             "PowerTimeoutKernelPanic=false. SMBIOS MacPro7,1.",
        note_en="The first AM5 platform in the catalog: DDR5, PCIe 5.0 and Zen 4 "
                "work, but the stock MediaTek MT7922 Wi-Fi is unsupported in macOS — "
                "Ethernet only. Shutdown and sleep are unstable; "
                "PowerTimeoutKernelPanic=false helps. SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=12, platform="desktop", dgpu="73FF",
        macos_min="Ventura", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_deskmini_x300",
        CAT_MINI,
        "ASRock DeskMini X300 · Ryzen 5 4650G + Vega 7",
        "ASRock DeskMini X300 · Ryzen 5 4650G + Vega 7",
        cpu="AMD Ryzen 5 4650G (Renoir, Zen 2)",
        gpu="Radeon Vega 7 (интегрированная)",
        macos="Big Sur 11 – Sonoma 14",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC",
               "RealtekRTL8125"),
        ssdts=("SSDT-EC-USBX",),
        quirks=("Kernel: AMD Vanilla",),
        note="Компактный APU-мини-ПК: графику даёт NootedRed, WhateverGreen не "
             "нужен. Звук — alcid=13, DisplayPort не даёт картинку до загрузки "
             "драйвера, поэтому монитор лучше вешать на HDMI. Микрофон и часть "
             "багов NootedRed остаются. SMBIOS MacPro7,1.",
        note_en="A compact APU mini-PC: NootedRed provides graphics and "
                "WhateverGreen is not needed. Audio uses alcid=13, DisplayPort "
                "stays dark until the driver loads, so prefer HDMI. The microphone "
                "and some NootedRed bugs remain. SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx"),
        url="https://github.com/ChefKissInc/NootedRed",
        vendor="amd", generation=10, platform="mini", igpu="1638",
        macos_min="Big Sur", macos_max="Sonoma",
    ),
    HwConfig(
        "ws_trx40_3960x",
        CAT_WORKSTATION,
        "MSI Creator TRX40 · Threadripper 3960X + RX 6950 XT",
        "MSI Creator TRX40 · Threadripper 3960X + RX 6950 XT",
        cpu="AMD Ryzen Threadripper 3960X (Zen 2, 24 ядра)",
        gpu="Radeon RX 6950 XT (Navi 21, NootRX)",
        macos="Monterey 12 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootRX", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor", "itlwm"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla", "Kernel: ProvideCurrentCpuInfo"),
        note="HEDT на TRX40: 24 ядра, 10GbE и сон работают, но RX 6950 XT "
             "заводится только через NootRX, а не WhateverGreen. Wi-Fi AX200 — "
             "itlwm. SMBIOS MacPro7,1, иначе ломается управление питанием.",
        note_en="TRX40 HEDT: 24 cores, 10GbE and sleep work, but the RX 6950 XT "
                "needs NootRX rather than WhateverGreen. AX200 Wi-Fi runs via "
                "itlwm. SMBIOS MacPro7,1, otherwise power management breaks.",
        sources=("oc_amd", "amd_osx", "gpu_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=10, platform="workstation", dgpu="73A5",
        macos_min="Monterey", macos_max="Tahoe",
    ),
    HwConfig(
        "ws_x299_10980xe",
        CAT_WORKSTATION,
        "ASUS Pro WS X299 Sage II · i9-10980XE + RX 580",
        "ASUS Pro WS X299 Sage II · i9-10980XE + RX 580",
        cpu="Intel Core i9-10980XE (Cascade Lake-X, 18 ядер)",
        gpu="Radeon RX 580 (Polaris 20)",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AppleXcpmCfgLock", "Kernel: AppleCpuPmCfgLock"),
        note="X299 без разгона по шине: нужны AppleXcpmCfgLock и "
             "AppleCpuPmCfgLock, иначе паника на старте. SMBIOS MacPro7,1; "
             "Sidecar на этой модели не работает — ограничение macOS. "
             "BCM943602CDP даёт нативный Wi-Fi.",
        note_en="X299 without BCLK overclocking: AppleXcpmCfgLock and "
                "AppleCpuPmCfgLock are required, otherwise it panics on boot. "
                "SMBIOS MacPro7,1; Sidecar does not work on this model — a macOS "
                "limitation. BCM943602CDP provides native Wi-Fi.",
        sources=("oc_guide", "gpu_amd", "wireless_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/skylake-x.html",
        vendor="intel", generation=10, platform="workstation", dgpu="67DF",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_x1c6",
        CAT_LAPTOP,
        "Lenovo ThinkPad X1 Carbon Gen 6 · i5-8250U + UHD 620",
        "Lenovo ThinkPad X1 Carbon Gen 6 · i5-8250U + UHD 620",
        cpu="Intel Core i5-8250U / i7-8550U (Kaby Lake-R)",
        gpu="UHD 620 (iGPU)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-USB-Reset"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="Рабочая лошадка для ноутбука: звук ALC285 с layout-id 21, "
             "батарея через SMCBatteryManager, тачпад по PS2. Wi-Fi — "
             "BCM94360CS2 (нативный) или Intel AX200 через itlwm. Не работают "
             "сканер отпечатков, WWAN и hot-plug USB 3.1 Gen2. SMBIOS "
             "MacBookPro15,2.",
        note_en="A dependable laptop build: ALC285 audio with layout-id 21, "
                "battery via SMCBatteryManager, PS2 touchpad. Wi-Fi is either "
                "BCM94360CS2 (native) or Intel AX200 via itlwm. The fingerprint "
                "reader, WWAN and USB 3.1 Gen2 hot-plug do not work. SMBIOS "
                "MacBookPro15,2.",
        sources=("laptop_guide", "oc_guide", "applealc_codecs", "itlwm_compat"),
        url="https://tylernguyen.github.io/x1c6-hackintosh/",
        vendor="intel", generation=8, platform="laptop", igpu="5917",
        macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_xps9570",
        CAT_LAPTOP,
        "Dell XPS 15 9570 · i7-8750H + UHD 630",
        "Dell XPS 15 9570 · i7-8750H + UHD 630",
        cpu="Intel Core i7-8750H (Coffee Lake-H, 6 ядер)",
        gpu="UHD 630 (iGPU), GeForce GTX 1050 Ti отключена",
        macos="Ventura 13 – Sonoma 14",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-USB-Reset"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="Шестиядерный ноутбук с отключённой Nvidia (-wegnoegpu): картинку "
             "даёт UHD 630, звук ALC298, тачпад по PS2 с жестами. Wi-Fi AX200 "
             "через itlwm — AirDrop нет, с Broadcom DW1830 работает. "
             "Thunderbolt виден только при холодной загрузке. SMBIOS "
             "MacBookPro15,1.",
        note_en="A six-core laptop with the Nvidia GPU disabled (-wegnoegpu): the "
                "UHD 630 drives the display, audio is ALC298, the touchpad works "
                "over PS2 with gestures. AX200 Wi-Fi via itlwm has no AirDrop; "
                "Broadcom DW1830 works fully. Thunderbolt is visible only on a cold "
                "boot. SMBIOS MacBookPro15,1.",
        sources=("laptop_guide", "oc_guide", "applealc_codecs", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        vendor="intel", generation=9, platform="laptop", igpu="3E9B",
        macos_min="Ventura", macos_max="Sonoma",
    ),
    HwConfig(
        "intel_b460_10400",
        CAT_DESKTOP_INTEL,
        "Intel B460 · i5-10400 + UHD 630",
        "Intel B460 · i5-10400 + UHD 630",
        cpu="Intel Core i5-10400 (Comet Lake-S, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU, ускорение работает)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "SMCProcessor", "SMCSuperIO", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-AWAC"),
        quirks=("DeviceProperties: ig-platform-id 0x9BC50003",),
        note="Comet Lake без дискретной карты: UHD 630 тянет интерфейс вплоть до "
             "Tahoe, отдельный dGPU не нужен. На 400-й серии обязателен SSDT-AWAC, "
             "иначе плата не стартует. SMBIOS iMac20,1, alcid подбирается по коду "
             "ALC (ALC1200 — 11); в Tahoe AppleHDA вырезан, аналоговый звук не "
             "заведётся. Wi-Fi Intel AX200/AX201 — через itlwm, AirDrop не будет.",
        note_en="Comet Lake without a dGPU: the UHD 630 drives the UI up to Tahoe, no "
                "discrete card needed. SSDT-AWAC is mandatory on 400-series boards "
                "or the board will not boot. SMBIOS iMac20,1; pick alcid by the ALC "
                "code (ALC1200 — 11). Tahoe dropped AppleHDA, so analog audio will "
                "not work there. Intel AX200/AX201 Wi-Fi runs via itlwm, no AirDrop.",
        sources=("oc_guide", "gpu_guide", "itlwm_compat", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/comet-lake.html",
        vendor="intel", generation=10, platform="desktop", igpu="9BC5",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_comet_u_10110u",
        CAT_LAPTOP,
        "Comet Lake-U · i3-10110U + UHD 620, MX250 отключена",
        "Comet Lake-U · i3-10110U + UHD 620, MX250 disabled",
        cpu="Intel Core i3-10110U (Comet Lake-U, 2 ядра / 4 потока)",
        gpu="UHD Graphics (Comet-U), GeForce MX250 отключена",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "CPUFriend", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("DeviceProperties: ig-platform-id 0x9BC80003", "Booter: -wegnoegpu"),
        note="Бюджетный Comet-U ноутбук: картинку даёт iGPU, NVIDIA MX250 "
             "неподдерживаемая — её надо гасить через -wegnoegpu, иначе будут "
             "чёрный экран и паника. Батарея через SMCBatteryManager, тачпад по "
             "PS2, Wi-Fi AX201 через itlwm. SMBIOS MacBookPro16,2. Состояние "
             "проверено сообществом частично: сон и яркость требуют подбора.",
        note_en="A budget Comet-U laptop: the iGPU drives the display and the "
                "unsupported NVIDIA MX250 must be disabled with -wegnoegpu, "
                "otherwise expect a black screen and a panic. Battery via "
                "SMCBatteryManager, PS2 touchpad, AX201 Wi-Fi via itlwm. SMBIOS "
                "MacBookPro16,2. Community-verified only partially: sleep and "
                "brightness need tuning.",
        sources=("laptop_guide", "oc_guide", "itlwm_compat", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        vendor="intel", generation=10, platform="laptop", igpu="9BC8",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_x1c8",
        CAT_LAPTOP,
        "Lenovo ThinkPad X1 Carbon Gen 8 · i7-10610U",
        "Lenovo ThinkPad X1 Carbon Gen 8 · i7-10610U",
        cpu="Intel Core i7-10610U (Comet Lake-U, 4 ядра)",
        gpu="UHD Graphics (Comet-U)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "CPUFriend", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-USB-Reset"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="Свежий ThinkPad на Comet-U: UHD 620 с ускорением, звук ALC285 "
             "(layout-id 21), батарея и тачпад штатные. Wi-Fi AX201 через itlwm, "
             "Bluetooth — IntelBluetoothFirmware; сканер отпечатков не работает. "
             "Нужны кастомный SMBIOS (MacBookPro16,2) и карта USB, иначе "
             "не поднимается тачпад после сна.",
        note_en="A newer ThinkPad on Comet-U: accelerated UHD 620, ALC285 audio "
                "(layout-id 21), native battery and touchpad. AX201 Wi-Fi via "
                "itlwm, Bluetooth via IntelBluetoothFirmware; the fingerprint "
                "reader does not work. A custom SMBIOS (MacBookPro16,2) and a USB "
                "map are required, or the touchpad dies after sleep.",
        sources=("laptop_guide", "oc_guide", "itlwm_compat", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        vendor="intel", generation=10, platform="laptop", igpu="9BC8",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_t14g2",
        CAT_LAPTOP,
        "Lenovo ThinkPad T14 Gen 2 · i5-1145G7",
        "Lenovo ThinkPad T14 Gen 2 · i5-1145G7",
        cpu="Intel Core i5-1145G7 (Tiger Lake, 4 ядра)",
        gpu="Iris Xe Graphics",
        macos="Big Sur 11 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "AppleALC", "VoodooPS2Controller",
               "SMCBatteryManager", "CPUFriend", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="Tiger Lake берётся только с ограничениями: у Iris Xe нет "
             "официального драйвера, ускорение (QE/CI) даёт лишь экспериментальный "
             "WhateverXe вместо WhateverGreen — без него система стартует, но "
             "интерфейс рисует программно. Wi-Fi AX201 через itlwm, звук ALC257, "
             "тачпад по PS2. SMBIOS MacBookPro16,2. Статус — «ограничено»: для "
             "работы с графикой нужен отдельный ноутбук или eGPU.",
        note_en="Tiger Lake only works with limitations: the Iris Xe has no official "
                "driver, and QE/CI acceleration comes only from the experimental "
                "WhateverXe in place of WhateverGreen — without it the system boots "
                "but renders in software. AX201 Wi-Fi via itlwm, ALC257 audio, PS2 "
                "touchpad. SMBIOS MacBookPro16,2. Status is limited: for real "
                "graphics work use another laptop or an eGPU.",
        sources=("laptop_guide", "gpu_guide", "itlwm_compat", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/ice-lake.html",
        vendor="intel", generation=11, platform="laptop", igpu="9A49",
        macos_min="Big Sur", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_b550_5600",
        CAT_DESKTOP_AMD,
        "AMD B550 · Ryzen 5 5600 + RX 6600 XT",
        "AMD B550 · Ryzen 5 5600 + RX 6600 XT",
        cpu="AMD Ryzen 5 5600 (Zen 3, 6 ядер)",
        gpu="Radeon RX 6600 XT (Navi 23)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootRX", "AppleALC", "RealtekRTL8125",
               "SMCAMDProcessor"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Booter: agdpmod=pikera",),
        note="Navi 23 (RX 6600/6600 XT) держится на NootRX, а не на "
             "WhateverGreen: кекст берётся кнопкой «Скачать NootRX…» в окне "
             "сборки, иначе получите чёрный экран после загрузки драйвера. "
             "Нужен agdpmod=pikera. Звук ALC1200/ALC897 через AppleALC, сеть "
             "Realtek 2.5G. SMBIOS MacPro7,1. На Tahoe звук только через "
             "VoodooHDA или цифровой выход.",
        note_en="Navi 23 (RX 6600/6600 XT) relies on NootRX, not WhateverGreen: "
                "grab it with the Download NootRX button in the build window, or "
                "you get a black screen once the driver loads. agdpmod=pikera is "
                "required. ALC1200/ALC897 audio via AppleALC, Realtek 2.5G "
                "networking. SMBIOS MacPro7,1. On Tahoe audio is VoodooHDA or "
                "digital output only.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "applealc_codecs"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="73FF",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_b650_7600x",
        CAT_DESKTOP_AMD,
        "AMD B650 · Ryzen 5 7600X + RX 5700",
        "AMD B650 · Ryzen 5 7600X + RX 5700",
        cpu="AMD Ryzen 5 7600X (Zen 4, 6 ядер)",
        gpu="Radeon RX 5700 (Navi 10)",
        macos="Ventura 13 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "SMCAMDProcessor"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla (Zen 4), ProvideCurrentCpuInfo",
                "Booter: agdpmod=pikera"),
        note="Zen 4 (family 19h) поддерживается AMD Vanilla, но требует патча "
             "IOPCIFamily и ProvideCurrentCpuInfo — без них зависание на "
             "старте. RX 5700 нативная, NootRX не нужен, но обязателен "
             "agdpmod=pikera. Проверьте, что ядро 6-ядерное: набор патчей "
             "подбирается по числу ядер. SMBIOS MacPro7,1, Wi-Fi через itlwm.",
        note_en="Zen 4 (family 19h) works with AMD Vanilla but needs the "
                "IOPCIFamily patch and ProvideCurrentCpuInfo — without them it "
                "hangs at boot. The RX 5700 is native, no NootRX, but agdpmod="
                "pikera is mandatory. Make sure the core count matches (6 cores) "
                "because the patch set is chosen by core count. SMBIOS MacPro7,1, "
                "Wi-Fi via itlwm.",
        sources=("oc_amd", "amd_osx", "gpu_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=12, platform="desktop", dgpu="731F",
        macos_min="Ventura", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_beelink_ser5",
        CAT_MINI,
        "Beelink SER5 Pro · Ryzen 5 5800H + Vega 8",
        "Beelink SER5 Pro · Ryzen 5 5800H + Vega 8",
        cpu="AMD Ryzen 5 5800H (Cezanne, Zen 3, 8 ядер)",
        gpu="Radeon Vega 8 (APU)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC", "RealtekRTL8125"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Мини-ПК на Cezanne: ускорение даёт NootedRed (WhateverGreen и NootRX "
             "с ним не ставятся). Видеовыходов два, оба работают через "
             "framebuffer APU. Сеть — Intel i225-V, на Catalina/Monterey её "
             "держит штатный кекст, на новых системах бывает нужен "
             "AppleIntelI210Ethernet. Wi-Fi AX200 меняется на BCM94360Z3 — "
             "родная карта через itlwm работает без AirDrop. SMBIOS MacPro7,1.",
        note_en="A Cezanne mini PC: acceleration comes from NootedRed (WhateverGreen "
                "and NootRX are not installed with it). Both video outputs work "
                "through the APU framebuffer. Networking is Intel i225-V: stock "
                "kext on Catalina/Monterey, newer releases sometimes need "
                "AppleIntelI210Ethernet. Swap AX200 for BCM94360Z3 — the stock "
                "card works via itlwm without AirDrop. SMBIOS MacPro7,1.",
        sources=("oc_amd", "amd_osx", "gpu_guide", "applealc_codecs"),
        url="https://github.com/daliansky/Beelink-SER5-Hackintosh",
        vendor="amd", generation=11, platform="mini", igpu="1638",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_nuc11_tiger",
        CAT_MINI,
        "Intel NUC11 · i5-1135G7 + Iris Xe (WhateverXe)",
        "Intel NUC11 · i5-1135G7 + Iris Xe (WhateverXe)",
        cpu="Intel Core i5-1135G7 (Tiger Lake, 4 ядра)",
        gpu="Iris Xe Graphics (96 EU)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC", "IntelMausi",
               "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Booter: -allow3d -disablegfxfirmware",),
        note="Единственный путь к ускорению Xe-LP — экспериментальный WhateverXe "
             "вместо WhateverGreen: Metal и OpenGL работают, аппаратные "
             "H.264/HEVC тоже, но это не официальный драйвер Apple. Нужны DVMT "
             "96 МБ в BIOS и бут-арги -allow3d -disablegfxfirmware; на части "
             "систем требуются патчи OCLP. Wi-Fi CNVi (AX201/AX211) через itlwm, "
             "сеть — Intel i225. Статус «ограничено»: возможны подвисания и "
             "проблемы с внешними дисплеями.",
        note_en="The only route to Xe-LP acceleration is the experimental "
                "WhateverXe in place of WhateverGreen: Metal and OpenGL work, and "
                "so does hardware H.264/HEVC, but it is not an official Apple "
                "driver. Set DVMT to 96 MB in BIOS and use -allow3d "
                "-disablegfxfirmware; some systems also need OCLP patches. CNVi "
                "Wi-Fi (AX201/AX211) via itlwm, Intel i225 networking. Status is "
                "limited: stalls and external-display quirks are possible.",
        sources=("gpu_guide", "itlwm_compat", "applealc_codecs", "oc_guide"),
        url="https://github.com/b00t0x/WhateverXe",
        vendor="intel", generation=11, platform="mini", igpu="9A49",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_thinkpad_e15g3",
        CAT_LAPTOP,
        "Lenovo ThinkPad E15 Gen 3 · Ryzen 5 5600U + Vega 7",
        "Lenovo ThinkPad E15 Gen 3 · Ryzen 5 5600U + Vega 7",
        cpu="AMD Ryzen 5 5600U (Cezanne, Zen 3, 6 ядер)",
        gpu="Radeon Vega 7 (APU)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AMD Vanilla",),
        note="AMD-ноутбук на Cezanne: ускорение через NootedRed, но аппаратного "
             "декодирования видео у APU нет — YouTube и плееры грузят процессор. "
             "Сон нестабилен, батарея управляется хуже, чем на Intel. Wi-Fi "
             "AX200 через itlwm (AirDrop нет), тачпад по PS2, звук ALC257. "
             "SMBIOS MacBookPro16,2. Проверено сообществом до Sonoma, на Tahoe "
             "нужны 1–2 ГБ UMA-памяти под iGPU.",
        note_en="A Cezanne AMD laptop: acceleration via NootedRed, but the APU has "
                "no hardware video decoding, so YouTube and players hammer the "
                "CPU. Sleep is unreliable and battery management is weaker than on "
                "Intel. AX200 Wi-Fi via itlwm (no AirDrop), PS2 touchpad, ALC257 "
                "audio. SMBIOS MacBookPro16,2. Community-verified up to Sonoma; on "
                "Tahoe allocate 1–2 GB of UMA memory to the iGPU.",
        sources=("oc_amd", "amd_osx", "laptop_guide", "itlwm_compat"),
        url="https://github.com/Seymour-Nguyen/ThinkPad-E15-Gen3-AMD-Ryzen-5-5600U-Hackintosh",
        vendor="amd", generation=11, platform="laptop", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_alder_uhd770",
        CAT_MINI,
        "Мини-ПК Alder Lake-S · i7-12700 + UHD 770 (WhateverXe)",
        "Alder Lake-S mini PC · i7-12700 + UHD 770 (WhateverXe)",
        cpu="Intel Core i7-12700 (Alder Lake-S, 8P+4E)",
        gpu="UHD Graphics 770 (32 EU)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverXe", "AppleALC", "AppleIGC",
               "CpuTopologyRebuild", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Booter: -allow3d -disablegfxfirmware", "Setup: DVMT 96 МБ"),
        note="Alder Lake-S с UHD 770 — одна из немногих платформ Xe, которую "
             "официально проверяли на WhateverXe: работают HDMI, DisplayPort и "
             "USB-C, до трёх дисплеев, Safari-видео и Widevine, macOS от Big Sur "
             "до Tahoe. Нужны DVMT 96 МБ (или -igfxdvmt при 60 МБ), "
             "csr-active-config 03080000 и пакет WhateverXe Graphics в "
             "/Library; вместе с WhateverGreen ставить нельзя. Сеть i225 через "
             "штатный кекст, i226 — через AppleIGC (нестабильно). Слабое место — "
             "сон и переподключение DisplayPort.",
        note_en="Alder Lake-S with the UHD 770 is one of the few Xe platforms the "
                "WhateverXe author actually tested: HDMI, DisplayPort and USB-C "
                "work, up to three displays, Safari video and Widevine, macOS from "
                "Big Sur to Tahoe. Set DVMT to 96 MB (or -igfxdvmt at 60 MB), "
                "csr-active-config 03080000, and install the WhateverXe Graphics "
                "package into /Library; never combine it with WhateverGreen. i225 "
                "works with the stock kext, i226 via AppleIGC (flaky). Sleep and "
                "DisplayPort reconnects are the weak spots.",
        sources=("gpu_guide", "itlwm_compat", "applealc_codecs", "oc_guide"),
        url="https://github.com/b00t0x/WhateverXe",
        vendor="intel", generation=12, platform="mini", igpu="4680",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "intel_z890_ultra9_285k",
        CAT_DESKTOP_INTEL,
        "Gigabyte Z890 AORUS · Core Ultra 9 285K + RX 6950 XT",
        "Gigabyte Z890 AORUS · Core Ultra 9 285K + RX 6950 XT",
        cpu="Intel Core Ultra 9 285K (Arrow Lake-S, 8P+16E)",
        gpu="Radeon RX 6950 XT (iGPU Arrow Lake не поддерживается)",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "CpuTopologyRebuild", "RestrictEvents"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Arrow Lake работает только с дискретной AMD-картой: iGPU Core Ultra "
             "200 официально не поддерживается (Xe-LPG — отдельный "
             "экспериментальный проект XeGfx, на Z890 пока без вывода картинки). "
             "Есть публичные EFI на Tahoe 26.x (Gigabyte Z890, MSI Z890-P): "
             "SMBIOS MacPro7,1 или iMacPro1,1, NVMeFix ставить нельзя — вешает "
             "загрузку, а без CpuTopologyRebuild возможны проблемы с E-ядрами. "
             "Thunderbolt на время установки лучше отключить. Сон не подтверждён.",
        note_en="Arrow Lake only works with a discrete AMD card: the Core Ultra 200 "
                "iGPU is not supported (Xe-LPG is a separate experimental project, "
                "XeGfx, and on Z890 it does not drive the display yet). Public EFIs "
                "exist on Tahoe 26.x (Gigabyte Z890, MSI Z890-P): SMBIOS MacPro7,1 "
                "or iMacPro1,1, do not install NVMeFix — it hangs the boot, and "
                "without CpuTopologyRebuild expect E-core issues. Disable "
                "Thunderbolt during installation. Sleep is unconfirmed.",
        sources=("oc_guide", "gpu_amd", "alder_lake_guide", "applealc_codecs"),
        url="https://github.com/luchina-gabriel/BASE-EFI-INTEL-DESKTOP-15THGEN-CORE-ULTRA-200-ARROW-LAKE-PUBLIC",
        vendor="intel", generation=15, platform="desktop", dgpu="73BF",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_rdna2_680m",
        CAT_LAPTOP,
        "RDNA2-ноутбук · Ryzen 7 6800HS + Radeon 680M (Radeonized)",
        "RDNA2 laptop · Ryzen 7 6800HS + Radeon 680M (Radeonized)",
        cpu="AMD Ryzen 7 6800HS (Rembrandt, Zen 3+, 8 ядер)",
        gpu="Radeon 680M (iGPU, RDNA2)",
        macos="Sequoia 15 – Tahoe 26",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "Radeonized", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AMD Vanilla", "Security: csr-active-config 03080000"),
        note="Radeon 680M заводится только через Radeonized — кекст работает с "
             "внутренней панелью ноутбука (eDP), Metal 3 есть, Geekbench Metal "
             "около 22k. Внешние дисплеи по USB-C DisplayPort НЕ работают "
             "(PHY порта в reset), WebGL с antialiasing даёт белые страницы, "
             "иногда подвешивает на пару секунд. Обязателен режим iGPU-only "
             "(Eco) в BIOS, ослабленный SIP и fbkext в /Library/Extensions. "
             "Проект ранний: публично проверен на одной-двух машинах, поэтому "
             "статус — «ограничено». RDNA2-мини-ПК этим путём не заводятся: "
             "внешнего вывода у драйвера нет.",
        note_en="The Radeon 680M only works through Radeonized: the kext drives the "
                "laptop's internal panel (eDP), Metal 3 works, Geekbench Metal is "
                "about 22k. External USB-C DisplayPort displays do NOT work (the "
                "port PHY stays in reset), WebGL with antialiasing renders white "
                "pages, and it occasionally stalls for a few seconds. iGPU-only "
                "(Eco) mode in BIOS, weakened SIP and the fbkext in "
                "/Library/Extensions are required. The project is early: verified "
                "publicly on one or two machines, hence the limited status. "
                "RDNA2 mini PCs cannot use this path because the driver has no "
                "external output.",
        sources=("gpu_guide", "oc_amd", "amd_osx", "laptop_guide"),
        url="https://github.com/FranciumOS-org/Radeonized",
        vendor="amd", generation=11, platform="laptop", igpu="1681",
        macos_min="Sequoia", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_um790_pro",
        CAT_MINI,
        "Minisforum UM790 Pro · Ryzen 9 7940HS + Radeon 780M (nullarc)",
        "Minisforum UM790 Pro · Ryzen 9 7940HS + Radeon 780M (nullarc)",
        cpu="AMD Ryzen 9 7940HS (Phoenix, Zen 4, 8 ядер)",
        gpu="Radeon 780M (iGPU, RDNA3)",
        macos="Tahoe 26",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "NullArc", "AppleALC", "RealtekRTL8125",
               "SMCAMDProcessor"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla (Zen 4), ProvideCurrentCpuInfo",
                "Security: csr-active-config 03080000"),
        note="780M — уже RDNA3, и NootedRed её не покрывает: ускорение даёт "
             "экспериментальный nullarc (Metal через Vulkan), публично проверен "
             "на Ryzen 7 7840HS и на UM790 Pro с macOS Tahoe. Работает "
             "WindowServer на GPU, Liquid Glass, яркость, звук через alcid=18; "
             "НЕ работают внешние дисплеи (HDMI и USB-C DP) и аппаратное "
             "декодирование видео. Сон в разработке (In Progress). Готового "
             "решения «из коробки» нет: патчить EFI и ставить кекст вручную, "
             "поэтому статус — «ограничено».",
        note_en="The 780M is RDNA3, which NootedRed does not cover: acceleration "
                "comes from the experimental nullarc (Metal over Vulkan), publicly "
                "tested on a Ryzen 7 7840HS and on the UM790 Pro with macOS Tahoe. "
                "WindowServer runs on the GPU, Liquid Glass, brightness and audio "
                "(alcid=18) work; external displays (HDMI and USB-C DP) and "
                "hardware video decoding do NOT. Sleep is still in progress. There "
                "is no out-of-the-box solution: the EFI has to be patched and the "
                "kext installed manually, hence the limited status.",
        sources=("gpu_guide", "oc_amd", "amd_osx", "applealc_codecs"),
        url="https://github.com/luuumi-dev/nullarc",
        vendor="amd", generation=12, platform="mini", igpu="15BF",
        macos_min="Tahoe", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_optiplex_7080_mff",
        CAT_MINI,
        "Dell OptiPlex 7080 MFF · i5-10500T + UHD 630",
        "Dell OptiPlex 7080 MFF · i5-10500T + UHD 630",
        cpu="Intel Core i5-10500T / i7-10700T (Comet Lake-S, 6/8 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Big Sur 11 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Booter: ResizeAppleGpuBars=0",),
        note="Классический «коробочный» хакинтош-корпус: компактный mini-PC на "
             "Comet Lake-S. UHD 630 работает штатно, корпус узкий (Micro), но "
             "весит мало и приятно греет — SMBIOS iMac20,1. Оба видеовыхода — "
             "DisplayPort, звук ALC3234 (ALC255), сеть i219 через штатный кекст. "
             "Wi-Fi Intel AX210 через itlwm + HeliPort, Bluetooth через "
             "IntelBluetoothFirmware. Проверено сообществом на Big Sur, Monterey "
             "и Sequoia.",
        note_en="The classic 'box' hackintosh chassis: a compact mini PC on Comet "
                "Lake-S. The UHD 630 works natively and the slim Micro chassis is "
                "light and runs cool — use SMBIOS iMac20,1. Both video outputs are "
                "DisplayPort, audio is ALC3234 (ALC255), i219 networking via the "
                "stock kext. Intel AX210 Wi-Fi via itlwm + HeliPort, Bluetooth via "
                "IntelBluetoothFirmware. Community-verified on Big Sur, Monterey "
                "and Sequoia.",
        sources=("gpu_guide", "oc_guide", "applealc_codecs"),
        url="https://github.com/likidu/opencore-7080-mff",
        vendor="intel", generation=10, platform="mini", igpu="9BC5",
        macos_min="Big Sur", macos_max="Sequoia",
    ),
    HwConfig(
        "mini_thinkcentre_m720q",
        CAT_MINI,
        "Lenovo ThinkCentre M720q Tiny · i5-9400T + UHD 630",
        "Lenovo ThinkCentre M720q Tiny · i5-9400T + UHD 630",
        cpu="Intel Core i5-9400T / i5-9500T (Coffee Lake, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: AAPL,ig-platform-id 0x3E920000",),
        note="Популярный Tiny-корпус Lenovo: Coffee Lake-S, UHD 630, один "
             "DisplayPort + один HDMI. Готовые EFI сообщества ведут систему до "
             "Sequoia с SMBIOS Macmini8,1; старшие M920q с i5-9600T (HD 630) "
             "проверены и на Catalina. Сеть — Intel i219, звук ALC222/ALC235. "
             "Tiny-формат удобен, если не нужна видеокарта: корпус почти "
             "бесшумный и занимает минимум места. Wi-Fi KK-карта AX210 через "
             "itlwm, при желании меняется на BCM94360NG для AirDrop.",
        note_en="A popular Lenovo Tiny chassis: Coffee Lake-S, UHD 630, one "
                "DisplayPort plus one HDMI. Community EFIs take the system up to "
                "Sequoia with SMBIOS Macmini8,1; the higher M920q with the i5-9600T "
                "(HD 630) is verified on Catalina too. Networking is Intel i219, "
                "audio ALC222/ALC235. The Tiny form factor suits anyone who does "
                "not need a GPU: the chassis is near-silent and takes little space. "
                "The AX210 Wi-Fi card works via itlwm or can be swapped for a "
                "BCM94360NG for AirDrop.",
        sources=("gpu_guide", "oc_guide", "applealc_codecs"),
        url="https://github.com/ecklf/OpenCore-Lenovo-M720q",
        vendor="intel", generation=9, platform="mini", igpu="3E9B",
        macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "mini_ms01_13900h",
        CAT_MINI,
        "Minisforum MS-01 · Core i9-13900H + Radeon RX 550 (OCLP)",
        "Minisforum MS-01 · Core i9-13900H + Radeon RX 550 (OCLP)",
        cpu="Intel Core i9-13900H (Raptor Lake, 14 ядер)",
        gpu="Intel Iris Xe (не ускоряется) + Radeon RX 550 (Lexa)",
        macos="Big Sur 11 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "AppleIGC"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo, ResizeAppleGpuBars=0",
                "Patch: OCLP (Legacy GPU)"),
        note="Простой многоместный мини-ПК с двумя слотами PCIe, куда ставят "
             "дискретную карту: штатно RX 550 (Lexa) как ускоритель. iGPU Iris Xe "
             "без WhateverXe картинку не даёт, поэтому нужна dGPU, а сама RX 550 "
             "в новых macOS держится только патчами OCLP (Legacy GPU) — статус "
             "«с патчами». Сеть — два 10GbE (i226 + X710) через AppleIGC/MTK, "
             "звук ALC897. Проверено сообществом на Sequoia 15.0.1.",
        note_en="A roomy multi-bay mini PC with two PCIe slots where a discrete "
                "card is installed: stock is an RX 550 (Lexa) as the accelerator. "
                "The Iris Xe iGPU produces no image without WhateverXe, so a dGPU "
                "is required, and the RX 550 itself only survives in newer macOS "
                "through OCLP (Legacy GPU) patches — hence the patched status. "
                "Networking is dual 10GbE (i226 + X710) via AppleIGC/MTK, audio "
                "ALC897. Community-verified on Sequoia 15.0.1.",
        sources=("gpu_amd", "gpu_guide", "oc_guide", "oclp"),
        url="https://github.com/beeline09/Hackintosh-Sequoia-Minisforum-Ms01",
        vendor="intel", generation=13, platform="mini", dgpu="7040",
        macos_min="Big Sur", macos_max="Sequoia",
    ),
)


# --- Поддерживаемые Polaris/Vega/Navi сборки (сверено с Dortania, 2026) ---
CONFIGS = (*CONFIGS,
    HwConfig(
        "intel_z490_i7_10700k_rx580",
        CAT_DESKTOP_INTEL,
        "Intel Z490 · i7-10700K + RX 580",
        "Intel Z490 · i7-10700K + RX 580",
        cpu="Intel Core i7-10700K (Comet Lake)",
        gpu="Radeon RX 580 8 GB (Polaris 20, 67DF)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        note="RX 580 (67DF) заводится нативно; UHD 630 можно оставить headless. "
             "Wi-Fi — Broadcom нативно или Intel через itlwm.",
        note_en="The RX 580 (67DF) works natively; keep the UHD 630 headless. "
                "Wi-Fi: native Broadcom or Intel via itlwm.",
        sources=("oc_guide", "gpu_amd", "intel_mausi", "itlwm_compat"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/comet-lake.html",
        vendor="intel", generation=10, platform="desktop",
        igpu="9BC5", dgpu="67DF", macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_x299_i9_10980xe_vega64",
        CAT_WORKSTATION,
        "Intel X299 · i9-10980XE + RX Vega 64",
        "Intel X299 · i9-10980XE + RX Vega 64",
        cpu="Intel Core i9-10980XE (Cascade Lake-X)",
        gpu="Radeon RX Vega 64 (Vega 10, 687F)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="Vega 64 (687F) нативно, SMBIOS iMacPro1,1. HEDT требует "
             "ProvideCurrentCpuInfo и аккуратного питания.",
        note_en="Vega 64 (687F) is native with SMBIOS iMacPro1,1. HEDT needs "
                "ProvideCurrentCpuInfo and careful power management.",
        sources=("oc_guide", "gpu_amd", "oc_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/skylake-x.html",
        vendor="intel", generation=10, platform="workstation",
        dgpu="687F", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_z690_i5_12600k_rx6800xt",
        CAT_DESKTOP_INTEL,
        "Intel Z690 · i5-12600K + RX 6800 XT",
        "Intel Z690 · i5-12600K + RX 6800 XT",
        cpu="Intel Core i5-12600K (6P+4E, Alder Lake)",
        gpu="Radeon RX 6800 XT (Navi 21, 73BF)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "CpuTopologyRebuild", "RestrictEvents"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Navi 21 (73BF) нативно с macOS 12.1, нужен agdpmod=pikera. "
             "Гибридные ядра Alder Lake закрывает CpuTopologyRebuild.",
        note_en="Navi 21 (73BF) is native since macOS 12.1 and needs "
                "agdpmod=pikera. CpuTopologyRebuild handles Alder Lake hybrid cores.",
        sources=("oc_guide", "gpu_amd", "intel_mausi"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/alder-lake.html",
        vendor="intel", generation=12, platform="desktop",
        dgpu="73BF", macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_z790_i7_14700k_rx5700xt",
        CAT_DESKTOP_INTEL,
        "Intel Z790 · i7-14700K + RX 5700 XT",
        "Intel Z790 · i7-14700K + RX 5700 XT",
        cpu="Intel Core i7-14700K (8P+12E, Raptor Lake Refresh)",
        gpu="Radeon RX 5700 XT (Navi 10, 731F)",
        macos="Sonoma 14 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "CpuTopologyRebuild", "RestrictEvents"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Navi 10 (731F) требует agdpmod=pikera. UHD 770 не имеет "
             "драйвера — вывод только через дискретную AMD.",
        note_en="Navi 10 (731F) needs agdpmod=pikera. The UHD 770 has no driver, "
                "so output goes through the AMD card only.",
        sources=("oc_guide", "gpu_amd", "intel_mausi"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/raptor-lake.html",
        vendor="intel", generation=14, platform="desktop",
        dgpu="731F", macos_min="Sonoma", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_b550_ryzen5_5600_rx580",
        CAT_DESKTOP_AMD,
        "AMD B550 · Ryzen 5 5600 + RX 580",
        "AMD B550 · Ryzen 5 5600 + RX 580",
        cpu="AMD Ryzen 5 5600 (Zen 3, 6 ядер)",
        gpu="Radeon RX 580 8 GB (Polaris 20, 67DF)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8111", "AppleMCEReporterDisabler", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="RX 580 нативно; для Ryzen обязательны AMD-патчи ядра. "
             "Wi-Fi — Broadcom или Intel через itlwm.",
        note_en="The RX 580 is native; Ryzen requires the AMD kernel patches. "
                "Wi-Fi: Broadcom or Intel via itlwm.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "rtl812xlucy"),
        url="",
        vendor="amd", generation=11, platform="desktop",
        dgpu="67DF", macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_x570_ryzen9_5900x_vega56",
        CAT_DESKTOP_AMD,
        "AMD X570 · Ryzen 9 5900X + Vega 56",
        "AMD X570 · Ryzen 9 5900X + Vega 56",
        cpu="AMD Ryzen 9 5900X (Zen 3, 12 ядер)",
        gpu="Radeon RX Vega 56 (Vega 10, 687F)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="Vega 56 (687F) нативно, SMBIOS iMacPro1,1. AMD-патчи ядра "
             "обязательны, X570 требует USB-карту портов.",
        note_en="Vega 56 (687F) is native with SMBIOS iMacPro1,1. AMD kernel "
                "patches are required and X570 needs a USB port map.",
        sources=("oc_amd", "amd_osx", "gpu_amd"),
        url="",
        vendor="amd", generation=11, platform="desktop",
        dgpu="687F", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_b650_ryzen7_7700_rx6800xt",
        CAT_DESKTOP_AMD,
        "AMD B650 · Ryzen 7 7700 + RX 6800 XT",
        "AMD B650 · Ryzen 7 7700 + RX 6800 XT",
        cpu="AMD Ryzen 7 7700 (Zen 4, 8 ядер)",
        gpu="Radeon RX 6800 XT (Navi 21, 73BF)",
        macos="Sonoma 14 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="Navi 21 (73BF) нативно, agdpmod=pikera. Zen 4 идёт на AMD-патчах "
             "ядра; сеть 2.5G — RTL8125.",
        note_en="Navi 21 (73BF) is native with agdpmod=pikera. Zen 4 runs on the "
                "AMD kernel patches; 2.5G Ethernet is RTL8125.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "rtl812xlucy"),
        url="",
        vendor="amd", generation=12, platform="desktop",
        dgpu="73BF", macos_min="Sonoma", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_trx40_3960x_wx9100",
        CAT_WORKSTATION,
        "AMD TRX40 · Threadripper 3960X + WX 9100",
        "AMD TRX40 · Threadripper 3960X + WX 9100",
        cpu="AMD Ryzen Threadripper 3960X (Zen 2, 24 ядра)",
        gpu="Radeon Pro WX 9100 (Vega 10, 6861)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="WX 9100 (Vega 10) нативно. TRX40 требует AMD-патчей и "
             "проверки MMIO/USB-карты портов.",
        note_en="The WX 9100 (Vega 10) is native. TRX40 needs AMD patches and a "
                "checked MMIO/USB port map.",
        sources=("oc_amd", "amd_osx", "gpu_amd"),
        url="",
        vendor="amd", generation=10, platform="workstation",
        dgpu="6861", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_x299_i9_9980xe_wx7100",
        CAT_WORKSTATION,
        "Intel X299 · i9-9980XE + WX 7100",
        "Intel X299 · i9-9980XE + WX 7100",
        cpu="Intel Core i9-9980XE (Skylake-X Refresh)",
        gpu="Radeon Pro WX 7100 (Polaris 10, 67C4)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="WX 7100 (Polaris 10) нативно. HEDT — ProvideCurrentCpuInfo и "
             "аккуратное питание; SMBIOS iMacPro1,1.",
        note_en="The WX 7100 (Polaris 10) is native. HEDT needs "
                "ProvideCurrentCpuInfo and careful power; SMBIOS iMacPro1,1.",
        sources=("oc_guide", "gpu_amd", "oc_amd"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/skylake-x.html",
        vendor="intel", generation=9, platform="workstation",
        dgpu="67C4", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_x570_ryzen7_3700x_rx6600",
        CAT_DESKTOP_AMD,
        "AMD X570 · Ryzen 7 3700X + RX 6600",
        "AMD X570 · Ryzen 7 3700X + RX 6600",
        cpu="AMD Ryzen 7 3700X (Zen 2, 8 ядер)",
        gpu="Radeon RX 6600 (Navi 23, 73FF)",
        macos="Ventura 13 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo",),
        note="Navi 23 (73FF) нативно с macOS 12.1, agdpmod=pikera. "
             "X570 требует USB-карту портов; сеть 2.5G — RTL8125.",
        note_en="Navi 23 (73FF) is native since macOS 12.1 with agdpmod=pikera. "
                "X570 needs a USB port map; 2.5G Ethernet is RTL8125.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "rtl812xlucy"),
        url="",
        vendor="amd", generation=10, platform="desktop",
        dgpu="73FF", macos_min="Ventura", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_b460_i5_10400",
        CAT_DESKTOP_INTEL,
        "Intel B460 · i5-10400 + UHD 630",
        "Intel B460 · i5-10400 + UHD 630",
        cpu="Intel Core i5-10400 (Comet Lake, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Big Sur 11 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("USB-карта обязательна",),
        note="Бюджетная офисная плата Comet Lake: UHD 630 работает без "
             "патчей, NVRAM нативный. Память ограничена 2666 MT/s, для macOS "
             "это не важно. Wi-Fi Intel — через itlwm, Ethernet i219 — "
             "IntelMausi.",
        note_en="A budget Comet Lake office board: the UHD 630 works without "
                "patches and NVRAM is native. Memory is capped at 2666 MT/s, "
                "which macOS does not mind. Intel Wi-Fi works via itlwm, i219 "
                "Ethernet via IntelMausi.",
        sources=("oc_guide", "gpu_intel", "intel_mausi"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/comet-lake.html",
        vendor="intel", generation=10, platform="desktop", igpu="9BC5",
        macos_min="Big Sur", macos_max="Sequoia",
    ),
    HwConfig(
        "intel_z590_i9_11900k_rx6800xt",
        CAT_DESKTOP_INTEL,
        "Intel Z590 · i9-11900K + RX 6800 XT",
        "Intel Z590 · i9-11900K + RX 6800 XT",
        cpu="Intel Core i9-11900K (Rocket Lake, 8 ядер)",
        gpu="Radeon RX 6800 XT (Navi 21, 73BF)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "RestrictEvents"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Resizable BAR: Disabled",
                "agdpmod=pikera"),
        note="Rocket Lake: iGPU UHD 750 без драйвера, вывод только через "
             "дискретную AMD. Navi 21 нативна с macOS 12.1, нужен "
             "agdpmod=pikera; Resizable BAR выключаем в BIOS.",
        note_en="Rocket Lake: the UHD 750 has no driver, so output goes through "
                "the AMD card only. Navi 21 is native since macOS 12.1 and "
                "needs agdpmod=pikera; disable Resizable BAR in the BIOS.",
        sources=("oc_guide", "gpu_amd", "intel_mausi"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config.plist/rocket-lake.html",
        vendor="intel", generation=11, platform="desktop",
        dgpu="73BF", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_b650e_ryzen7_7800x3d_rx6900xt",
        CAT_DESKTOP_AMD,
        "AMD B650E · Ryzen 7 7800X3D + RX 6900 XT",
        "AMD B650E · Ryzen 7 7800X3D + RX 6900 XT",
        cpu="AMD Ryzen 7 7800X3D (Zen 4, 8 ядер)",
        gpu="Radeon RX 6900 XT (Navi 21, 73BF)",
        macos="Sonoma 14 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "agdpmod=pikera"),
        note="Zen 4 требует AMD-патчей ядра; iGPU Raphael без драйвера — "
             "нужна дискретная AMD. B650E: PCIe 5.0 на слот видеокарты, "
             "сеть 2.5G через RTL8125.",
        note_en="Zen 4 needs the AMD kernel patches; the Raphael iGPU has no "
                "driver, so a discrete AMD card is required. B650E brings "
                "PCIe 5.0 to the GPU slot and 2.5G Ethernet via RTL8125.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "rtl812xlucy"),
        url="",
        vendor="amd", generation=13, platform="desktop",
        dgpu="73BF", macos_min="Sonoma", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_wrx80_tr_pro_3975wx_rx6800xt",
        CAT_WORKSTATION,
        "AMD WRX80 · Threadripper PRO 3975WX + RX 6800 XT",
        "AMD WRX80 · Threadripper PRO 3975WX + RX 6800 XT",
        cpu="AMD Ryzen Threadripper PRO 3975WX (Zen 2, 32 ядра)",
        gpu="Radeon RX 6800 XT (Navi 21, 73BF)",
        macos="Monterey 12 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8125", "AppleMCEReporterDisabler"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "npci=0x2000",
                "agdpmod=pikera"),
        note="Серверная WRX80: iGPU нет, много USB-контроллеров — карта "
             "портов обязательна. Часто требуется npci=0x2000; AMD-патчи "
             "ядра как на TRX40.",
        note_en="A server-grade WRX80 board: no iGPU and many USB controllers, "
                "so a port map is mandatory. npci=0x2000 is often needed; AMD "
                "kernel patches as on TRX40.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "rtl812xlucy"),
        url="",
        vendor="amd", generation=10, platform="workstation",
        dgpu="73BF", macos_min="Monterey", macos_max="Sequoia",
    ),
    HwConfig(
        "amd_a520m_k_v2_rx6600",
        CAT_DESKTOP_AMD,
        "GIGABYTE A520M K V2 · Ryzen 5 5600 + RX 6600",
        "GIGABYTE A520M K V2 · Ryzen 5 5600 + RX 6600",
        cpu="AMD Ryzen 5 5600 / 5600X (Zen 3, AM4)",
        gpu="Radeon RX 6600 (Navi 23, 73FF)",
        macos="Monterey 12 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8111", "AppleMCEReporterDisabler", "RestrictEvents",
               "NVMeFix", "USBToolBox"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla", "boot-args: agdpmod=pikera"),
        note="Плата AM4 на A520: сеть Realtek GbE — RealtekRTL8111, звук "
             "Realtek — AppleALC (alcid подбирается). В готовом EFI с канала "
             "«Хакинтош» дополнительно лежат SSDT-CPUR и SSDT-PLUG-ALT (в нашей "
             "базе их нет) и карта портов USBPorts; SMBIOS iMacPro1,1, SIP частично открыт "
             "(csr 0x0A03). RX 6600 требует macOS 12.1+ и agdpmod=pikera.",
        note_en="An AM4 board on A520: Realtek GbE uses RealtekRTL8111, Realtek "
                "audio uses AppleALC (pick alcid). The ready EFI from the "
                "Hackintosh channel ships SSDT-CPUR, SSDT-PLUG-ALT, SSDT-EC, "
                "SSDT-USBX and a USBPorts map; SMBIOS is iMacPro1,1 with SIP "
                "partially open (csr 0x0A03). The RX 6600 needs macOS 12.1+ and "
                "agdpmod=pikera.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "gigabyte_a520m_k_v2"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="73FF",
        macos_min="Monterey", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_a520m_k_v2_rx580",
        CAT_DESKTOP_AMD,
        "GIGABYTE A520M K V2 · Ryzen 5 5600 + RX 580",
        "GIGABYTE A520M K V2 · Ryzen 5 5600 + RX 580",
        cpu="AMD Ryzen 5 5600 (Zen 3, AM4, 6 ядер)",
        gpu="Radeon RX 580 8 GB (Polaris 20, 67DF)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "RealtekRTL8111", "AppleMCEReporterDisabler", "RestrictEvents",
               "NVMeFix", "USBToolBox"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Тот же A520M K V2 с Polaris: RX 580 работает нативно, "
             "WhateverGreen нужен для коннекторов. AMD-патчи ядра обязательны, "
             "иначе система не стартует. Сеть Realtek GbE — RealtekRTL8111, "
             "звук — AppleALC, карта USB-портов из готового EFI (USBPorts).",
        note_en="The same A520M K V2 with Polaris: the RX 580 is native and "
                "WhateverGreen handles connectors. AMD kernel patches are "
                "mandatory or the system will not boot. Realtek GbE uses "
                "RealtekRTL8111, audio uses AppleALC, and the ready EFI includes "
                "a USBPorts map.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "gigabyte_a520m_k_v2"),
        url="https://dortania.github.io/OpenCore-Install-Guide/AMD/zen.html",
        vendor="amd", generation=11, platform="desktop", dgpu="67DF",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "amd_a520m_k_v2_5600g_vega8",
        CAT_DESKTOP_AMD,
        "GIGABYTE A520M K V2 · Ryzen 5 5600G + Vega 8",
        "GIGABYTE A520M K V2 · Ryzen 5 5600G + Vega 8",
        cpu="AMD Ryzen 5 5600G / 5700G (Cezanne, AM4)",
        gpu="Radeon Vega 8 (Cezanne iGPU, NootedRed)",
        macos="Big Sur 11 – Sonoma 14",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC",
               "RealtekRTL8111", "AppleMCEReporterDisabler", "RestrictEvents",
               "NVMeFix"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla", "boot-args: npci=0x2000"),
        note="APU Cezanne без дискретной карты: графику поднимает NootedRed "
             "вместо WhateverGreen, добавлен npci=0x2000. NootedRed рассчитан "
             "на Vega (Renoir/Cezanne) и работает до Sonoma — на Sequoia/Tahoe "
             "ускорения не будет. Сеть Realtek GbE — RealtekRTL8111, звук — "
             "AppleALC, USB-карта из готового EFI.",
        note_en="A Cezanne APU without a discrete GPU: NootedRed provides "
                "graphics instead of WhateverGreen, with npci=0x2000 added. "
                "NootedRed targets Vega (Renoir/Cezanne) and works up to Sonoma; "
                "there is no acceleration on Sequoia/Tahoe. Realtek GbE uses "
                "RealtekRTL8111, audio uses AppleALC, and the ready EFI includes "
                "a USB map.",
        sources=("oc_amd", "amd_osx", "gpu_amd", "gigabyte_a520m_k_v2"),
        url="https://github.com/ChefKissInc/NootedRed",
        vendor="amd", generation=11, platform="desktop", igpu="1638",
        macos_min="Big Sur", macos_max="Sonoma",
    ),
    HwConfig(
        "laptop_sandy_bridge",
        CAT_LAPTOP,
        "Ноутбук Sandy Bridge · MacBookPro8,1",
        "Sandy Bridge laptop · MacBookPro8,1",
        cpu="Intel Core i5/i7 (Sandy Bridge, 2-е поколение)",
        gpu="Intel HD Graphics 3000",
        macos="Lion 10.7 – High Sierra 10.13",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -wegnoegpu", "SMBIOS: MacBookPro8,1 — из пака OpenCore"),
        note="Самый старый разумный вариант: HD 3000 работает нативно только до High Sierra, дальше нужен OCLP. Патч -no_compat_check из пака обходится без него, если SMBIOS подобран под ту же macOS. Wi-Fi зависит от модуля: Atheros/Broadcom требуют AirportBrcmFixup, Intel — itlwm.",
        note_en="The oldest sensible option: HD 3000 works natively only up to High Sierra, later releases need OCLP. Wi-Fi depends on the module: Atheros/Broadcom need AirportBrcmFixup, Intel needs itlwm.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/sandy-bridge.html",
        vendor="intel", generation=2, platform="laptop",
        igpu="0116",
        macos_min="Lion", macos_max="High Sierra",
    ),
    HwConfig(
        "laptop_ivy_bridge",
        CAT_LAPTOP,
        "Ноутбук Ivy Bridge · MacBookPro9,1",
        "Ivy Bridge laptop · MacBookPro9,1",
        cpu="Intel Core i5/i7 (Ivy Bridge, 3-е поколение)",
        gpu="Intel HD Graphics 4000",
        macos="Mountain Lion 10.8 – Catalina 10.15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -wegnoegpu", "SMBIOS: MacBookPro9,1 — из пака OpenCore"),
        note="HD 4000 тянет до Catalina включительно; Sonoma и новее — только через OCLP с потерей части ускорения. Клавиатура и тачпад через VoodooPS2Controller, яркость — BrightnessKeys, батарея — SMCBatteryManager.",
        note_en="HD 4000 is supported up to Catalina; Sonoma and newer need OCLP with partial acceleration loss. Keyboard and touchpad use VoodooPS2Controller, brightness uses BrightnessKeys.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/ivy-bridge.html",
        vendor="intel", generation=3, platform="laptop",
        igpu="0166",
        macos_min="Mountain Lion", macos_max="Catalina",
    ),
    HwConfig(
        "laptop_haswell",
        CAT_LAPTOP,
        "Ноутбук Haswell · MacBookPro11,1",
        "Haswell laptop · MacBookPro11,1",
        cpu="Intel Core i5/i7 (Haswell, 4-е поколение)",
        gpu="Intel HD Graphics 4400/5000",
        macos="Mavericks 10.9 – Big Sur 11",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -wegnoegpu", "SMBIOS: MacBookPro11,1 — из пака OpenCore"),
        note="Рабочая лошадка: до Big Sur включительно без кекстов-патчей, дискретная NVIDIA в ноутбуках не заводится (Optimus), поэтому в паке стоит -wegnoegpu.",
        note_en="A workhorse: up to Big Sur without patched kexts; discrete NVIDIA in laptops does not work (Optimus), hence -wegnoegpu in the pack.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/haswell.html",
        vendor="intel", generation=4, platform="laptop",
        igpu="0a26",
        macos_min="Mavericks", macos_max="Big Sur",
    ),
    HwConfig(
        "laptop_broadwell",
        CAT_LAPTOP,
        "Ноутбук Broadwell · MacBookPro12,1",
        "Broadwell laptop · MacBookPro12,1",
        cpu="Intel Core i5/i7 (Broadwell, 5-е поколение)",
        gpu="Intel Iris Graphics 6100",
        macos="Yosemite 10.10 – Monterey 12",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -wegnoegpu", "SMBIOS: MacBookPro12,1 — из пака OpenCore"),
        note="Iris 6100 требует framebuffer-patch, поэтому без WhateverGreen экран останется 7 МБ. Monterey — последняя официальная для этой модели, дальше нужен OCLP.",
        note_en="Iris 6100 needs a framebuffer patch, so without WhateverGreen the screen stays at 7 MB. Monterey is the last official release.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/broadwell.html",
        vendor="intel", generation=5, platform="laptop",
        igpu="1626",
        macos_min="Yosemite", macos_max="Monterey",
    ),
    HwConfig(
        "laptop_skylake",
        CAT_LAPTOP,
        "Ноутбук Skylake · MacBookPro13,1",
        "Skylake laptop · MacBookPro13,1",
        cpu="Intel Core i5/i7 (Skylake, 6-е поколение, SMBIOS MacBookPro13,1)",
        gpu="Intel HD Graphics 520/530",
        macos="Sierra 10.12 – Monterey 12",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox",
               "RestrictEvents", "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -wegnoegpu igfxagdc=0", "SMBIOS: MacBookPro13,1 — из пака OpenCore"),
        note="Skylake часто уходит в чёрный экран из-за AGDC — отсюда igfxagdc=0. Пак с Ventura лежит отдельным профилем: там SMBIOS MacBookPro14,1 и та же начинка.",
        note_en="Skylake often boots to a black screen because of AGDC, hence igfxagdc=0. The Ventura pack is a separate profile with MacBookPro14,1.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/skylake.html",
        vendor="intel", generation=6, platform="laptop",
        igpu="1916",
        macos_min="Sierra", macos_max="Monterey",
    ),
    HwConfig(
        "laptop_skylake_ventura",
        CAT_LAPTOP,
        "Ноутбук Skylake · MacBookPro14,1 (Ventura)",
        "Skylake laptop · MacBookPro14,1 (Ventura)",
        cpu="Intel Core i5/i7 (Skylake, 6-е поколение, SMBIOS MacBookPro14,1)",
        gpu="Intel HD Graphics 520/530",
        macos="Sierra 10.12 – Ventura 13",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "BrightnessKeys", "ECEnabler", "USBToolBox",
               "RestrictEvents", "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: igfxsklaskbl agdpmod=vit9696", "SMBIOS: MacBookPro14,1"),
        note="Вариант пака под Ventura: Skylake официально её не поддерживает, поэтому SMBIOS от Kaby Lake и igfxsklaskbl вместо штатного патча подсветки. На Sonoma и новее нужен OCLP.",
        note_en="The Ventura variant of the pack: Skylake is not officially supported, so it uses a Kaby Lake SMBIOS and igfxsklaskbl. Sonoma and newer need OCLP.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/skylake.html",
        vendor="intel", generation=6, platform="laptop",
        igpu="1916",
        macos_min="Sierra", macos_max="Ventura",
    ),
    HwConfig(
        "laptop_kaby_lake",
        CAT_LAPTOP,
        "Ноутбук Kaby Lake · MacBookPro14,1",
        "Kaby Lake laptop · MacBookPro14,1",
        cpu="Intel Core i5/i7 (Kaby Lake, 7-е поколение)",
        gpu="Intel HD Graphics 620",
        macos="Sierra 10.12 – Ventura 13",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "VoodooI2C", "VoodooI2CHID", "BrightnessKeys", "ECEnabler",
               "USBToolBox", "RestrictEvents", "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: agdpmod=vit9696 -vi2c-force-polling -igfxnohdmi", "SMBIOS: MacBookPro14,1 — из пака OpenCore"),
        note="Ventura — последняя официальная. Тачпад бывает I2C (VoodooI2C + VoodooI2CHID) или PS/2 (VoodooPS2Controller): держите оба, лишний просто не загрузится.",
        note_en="Ventura is the last official release. Touchpads are either I2C (VoodooI2C + VoodooI2CHID) or PS/2 (VoodooPS2Controller); keep both, the unused one simply does not attach.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/kaby-lake.html",
        vendor="intel", generation=7, platform="laptop",
        igpu="5916",
        macos_min="Sierra", macos_max="Ventura",
    ),
    HwConfig(
        "laptop_coffee_whiskey",
        CAT_LAPTOP,
        "Ноутбук Coffee/Whiskey Lake · MacBookPro15,2",
        "Coffee/Whiskey Lake laptop · MacBookPro15,2",
        cpu="Intel Core i5/i7 (Coffee Lake / Whiskey Lake, 8-е поколение)",
        gpu="Intel UHD Graphics 620",
        macos="Mojave 10.14 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "VoodooI2C", "VoodooI2CHID", "BrightnessKeys", "ECEnabler",
               "USBToolBox", "CpuTscSync", "RestrictEvents",
               "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: agdpmod=vit9696 -vi2c-force-polling igfxfw=2", "SMBIOS: MacBookPro15,2"),
        note="Начиная с Coffee Lake нужен CpuTscSync: без синхронизации TSC macOS зависает на старте. Отсюда же igfxfw=2 для прошивки графики и -vi2c-force-polling для тачпада.",
        note_en="Coffee Lake needs CpuTscSync: without TSC sync macOS hangs on boot. The same pack adds igfxfw=2 for the graphics firmware and -vi2c-force-polling for the touchpad.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        vendor="intel", generation=8, platform="laptop",
        igpu="3EA5",
        macos_min="Mojave", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_coffee_comet",
        CAT_LAPTOP,
        "Ноутбук Comet Lake · MacBookPro16,4",
        "Comet Lake laptop · MacBookPro16,4",
        cpu="Intel Core i5/i7 (Comet Lake, 10-е поколение)",
        gpu="Intel UHD Graphics 630",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "VoodooI2C", "VoodooI2CHID", "BrightnessKeys", "ECEnabler",
               "USBToolBox", "CpuTscSync", "RestrictEvents",
               "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: agdpmod=vit9696 -noDC9", "SMBIOS: MacBookPro16,4"),
        note="Comet Lake требует -noDC9, иначе ноутбук не просыпается после сна. SMBIOS MacBookPro16,4 — четырёхпортовый 13″ 2020 года.",
        note_en="Comet Lake needs -noDC9, otherwise the laptop does not wake from sleep. The SMBIOS is the 2020 four-port 13-inch model.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/coffee-lake-plus.html",
        vendor="intel", generation=10, platform="laptop",
        igpu="9BC4",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_ice_lake",
        CAT_LAPTOP,
        "Ноутбук Ice Lake · MacBookPro16,2",
        "Ice Lake laptop · MacBookPro16,2",
        cpu="Intel Core i5/i7 (Ice Lake, 10-е поколение)",
        gpu="Intel Iris Plus Graphics",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "VoodooI2C", "VoodooI2CHID", "BrightnessKeys", "ECEnabler",
               "USBToolBox", "CpuTscSync", "RestrictEvents",
               "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -igfxdbeo -vi2c-force-polling", "SMBIOS: MacBookPro16,2"),
        note="Ice Lake: кекстов-патчей не нужно, но HDR-дисплеи требуют -igfxdbeo. Wi-Fi почти всегда Intel — в паке не лежит, поставьте itlwm или AirportItlwm под свою версию macOS.",
        note_en="Ice Lake needs no patched kexts, but HDR panels require -igfxdbeo. Wi-Fi is usually Intel: the pack omits it, so add itlwm or AirportItlwm matching your macOS version.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/ice-lake.html",
        vendor="intel", generation=10, platform="laptop",
        igpu="8A52",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_tiger_lake",
        CAT_LAPTOP,
        "Ноутбук Tiger Lake · MacBookPro16,2",
        "Tiger Lake laptop · MacBookPro16,2",
        cpu="Intel Core i5/i7 (Tiger Lake, 11-е поколение)",
        gpu="Intel Iris Xe (нет драйвера macOS)",
        macos="Big Sur 11 – Sequoia 15 (без ускорения графики)",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "AirportBrcmFixup",
               "IntelMausiEthernet", "RealtekRTL8111", "SMCBatteryManager",
               "SMCLightSensor", "SMCProcessor", "VoodooPS2Controller",
               "VoodooI2C", "VoodooI2CHID", "BrightnessKeys", "ECEnabler",
               "USBToolBox", "CpuTscSync", "RestrictEvents",
               "XHCI-unsupported"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("boot-args: -igfxvesa", "SMBIOS: MacBookPro16,2"),
        note="Iris Xe у macOS драйвера не имеет: пак грузится с -igfxvesa, то есть в VESA-режиме, без ускорения и с одной частотой экрана. Как рабочая система это компромисс, но для тестов и восстановления данных годится.",
        note_en="macOS has no Iris Xe driver: the pack boots with -igfxvesa, so no acceleration and a single resolution. Acceptable for testing and data recovery, not as a daily driver.",
        sources=("oc_guide", "laptop_guide"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-laptop.plist/tiger-lake.html",
        vendor="intel", generation=11, platform="laptop",
        igpu="9A49",
        macos_min="Big Sur", macos_max="Sequoia",
    ),
    HwConfig(
        "ws_x79_sandy_e",
        CAT_WORKSTATION,
        "X79 · i7-3930K/i7-4960X + RX 580",
        "X79 · i7-3930K/i7-4960X + RX 580",
        cpu="Intel Core i7-3930K / i7-4960X (Sandy Bridge-E / Ivy Bridge-E, X79)",
        gpu="Radeon RX 580 (iGPU у платформы нет)",
        macos="Catalina 10.15 – Monterey 12",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "CpuTscSync", "RestrictEvents"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AppleXcpmCfgLock", "boot-args: npci=0x2000"),
        note="Пак выдаёт iMacPro1,1 всем десктопам без разбора; для X79 это "
             "допустимо (модель существует с High Sierra), но c настоящим "
             "поколением её роднит только Xeon W. CpuTscSync обязателен: без "
             "синхронизации TSC 6–8 ядер зависают на старте, а npci=0x2000 "
             "лечит конфликт PCI-ресурсов.",
        note_en="The pack hands iMacPro1,1 to every desktop; for X79 that is "
                "acceptable (the model exists since High Sierra), but only the "
                "Xeon W is truly the same generation. CpuTscSync is required: "
                "without TSC sync 6–8 cores hang on boot, and npci=0x2000 "
                "fixes PCI resource conflicts.",
        sources=("oc_guide", "gpu_guide", "tonymacx86"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-HEDT/ivy-bridge-e.html",
        vendor="intel", generation=3, platform="workstation", dgpu="67DF",
        macos_min="Catalina", macos_max="Monterey",
    ),
    HwConfig(
        "ws_x99_broadwell_e",
        CAT_WORKSTATION,
        "X99 · i7-6950X/i7-5960X + RX 6600",
        "X99 · i7-6950X/i7-5960X + RX 6600",
        cpu="Intel Core i7-6950X / i7-5960X (Haswell-E / Broadwell-E, X99)",
        gpu="Radeon RX 6600 (Navi 23)",
        macos="Catalina 10.15 – Ventura 13",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "IntelMausiEthernet", "CpuTscSync", "CPUFriend",
               "CPUFriendDataProvider", "RestrictEvents", "NVMeFix"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("boot-args: npci=0x2000 pxb=off", "Kernel: AppleXcpmCfgLock"),
        note="Пара CPUFriend + CPUFriendDataProvider — ровно как в паке: сам "
             "CPUFriend приходит из релиза, а DataProvider генерируется "
             "CPUFriendFriend под конкретный CPU, скачать его нельзя. X99 "
             "дополнительно требует CpuTscSync и npci=0x2000, а NVMeFix — "
             "только для NVMe-накопителей.",
        note_en="CPUFriend plus CPUFriendDataProvider as in the pack: CPUFriend "
                "comes from the release, while the data provider is generated "
                "by CPUFriendFriend for a specific CPU and cannot be "
                "downloaded. X99 also needs CpuTscSync and npci=0x2000; NVMeFix "
                "only matters for NVMe drives.",
        sources=("oc_guide", "gpu_guide", "tonymacx86"),
        url="https://dortania.github.io/OpenCore-Install-Guide/config-HEDT/haswell-e.html",
        vendor="intel", generation=4, platform="workstation", dgpu="73FF",
        macos_min="Catalina", macos_max="Ventura",
    ),

    # --- добавлено по итогам сверки с OCBoot, CharlesCCC и GitHub-каталогами ---
    HwConfig(
        "mini_asus_vc66_c2",
        CAT_MINI,
        "ASUS VC66-C2 · i5-10400 + UHD 630",
        "ASUS VC66-C2 · i5-10400 + UHD 630",
        cpu="Intel Core i5-10400 (Comet Lake, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("USB-карта обязательна", "Booter: ResizeAppleGpuBars=0"),
        note="Мини-ПК из каталога OCBoot (OpenCore 1.0.8): ALC255, Intel i219-v, "
             "BCM94360CD — Wi‑Fi, Bluetooth, AirDrop и Handoff работают штатно. "
             "В карту USB не попали задний Type‑C и один USB 3, в BIOS нужен "
             "XHCI Hand‑off. Вывод — DisplayPort, HDMI не проверялся.",
        note_en="A mini PC from the OCBoot catalog (OpenCore 1.0.8): ALC255, "
                "Intel i219-v, BCM94360CD — Wi-Fi, Bluetooth, AirDrop and Handoff "
                "work natively. The USB map drops the rear Type-C port and one USB 3 "
                "port; enable XHCI Hand-off in BIOS. DisplayPort output works, HDMI "
                "was not tested.",
        sources=("ocboot", "oc_guide", "gpu_intel", "applealc_codecs"),
        url="https://ocboot.com/asus-vc66-c2-hackintosh-efi/",
        vendor="intel", generation=10, platform="mini", igpu="9BC5",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_nuc9_extreme",
        CAT_MINI,
        "Intel NUC9 Extreme · i9-9980HK + UHD 630 / RX 6600 XT",
        "Intel NUC9 Extreme · i9-9980HK + UHD 630 / RX 6600 XT",
        cpu="Intel Core i9-9980HK (Coffee Lake-H Refresh, 8 ядер)",
        gpu="UHD 630 (iGPU) + Radeon RX 6900 XT / RX 6600 XT",
        macos="High Sierra 10.13 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "AppleIGB"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("USB-карта обязательна", "DeviceProperties: ig-platform-id 0x3E9B0007"),
        note="NUC9 Extreme (Ghost Canyon NUC9i9QNX/QNB и др.) по карточке OCBoot "
             "(OpenCore 1.0.8): ALC256, Intel I210 + I219-V, AX210 (Wi‑Fi работает, "
             "Bluetooth нестабилен), Thunderbolt с hot-plug. В комплекте два "
             "config.plist — для iGPU и для dGPU; RX 6600 XT требует macOS 12.1+. "
             "OCBoot заявляет и Tahoe, но 9-е поколение официально до Sequoia.",
        note_en="NUC9 Extreme (Ghost Canyon NUC9i9QNX/QNB and others) from the "
                "OCBoot card (OpenCore 1.0.8): ALC256, Intel I210 + I219-V, AX210 "
                "(Wi-Fi works, Bluetooth is unstable), Thunderbolt with hot-plug. "
                "Two config.plist files ship with it — iGPU-only and dGPU; the "
                "RX 6600 XT needs macOS 12.1+. OCBoot also lists Tahoe, but 9th-gen "
                "Intel is officially supported up to Sequoia.",
        sources=("ocboot", "oc_guide", "gpu_amd", "itlwm_compat", "appleigb"),
        url="https://ocboot.com/intel-nuc9-extreme-hackintosh-efi/",
        vendor="intel", generation=9, platform="mini", igpu="3E9B", dgpu="73FF",
        macos_min="High Sierra", macos_max="Sequoia",
    ),
    HwConfig(
        "mini_nuc8_hades_canyon",
        CAT_MINI,
        "Intel NUC8 Hades Canyon (NUC8i7HVK) · i7-8809G + Vega M GH",
        "Intel NUC8 Hades Canyon (NUC8i7HVK) · i7-8809G + Vega M GH",
        cpu="Intel Core i7-8809G (Kaby Lake-G, 4 ядра)",
        gpu="Radeon RX Vega M GH + HD Graphics 630",
        macos="High Sierra 10.13 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("USB-карта обязательна",),
        note="Компактный NUC8 с гибридной Vega M GH (NUC8i7HVK/HVB/HNK/HNB) по "
             "карточке OCBoot (OpenCore 1.0.8): ALC700, I219-LM + I210-AT, "
             "AC 8265. Работают dGPU, звук, USB Type‑C, Ethernet, частоты и "
             "несколько дисплеев; Wi‑Fi и Bluetooth в списке «работает» не "
             "указаны — заводите itlwm или меняйте карту.",
        note_en="A compact NUC8 with a hybrid Vega M GH (NUC8i7HVK/HVB/HNK/HNB) "
                "from the OCBoot card (OpenCore 1.0.8): ALC700, I219-LM + "
                "I210-AT, AC 8265. The dGPU, audio, USB Type-C, Ethernet, "
                "frequency scaling and multiple displays work; Wi-Fi and "
                "Bluetooth are not listed as working — use itlwm or swap the card.",
        sources=("ocboot", "oc_guide", "gpu_guide", "applealc_codecs"),
        url="https://ocboot.com/intel-nuc8i7hvk-hackintosh-efi/",
        vendor="intel", generation=8, platform="mini", igpu="3E9B",
        macos_min="High Sierra", macos_max="Sequoia",
    ),
    HwConfig(
        "mini_elitedesk_800_g4",
        CAT_MINI,
        "HP EliteDesk 800 G4/G5 Desktop Mini · i3-8100 / i7-8700T + UHD 630",
        "HP EliteDesk 800 G4/G5 Desktop Mini · i3-8100 / i7-8700T + UHD 630",
        cpu="Intel Core i3-8100 / i7-8700T (Coffee Lake, 4/6 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Catalina 10.15 – Sonoma 14",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: ig-platform-id 0x3E9B0007",),
        note="HP EliteDesk 800 G4/G5 Desktop Mini (HP 83E2/845A) по карточке "
             "OCBoot (OpenCore 1.0.8): Conexant CX20632, I219-LM, AC 9560 или "
             "Broadcom. В BIOS выставить DVMT Pre-Allocated = 128 MB и подключать "
             "монитор напрямую по HDMI; Broadcom даёт AirDrop. По примечанию "
             "OCBoot подтверждено до Sonoma 14.6.",
        note_en="HP EliteDesk 800 G4/G5 Desktop Mini (HP 83E2/845A) from the "
                "OCBoot card (OpenCore 1.0.8): Conexant CX20632, I219-LM, "
                "AC 9560 or Broadcom. Set DVMT Pre-Allocated = 128 MB in BIOS "
                "and connect the monitor directly via HDMI; Broadcom enables "
                "AirDrop. OCBoot notes confirmed support up to Sonoma 14.6.",
        sources=("ocboot", "oc_guide", "gpu_intel", "applealc_codecs"),
        url="https://ocboot.com/hp-elitedesk-800-g4-g5-desktop-mini-hackintosh-efi/",
        vendor="intel", generation=8, platform="mini", igpu="3E9B",
        macos_min="Catalina", macos_max="Sonoma",
    ),
    HwConfig(
        "mini_thinkcentre_m710q",
        CAT_MINI,
        "Lenovo ThinkCentre M710q / M910x / P320 Tiny · i9-10980HK + UHD 630",
        "Lenovo ThinkCentre M710q / M910x / P320 Tiny · i9-10980HK + UHD 630",
        cpu="Intel Core i9-10980HK / QQBZ (Comet Lake-H / Coffee Lake-H ES, 8 ядер)",
        gpu="UHD Graphics 620 / 630 (iGPU)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: ig-platform-id 0x3E9B0007",),
        note="Tiny-корпус Lenovo (ThinkStation P320 Tiny, ThinkCentre M710q, "
             "M910x, NEC7) по карточке OCBoot (OpenCore 1.0.8): ALC, I219-LM, "
             "BCM94360. В BIOS Primary Video = IGD и DVMT 128 MB; HDMI и DP "
             "работают, внутренний динамик тихий, а 3.5 мм и HDMI-звук в порядке.",
        note_en="A Lenovo Tiny chassis (ThinkStation P320 Tiny, ThinkCentre "
                "M710q, M910x, NEC7) from the OCBoot card (OpenCore 1.0.8): "
                "ALC, I219-LM, BCM94360. Set Primary Video = IGD and DVMT "
                "128 MB in BIOS; HDMI and DP work, the internal speaker is "
                "quiet while the 3.5 mm jack and HDMI audio work.",
        sources=("ocboot", "oc_guide", "gpu_intel", "applealc_codecs"),
        url="https://ocboot.com/lenovo-thinkcentre-m710q-m910x-p320-tiny-hackintosh-efi/",
        vendor="intel", generation=10, platform="mini", igpu="9BC4",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_beelink_gti12_ultra",
        CAT_MINI,
        "Beelink GTi12 Ultra · i9-12900HK + RX 6650 XT",
        "Beelink GTi12 Ultra · i9-12900HK + RX 6650 XT",
        cpu="Intel Core i9-12900HK (Alder Lake-P, 14 ядер)",
        gpu="Radeon RX 6650 XT (Navi 23)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "AppleIGC", "CpuTopologyRebuild", "RestrictEvents", "itlwm"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "Booter: ResizeAppleGpuBars=0"),
        note="Мини-ПК OCBoot (OpenCore 1.0.8) с i9-12900HK и дискретной "
             "RX 6650 XT: iGPU Alder Lake без драйвера, вывод только через dGPU. "
             "Звук Conexant CX20632, сеть Intel I226-V (AppleIGC), Wi‑Fi AX200 "
             "через itlwm (AirDrop нет; при замене на Broadcom — нативно), "
             "нужны CpuTopologyRebuild и ProvideCurrentCpuInfo.",
        note_en="An OCBoot mini PC (OpenCore 1.0.8) with an i9-12900HK and a "
                "discrete RX 6650 XT: the Alder Lake iGPU has no driver, so "
                "displays run from the dGPU only. Conexant CX20632 audio, Intel "
                "I226-V Ethernet (AppleIGC), AX200 Wi-Fi via itlwm (no AirDrop; "
                "native with a Broadcom swap), and CpuTopologyRebuild plus "
                "ProvideCurrentCpuInfo are required.",
        sources=("ocboot", "oc_guide", "gpu_amd", "appleigc", "itlwm_compat"),
        url="https://ocboot.com/beelink-gti12-ultra-hackintosh-efi/",
        vendor="intel", generation=12, platform="mini", dgpu="73EF",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_minisforum_u820",
        CAT_MINI,
        "Minisforum U820 · i5-8279U + Iris Plus 655",
        "Minisforum U820 · i5-8279U + Iris Plus 655",
        cpu="Intel Core i5-8279U (Coffee Lake-U, 4 ядра)",
        gpu="Iris Plus Graphics 655",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "AppleIGC", "RealtekRTL8111"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("DeviceProperties: ig-platform-id 0x3EA50009",),
        note="Мини-ПК Minisforum U820 по карточке OCBoot (OpenCore 1.0.8): "
             "ALC255, два Ethernet (i225-V и RTL8168), HDMI и DP работают. "
             "В тестовой машине Wi‑Fi заменён на нативный Broadcom; "
             "теоретически подходит и i5-8259U.",
        note_en="Minisforum U820 from the OCBoot card (OpenCore 1.0.8): ALC255, "
                "two Ethernet controllers (i225-V and RTL8168), both HDMI and "
                "DP work. The tested unit had its Wi-Fi swapped for native "
                "Broadcom; the i5-8259U variant should also work.",
        sources=("ocboot", "oc_guide", "gpu_intel", "applealc_codecs"),
        url="https://ocboot.com/minisforum-u820-hackintosh-efi/",
        vendor="intel", generation=8, platform="mini", igpu="3EA5",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "mini_minisforum_um560xt",
        CAT_MINI,
        "Minisforum UM560XT · Ryzen 5 5600H + Vega 7",
        "Minisforum UM560XT · Ryzen 5 5600H + Vega 7",
        cpu="AMD Ryzen 5 5600H (Cezanne, Zen 3, 6 ядер)",
        gpu="Radeon Vega 7 (APU, NootedRed)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC", "AppleIGC"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="AMD-мини-ПК OCBoot (OpenCore 1.0.8): Ryzen 5 5600H, Vega 7 через "
             "NootedRed, звук ALC269, сеть Intel I225-V (AppleIGC), Wi‑Fi "
             "BCM94360Z3 (на Sonoma+ требуется OCLP). У APU нет аппаратного "
             "декодирования видео; заявленные OCBoot версии выше Sonoma "
             "проверяйте самостоятельно.",
        note_en="An AMD mini PC from OCBoot (OpenCore 1.0.8): Ryzen 5 5600H, "
                "Vega 7 via NootedRed, ALC269 audio, Intel I225-V Ethernet "
                "(AppleIGC), BCM94360Z3 Wi-Fi (OCLP needed on Sonoma+). The APU "
                "lacks hardware video decoding; verify OCBoot's newer macOS "
                "claims on your own unit.",
        sources=("ocboot", "oc_amd", "amd_osx", "gpu_guide"),
        url="https://ocboot.com/minisforum-um560xt-hackintosh-efi/",
        vendor="amd", generation=11, platform="mini", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "mini_asrock_x300m_stx",
        CAT_MINI,
        "ASRock X300M-STX · Ryzen 7 5700G / PRO 4750GE + Vega",
        "ASRock X300M-STX · Ryzen 7 5700G / PRO 4750GE + Vega",
        cpu="AMD Ryzen 7 5700G / PRO 4750GE (Cezanne / Renoir, Zen 3 / Zen 2)",
        gpu="Radeon Vega 8 / Vega 7 (APU, NootedRed)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC", "RealtekRTL8111",
               "itlwm"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="STX-мини-ПК на ASRock X300M-STX по карточке OCBoot (OpenCore "
             "1.0.8): ALC235/ALC887, RTL8168, Intel AX (itlwm). iGPU ускорен "
             "через NootedRed, но аппаратного декодирования видео и микрофона "
             "нет; BIOS обновить до 1.80F или новее.",
        note_en="An STX mini PC on ASRock X300M-STX from the OCBoot card "
                "(OpenCore 1.0.8): ALC235/ALC887, RTL8168, Intel AX (itlwm). "
                "The iGPU is accelerated via NootedRed, but hardware video "
                "decoding and the microphone do not work; update BIOS to 1.80F "
                "or newer.",
        sources=("ocboot", "oc_amd", "amd_osx", "gpu_guide"),
        url="https://ocboot.com/asrock-x300m-stx-hackintosh-efi/",
        vendor="amd", generation=11, platform="mini", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "desktop_alienware_aurora_r7",
        CAT_DESKTOP_INTEL,
        "Alienware Aurora R7 · i7-8700K + UHD 630",
        "Alienware Aurora R7 · i7-8700K + UHD 630",
        cpu="Intel Core i7-8700K (Coffee Lake, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU) + GeForce GTX 1080 (не поддерживается)",
        macos="High Sierra 10.13 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "AtherosE2200Ethernet", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("USB-карта обязательна",),
        note="Игровой ПК Alienware Aurora R7 (Z370, BIOS 1.0.21) из карточки "
             "OCBoot (OpenCore 1.0.8) и коллекции RockJesus: ALC3861, Killer "
             "E2500 (AtherosE2200Ethernet), Killer AC 1535 (Wi‑Fi не "
             "поддерживается — замените на Intel/BCM). GTX 1080 работает только "
             "на High Sierra с NVIDIA Web Driver; в новых macOS остаётся UHD 630. "
             "Пометка «dGPU» в OCBoot относится к старой системе.",
        note_en="The Alienware Aurora R7 gaming PC (Z370, BIOS 1.0.21) from the "
                "OCBoot card (OpenCore 1.0.8) and the RockJesus collection: "
                "ALC3861, Killer E2500 (AtherosE2200Ethernet), Killer AC 1535 "
                "(unsupported Wi-Fi — swap for Intel/BCM). The GTX 1080 only "
                "works on High Sierra with the NVIDIA Web Driver; newer macOS "
                "releases use the UHD 630. OCBoot's dGPU mark refers to the "
                "older system.",
        sources=("ocboot", "github_rockjesus", "gpu_nvidia", "atheros_e2200"),
        url="https://ocboot.com/alienware-aurora-r7-hackintosh-efi/",
        vendor="intel", generation=8, platform="desktop", igpu="3E92",
        macos_min="High Sierra", macos_max="Sequoia",
    ),
    HwConfig(
        "desktop_asrock_ab350m_hdv",
        CAT_DESKTOP_AMD,
        "ASRock AB350M-HDV · Ryzen 5 5500GT + Vega 7",
        "ASRock AB350M-HDV · Ryzen 5 5500GT + Vega 7",
        cpu="AMD Ryzen 5 5500GT (Cezanne, Zen 3, 6 ядер)",
        gpu="Radeon Vega 7 (Cezanne iGPU, NootedRed)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC", "RealtekRTL8125",
               "AppleMCEReporterDisabler", "itlwm"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX"),
        quirks=("Kernel: AMD Vanilla",),
        note="Сборка OCBoot (OpenCore 1.0.8) только на APU Ryzen 5 5500GT: "
             "звук ALC897, сеть Realtek RTL8125, Wi‑Fi AX200 через itlwm "
             "(AirDrop нет). UEFI/BIOS настраивать строго по гайду из EFI, "
             "иначе установщик не стартует; для Zen 3 на B350 нужна свежая "
             "AGESA. Графика — NootedRed без аппаратного декодирования.",
        note_en="An OCBoot build (OpenCore 1.0.8) using the Ryzen 5 5500GT APU "
                "only: ALC897 audio, Realtek RTL8125 Ethernet, AX200 Wi-Fi via "
                "itlwm (no AirDrop). Configure BIOS strictly per the guide "
                "inside the EFI or the installer will not boot; Zen 3 on B350 "
                "needs a recent AGESA. Graphics run through NootedRed without "
                "hardware video decoding.",
        sources=("ocboot", "oc_amd", "amd_osx", "gpu_guide"),
        url="https://ocboot.com/asrock-ab350m-hdv-hackintosh-efi/",
        vendor="amd", generation=11, platform="desktop", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "ws_hp_z2_tower_g5",
        CAT_WORKSTATION,
        "HP Z2 Tower G5 · Xeon W-1250 + RX 5500 XT / Radeon VII",
        "HP Z2 Tower G5 · Xeon W-1250 + RX 5500 XT / Radeon VII",
        cpu="Intel Xeon W-1250 / W-1250P (Comet Lake, 6 ядер)",
        gpu="Radeon RX 5500 XT / Radeon VII + UHD 630 (iGPU)",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_NATIVE,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Booter: ResizeAppleGpuBars=0",),
        note="Рабочая станция HP Z2 Tower G5 (HP 8750, W480) по карточке "
             "OCBoot (OpenCore 1.0.8): ALC, I219-LM, BCM94360CD/CS. Проверено "
             "на Xeon W-1250P ES + Radeon VII под Ventura 13.6; по поведению "
             "это обычный десктоп 10-го поколения, без сложностей C621/X299.",
        note_en="The HP Z2 Tower G5 workstation (HP 8750, W480) from the OCBoot "
                "card (OpenCore 1.0.8): ALC, I219-LM, BCM94360CD/CS. Verified on "
                "a Xeon W-1250P ES with a Radeon VII under Ventura 13.6; it "
                "behaves like a regular 10th-gen desktop without the C621/X299 "
                "complexity.",
        sources=("ocboot", "oc_guide", "gpu_amd", "applealc_codecs"),
        url="https://ocboot.com/hp-z2-tower-g5-hackintosh-efi/",
        vendor="intel", generation=10, platform="workstation", igpu="9BC5",
        dgpu="7340", macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "ws_lenovo_thinkstation_p310",
        CAT_WORKSTATION,
        "Lenovo ThinkStation P310 · Xeon E3-1230 v5 + RX 560",
        "Lenovo ThinkStation P310 · Xeon E3-1230 v5 + RX 560",
        cpu="Intel Xeon E3-1230 v5 (Skylake, 4 ядра)",
        gpu="Radeon RX 560 (Polaris 11)",
        macos="High Sierra 10.13 – Monterey 12",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="ThinkStation P310 (Lenovo 30C0) по карточке OCBoot (OpenCore "
             "1.0.8): ALC662, I219-LM, Radeon RX 560. Платформа Xeon E3 v5 "
             "(Skylake, X150/C236) без iGPU; без OCLP ограничена Monterey, "
             "хотя OCBoot показывает более новые версии — считайте это "
             "предположением.",
        note_en="ThinkStation P310 (Lenovo 30C0) from the OCBoot card (OpenCore "
                "1.0.8): ALC662, I219-LM, Radeon RX 560. The Xeon E3 v5 "
                "platform (Skylake, X150/C236) has no iGPU; without OCLP it is "
                "limited to Monterey, although OCBoot lists newer icons — treat "
                "those as assumed.",
        sources=("ocboot", "oc_guide", "gpu_guide"),
        url="https://ocboot.com/lenovo-thinkstation-p310-hackintosh-efi/",
        vendor="intel", generation=6, platform="workstation", dgpu="67FF",
        macos_min="High Sierra", macos_max="Monterey",
    ),
    HwConfig(
        "ws_dell_precision_3660",
        CAT_WORKSTATION,
        "Dell Precision 3660 · i5-12500 + RX 550",
        "Dell Precision 3660 · i5-12500 + RX 550",
        cpu="Intel Core i5-12500 (Alder Lake, 6P)",
        gpu="Radeon RX 550 4GB (нужен spoof ID)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "CpuTopologyRebuild", "RestrictEvents"),
        ssdts=("SSDT-PLUG-ALT", "SSDT-EC-USBX"),
        quirks=("Kernel: ProvideCurrentCpuInfo", "DeviceProperties: spoof RX 550"),
        note="Dell Precision 3660 (Dell 0N0992) по карточке OCBoot (OpenCore "
             "1.0.8): i5-12500, RX 550 требует подмены device-id, I219-LM. "
             "iGPU Alder Lake без драйвера, нужна дискретная AMD. OCBoot "
             "предупреждает, что EFI не подходит для 13-го поколения.",
        note_en="Dell Precision 3660 (Dell 0N0992) from the OCBoot card "
                "(OpenCore 1.0.8): i5-12500, the RX 550 needs a spoofed "
                "device-id, I219-LM. The Alder Lake iGPU has no driver, so a "
                "discrete AMD card is required. OCBoot warns that this EFI does "
                "not apply to 13th-gen CPUs.",
        sources=("ocboot", "oc_guide", "gpu_amd", "alder_lake_guide"),
        url="https://ocboot.com/dell-precision-3660-hackintosh-efi/",
        vendor="intel", generation=12, platform="workstation",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "ws_supermicro_x11spl_f",
        CAT_WORKSTATION,
        "Supermicro X11SPL-F (C621) · Xeon Scalable + RX 6600",
        "Supermicro X11SPL-F (C621) · Xeon Scalable + RX 6600",
        cpu="Intel Xeon Scalable (Skylake-SP / Cascade Lake-SP, LGA3647)",
        gpu="Radeon RX 6600 (iGPU нет)",
        macos="Catalina 10.15 – Ventura 13",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "IntelMausi",
               "CpuTscSync", "RestrictEvents"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX"),
        quirks=("Kernel: AppleXcpmCfgLock", "boot-args: npci=0x2000"),
        note="Плата указана в сводке CharlesCCC (OC-Hackintosh-Builds) для "
             "Cascade Lake, но ссылки на проверенный EFI там нет: статус — "
             "предполагаемая совместимость, а не проверенная сборка. C621 — "
             "серверная платформа без iGPU; подтверждённых конфигураций мало, "
             "нужны XCPM-патчи, дискретная AMD и USB-карта. Проверяйте на своей "
             "плате.",
        note_en="The board is listed in CharlesCCC's OC-Hackintosh-Builds for "
                "Cascade Lake, but there is no link to a tested EFI there: this "
                "is assumed compatibility, not a verified build. C621 is a "
                "server platform without an iGPU; confirmed configurations are "
                "rare and require XCPM patches, a discrete AMD card and a USB "
                "map. Verify on your own board.",
        sources=("github_charlesccc", "oc_guide", "anti_hackintosh_guide"),
        url="https://github.com/CharlesCCC/OC-Hackintosh-Builds",
        vendor="intel", generation=10, platform="workstation", dgpu="73FF",
        macos_min="Catalina", macos_max="Ventura",
    ),
    HwConfig(
        "laptop_x1c7",
        CAT_LAPTOP,
        "Lenovo ThinkPad X1 Carbon 7th · i7-8565U + UHD 620",
        "Lenovo ThinkPad X1 Carbon 7th · i7-8565U + UHD 620",
        cpu="Intel Core i7-8565U / i5-8265U / i7-10710U (Whiskey Lake / Comet Lake-U)",
        gpu="UHD Graphics 620 / 630",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-USB-Reset"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="X1 Carbon 7th по карточке OCBoot (OpenCore 1.0.8): ALC285, "
             "I219-LM, Intel AC 9560 через itlwm; под Ventura Bluetooth может "
             "не работать. В BIOS отключить Security Chip, Fingerprint, Secure "
             "Boot и SGX, включить UEFI Only и CSM off. Поддерживаются "
             "1080p и 4K панели; OCBoot заявляет и Tahoe, но Whiskey Lake "
             "официально заканчивается на Sequoia.",
        note_en="X1 Carbon 7th from the OCBoot card (OpenCore 1.0.8): ALC285, "
                "I219-LM, Intel AC 9560 via itlwm; Bluetooth may not work "
                "under Ventura. In BIOS disable Security Chip, Fingerprint, "
                "Secure Boot and SGX, set UEFI Only and CSM off. 1080p and 4K "
                "panels are supported; OCBoot also lists Tahoe, but Whiskey "
                "Lake officially ends at Sequoia.",
        sources=("ocboot", "laptop_guide", "itlwm_compat", "applealc_codecs"),
        url="https://ocboot.com/thinkpad-x1-carbon-7th-hackintosh-efi/",
        vendor="intel", generation=8, platform="laptop", igpu="3EA0",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_lg_gram_z90n",
        CAT_LAPTOP,
        "LG gram 17Z90N · i7-1065G7 + Iris Plus",
        "LG gram 17Z90N · i7-1065G7 + Iris Plus",
        cpu="Intel Core i7-1065G7 (Ice Lake, 4 ядра)",
        gpu="Iris Plus Graphics (Ice Lake, 17Z90N)",
        macos="Catalina 10.15 – Monterey 12",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("USB-карта обязательна",),
        note="LG gram 17Z90N (24 ГБ, 17″ 2K) по карточке OCBoot (OpenCore "
             "1.0.8). Сам OCBoot прямо пишет: пригоден только для Monterey "
             "(проверено на 12.6.8), новые версии в списке — предположение. "
             "В BIOS нужно выставить DVMT Pre-Allocated = 160M (скрытые "
             "настройки открываются Ctrl+Alt+F7); совместимые сборки — "
             "17Z90N V.AA75A1 и V.AA77C.",
        note_en="LG gram 17Z90N (24 GB, 17-inch 2K) from the OCBoot card "
                "(OpenCore 1.0.8). OCBoot itself says it is only suitable for "
                "Monterey (verified on 12.6.8); newer versions in the list are "
                "assumed. Set DVMT Pre-Allocated = 160M in BIOS (hidden "
                "settings open with Ctrl+Alt+F7); compatible units are "
                "17Z90N V.AA75A1 and V.AA77C.",
        sources=("ocboot", "laptop_guide", "itlwm_compat"),
        url="https://ocboot.com/lg-gram-z90n-hackintosh-efi/",
        vendor="intel", generation=10, platform="laptop", igpu="8A52",
        macos_min="Catalina", macos_max="Monterey",
    ),
    HwConfig(
        "laptop_hp_elitebook_g5",
        CAT_LAPTOP,
        "HP EliteBook 830/840/850 G5 · i5-8250U + UHD 620",
        "HP EliteBook 830/840/850 G5 · i5-8250U + UHD 620",
        cpu="Intel Core i5-7200U / i5-8250U (Kaby Lake / Kaby Lake-R)",
        gpu="HD Graphics 620 / UHD 620",
        macos="High Sierra 10.13 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="Бизнес-ноутбуки HP EliteBook 830/840/850 G5 (HP 83B3) по "
             "карточке OCBoot и репозиторию HP-EliteBook-Intel-Hackintosh-EFI "
             "(OpenCore 1.0.8): I219-LM, Wi‑Fi Intel или Broadcom. В BIOS "
             "DVMT 64 MB, Legacy Boot/CSM и Secure Boot выключить; HDMI и "
             "Type‑C видео работают, тачпад периодически отваливается.",
        note_en="HP EliteBook 830/840/850 G5 business laptops (HP 83B3) from "
                "the OCBoot card and the HP-EliteBook-Intel-Hackintosh-EFI "
                "repository (OpenCore 1.0.8): I219-LM, Intel or Broadcom "
                "Wi-Fi. Set DVMT 64 MB in BIOS, disable Legacy Boot/CSM and "
                "Secure Boot; HDMI and Type-C video work, the trackpad is "
                "intermittent.",
        sources=("ocboot", "hp_elitebook_efi", "laptop_guide"),
        url="https://ocboot.com/hp-elitebook-830-840-850-g5-hackintosh-efi/",
        vendor="intel", generation=8, platform="laptop", igpu="5916",
        macos_min="High Sierra", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_huawei_matebook_d14_2020",
        CAT_LAPTOP,
        "HUAWEI MateBook D 14/15 2020 · i7-10510U + UHD 620",
        "HUAWEI MateBook D 14/15 2020 · i7-10510U + UHD 620",
        cpu="Intel Core i7-10510U / i5-10210U / i3-10110U (Comet Lake-U)",
        gpu="UHD Graphics (Comet Lake-U)",
        macos="Catalina 10.15 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="MateBook D 14/15 2020 (BOHB-WAX9, NBLB-WAX9N) по карточке "
             "OCBoot (OpenCore 1.0.8): Wi‑Fi/Bluetooth Intel Wireless-AC 9560 "
             "через itlwm, звук — Intel cAVS (проверьте layout из EFI). "
             "Работают iGPU, звук, USB Type‑C, клавиатура, тачпад, яркость и "
             "батарея; подходят i3-10110U, i5-10210U и i7-10510U.",
        note_en="MateBook D 14/15 2020 (BOHB-WAX9, NBLB-WAX9N) from the OCBoot "
                "card (OpenCore 1.0.8): Intel Wireless-AC 9560 Wi-Fi/Bluetooth "
                "via itlwm, Intel cAVS audio (check the layout shipped with "
                "the EFI). The iGPU, audio, USB Type-C, keyboard, trackpad, "
                "brightness and battery work; i3-10110U, i5-10210U and "
                "i7-10510U are supported.",
        sources=("ocboot", "laptop_guide", "itlwm_compat"),
        url="https://ocboot.com/huawei-matebook-d-14-15-2020-bohb-wax9-nblb-wax9n-hackintosh-efi/",
        vendor="intel", generation=10, platform="laptop", igpu="9BC8",
        macos_min="Catalina", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_dell_7567",
        CAT_LAPTOP,
        "Dell Inspiron 7567 · i7-7700HQ + HD 630",
        "Dell Inspiron 7567 · i7-7700HQ + HD 630",
        cpu="Intel Core i7-7700HQ (Kaby Lake-H, 4 ядра)",
        gpu="HD Graphics 630 (iGPU), GTX 1050 Ti отключена",
        macos="High Sierra 10.13 – Ventura 13",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm",
               "RestrictEvents"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock", "boot-args: -wegnoegpu"),
        note="Inspiron 15 7000 Gaming (7567/7467) по репозиторию leandroprz и "
             "карточке OCBoot (OpenCore 1.0.8, BIOS 1.15.0): HM175, ALC256, "
             "RTL8111/8168, Intel AC 3165. GTX 1050 Ti не поддерживается и "
             "отключается SSDT, HDMI подключён к dGPU и потому не работает; "
             "сон не работает, Bluetooth частично. SMBIOS MacBookPro14,3; в "
             "репозитории собрано до Tahoe 26.7.4 через RestrictEvents/OCLP, "
             "официальный потолок Kaby Lake — Ventura.",
        note_en="Inspiron 15 7000 Gaming (7567/7467) from the leandroprz "
                "repository and OCBoot card (OpenCore 1.0.8, BIOS 1.15.0): "
                "HM175, ALC256, RTL8111/8168, Intel AC 3165. The GTX 1050 Ti is "
                "unsupported and disabled by SSDT; HDMI is wired to the dGPU "
                "and does not work; sleep fails and Bluetooth is partial. SMBIOS "
                "MacBookPro14,3; the repository reaches Tahoe 26.7.4 with "
                "RestrictEvents/OCLP, while the official Kaby Lake ceiling is "
                "Ventura.",
        sources=("github_dell7567", "ocboot", "laptop_guide", "itlwm_compat"),
        url="https://github.com/leandroprz/Dell-7567-Laptop-Hackintosh-OpenCore",
        vendor="intel", generation=7, platform="laptop", igpu="591B",
        macos_min="High Sierra", macos_max="Ventura",
    ),
    HwConfig(
        "laptop_thinkpad_p1_gen2",
        CAT_LAPTOP,
        "Lenovo ThinkPad P1 Gen 2 / X1 Extreme Gen 2 · i7-9750H + UHD 630",
        "Lenovo ThinkPad P1 Gen 2 / X1 Extreme Gen 2 · i7-9750H + UHD 630",
        cpu="Intel Core i7-9750H (Coffee Lake-H Refresh, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU), Quadro T1000 отключена",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="ThinkPad P1 Gen 2 / X1 Extreme Gen 2 (HM370) по карточке OCBoot "
             "(OpenCore 1.0.8): i7-9750H, UHD 630 + Quadro T1000 (NVIDIA не "
             "поддерживается, работает iGPU), звук Conexant CX8070, I219, "
             "AX200 через itlwm. EFI только для 1080p-панели — 4K-вариант "
             "несовместим; проверено на Sonoma 14.6.",
        note_en="ThinkPad P1 Gen 2 / X1 Extreme Gen 2 (HM370) from the OCBoot "
                "card (OpenCore 1.0.8): i7-9750H, UHD 630 plus Quadro T1000 "
                "(NVIDIA is unsupported, so the iGPU drives displays), Conexant "
                "CX8070 audio, I219, AX200 via itlwm. The EFI is for the "
                "1080p panel only — the 4K variant is incompatible; verified on "
                "Sonoma 14.6.",
        sources=("ocboot", "laptop_guide", "itlwm_compat", "applealc_codecs"),
        url="https://ocboot.com/thinkpad-p1-gen-2-x1-extreme-gen-2-hackintosh-efi/",
        vendor="intel", generation=9, platform="laptop", igpu="3E9B",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_thinkpad_p52",
        CAT_LAPTOP,
        "Lenovo ThinkPad P52 · i7-8850H + UHD 630",
        "Lenovo ThinkPad P52 · i7-8850H + UHD 630",
        cpu="Intel Core i7-8850H (Coffee Lake-H, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU)",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="ThinkPad P52 (HM370, 4K-дисплей) по карточке OCBoot (OpenCore "
             "1.0.8): ALC285, I219, Intel AC 9560 через itlwm; работает с "
             "Samsung 970 PRO. Проверено на Sequoia 15.1; видеовыход идёт "
             "через iGPU UHD 630.",
        note_en="ThinkPad P52 (HM370, 4K display) from the OCBoot card "
                "(OpenCore 1.0.8): ALC285, I219, Intel AC 9560 via itlwm; "
                "works with a Samsung 970 PRO. Verified on Sequoia 15.1; video "
                "runs through the UHD 630 iGPU.",
        sources=("ocboot", "laptop_guide", "itlwm_compat"),
        url="https://ocboot.com/thinkpad-p52-hackintosh-efi/",
        vendor="intel", generation=8, platform="laptop", igpu="3E9B",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_thinkpad_t14_gen1_amd",
        CAT_LAPTOP,
        "Lenovo ThinkPad T14 Gen 1 AMD · Ryzen 7 PRO 4750U + Vega 7",
        "Lenovo ThinkPad T14 Gen 1 AMD · Ryzen 7 PRO 4750U + Vega 7",
        cpu="AMD Ryzen 7 PRO 4750U (Renoir, Zen 2, 8 ядер)",
        gpu="Radeon Vega 7 (APU, NootedRed)",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AMD Vanilla",),
        note="ThinkPad T14 Gen 1 AMD (Ryzen 7 PRO 4750U) по карточке OCBoot "
             "(OpenCore 1.0.8): ALC257, RTL8111/8168. Штатный MediaTek MT7921 "
             "не заводится — в списке «работает» у OCBoot нет Wi‑Fi и "
             "Bluetooth, нужна замена карты. Выпущен для Ventura 13.6.7, "
             "обновлён под Sequoia 15.4.1; совместим с P14s Gen 1 AMD.",
        note_en="ThinkPad T14 Gen 1 AMD (Ryzen 7 PRO 4750U) from the OCBoot card "
                "(OpenCore 1.0.8): ALC257, RTL8111/8168. The stock MediaTek "
                "MT7921 does not work — OCBoot's working list has no Wi-Fi or "
                "Bluetooth, so the card must be replaced. Released for "
                "Ventura 13.6.7 and updated for Sequoia 15.4.1; compatible with "
                "the P14s Gen 1 AMD.",
        sources=("ocboot", "oc_amd", "amd_osx", "laptop_guide"),
        url="https://ocboot.com/thinkpad-t14-gen-1-r7-pro-hackintosh-efi/",
        vendor="amd", generation=10, platform="laptop", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_lenovo_legion_r7000_2021",
        CAT_LAPTOP,
        "Lenovo Legion R7000 2021 · Ryzen 7 5800H + Vega 8",
        "Lenovo Legion R7000 2021 · Ryzen 7 5800H + Vega 8",
        cpu="AMD Ryzen 7 5800H (Cezanne, Zen 3, 8 ядер)",
        gpu="Radeon Vega 8 (APU), GeForce RTX 3050 отключена",
        macos="Big Sur 11 – Tahoe 26",
        status=STATUS_PATCHED,
        kexts=("Lilu", "VirtualSMC", "NootedRed", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "RealtekRTL8111"),
        ssdts=("SSDT-CPUR", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AMD Vanilla", "boot-args: -wegnoegpu"),
        note="Legion R7000 2021 (Ryzen 7 5800H) по карточке OCBoot (OpenCore "
             "1.0.8): ALC287, Realtek GbE, Wi‑Fi MediaTek MT7921 (драйвера "
             "нет — замена карты). По умолчанию работает iGPU Vega 8 через "
             "NootedRed (нет аппаратного декодирования видео), в BIOS нужен "
             "режим Switchable/Hybrid. RTX 3050 с 2026 заводится отдельным "
             "NullMoth-NVIDIA-Drivers и config-dgpu.plist.",
        note_en="Legion R7000 2021 (Ryzen 7 5800H) from the OCBoot card "
                "(OpenCore 1.0.8): ALC287, Realtek GbE, MediaTek MT7921 Wi-Fi "
                "(no driver — swap the card). The Vega 8 iGPU runs via "
                "NootedRed by default (no hardware video decoding), and BIOS "
                "must be in Switchable/Hybrid mode. Since 2026 the RTX 3050 can "
                "be enabled with NullMoth-NVIDIA-Drivers and config-dgpu.plist.",
        sources=("ocboot", "oc_amd", "amd_osx", "laptop_guide"),
        url="https://ocboot.com/lenovo-legion-r7000-2021-hackintosh-efi/",
        vendor="amd", generation=11, platform="laptop", igpu="1638",
        macos_min="Big Sur", macos_max="Tahoe",
    ),
    HwConfig(
        "laptop_microsoft_surface_laptop_3",
        CAT_LAPTOP,
        "Microsoft Surface Laptop 3 13.5″ · i7-1065G7 + Iris Plus",
        "Microsoft Surface Laptop 3 13.5″ · i7-1065G7 + Iris Plus",
        cpu="Intel Core i7-1065G7 (Ice Lake, 4 ядра)",
        gpu="Iris Plus Graphics (Ice Lake, Surface Laptop 3)",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC", "BigSurface",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock",),
        note="Surface Laptop 3 (13.5″) по карточке OCBoot (OpenCore 1.0.8): "
             "Ice Lake, Iris Plus, Wi‑Fi AX201 через itlwm, BIOS Secure Boot = "
             "NONE. Для клавиатуры и тачпада Surface нужен BigSurface; OCBoot "
             "теоретически допускает Tahoe, но рекомендует Sequoia 15.",
        note_en="Surface Laptop 3 (13.5-inch) from the OCBoot card (OpenCore "
                "1.0.8): Ice Lake, Iris Plus, AX201 Wi-Fi via itlwm, BIOS "
                "Secure Boot = NONE. The Surface keyboard and trackpad need "
                "BigSurface; OCBoot theoretically allows Tahoe but recommends "
                "Sequoia 15.",
        sources=("ocboot", "laptop_guide", "itlwm_compat"),
        url="https://ocboot.com/microsoft-surface-laptop-3-hackintosh-efi/",
        vendor="intel", generation=10, platform="laptop", igpu="8A52",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_razer_blade_15_2019",
        CAT_LAPTOP,
        "Razer Blade 15 Advanced 2019 · i7-9750H + UHD 630",
        "Razer Blade 15 Advanced 2019 · i7-9750H + UHD 630",
        cpu="Intel Core i7-9750H (Coffee Lake-H Refresh, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU), RTX 2070/2080 отключена",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock", "boot-args: -wegnoegpu"),
        note="Razer Blade 15 Advanced 2019 (RZ09-0301x, HM370) по карточке "
             "OCBoot (OpenCore 1.0.8): ALC298, AX200 через itlwm, 4K-панель. "
             "Для 240-Гц панели нужна правка DVMT, а на Ventura 13 Wi‑Fi и "
             "батарея не завелись — ей рекомендуют Monterey; на 4K OLED "
             "дисплей не просыпается; Thunderbolt с монитором не проверен. "
             "RTX 2070/2080 не поддерживаются.",
        note_en="Razer Blade 15 Advanced 2019 (RZ09-0301x, HM370) from the "
                "OCBoot card (OpenCore 1.0.8): ALC298, AX200 via itlwm, 4K "
                "panel. The 240 Hz panel needs a DVMT edit, and on Ventura 13 "
                "Wi-Fi and battery failed — Monterey is recommended for it; on "
                "the 4K OLED the display does not wake from sleep; Thunderbolt "
                "with an external monitor is untested. RTX 2070/2080 are "
                "unsupported.",
        sources=("ocboot", "laptop_guide", "itlwm_compat", "applealc_codecs"),
        url="https://ocboot.com/razer-blade-15-advanced-2019-rz09-0301x-hackintosh-efi/",
        vendor="intel", generation=9, platform="laptop", igpu="3E9B",
        macos_min="Catalina", macos_max="Sequoia",
    ),
    HwConfig(
        "laptop_alienware_15_r4",
        CAT_LAPTOP,
        "Alienware 15 R4 · i9-8950HK + UHD 630",
        "Alienware 15 R4 · i9-8950HK + UHD 630",
        cpu="Intel Core i9-8950HK (Coffee Lake-H, 6 ядер)",
        gpu="UHD Graphics 630 (iGPU), GTX 1080 Max-Q отключена",
        macos="Catalina 10.15 – Sequoia 15",
        status=STATUS_LIMITED,
        kexts=("Lilu", "VirtualSMC", "WhateverGreen", "AppleALC",
               "VoodooPS2Controller", "SMCBatteryManager",
               "AtherosE2200Ethernet", "itlwm"),
        ssdts=("SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF"),
        quirks=("Kernel: AppleXcpmCfgLock", "boot-args: -wegnoegpu"),
        note="Alienware 15 R4 (CM246) по карточке OCBoot (OpenCore 1.0.8) и "
             "коллекции RockJesus: ALC3266, Killer E2500 "
             "(AtherosE2200Ethernet), Killer AC 1550 (Intel-база, через itlwm). "
             "GTX 1080 Max-Q не поддерживается и отключается; в OCBoot Wi‑Fi "
             "и Bluetooth отмечены как работающие, 1080p-панель.",
        note_en="Alienware 15 R4 (CM246) from the OCBoot card (OpenCore 1.0.8) "
                "and the RockJesus collection: ALC3266, Killer E2500 "
                "(AtherosE2200Ethernet), Killer AC 1550 (Intel-based, via "
                "itlwm). The GTX 1080 Max-Q is unsupported and disabled; OCBoot "
                "marks Wi-Fi and Bluetooth as working, 1080p panel.",
        sources=("ocboot", "github_rockjesus", "laptop_guide", "atheros_e2200"),
        url="https://ocboot.com/alienware-15-r4-hackintosh-efi/",
        vendor="intel", generation=8, platform="laptop", igpu="3E9B",
        macos_min="Catalina", macos_max="Sequoia",
    ),
)


# Конкретные ноутбуки, сверенные с официальными спецификациями и сообществом.
CONFIGS = (*CONFIGS, HwConfig(
    "laptop_ideapad_gaming3_15arh05",
    CAT_LAPTOP,
    "Lenovo IdeaPad Gaming 3 15ARH05 · Ryzen 7 4800H + Vega 7",
    "Lenovo IdeaPad Gaming 3 15ARH05 · Ryzen 7 4800H + Vega 7",
    cpu="AMD Ryzen 7 4800H (Renoir, Zen 2, 8 ядер / 16 потоков)",
    gpu="Radeon Vega 7 (APU) + NVIDIA GeForce GTX 1650 Ti (не поддерживается)",
    macos="Big Sur 11 – Tahoe 26",
    status=STATUS_PATCHED,
    kexts=("Lilu", "VirtualSMC", "NootedRed", "RadeonSensor", "SMCRadeonGPU",
           "AppleALC", "RealtekRTL8111", "USBToolBox", "XHCI-unsupported",
           "ECEnabler", "SMCBatteryManager", "SMCAMDProcessor", "CryptexFixup",
           "RestrictEvents", "AppleMCEReporterDisabler", "NVMeFix",
           "VoodooPS2Controller", "VoodooInput", "VoodooI2C", "VoodooI2CHID"),
    ssdts=("SSDT-CPUR", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-GPRW",
           "SSDT-XOSI", "SSDT-GPI0", "SSDT-USB-Reset", "SSDT-HPET"),
    quirks=("Kernel: AMD Vanilla, ProvideCurrentCpuInfo",
            "Booter: RebuildAppleMemoryMap, SetupVirtualMap",
            "boot-args: npci=0x3000, alcid=11"),
    note="Игровой ноутбук на Renoir: iGPU Vega 7 ускоряется через NootedRed "
         "(Big Sur – Tahoe; сообщество проверяло Ventura – Sequoia), NVIDIA "
         "GTX 1650 Ti в macOS не работает и остаётся отключённой. Звук ALC257 "
         "через AppleALC (layout 11), Ethernet Realtek RTL8111, тачпад I2C "
         "через VoodooI2C, клавиатура — VoodooPS2Controller. Штатный Wi-Fi "
         "QCA61x4A (168c:003e) и Bluetooth не поддерживаются: нужна замена на "
         "Broadcom/Intel или USB-адаптер. SMBIOS MacBookPro16,3.",
    note_en="A Renoir gaming laptop: the Vega 7 iGPU is accelerated by "
            "NootedRed (Big Sur – Tahoe; community-verified on Ventura – "
            "Sequoia), the NVIDIA GTX 1650 Ti is unsupported and stays "
            "disabled. ALC257 audio via AppleALC (layout 11), Realtek RTL8111 "
            "Ethernet, I2C touchpad via VoodooI2C and keyboard via "
            "VoodooPS2Controller. The stock QCA61x4A Wi-Fi (168c:003e) and "
            "Bluetooth are unsupported: replace with Broadcom/Intel or use a "
            "USB adapter. SMBIOS MacBookPro16,3.",
    sources=("oc_amd", "amd_osx", "laptop_guide", "psref_ideapad_gaming3_15arh05",
             "efi_ideapad_gaming3_15arh05"),
    url="https://github.com/aman71711/Lenovo-IdeaPad-Gaming-3-15ARH05-Hackintosh-EFI-",
    vendor="amd", generation=10, platform="laptop", igpu="1636", dgpu="1F95",
    macos_min="Big Sur", macos_max="Tahoe",
))

# Новые сборки из GitHub-источников (chriswayg, quynkk5, RockJesus),
# сверенные с README и прогнанные через tools/intake.py и матрицу.
from .community_catalog import build_configs as _build_community_configs  # noqa: E402

# Каталог OCBoot: отсутствующие в основном списке карточки (генерируется
# build/ocboot_catalog_gen.py). Импорт внизу, после определения HwConfig и
# CONFIGS, чтобы не было циклической зависимости.
from .ocboot_catalog import build_configs as _build_ocboot_configs  # noqa: E402

CONFIGS = (
    *CONFIGS,
    *_build_ocboot_configs(HwConfig),
    *_build_community_configs(HwConfig),
)


def all_configs() -> tuple[HwConfig, ...]:
    return CONFIGS


def by_category(category: str) -> list[HwConfig]:
    return [c for c in CONFIGS if c.category == category]


def categories_of(configs: list[HwConfig] | tuple[HwConfig, ...] = CONFIGS) -> list[str]:
    """Категории в фиксированном порядке, только те, где есть записи."""
    present = {c.category for c in configs}
    return [c for c in CATEGORIES if c in present]


def _haystack(cfg: HwConfig) -> str:
    parts = [cfg.title, cfg.title_en, cfg.cpu, cfg.gpu, cfg.macos, cfg.note, cfg.note_en]
    parts.extend(cfg.kexts)
    parts.extend(cfg.ssdts)
    parts.extend(cfg.quirks)
    return " ".join(parts).lower()


def search_configs(query: str = "", category: str = "") -> list[HwConfig]:
    """Фильтр по подстроке (без учёта регистра) и категории."""
    q = (query or "").strip().lower()
    out = [c for c in CONFIGS if not category or c.category == category]
    if q:
        out = [c for c in out if q in _haystack(c)]
    return out


def _profile_words(profile) -> set[str]:
    if profile is None:
        return set()
    words: set[str] = set()
    cpu = getattr(profile, "cpu", None)
    if cpu is not None:
        for attr in ("name", "codename", "oc_platform", "vendor", "brand"):
            value = str(getattr(cpu, attr, "") or "").lower()
            words.update(w for w in value.replace("-", " ").split() if len(w) > 2)
    gpu = getattr(profile, "dgpu", None) or getattr(profile, "igpu", None)
    if gpu is not None:
        name = str(getattr(gpu, "name", "") or "").lower()
        words.update(w for w in name.replace("-", " ").split() if len(w) > 2)
    platform = str(getattr(profile, "platform", "") or "").lower()
    if platform:
        words.add(platform)
    return words


def similar_configs(profile, limit: int = 3) -> list[HwConfig]:
    """Ближайшие записи каталога: поколение и платформа важнее совпадения слов.

    Раньше подбор шёл только по словам, поэтому «amd», «ryzen», «radeon» и
    «580» одинаково подходили и Zen 2, и Zen+, и вперёд выходила чужая сборка.
    """
    if profile is None:
        return []
    cpu = getattr(profile, "cpu", None)
    vendor = str(getattr(cpu, "vendor", "") or "").lower()
    generation = int(getattr(cpu, "generation", 0) or 0)
    platform = str(getattr(profile, "platform", "") or "").lower()
    dgpu = getattr(profile, "dgpu", None)
    dgpu_dev = str(getattr(dgpu, "device_id", "") or "").lower().replace("0x", "")

    words = _profile_words(profile)
    scored: list[tuple[int, HwConfig]] = []
    for cfg in CONFIGS:
        hay = _haystack(cfg)
        score = sum(1 for w in words if w in hay)
        if vendor and cfg.vendor == vendor:
            score += 3
        if generation and cfg.generation == generation:
            score += 5
        if platform and cfg.platform == platform:
            score += 2
        if dgpu_dev and str(cfg.dgpu or "").lower().replace("0x", "") == dgpu_dev:
            score += 3
        if score:
            scored.append((score, cfg))
    scored.sort(key=lambda pair: (-pair[0], pair[1].key))
    return [cfg for _, cfg in scored[:limit]]



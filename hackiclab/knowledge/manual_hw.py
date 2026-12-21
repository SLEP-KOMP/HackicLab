"""Ручной ввод железа: варианты CPU/GPU/сети и проверка выбора по источникам.

Нужен для машин, которые нельзя просканировать (собираем EFI на другом ПК)
или когда автоопределение ошибается. Каждый вариант хранит только те данные,
которые реально влияют на config.plist и подбор кекстов, а проверка
(review) опирается на наши же базы: MAX_MACOS_BY_GEN, KEXT_DB, SSDT_DB,
таблицы ig-platform-id из config_gen.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..scanner.models import AudioInfo, CPUInfo, GPUInfo, HardwareProfile, NetInfo, StorageInfo


@dataclass(frozen=True)
class CpuOption:
    key: str
    group: str          # intel_desktop / intel_laptop / amd_desktop / amd_hedt / amd_laptop
    vendor: str         # intel / amd
    generation: int
    codename: str
    title: str          # что видит пользователь
    platform: str = "desktop"
    family: str = "desktop"
    cores: int = 4
    note: str = ""


def _intel(key: str, group: str, gen: int, codename: str, title: str,
           platform: str, cores: int = 4, note: str = "") -> CpuOption:
    return CpuOption(key, group, "intel", gen, codename, title, platform,
                     "laptop" if platform == "laptop" else "desktop", cores, note)


def _amd(key: str, group: str, gen: int, codename: str, title: str,
         platform: str = "desktop", family: str = "desktop", cores: int = 6,
         note: str = "") -> CpuOption:
    return CpuOption(key, group, "amd", gen, codename, title, platform, family,
                     cores, note)


CPU_OPTIONS: tuple[CpuOption, ...] = (
    # Intel Desktop
    _intel("intel-2", "intel_desktop", 2, "Sandy Bridge",
           "Intel Core i3/i5/i7-2xxx — Sandy Bridge", "desktop", 4),
    _intel("intel-3", "intel_desktop", 3, "Ivy Bridge",
           "Intel Core i3/i5/i7-3xxx — Ivy Bridge", "desktop", 4),
    _intel("intel-4", "intel_desktop", 4, "Haswell",
           "Intel Core i3/i5/i7-4xxx — Haswell", "desktop", 4),
    _intel("intel-5d", "intel_desktop", 5, "Broadwell",
           "Intel Core i5/i7-5xxx — Broadwell", "desktop", 4),
    _intel("intel-6d", "intel_desktop", 6, "Skylake",
           "Intel Core i3/i5/i7-6xxx — Skylake", "desktop", 4),
    _intel("intel-7d", "intel_desktop", 7, "Kaby Lake",
           "Intel Core i3/i5/i7-7xxx — Kaby Lake", "desktop", 4),
    _intel("intel-8d", "intel_desktop", 8, "Coffee Lake",
           "Intel Core i3/i5/i7/i9-8xxx — Coffee Lake", "desktop", 6),
    _intel("intel-9d", "intel_desktop", 9, "Coffee Lake Refresh",
           "Intel Core i5/i7/i9-9xxx — Coffee Lake Refresh", "desktop", 8),
    _intel("intel-10d", "intel_desktop", 10, "Comet Lake",
           "Intel Core i3/i5/i7/i9-10xxx — Comet Lake", "desktop", 8),
    _intel("intel-11d", "intel_desktop", 11, "Rocket Lake",
           "Intel Core i5/i7/i9-11xxx — Rocket Lake (iGPU без драйвера)",
           "desktop", 8, note="UHD 750 не поддерживается macOS — нужна dGPU AMD"),
    _intel("intel-12d", "intel_desktop", 12, "Alder Lake",
           "Intel Core i3/i5/i7/i9-12xxx — Alder Lake (iGPU без драйвера)",
           "desktop", 8, note="UHD 770 не поддерживается — нужна dGPU AMD"),
    _intel("intel-13d", "intel_desktop", 13, "Raptor Lake",
           "Intel Core i5/i7/i9-13xxx — Raptor Lake (iGPU без драйвера)",
           "desktop", 8, note="UHD 770 не поддерживается — нужна dGPU AMD"),
    _intel("intel-14d", "intel_desktop", 14, "Raptor Lake Refresh",
           "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh (iGPU без драйвера)",
           "desktop", 8, note="UHD 770 не поддерживается — нужна dGPU AMD"),
    _intel("intel-15d", "intel_desktop", 15, "Arrow Lake",
           "Intel Core Ultra 200S — Arrow Lake (iGPU без драйвера)",
           "desktop", 8, note="Xe2 без драйвера — нужна dGPU AMD; macOS 26 требует патчей"),
    # Intel Laptop
    _intel("intel-2m", "intel_laptop", 2, "Sandy Bridge",
           "Intel Core i5/i7-2xxx — Sandy Bridge (ноутбук)", "laptop", 2),
    _intel("intel-3m", "intel_laptop", 3, "Ivy Bridge",
           "Intel Core i5/i7-3xxx — Ivy Bridge (ноутбук)", "laptop", 2),
    _intel("intel-4m", "intel_laptop", 4, "Haswell",
           "Intel Core i5/i7-4xxx — Haswell (ноутбук)", "laptop", 2),
    _intel("intel-5m", "intel_laptop", 5, "Broadwell",
           "Intel Core i5/i7-5xxx — Broadwell (ноутбук)", "laptop", 2),
    _intel("intel-6m", "intel_laptop", 6, "Skylake",
           "Intel Core i3/i5/i7-6xxx — Skylake (ноутбук)", "laptop", 2),
    _intel("intel-7m", "intel_laptop", 7, "Kaby Lake",
           "Intel Core i3/i5/i7-7xxx — Kaby Lake (ноутбук)", "laptop", 4),
    _intel("intel-8kr", "intel_laptop", 8, "Kaby Lake-R",
           "Intel Core i5/i7-8xxx U — Kaby Lake-R (ноутбук)", "laptop", 4),
    _intel("intel-8wl", "intel_laptop", 8, "Whiskey Lake",
           "Intel Core i5/i7-8xxx U — Whiskey Lake (ноутбук)", "laptop", 4),
    _intel("intel-8cl", "intel_laptop", 8, "Coffee Lake-H",
           "Intel Core i7/i9-8xxx H — Coffee Lake-H (ноутбук)", "laptop", 6),
    _intel("intel-9m", "intel_laptop", 9, "Coffee Lake Refresh",
           "Intel Core i5/i7/i9-9xxx H — Coffee Lake Refresh (ноутбук)", "laptop", 8),
    _intel("intel-10cm", "intel_laptop", 10, "Comet Lake-H",
           "Intel Core i3/i5/i7-10xxx H — Comet Lake-H (ноутбук)", "laptop", 8),
    _intel("intel-10il", "intel_laptop", 10, "Ice Lake",
           "Intel Core i3/i5/i7-10xxx U/Y — Ice Lake, Iris Plus (ноутбук)", "laptop", 4),
    _intel("intel-11tl", "intel_laptop", 11, "Tiger Lake",
           "Intel Core i5/i7-11xxx — Tiger Lake (iGPU без драйвера)", "laptop", 4,
           note="iGPU Xe не поддерживается macOS — нужен dGPU или OCLP"),
    _intel("intel-12m", "intel_laptop", 12, "Alder Lake",
           "Intel Core i5/i7-12xxx — Alder Lake (iGPU без драйвера)", "laptop", 6,
           note="iGPU Xe не поддерживается macOS — нужен dGPU или OCLP"),
    _intel("intel-13m", "intel_laptop", 13, "Raptor Lake",
           "Intel Core i5/i7/i9-13xxx — Raptor Lake (iGPU без драйвера) (ноутбук)",
           "laptop", 8, note="iGPU Xe не поддерживается macOS — нужен dGPU или OCLP"),
    _intel("intel-14m", "intel_laptop", 14, "Raptor Lake Refresh",
           "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh (iGPU без драйвера) (ноутбук)",
           "laptop", 8, note="iGPU Xe не поддерживается macOS — нужен dGPU или OCLP"),
    _intel("intel-15m", "intel_laptop", 15, "Arrow Lake",
           "Intel Core Ultra 200H — Arrow Lake (iGPU без драйвера)",
           "laptop", 8, note="Xe2 без драйвера — нужен dGPU или OCLP"),
    # AMD Desktop
    _amd("amd-zen1d", "amd_desktop", 8, "Zen",
         "AMD Ryzen 3/5/7 1xxx — Zen", cores=6),
    _amd("amd-zenpd", "amd_desktop", 9, "Zen+",
         "AMD Ryzen 3/5/7 2xxx — Zen+", cores=6),
    _amd("amd-zen2d", "amd_desktop", 10, "Zen 2",
         "AMD Ryzen 5/7/9 3xxx — Zen 2", cores=6),
    _amd("amd-zen3d", "amd_desktop", 11, "Zen 3",
         "AMD Ryzen 5/7/9 5xxx — Zen 3", cores=8),
    _amd("amd-zen4d", "amd_desktop", 12, "Zen 4",
         "AMD Ryzen 5/7/9 7xxx — Zen 4 (AM5)", cores=8),
    _amd("amd-zen5d", "amd_desktop", 13, "Zen 5",
         "AMD Ryzen 5/7/9 9xxx — Zen 5 (AM5)", cores=8),
    # AMD Threadripper
    _amd("amd-tr1", "amd_hedt", 8, "Zen",
         "AMD Threadripper 1xxx — Zen (HEDT)", family="hedt", cores=12),
    _amd("amd-tr2", "amd_hedt", 8, "Zen+",
         "AMD Threadripper 2xxx — Zen+ (HEDT)", family="hedt", cores=16),
    _amd("amd-tr3", "amd_hedt", 10, "Zen 2",
         "AMD Threadripper 3xxx — Zen 2 (HEDT)", family="hedt", cores=16),
    _amd("amd-trpro", "amd_hedt", 11, "Zen 3",
         "AMD Threadripper PRO 3000/5000 — Zen 2/Zen 3 (WRX80)",
         family="hedt", cores=16),
    _amd("amd-tr5", "amd_hedt", 11, "Zen 3",
         "AMD Threadripper 5xxx — Zen 3 (HEDT)", family="hedt", cores=16),
    # AMD Laptop / APU
    _amd("amd-zen1m", "amd_laptop", 8, "Zen",
         "AMD Ryzen 3/5/7 2xxx U — Zen (APU)", platform="laptop",
         family="laptop", cores=4),
    _amd("amd-zenpm", "amd_laptop", 9, "Zen+",
         "AMD Ryzen 3/5/7 3xxx U — Zen+ (APU)", platform="laptop",
         family="laptop", cores=4),
    _amd("amd-zen2m", "amd_laptop", 10, "Zen 2",
         "AMD Ryzen 4xxx/5xxx H/U — Zen 2 (APU)", platform="laptop",
         family="laptop", cores=6),
    _amd("amd-zen3m", "amd_laptop", 11, "Zen 3",
         "AMD Ryzen 5xxx / PRO 5xxx — Zen 3 (APU)", platform="laptop",
         family="laptop", cores=8),
    _amd("amd-zen3pm", "amd_laptop", 11, "Zen 3+",
         "AMD Ryzen 6xxx — Zen 3+ (APU)", platform="laptop",
         family="laptop", cores=8),
    _amd("amd-zen4m", "amd_laptop", 12, "Zen 4",
         "AMD Ryzen 7xxx / AI 3xx — Zen 4 (APU)", platform="laptop",
         family="laptop", cores=8),
    _amd("amd-zen5m", "amd_laptop", 13, "Zen 5",
         "AMD Ryzen AI 3xx / 9xxx — Zen 5 (APU)", platform="laptop",
         family="laptop", cores=8),
)

CPU_BY_KEY = {option.key: option for option in CPU_OPTIONS}

#: Поколение Intel -> ключ ручного профиля. Ключи не совпадают с шаблоном
#: ``intel-<gen>d`` (у 2/3/4 нет суффикса, у ноутбучных 8 — 8kr/8wl/8cl),
#: поэтому подбор идёт по таблице, а не склейкой строки.
_INTEL_DESKTOP_KEYS = {
    0: "intel-2", 1: "intel-2", 2: "intel-2", 3: "intel-3", 4: "intel-4",
    5: "intel-5d", 6: "intel-6d", 7: "intel-7d", 8: "intel-8d",
    9: "intel-9d", 10: "intel-10d", 11: "intel-11d", 12: "intel-12d",
    13: "intel-13d", 14: "intel-14d", 15: "intel-15d",
}
_INTEL_LAPTOP_KEYS = {
    0: "intel-2m", 1: "intel-2m", 2: "intel-2m", 3: "intel-3m", 4: "intel-4m",
    5: "intel-5m", 6: "intel-6m", 7: "intel-7m", 8: "intel-8kr",
    9: "intel-9m", 10: "intel-10cm", 11: "intel-11tl", 12: "intel-12m",
    13: "intel-13m", 14: "intel-14m", 15: "intel-15m",
}


def intel_option_key(generation: int, laptop: bool = False) -> str:
    """Ключ Intel-профиля для поколения из сканирования.

    Core 2/Nehalem (0/1) ближе всего к Sandy Bridge, а не к Coffee Lake:
    иначе ручная форма подставляла современные кексты и macOS.
    """
    try:
        gen = int(generation or 0)
    except (TypeError, ValueError):
        gen = 0
    table = _INTEL_LAPTOP_KEYS if laptop else _INTEL_DESKTOP_KEYS
    if gen in table:
        return table[gen]
    return "intel-15m" if laptop else "intel-15d"


def cpu_option_key_for(cpu, laptop: bool = False) -> str:
    """Ключ ручного CPU-варианта по профилю процессора из сканера.

    Учитывает то, что поколение не всегда однозначно: у AMD есть Zen+ (9),
    Zen 3+ (11) и Zen 5 (13), а у Intel 8-го поколения ноутбуков — Kaby Lake-R,
    Whiskey Lake и Coffee Lake-H; у 10-го — Comet Lake и Ice Lake.
    """
    vendor = str(getattr(cpu, "vendor", "") or "").lower()
    gen = int(getattr(cpu, "generation", 0) or 0)
    name = str(getattr(cpu, "name", "") or "").lower()
    codename = str(getattr(cpu, "codename", "") or "").lower()
    if vendor == "amd":
        if "threadripper" in name:
            if "pro" in name:
                return "amd-trpro"
            if gen >= 11:
                return "amd-tr5"
            if gen >= 10:
                return "amd-tr3"
            if gen >= 9:
                return "amd-tr2"
            return "amd-tr1"
        if laptop:
            if gen >= 13 or "zen 5" in codename:
                return "amd-zen5m"
            if gen >= 12:
                return "amd-zen4m"
            if gen >= 11:
                if ("zen 3+" in codename
                        or any(x in name for x in ("6000", "6600", "6800", "6900",
                                                   "7035", "7335", "7535"))):
                    return "amd-zen3pm"
                return "amd-zen3m"
            if gen >= 10:
                return "amd-zen2m"
            if gen >= 9:
                return "amd-zenpm"
            if any(x in name for x in ("3500u", "3700u", "3200u", "3550h", "3750h")):
                return "amd-zenpm"
            return "amd-zen1m"
        if gen >= 13 or "zen 5" in codename:
            return "amd-zen5d"
        if gen >= 12:
            return "amd-zen4d"
        if gen >= 11:
            return "amd-zen3d"
        if gen >= 10:
            return "amd-zen2d"
        if gen >= 9:
            return "amd-zenpd"
        if any(x in name for x in ("2200g", "2400g", "2200ge", "2400ge")):
            return "amd-zen1d"
        if any(x in name for x in ("2600", "2700", "3200g", "3400g")):
            return "amd-zenpd"
        return "amd-zen1d"
    if vendor == "intel" and laptop:
        if gen == 8:
            if any(x in name for x in ("8300h", "8750h", "8850h", "8950hk",
                                       "e-2176m", "e-2186m")) or "coffee lake-h" in codename:
                return "intel-8cl"
            if any(x in name for x in ("8265u", "8565u", "8665u", "8365u",
                                       "8145u", "8150u")) or "whiskey" in codename:
                return "intel-8wl"
            return "intel-8kr"
        if gen == 10:
            if (any(x in name for x in ("1005g1", "1035g1", "1035g4", "1038ng7",
                                        "1065g7", "1068ng7"))
                    or "ice lake" in codename):
                return "intel-10il"
            return "intel-10cm"
    return intel_option_key(gen, laptop=laptop)
CPU_GROUPS = (
    ("intel_desktop", "CPU — Intel, настольный"),
    ("intel_laptop", "CPU — Intel, ноутбук"),
    ("amd_desktop", "CPU — AMD, настольный"),
    ("amd_hedt", "CPU — AMD Threadripper"),
    ("amd_laptop", "CPU — AMD APU / ноутбук"),
)


@dataclass(frozen=True)
class GpuOption:
    key: str
    title: str
    vendor: str = ""
    device_id: str = ""
    integrated: bool = False
    note: str = ""
    platform: str = ""  # пусто — подходит и ПК, и ноутбуку
    #: Не поддерживается macOS даже с патчами и не имеет кекстов: знание о
    #: карте остаётся в базе, но в списке выбора её не показываем.
    hidden: bool = False


GPU_OPTIONS: tuple[GpuOption, ...] = (
    GpuOption("", "Авто / как iGPU процессора"),
    GpuOption("5916", "Intel HD 620 (Kaby Lake)", "intel", "5916", True,
              platform="laptop"),
    GpuOption("591b", "Intel HD 630 (Kaby Lake, ноутбук)", "intel", "591B", True,
              platform="laptop"),
    GpuOption("5917", "Intel HD 620 (Kaby Lake-R)", "intel", "5917", True,
              platform="laptop"),
    GpuOption("3ea0", "Intel UHD 620 (Whiskey Lake)", "intel", "3EA0", True,
              platform="laptop"),
    GpuOption("3e98", "Intel UHD 630 (Coffee Lake)", "intel", "3E98", True,
              platform="desktop"),
    GpuOption("9bca", "Intel UHD 620 (Comet Lake)", "intel", "9BCA", True,
              platform="laptop"),
    GpuOption("9bc4", "Intel UHD 630 (Comet Lake)", "intel", "9BC4", True,
              platform="desktop"),
    GpuOption("0166", "Intel HD 4000 (Ivy Bridge)", "intel", "0166", True,
              platform="desktop"),
    GpuOption("0416", "Intel HD 4600 (Haswell)", "intel", "0416", True,
              platform="desktop"),
    GpuOption("1916", "Intel HD 520 (Skylake)", "intel", "1916", True,
              platform="laptop"),
    GpuOption("vega-apu", "AMD Radeon Vega 8/7 (APU Ryzen 2000–5000)", "amd",
              "1638", True, "Графика APU: ускорение через NootedRed",
              platform=""),
    GpuOption("rdna2-apu", "AMD Radeon 660M/680M (APU Ryzen 6000/7035)", "amd",
              "1681", True, "RDNA2 APU: экспериментальный Radeonized",
              platform=""),
    GpuOption("rdna3-apu", "AMD Radeon 760M/780M (APU Ryzen 7040/8040)", "amd",
              "15BF", True, "RDNA3 APU: экспериментальный nullarc", platform=""),
    GpuOption("amd", "AMD Radeon (iGPU или дискретная)", "amd", "", False),
    GpuOption("6fdf", "AMD Radeon RX 580 2048SP", "amd", "6FDF", False,
              "Нет драйвера: патч device-id или правка VBIOS на RX 570"),
    GpuOption("731f", "AMD Radeon RX 5700 XT (Navi 10)", "amd", "731F", False,
              "Navi 10: нужен agdpmod=pikera"),
    GpuOption("66af", "AMD Radeon VII (Vega 20)", "amd", "66AF", False,
              "Vega 20: нативно, SMBIOS iMacPro1,1"),
    GpuOption("7340", "AMD Radeon RX 5500 XT (Navi 14)", "amd", "7340", False,
              "Navi 14: macOS 10.15.4+"),
    GpuOption("73bf", "AMD Radeon RX 6800 / 6800 XT / 6900 XT (Navi 21)", "amd", "73BF",
              False, "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera"),
    GpuOption("73df", "AMD Radeon RX 6700 / 6750 XT (Navi 22)", "amd", "73DF", False,
              "Navi 22: NootRX, нужен agdpmod=pikera"),
    GpuOption("73ff", "AMD Radeon RX 6600 / 6650 XT (Navi 23)", "amd", "73FF", False,
              "Navi 23: NootRX, нужен agdpmod=pikera"),
    GpuOption("73ef", "AMD Radeon RX 6650 XT / 6700S / 6800S (Navi 23)", "amd", "73EF",
              False, "Navi 23: NootRX, нужен agdpmod=pikera"),
    GpuOption("73e3", "AMD Radeon PRO W6600 (Navi 23)", "amd", "73E3", False,
              "Navi 23: NootRX, нужен agdpmod=pikera"),
    GpuOption("73a5", "AMD Radeon RX 6950 XT (Navi 21)", "amd", "73A5", False,
              "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera"),
    GpuOption("73a3", "AMD Radeon PRO W6800 (Navi 21)", "amd", "73A3", False,
              "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera"),
    GpuOption("67df", "AMD Radeon RX 470 / 480 / 570 / 580 / 590 (Polaris 10/20)", "amd",
              "67DF", False,
              "Нативно. Вариант 2048SP (6FDF) — только прошивка VBIOS"),
    GpuOption("67ff", "AMD Radeon RX 550 / 560 (Polaris 11, Baffin)", "amd", "67FF",
              False, "Нативно (Baffin); Lexa-варианты требуют спуф на Baffin"),
    GpuOption("699f", "AMD Radeon RX 550 (Lexa) — подмена device-id на 67FF", "amd",
              "699F", False,
              "Lexa без драйвера: авто-патч device-id 699F → 67FF (Baffin)"),
    GpuOption("67c4", "AMD Radeon Pro WX 7100 (Polaris 10)", "amd", "67C4", False,
              "Нативно"),
    GpuOption("67c7", "AMD Radeon Pro WX 5100 (Polaris 10)", "amd", "67C7", False,
              "Нативно"),
    GpuOption("67e3", "AMD Radeon Pro WX 4100 (Polaris 11)", "amd", "67E3", False,
              "Нативно"),
    GpuOption("687f", "AMD Radeon RX Vega 56 / 64 (Vega 10)", "amd", "687F", False,
              "Нативно; SMBIOS iMacPro1,1"),
    GpuOption("6861", "AMD Radeon Pro WX 9100 (Vega 10)", "amd", "6861", False,
              "Нативно; SMBIOS iMacPro1,1"),
    GpuOption("6868", "AMD Radeon Pro WX 8200 (Vega 10)", "amd", "6868", False,
              "Нативно; SMBIOS iMacPro1,1"),
    GpuOption("743f", "AMD Radeon RX 6400 / 6500 XT (Navi 24)", "amd", "743F", False,
              "Драйвера нет: macOS не поддерживает Navi 24", hidden=True),
    GpuOption("744c", "AMD Radeon RX 7900 XTX (Navi 31)", "amd", "744C", False,
              "Драйвера нет: macOS не поддерживает Navi 31", hidden=True),
    GpuOption("7480", "AMD Radeon RX 7600 (Navi 33)", "amd", "7480", False,
              "Драйвера нет: macOS не поддерживает Navi 33", hidden=True),
    GpuOption("nvidia", "NVIDIA (macOS не поддерживает)", "nvidia", "", False,
              "Отключите в BIOS или выберите «отключить dGPU» в мастере",
              hidden=True),
)

GPU_BY_KEY = {option.key: option for option in GPU_OPTIONS}


def cpu_options_for(laptop: bool) -> tuple[CpuOption, ...]:
    """Только настольные или только ноутбучные процессоры."""
    want = "laptop" if laptop else "desktop"
    return tuple(option for option in CPU_OPTIONS if option.platform == want)


def gpu_options_for(laptop: bool) -> tuple[GpuOption, ...]:
    """Графика для выбранной платформы; дискретные карты общие.

    Карты без драйвера и без патчей (``hidden``) в выбор не попадают: знание о
    них остаётся в ``GPU_OPTIONS``, но пользователю их не предлагаем.
    """
    want = "laptop" if laptop else "desktop"
    return tuple(option for option in GPU_OPTIONS
                 if not option.platform or option.platform == want
                 if not option.hidden)

ETHERNET_OPTIONS = (
    ("", "Нет / неизвестно"),
    ("rtl8111", "Realtek RTL8111 / RTL8168"),
    ("rtl8125", "Realtek RTL8125 (2.5G)"),
    ("rtl8100", "Realtek RTL8100 (Fast Ethernet)"),
    ("i219", "Intel I219-V / I219-LM"),
    ("intel-legacy", "Intel 82579 / 82578 / 82577 (IntelMausi)"),
    ("i210", "Intel I210-AT"),
    ("i211", "Intel I211-AT"),
    ("i350", "Intel I350"),
    ("i225", "Intel I225-V (2.5G)"),
    ("i226", "Intel I226-V (2.5G)"),
    ("intel-10g", "Intel 10GbE (X520 / X540 / X550 / 82599)"),
    ("killer", "Killer / Atheros E2200 / E2400 / E2500 (AR816x/817x)"),
)

@dataclass(frozen=True)
class WifiOption:
    """Одна модель Wi-Fi-адаптера в ручном выборе.

    ``adapter`` — имя, по которому ``wifi_bt`` распознаёт чипсет и набор
    кекстов (та же строка, что уходит в ``NetInfo.wifi_name``). ``bt`` задаёт
    тип Bluetooth: ``native`` (встроенный Apple-модуль — кексты не нужны),
    ``intel``/``broadcom`` (нужны соответствующие BT-кексты) или ``""``.
    ``max_macos`` — самая новая macOS, на которой модель ещё заводится
    (пусто — ограничения нет, работает на всём поддерживаемом железе).
    ``en`` — английская подпись, если отличается от русской.
    """

    key: str
    family: str        # "" / intel / broadcom / atheros
    title: str
    adapter: str = ""
    bt: str = ""       # "" / intel / broadcom / native
    max_macos: str = ""
    en: str = ""


WIFI_MODELS: tuple[WifiOption, ...] = (
    WifiOption("", "", "Нет", en="None"),
    # --- Intel (OpenIntelWireless: itlwm/AirportItlwm, BT через IntelBluetoothFirmware) ---
    WifiOption("intel-ax210", "intel", "Intel AX210", "Intel AX210", bt="intel"),
    WifiOption("intel-ax200", "intel", "Intel AX200", "Intel AX200", bt="intel"),
    WifiOption("intel-ax201", "intel", "Intel AX201 (CNVio2 — нужен Intel PCH)",
               "Intel AX201", bt="intel", en="Intel AX201 (CNVio2 — Intel PCH required)"),
    WifiOption("intel-ax211", "intel", "Intel AX211 (CNVio2 — нужен Intel PCH)",
               "Intel AX211", bt="intel", en="Intel AX211 (CNVio2 — Intel PCH required)"),
    WifiOption("intel-ax411", "intel", "Intel AX411 (CNVio2 — нужен Intel PCH)",
               "Intel AX411", bt="intel", en="Intel AX411 (CNVio2 — Intel PCH required)"),
    WifiOption("intel-ax101", "intel", "Intel AX101", "Intel AX101", bt="intel"),
    WifiOption("intel-ax1650", "intel",
               "Killer AX1650 / AX1650x / AX1650w (Intel AX200)",
               "Killer Wi-Fi 6 AX1650", bt="intel"),
    WifiOption("intel-ax1650i", "intel",
               "Killer AX1650i / AX1650s (Intel AX201, CNVio2)",
               "Killer AX1650i", bt="intel",
               en="Killer AX1650i / AX1650s (Intel AX201, CNVio2)"),
    WifiOption("intel-killer-1550", "intel",
               "Killer Wireless-AC 1550 (Intel)", "Killer Wireless-AC 1550",
               bt="intel"),
    WifiOption("intel-9560", "intel", "Intel Wireless-AC 9560", "Intel 9560", bt="intel"),
    WifiOption("intel-9260", "intel", "Intel Wireless-AC 9260", "Intel 9260", bt="intel"),
    WifiOption("intel-9462", "intel", "Intel Wireless-AC 9462", "Intel 9462", bt="intel"),
    WifiOption("intel-9461", "intel", "Intel Wireless-AC 9461", "Intel 9461", bt="intel"),
    WifiOption("intel-8275", "intel", "Intel Wireless-AC 8275", "Intel 8275", bt="intel"),
    WifiOption("intel-8265", "intel", "Intel Wireless-AC 8265", "Intel 8265", bt="intel"),
    WifiOption("intel-8260", "intel", "Intel Wireless-AC 8260", "Intel 8260", bt="intel"),
    WifiOption("intel-7265", "intel", "Intel Dual Band Wireless-AC 7265", "Intel 7265", bt="intel"),
    WifiOption("intel-7260", "intel", "Intel Dual Band Wireless-AC 7260", "Intel 7260", bt="intel"),
    WifiOption("intel-3168", "intel", "Intel Dual Band Wireless-AC 3168", "Intel 3168", bt="intel"),
    WifiOption("intel-3165", "intel", "Intel Dual Band Wireless-AC 3165", "Intel 3165", bt="intel"),
    WifiOption("intel-3160", "intel", "Intel Dual Band Wireless-AC 3160", "Intel 3160", bt="intel"),
    WifiOption("intel-centrino", "intel", "Intel Centrino / WiFi Link 1000–6300",
               "Intel Centrino 2230", bt=""),
    # --- Broadcom (Dortania Wireless Buyers Guide) ---
    WifiOption("bcm43602", "broadcom",
               "Broadcom BCM43602 / Dell DW1830 (AirPortBrcmNIC, до Ventura)",
               "Broadcom BCM43602", bt="broadcom", max_macos="Ventura",
               en="Broadcom BCM43602 / Dell DW1830 (AirPortBrcmNIC, up to Ventura)"),
    WifiOption("bcm4350", "broadcom",
               "Broadcom BCM4350 (14e4:43a3, до Ventura)",
               "Broadcom BCM4350", bt="broadcom", max_macos="Ventura",
               en="Broadcom BCM4350 (14e4:43a3, up to Ventura)"),
    WifiOption("bcm4360", "broadcom", "Broadcom BCM4360 (PCI 14e4:43a0)",
               "Broadcom BCM4360", bt="native"),
    WifiOption("bcm94360cd", "broadcom", "BCM94360CD (Apple, BT 20702B0)",
               "BCM94360CD", bt="native"),
    WifiOption("bcm943602cdp", "broadcom", "BCM943602CDP (Apple, BT 20703A1/20703A2)",
               "BCM943602CDP", bt="native"),
    WifiOption("bcm94360cs2", "broadcom", "BCM94360CS2 (Apple, BT 05ac:821f)",
               "BCM94360CS2", bt="native"),
    WifiOption("bcm943602cs", "broadcom", "BCM943602CS (Apple, BT 20703A1)",
               "BCM943602CS", bt="native"),
    WifiOption("bcm94360cs", "broadcom", "BCM94360CS (Apple, BT 20702B0)",
               "BCM94360CS", bt="native"),
    WifiOption("bcm94360csax", "broadcom", "BCM94360CSAX (Apple, BT 05ac:828c)",
               "BCM94360CSAX", bt="native"),
    WifiOption("bcm94360ng", "broadcom", "BCM94360NG (Apple-совместимый)",
               "BCM94360NG", bt="native", en="BCM94360NG (Apple-compatible)"),
    WifiOption("fenvi-t919", "broadcom", "Fenvi FV-T919 / FV-HB1200",
               "Fenvi FV-T919", bt="native"),
    WifiOption("bcm94352", "broadcom", "BCM94352Z / Dell DW1560",
               "BCM94352Z", bt="broadcom"),
    WifiOption("bcm94350", "broadcom", "BCM94350ZAE / Dell DW1820A",
               "BCM94350ZAE", bt="broadcom"),
    WifiOption("bcm94331cd", "broadcom", "BCM94331CD (до Catalina)",
               "BCM94331CD", bt="native", max_macos="Catalina",
               en="BCM94331CD (up to Catalina)"),
    WifiOption("bcm943224", "broadcom", "BCM943224HMB / BCM943225HMB (до Catalina)",
               "BCM943224HMB", bt="broadcom", max_macos="Catalina",
               en="BCM943224HMB / BCM943225HMB (up to Catalina)"),
    # --- Atheros (Dortania: нативно до High Sierra / ATH9KFixup до Mojave) ---
    WifiOption("ar9280", "atheros", "AR9280 (AR5BHB92)", "Atheros AR9280",
               max_macos="High Sierra"),
    WifiOption("ar9285", "atheros", "AR9285 (AR5BHB95)", "Atheros AR9285",
               max_macos="High Sierra"),
    WifiOption("ar9287", "atheros", "AR9287 (AR5BHB97)", "Atheros AR9287",
               max_macos="High Sierra"),
    WifiOption("ar9380", "atheros", "AR9380 (AR5BXB112)", "Atheros AR9380",
               max_macos="High Sierra"),
    WifiOption("ar9462", "atheros", "AR9462 / AR9463 (до Mojave)", "Atheros AR9462",
               max_macos="Mojave", en="AR9462 / AR9463 (up to Mojave)"),
    WifiOption("ar9485", "atheros", "AR9485 (до Mojave)", "Atheros AR9485",
               max_macos="Mojave", en="AR9485 (up to Mojave)"),
    WifiOption("ar9565", "atheros", "AR9565 / AR5B22 (до Mojave)", "Atheros AR9565",
               max_macos="Mojave", en="AR9565 / AR5B22 (up to Mojave)"),
)

WIFI_MODEL_BY_KEY = {option.key: option for option in WIFI_MODELS}

#: Порядок групп в списке ручного выбора.
WIFI_GROUPS = ("Intel", "Broadcom", "Atheros")


def wifi_group_of(option: WifiOption) -> str:
    return {"intel": "Intel", "broadcom": "Broadcom",
            "atheros": "Atheros"}.get(option.family, "")


def wifi_ui_groups() -> tuple[tuple[str, tuple[WifiOption, ...]], ...]:
    """Группы моделей для выпадающего списка (заголовок, опции), по порядку."""
    return tuple((group, tuple(o for o in WIFI_MODELS if wifi_group_of(o) == group))
                 for group in WIFI_GROUPS if any(wifi_group_of(o) == group
                                                 for o in WIFI_MODELS))


def wifi_ui_title(option: WifiOption, lang: str = "ru") -> str:
    """Подпись модели для текущего языка интерфейса."""
    return (option.en or option.title) if lang == "en" else option.title


def _wifi_tokens(option: WifiOption) -> tuple[str, ...]:
    """Подстроки имени устройства Windows, по которым узнаётся модель."""
    key = option.key
    if option.family == "intel" and key.startswith("intel-"):
        suffix = key.split("-", 1)[1]
        if suffix == "centrino":
            return ("centrino", "wifi link", "advanced-n")
        if suffix == "ax1650":
            return ("ax1650", "killer 1650")
        if suffix == "ax1650i":
            return ("ax1650i", "ax1650s", "1650i", "1650s")
        if suffix == "killer-1550":
            return ("killer 1550", "1550")
        return (suffix,)
    if key == "fenvi-t919":
        return ("fv-t919", "fv-hb1200")
    if option.family == "broadcom" and key.startswith("bcm"):
        return (key[3:],)
    if option.family == "atheros" and key.startswith("ar"):
        suffix = key[2:]
        if suffix == "9565":
            return ("9565", "ar5b22")
        return (suffix,)
    return ()


def _token_match(token: str, low: str) -> bool:
    """Подстрока с цифровой границей: «4360» не находит «43602»."""
    start = 0
    while True:
        pos = low.find(token, start)
        if pos < 0:
            return False
        end = pos + len(token)
        nxt = low[end:end + 1]
        if not (token[-1:].isdigit() and nxt.isdigit()):
            return True
        start = pos + 1


def wifi_option_for_profile(net) -> WifiOption | None:
    """Какой пункт списка стоит в профиле: по имени/PCI, иначе по семейству."""
    from .wifi_bt import adapter_for
    name = (getattr(net, "wifi_name", "") or "").strip()
    chipset = (getattr(net, "wifi_chipset", "") or "").strip().lower()
    pci = (getattr(net, "wifi_pci_id", "") or "").strip()
    low = name.lower()
    if low:
        best: WifiOption | None = None
        best_len = 0
        for option in WIFI_MODELS:
            if not option.family:
                continue
            for token in _wifi_tokens(option):
                if len(token) > best_len and _token_match(token, low):
                    best, best_len = option, len(token)
        if best is not None:
            return best
    adapter = adapter_for(name, chipset, pci)
    key = adapter.key if adapter is not None else ""
    # PCI-чип, у которого имя Windows общее, даёт точный ключ базы.
    mapped = {"bcm4360": "bcm4360", "bcm94352": "bcm94352",
              "bcm94350": "bcm94350", "bcm43602": "bcm43602",
              "bcm4350": "bcm4350"}.get(key, "")
    if mapped:
        return WIFI_MODEL_BY_KEY.get(mapped)
    if key == "bcm94360":
        return WIFI_MODEL_BY_KEY.get("bcm94360cd")
    return WIFI_MODEL_BY_KEY.get((chipset or "").lower())

TOUCHPAD_OPTIONS = (("ps2", "PS/2"), ("i2c", "I2C (VoodooI2C)"), ("none", "Нет"))

# Подписи вариантов показываются в списках ручной сборки, поэтому в английском
# интерфейсе русские пометки нужно переводить. Большая часть названий — модели
# и кодовые имена, они одинаковы на обоих языках; здесь только отличия.
_EN_TITLES = {
    "Авто / как iGPU процессора": "Auto / as CPU iGPU",
    "AMD Radeon (iGPU или дискретная)": "AMD Radeon (iGPU or discrete)",
    "NVIDIA (macOS не поддерживает)": "NVIDIA (not supported by macOS)",
    "MediaTek (MT7925 и др.) — только USB-замена":
        "MediaTek (MT7925 etc.) — USB adapter only",
    "MediaTek — драйвера нет": "MediaTek — no driver",
    "Realtek — драйвера нет": "Realtek — no driver",
    "Qualcomm Atheros — драйвера нет": "Qualcomm Atheros — no driver",
    "Broadcom (BCM94360/943602/94352/94350)":
        "Broadcom (BCM94360/943602/94352/94350)",
    "Atheros (AR9280/9285/9462/9565)": "Atheros (AR9280/9285/9462/9565)",
    "Intel (AX200/210/211, 9560/9260)": "Intel (AX200/210/211, 9560/9260)",
    "Нет": "None",
    "Нет / неизвестно": "None / unknown",
    "AX200/AX210/AX211, AX101/AX411, 9560/9260/9461/9462, 7260/7265, 3160–3168, 8260/8265: "
    "itlwm + HeliPort; AirportItlwm до Sonoma 14.4 (на Sequoia — только itlwm/форк). "
    "AirDrop не работает; BT: IntelBluetoothFirmware":
        "AX200/AX210/AX211, AX101/AX411, 9560/9260/9461/9462, 7260/7265, 3160–3168, 8260/8265: "
        "itlwm + HeliPort; AirportItlwm up to Sonoma 14.4 (Sequoia: itlwm/fork only). "
        "No AirDrop; BT: IntelBluetoothFirmware",
    "BCM94360CD/CS/CS2/CSAX, BCM943602CDP/CS, BCM94360NG: Ventura нативно, "
    "Sonoma+ — OCLP (IOSkywalkFamily + IO80211FamilyLegacy). "
    "BCM94352/94350 — AirportBrcmFixup (+OCLP на 14+)":
        "BCM94360CD/CS/CS2/CSAX, BCM943602CDP/CS, BCM94360NG: native in Ventura, "
        "Sonoma+ needs OCLP (IOSkywalkFamily + IO80211FamilyLegacy). "
        "BCM94352/94350: AirportBrcmFixup (+OCLP on 14+)",
    "AR92xx нативно до High Sierra; AR9462/9485/9565 — ATH9KFixup до Mojave; "
    "на 13–15 — только OCLP AirPortAtheros40":
        "AR92xx native up to High Sierra; AR9462/9485/9565: ATH9KFixup up to Mojave; "
        "on 13–15 only OCLP AirPortAtheros40",
    "драйвера нет: замена на Intel/Broadcom или USB-адаптер":
        "no driver: replace with Intel/Broadcom or use a USB adapter",
    "драйвера нет: PCIe-карты не заводятся, только USB-пакет chris1111":
        "no driver: PCIe cards do not work, only the chris1111 USB package",
    "штатного драйвера нет: только экспериментальный Ath10kMac":
        "no stock driver: only the experimental Ath10kMac",
}

_EN_SNIPPETS = (
    ("Модель ", "Model "),
    ("(ноутбук)", "(laptop)"),    ("(Kaby Lake, ноутбук)", "(Kaby Lake, laptop)"),
    ("(iGPU без драйвера)", "(iGPU without driver)"),
    ("Драйвера нет: macOS не поддерживает ", "No driver: macOS does not support "),
    ("Нет драйвера: ", "No driver: "),
    (" работает до ", " works up to "),
    (" — на ", " — on "),
    (" Wi-Fi не заведётся", " the Wi-Fi won't start"),
    ("нужна dGPU AMD", "an AMD dGPU is required"),
    ("нужен dGPU или OCLP", "a dGPU or OCLP is required"),
)

# Замечания обзора ручной сборки: те же тексты для английского интерфейса.
_EN_ISSUES = {
    "iGPU 11-го поколения и новее не имеет драйвера macOS":
        "11th-gen and newer iGPU has no macOS driver",
    "NVIDIA не поддерживается macOS — отключите dGPU":
        "NVIDIA is not supported by macOS — disable the dGPU",
    "Для этого Wi-Fi нет драйвера: USB-адаптер или замена модуля":
        "No driver for this Wi-Fi: use a USB adapter or replace the module",
    "Поддержка Atheros ограничена старыми картами":
        "Atheros support is limited to older cards",
    "AirportItlwm не существует для этой macOS — будет itlwm":
        "AirportItlwm does not exist for this macOS — itlwm will be used",
    "AX201/AX211/AX411 это CNVio2: требуют Intel PCH, на AMD Wi-Fi не заведётся":
        "AX201/AX211/AX411 are CNVio2: they need the Intel PCH, on AMD the "
        "Wi-Fi won't start",
    "Тачпад отключён в выборе": "Touchpad is disabled in the selection",
    "Нужны VoodooI2C + сателлит по модели тачпада":
        "VoodooI2C plus a model-specific satellite kext is required",
    "Будут SSDT-PNLF (яркость) и SSDT-EC-USBX (батарея/питание)":
        "SSDT-PNLF (brightness) and SSDT-EC-USBX (battery/power) will be added",
    "NVMeFix добавлен": "NVMeFix added",
    "Thunderbolt: проверьте BIOS и IOMMU": "Thunderbolt: check BIOS and IOMMU",
    "Кодек не в таблице layout — подберите alcid вручную":
        "Codec is not in the layout table — pick alcid manually",
    "Dortania: iMacPro1,1/MacPro7,1 на не-Mac железе могут потребовать "
    "правки питания — при проблемах со сном смотрите Fixing Power Management":
        "Dortania: iMacPro1,1/MacPro7,1 on non-Mac hardware may need power "
        "management tweaks — see Fixing Power Management if sleep misbehaves",
}


def ui_issue(text: str, lang: str = "ru") -> str:
    """Замечание обзора для текущего языка интерфейса."""
    if lang != "en":
        return text
    exact = _EN_ISSUES.get(text)
    if exact is not None:
        return exact
    out = str(text)
    if out.startswith("Модель ") and " не поддерживает " in out:
        out = (out.replace("Модель ", "Model ", 1)
                  .replace(" не поддерживает ", " does not support ", 1)
                  .replace(" — она не появится в этой системе",
                           " — it will not appear in this macOS"))
        return out
    for ru, en in _EN_SNIPPETS:
        out = out.replace(ru, en)
    return out


def ui_title(text: str, lang: str = "ru") -> str:
    """Подпись варианта для текущего языка интерфейса."""
    if lang != "en":
        return text
    exact = _EN_TITLES.get(text)
    if exact is not None:
        return exact
    out = str(text)
    for ru, en in _EN_SNIPPETS:
        out = out.replace(ru, en)
    return out


@dataclass
class ManualSelection:
    cpu: str = "intel-8d"
    laptop: bool = False
    cores: int = 0
    gpu: str = ""
    audio_codec: str = ""
    ethernet: str = ""
    wifi: str = ""
    nvme: bool = True
    thunderbolt: bool = False
    tb_model: str = ""
    touchpad: str = "ps2"
    extra: dict = field(default_factory=dict)


def _cpu_name(option: CpuOption) -> str:
    return f"{option.title.split(' — ')[0].strip()} ({option.codename})"


def build_profile(selection: ManualSelection) -> HardwareProfile:
    """Собирает профиль железа из ручного выбора."""
    option = CPU_BY_KEY.get(selection.cpu) or CPU_OPTIONS[0]
    platform = "laptop" if selection.laptop else option.platform
    profile = HardwareProfile(platform=platform)
    cores = selection.cores or option.cores
    profile.cpu = CPUInfo(
        name=_cpu_name(option), vendor=option.vendor, generation=option.generation,
        codename=option.codename, oc_platform=option.codename,
        family="laptop" if platform == "laptop" else option.family,
        core_count=cores, thread_count=cores * 2,
    )
    gpu = GPU_BY_KEY.get(selection.gpu) or GPU_OPTIONS[0]
    if gpu.vendor == "intel":
        profile.igpu = GPUInfo(name=gpu.title.split(" (")[0], vendor="intel",
                               device_id=gpu.device_id, is_integrated=True)
    elif gpu.integrated:
        # Встроенная графика APU (Vega/RDNA2 у Ryzen). NootedRed выбирается
        # только по profile.igpu, поэтому её нельзя отправлять в dgpu.
        profile.igpu = GPUInfo(name=gpu.title.split(" (")[0], vendor=gpu.vendor,
                               device_id=gpu.device_id, is_integrated=True)
    elif gpu.vendor in ("amd", "nvidia"):
        profile.dgpu = GPUInfo(name=gpu.title.split(" (")[0], vendor=gpu.vendor,
                               device_id=gpu.device_id)
    elif option.vendor == "intel" and 2 <= option.generation <= 10:
        # «Авто» на Intel означает встроенную графику: без этого профиль
        # оставался без iGPU и config.plist не получал ig-platform-id.
        profile.igpu = GPUInfo(name=f"Intel iGPU ({option.codename})",
                               vendor="intel", is_integrated=True)
    audio_codec = (selection.audio_codec or "").strip().upper()
    profile.audio = AudioInfo(codec=audio_codec, name=audio_codec)
    if audio_codec:
        from .audio_layouts import layouts_for, recommended
        candidates = layouts_for(audio_codec)
        profile.audio.layout_candidates = list(candidates)
        profile.audio.layout_id = recommended(audio_codec)
    wifi_key = (selection.wifi or "").lower()
    wmodel = WIFI_MODEL_BY_KEY.get(wifi_key)
    if wmodel is not None and wmodel.family:
        # Конкретная модель: имя для wifi_bt, свой Bluetooth и свой потолок.
        wifi_chipset = wmodel.family
        wifi_name = wmodel.adapter
        bt_chipset = ("broadcom" if wmodel.bt in ("native", "broadcom")
                      else ("intel" if wmodel.bt == "intel" else ""))
        has_bt = bool(wmodel.bt)
        bt_native = wmodel.bt == "native"
    else:
        # Легаси/неизвестный ключ («mediatek», «realtek», «qualcomm» и т.п.):
        # чипсет как есть, Bluetooth только у Intel/Broadcom, без нативности.
        wifi_chipset = wifi_key
        wifi_name = ""
        has_bt = wifi_key in ("intel", "broadcom")
        bt_chipset = wifi_key if has_bt else ""
        bt_native = False
    profile.net = NetInfo(eth_chipset=selection.ethernet,
                          eth_name=selection.ethernet.upper(),
                          wifi_chipset=wifi_chipset,
                          wifi_name=wifi_name,
                          bt_chipset=bt_chipset,
                          has_bt=has_bt,
                          bt_native_apple=bt_native)
    profile.storage = StorageInfo(nvme_present=bool(selection.nvme),
                                  sata_present=True)
    profile.has_thunderbolt = bool(selection.thunderbolt)
    profile.tb_model = str(selection.tb_model or "") if selection.thunderbolt else ""
    profile.has_touchpad = platform == "laptop" and selection.touchpad != "none"
    profile.touchpad_type = selection.touchpad if profile.has_touchpad else "none"
    return profile


def smbios_options(profile: HardwareProfile) -> tuple[str, ...]:
    """Модели, которые имеет смысл предлагать вручную для этого железа."""
    if getattr(profile, "platform", "") == "laptop":
        return ("MacBookPro14,1", "MacBookPro15,2", "MacBookPro16,1")
    cpu = getattr(profile, "cpu", None)
    if str(getattr(cpu, "vendor", "")).lower() == "amd":
        # У AMD нет iGPU: годятся только модели, где всё рисует дискретка.
        return ("iMacPro1,1", "MacPro7,1")
    return ("iMac18,3", "iMac19,1", "iMac20,1", "MacPro7,1")


def supports_model(model: str, macos_target: str) -> bool:
    """Поддерживает ли принудительная модель выбранную macOS (неизвестная — да)."""
    from .smbios_support import supports
    return supports(model, macos_target or "")


def review(profile: HardwareProfile, macos_target: str = "",
           wifi_mode: str = "itlwm", smbios_override: str = "") -> dict:
    """Проверка выбора по нашим базам: что получится и где будут проблемы."""
    from .kexts import KEXT_DB, select_kexts, smbios_model_for
    from .oc_platforms import max_macos_for
    from .ssdt_logics import required_ssdts

    gen = profile.cpu.generation
    # Тот же потолок, что у мастера и сборки: у AMD и Skylake-X он выше,
    # чем «поколение по таблице», и раньше проверка показывала другой предел.
    max_macos = max_macos_for(profile)
    smbios = smbios_override or smbios_model_for(profile, macos_target)
    kexts = [entry.name for entry in select_kexts(profile, wifi_mode,
                                                  target_macos=macos_target)]
    ssdts = [entry.name for entry in required_ssdts(profile)]
    issues: list[dict] = []

    def add(level: str, key: str, text: str):
        issues.append({"level": level, "key": key, "text": text})

    if "unsupported" in max_macos.lower():
        add("err", "max_macos", max_macos)
    if gen >= 11 and profile.cpu.vendor == "intel" and profile.igpu:
        add("warn", "igpu_tiger", "iGPU 11-го поколения и новее не имеет драйвера macOS")
    if profile.dgpu and profile.dgpu.vendor == "nvidia":
        add("err", "nvidia", "NVIDIA не поддерживается macOS — отключите dGPU")
    if profile.net.wifi_chipset in ("mediatek", "realtek"):
        add("err", "wifi_unsupported",
            "Для этого Wi-Fi нет драйвера: USB-адаптер или замена модуля")
    if profile.net.wifi_chipset == "atheros":
        add("warn", "wifi_atheros", "Поддержка Atheros ограничена старыми картами")
    # Потолок конкретной модели: старее — Wi-Fi не заведётся.
    option = wifi_option_for_profile(profile.net)
    if option is not None and option.max_macos and macos_target:
        from .kexts import _macos_idx
        limit = _macos_idx(option.max_macos)
        if limit >= 0 and _macos_idx(macos_target) > limit:
            add("err", "wifi_model_range",
                f"Модель {option.adapter or option.title} работает до "
                f"{option.max_macos} — на {macos_target} Wi-Fi не заведётся")
    if profile.net.wifi_chipset == "intel" and profile.cpu.vendor == "amd":
        from .wifi_bt import needs_intel_cnvi
        if needs_intel_cnvi(getattr(profile.net, "wifi_name", "")):
            add("err", "wifi_cnvi_amd",
                "AX201/AX211/AX411 это CNVio2: требуют Intel PCH, на AMD Wi-Fi не заведётся")
    if profile.net.wifi_chipset == "intel" and wifi_mode == "airport" and macos_target:
        from .kexts import _macos_idx
        if _macos_idx(macos_target) > _macos_idx("sonoma"):
            add("warn", "airport_sequoia",
                "AirportItlwm не существует для этой macOS — будет itlwm")
    if profile.platform == "laptop":
        if not profile.has_touchpad:
            add("info", "touchpad_off", "Тачпад отключён в выборе")
        if profile.touchpad_type == "i2c":
            add("info", "touchpad_i2c", "Нужны VoodooI2C + сателлит по модели тачпада")
        add("info", "laptop_backlight",
            "Будут SSDT-PNLF (яркость) и SSDT-EC-USBX (батарея/питание)")
    if profile.storage.nvme_present and "NVMeFix" in kexts:
        add("ok", "nvme", "NVMeFix добавлен")
    if profile.has_thunderbolt:
        add("info", "thunderbolt", "Thunderbolt: проверьте BIOS и IOMMU")
    if profile.audio.codec and not profile.audio.layout_id:
        add("warn", "audio_layout", "Кодек не в таблице layout — подберите alcid вручную")
    if smbios_override and not supports_model(smbios_override, macos_target):
        add("err", "smbios_range",
            f"Модель {smbios_override} не поддерживает {macos_target or 'эту macOS'} — она не появится в этой системе")
    if profile.cpu.vendor == "amd" and smbios in ("iMacPro1,1", "MacPro7,1"):
        add("info", "smbios_pm",
            "Dortania: iMacPro1,1/MacPro7,1 на не-Mac железе могут потребовать "
            "правки питания — при проблемах со сном смотрите Fixing Power Management")
    return {
        "max_macos": max_macos,
        "smbios": smbios,
        "kexts": kexts,
        "kext_count": len(kexts),
        "ssdts": ssdts,
        "issues": issues,
        "generation": gen,
        "codename": profile.cpu.codename,
        "platform": profile.platform,
        "known_kexts": sum(1 for name in kexts if name in KEXT_DB),
    }


def check_macos(profile: HardwareProfile, target: str) -> tuple[bool, str]:
    """Поддерживает ли железо выбранную macOS (по потолку поколения)."""
    from .kexts import _macos_idx
    from .oc_platforms import max_macos_for

    max_macos = max_macos_for(profile)
    if "unsupported" in max_macos.lower():
        return False, max_macos
    return _macos_idx(target) <= _macos_idx(max_macos), max_macos

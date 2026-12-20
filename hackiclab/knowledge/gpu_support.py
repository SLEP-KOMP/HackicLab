"""Поддержка видеокарт: device-id -> семейство и статус."""

from __future__ import annotations

import re

#: (префикс device-id, семейство, поддерживается, заметка RU, EN)
AMD_PREFIXES: tuple[tuple[str, str, bool, str, str], ...] = (
    ("67", "Polaris", True, "Polaris: нативно, agdpmod не нужен.", "Polaris: native, no agdpmod."),
    ("6f", "Polaris", True, "Polaris: нативно.", "Polaris: native."),
    ("731", "Navi 10/14", True, "Navi 1x: нужен agdpmod=pikera.", "Navi 1x: needs agdpmod=pikera."),
    ("73b", "Navi 21", True, "Navi 21: macOS 12.1+.", "Navi 21: macOS 12.1+."),
    ("73d", "Navi 22", True,
     "Navi 22 (RX 6700/6750): нативной поддержки нет, нужен NootRX.",
     "Navi 22 (RX 6700/6750): no native support, NootRX required."),
    ("73e", "Navi 23", True,
     "Navi 23: нативно с Monterey 12.1 (WhateverGreen + agdpmod=pikera), "
     "на Tahoe нужен NootRX.",
     "Navi 23: native from Monterey 12.1 (WhateverGreen + agdpmod=pikera), "
     "NootRX on Tahoe."),
    ("73f", "Navi 23", True,
     "Navi 23: нативно с Monterey 12.1 (WhateverGreen + agdpmod=pikera), "
     "на Tahoe нужен NootRX.",
     "Navi 23: native from Monterey 12.1 (WhateverGreen + agdpmod=pikera), "
     "NootRX on Tahoe."),
    ("687", "Vega", True, "Vega: нативно, нужен SMBIOS iMacPro1,1.", "Vega: native, use iMacPro1,1."),
    ("686", "Vega", True, "Vega (WX 8200/9100): нативно, SMBIOS iMacPro1,1.", "Vega (WX 8200/9100): native, use iMacPro1,1."),
    ("69a", "Vega", True, "Vega: нативно.", "Vega: native."),
    ("743", "Navi 24", False,
     "Navi 24 (RX 6400/6500 XT): драйвера в macOS нет.",
     "Navi 24 (RX 6400/6500 XT): no macOS driver."),
    ("744", "Navi 31", False,
     "Navi 31 (RX 7900): драйвера в macOS нет.",
     "Navi 31 (RX 7900): no macOS driver."),
    ("748", "Navi 33", False,
     "Navi 33 (RX 7600): драйвера в macOS нет.",
     "Navi 33 (RX 7600): no macOS driver."),
)


def gpu_note(vendor: str, device_id: str = "", name: str = "") -> dict[str, str]:
    """Заметка о поддержке GPU: {'ru': ..., 'en': ...} или пусто."""
    vend = (vendor or "").lower()
    dev = (device_id or "").lower().replace("0x", "")
    low = (name or "").lower()
    if vend == "nvidia":
        if any(key in low for key in ("rtx 50", "gtx 50", "blackwell", "b100", "b200")):
            return {
                "ru": "Blackwell (RTX 50): драйверов нет ни в одной macOS — ускорения "
                      "не будет. Карту лучше вынуть или отключить: без драйвера она "
                      "работает через VESA и ломает сон.",
                "en": "Blackwell (RTX 50): no driver in any macOS, so there is no "
                      "acceleration. Better remove or disable the card: without a "
                      "driver it runs on VESA and breaks sleep.",
            }
        if any(key in low for key in ("rtx 40", "rtx 30", "rtx 20", "gtx 16", "ada",
                                      "ampere", "turing")):
            return {
                "ru": "NVIDIA Turing/Ampere/Ada: драйверов для macOS нет вообще "
                      "(даже для High Sierra), нужна дискретная AMD.",
                "en": "NVIDIA Turing/Ampere/Ada: no macOS drivers at all (not even "
                      "High Sierra); use an AMD dGPU.",
            }
        return {
            "ru": "NVIDIA: нативно поддерживаются только Kepler/Maxwell/Pascal до "
                  "macOS 10.13–11. Для новых систем нужна AMD.",
            "en": "NVIDIA: only Kepler/Maxwell/Pascal are native up to macOS "
                  "10.13–11. Newer systems need AMD.",
        }
    if vend == "amd":
        for prefix, family, _ok, ru, en in AMD_PREFIXES:
            if dev.startswith(prefix):
                return {"ru": f"{family}: {ru}", "en": f"{family}: {en}"}
        return {"ru": "AMD: семейство не распознано, сверьтесь с гайдом.",
                "en": "AMD: family not recognised, check the guide."}
    if vend == "intel":
        if any(key in low for key in ("uhd graphics 7", "uhd 7", "iris xe", "xe graphics",
                                      "uhd graphics for", "graphics 7")):
            return {
                "ru": "iGPU Xe (11-е поколение и новее, UHD 770/750): драйвера в macOS "
                      "нет. Нужна дискретная AMD — встроенная графика не спасёт.",
                "en": "Xe iGPU (11th gen and newer, UHD 770/750): there is no macOS "
                      "driver. An AMD dGPU is required — the iGPU cannot render.",
            }
        return {"ru": "Intel iGPU: поддержка зависит от поколения (до Comet Lake).",
                "en": "Intel iGPU: support depends on generation (up to Comet Lake)."}
    return {}

_VEGA_APU_MODELS = ("7030", "7330", "7430", "7530", "7730")
#: RDNA3 APU: Phoenix/Hawk Point (7040/8040 и 8xxxG).
_RDNA3_MODELS = ("7040", "7045", "7640", "7645", "7840", "7845", "7940",
                 "7945", "8040", "8045", "8500", "8600", "8700", "8640",
                 "8840", "8845", "8940", "8945")
#: RDNA2 APU с поддержкой Radeonized (Rembrandt / Rembrandt-R).
_REMBRANDT_IDS = ("1681", "164d")
#: RDNA3 APU с поддержкой nullarc (Phoenix / Hawk Point).
_PHOENIX_IDS = ("15bf", "1900")


def apu_family(cpu_name: str, device_id: str = "", gpu_name: str = "") -> str:
    """Семейство iGPU AMD APU: ``vega`` / ``rdna2`` / ``rdna3`` / ``""``.

    Источники: Ryzen 7035 — Rembrandt-R с Radeon 660M/680M (RDNA2),
    Ryzen 7030 — Barcelo-R с Vega. Radeonized заявлен для 1002:1681/164D,
    nullarc — для Phoenix/Hawk Point (780M/760M/740M).
    """
    dev = (device_id or "").lower().replace("0x", "")
    name = (gpu_name or "").lower()
    if dev in _REMBRANDT_IDS or any(x in name for x in ("680m", "660m", "rembrandt")):
        return "rdna2"
    if dev in _PHOENIX_IDS or any(x in name for x in ("780m", "760m", "740m", "phoenix", "hawk point")):
        return "rdna3"
    n = (cpu_name or "").lower()
    m = re.search(r"ryzen\s+(?:[3579]\s+)?(?:pro\s+)?(\d{4})", n)
    if m:
        model = int(m.group(1))
        if 6000 <= model < 7000 or model in (7035, 7335, 7535):
            return "rdna2"
        if model in (7020, 7520):
            # Mendocino: RDNA2 610M, но Radeonized его не поддерживает.
            return "rdna2_mendocino"
        if f"{model}" in _RDNA3_MODELS:
            return "rdna3"
    if "vega" in name or nootedred_supported(cpu_name):
        return "vega"
    return ""


def apu_kext(cpu_name: str, device_id: str = "", gpu_name: str = "") -> str:
    """Кекст ускорения для APU: NootedRed / Radeonized / NullArc / пусто."""
    family = apu_family(cpu_name, device_id, gpu_name)
    if family == "rdna2":
        return "Radeonized"
    if family == "rdna3":
        return "NullArc"
    if family == "vega":
        # В ручном списке CPU названия диапазонные («Ryzen 5/7/9 3xxx»),
        # поэтому здесь достаточно самого семейства iGPU.
        return "NootedRed"
    return ""


def nootedred_supported(cpu_name: str) -> bool:
    """Тянет ли NootedRed iGPU этого APU: только Vega (Ryzen 2000–5000, 7030).

    RDNA2/RDNA3 в NootedRed не поддерживаются: 6000 и 7035 (660M/680M),
    7020/7520 (610M), 7040/8040 (760M/780M) и Ryzen AI. Ryzen 7030 —
    Barcelo-R с Vega, поэтому он остаётся в списке.
    """
    n = (cpu_name or "").lower()
    m = re.search(r"ryzen\s+(?:[3579]\s+)?(?:pro\s+)?(\d{4})", n)
    if not m:
        return False
    model = int(m.group(1))
    if model >= 8000:
        return False
    if 7000 <= model < 8000:
        return f"{model}" in _VEGA_APU_MODELS
    return not 6000 <= model < 7000


def amd_gpu_supported(device_id: str = "", name: str = "") -> bool:
    """Есть ли у дискретной AMD драйвер в актуальных macOS.

    True — Polaris/Vega/Navi 1x–2x; False — RDNA3/RDNA4 (RX 7000/9000) и
    старые GCN (R7/R9 3xx). Неизвестное семейство считаем поддерживаемым,
    чтобы не пугать ложным предупреждением.
    """
    dev = (device_id or "").lower().replace("0x", "")
    if dev:
        for prefix, _family, ok, _ru, _en in AMD_PREFIXES:
            if dev.startswith(prefix):
                return ok
    low = (name or "").lower()
    if re.search(r"\brx\s*9\d{3}", low) or re.search(r"\brx\s*7\d{3}", low):
        return False
    # Navi 24 (RX 6400/6500 XT) не имеет драйвера, хотя это не 7000-я серия.
    if re.search(r"\brx\s*6[45]\d{2}\b", low):
        return False
    if re.search(r"\br[79]\s*3\d{2}\b", low):
        return False
    if re.search(r"\brx\s*[456]\d{2,3}\b", low) or "vega" in low:
        return True
    return True

"""Проверки совместимости по итогам тем сообщество (Sequoia/Sonoma/Ventura/…)."""

from __future__ import annotations

from ..builder.config_gen import _macos_major
from .gpu_support import amd_gpu_supported, nootedred_supported
from .storage_support import storage_notes
from .wifi_bt import is_unsupported as wifi_unsupported


def _has(name: str, *keys: str) -> bool:
    low = (name or "").lower()
    return any(k in low for k in keys)


def warnings_for(profile, target: str = "") -> list[tuple[str, str]]:
    """Список (ru, en) предупреждений для профиля и целевой macOS."""
    out: list[tuple[str, str]] = []
    for note in storage_notes(getattr(profile, "storage", None)):
        out.append((note.ru, note.en))
    cpu = getattr(profile, "cpu", None)
    if cpu is None:
        return out
    gen = int(getattr(cpu, "generation", 0) or 0)
    # Пустая цель — это «авто», то есть потолок железа, а не Tahoe по умолчанию.
    if not str(target or "").strip():
        try:
            from .oc_platforms import max_macos_for
            target = max_macos_for(profile)
        except Exception:
            target = ""
    major = _macos_major(target)

    if (getattr(cpu, "vendor", "") == "intel" and gen < 4 and major >= 12):
        out.append((
            "Haswell и старше на Monterey+ требует CryptexFixup/OCLP: без патчей не загрузится.",
            "Haswell and older need CryptexFixup/OCLP on Monterey+: no boot without patches."))

    gpu = getattr(profile, "dgpu", None)
    if gpu is not None and getattr(gpu, "vendor", "") == "nvidia":
        name = str(getattr(gpu, "name", ""))
        if _has(name, "gtx 7", "gtx 9", "gtx 10", "rtx", "maxwell", "pascal", "turing"):
            out.append((
                "NVIDIA Maxwell/Pascal/Turing: Web Driver нет, на Big Sur+ не заведётся.",
                "NVIDIA Maxwell/Pascal/Turing: no Web Driver, won't work on Big Sur+."))

    igpu = getattr(profile, "igpu", None)
    if (igpu is not None and getattr(igpu, "vendor", "") == "intel"
            and gen and (gen < 2 or gen > 10)):
        out.append((
            "iGPU без драйвера: в системе будет ~7 МБ видеопамяти. Нужна дискретная карта.",
            "iGPU has no driver: expect ~7 MB VRAM. A discrete GPU is required."))

    audio = getattr(profile, "audio", None)
    if audio is not None and getattr(audio, "codec", "") and not getattr(audio, "layout_id", 0):
        out.append((
            "Кодек найден, но layout-id не подобран: переберите alcid или используйте VoodooHDA.",
            "Codec found but no layout-id: try other alcid values or VoodooHDA."))

    if major >= 26:
        # macOS 26 (Tahoe): проверено по Dortania OS Specific: macOS 26 Tahoe.
        out.append((
            "macOS 26 без AppleHDA: AppleALC и alcid не дают аналоговый звук — "
            "нужен VoodooHDA или root-патч с возвратом AppleHDA.",
            "macOS 26 has no AppleHDA: AppleALC and alcid give no analog sound — "
            "use VoodooHDA or a root patch restoring AppleHDA."))
        dgpu = getattr(profile, "dgpu", None)
        if dgpu is not None and str(getattr(dgpu, "vendor", "") or "").lower() == "amd":
            out.append((
                "WhateverGreen на macOS 26 конфликтует с AMD: возможна паника на "
                "коннекторах. При панике кекст убирают, а agdpmod=pikera ставят "
                "патчем в Kernel → Patch.",
                "WhateverGreen clashes with AMD on macOS 26: connector-related kernel "
                "panics. On panic remove the kext and add agdpmod=pikera via "
                "Kernel → Patch."))
        out.append((
            "OTA-обновления на macOS 14.4+: нужны RestrictEvents, revpatch=sbvmm "
            "и SecureBootModel Disabled (или iBridged).",
            "OTA updates on macOS 14.4+: RestrictEvents, revpatch=sbvmm and "
            "SecureBootModel Disabled (or iBridged) are required."))
        if major >= 27:
            # Golden Gate — только Apple Silicon: ядра x86-64 там нет.
            out.append((
                "macOS 27 Golden Gate поддерживает только Apple Silicon: на "
                "Hackintosh она не загрузится. Потолок для x86 — macOS 26 Tahoe.",
                "macOS 27 Golden Gate supports Apple silicon only: it will not boot "
                "on a Hackintosh. The x86 ceiling is macOS 26 Tahoe."))
        net = getattr(profile, "net", None)
        if net is not None and (getattr(net, "wifi_chipset", "") or "").lower() == "broadcom":
            out.append((
                "Broadcom Wi-Fi на macOS 26: набор OCLP прекратил работать, "
                "root-патч Wi-Fi для Tahoe вышел/выходит отдельно. Без него Wi-Fi "
                "не поднимется — альтернатива: Intel-модуль (itlwm + HeliPort).",
                "Broadcom Wi-Fi on macOS 26: the OCLP set no longer works and a "
                "Tahoe Wi-Fi root patch ships separately. Without it Wi-Fi stays "
                "down — alternative: an Intel module (itlwm + HeliPort)."))

    # --- AMD: границы AMD Vanilla и iGPU APU ---
    is_amd = (getattr(cpu, "vendor", "") or "").lower() == "amd"
    igpu = getattr(profile, "igpu", None)
    dgpu = getattr(profile, "dgpu", None)
    cn_low = (getattr(cpu, "codename", "") or "").lower()
    gpu_explained = False
    if is_amd:
        if gen == 0 and "pre-zen" in cn_low:
            out.append((
                "AMD вне Zen (Excavator/Jaguar): патчи AMD Vanilla рассчитаны на "
                "15h–19h, но iGPU Radeon R4/R5 macOS не поддерживает — нужна "
                "дискретная AMD.",
                "Non-Zen AMD (Excavator/Jaguar): AMD Vanilla patches cover "
                "15h–19h, but macOS has no driver for the Radeon R4/R5 iGPU — "
                "an AMD dGPU is required."))
            gpu_explained = True
        elif gen == 0:
            out.append((
                "Семейство AMD не распознано: AMD Vanilla не гарантирует "
                "загрузку — уточните модель CPU.",
                "AMD family not recognised: AMD Vanilla does not guarantee "
                "booting — check the CPU model."))
        elif "zen 5" in cn_low:
            out.append((
                "Ryzen 9000 (Zen 5): AMD Vanilla заявлен до Zen 4 — патчей для "
                "Zen 5 нет, загрузка не гарантирована.",
                "Ryzen 9000 (Zen 5): AMD Vanilla is listed up to Zen 4 — there "
                "are no Zen 5 patches, so booting is not guaranteed."))
        if (igpu is not None and (igpu.vendor or "").lower() == "amd"
                and dgpu is None and gen != 0
                and not nootedred_supported(cpu.name)):
            out.append((
                "AMD iGPU RDNA2/RDNA3 (Ryzen 6000/7000/8000, 7020/7520): "
                "NootedRed поддерживает только Vega — без дискретной AMD "
                "ускорения не будет.",
                "AMD RDNA2/RDNA3 iGPU (Ryzen 6000/7000/8000, 7020/7520): "
                "NootedRed supports Vega only, so there is no acceleration "
                "without an AMD dGPU."))
            gpu_explained = True
    elif ((getattr(cpu, "vendor", "") or "").lower() == "intel" and gen >= 12
          and ("meteor" in cn_low or "arrow" in cn_low)):
        out.append((
                "Intel Meteor/Arrow Lake: официальной поддержки в macOS нет, "
                "работает только экспериментально; iGPU без драйвера — нужна "
                "дискретная AMD.",
                "Intel Meteor/Arrow Lake: macOS has no official support, it "
                "works experimentally at best; the iGPU has no driver — an AMD "
                "dGPU is required."))
        gpu_explained = True

    if (dgpu is not None and (dgpu.vendor or "").lower() == "amd"
            and not amd_gpu_supported(getattr(dgpu, "device_id", ""),
                                      getattr(dgpu, "name", ""))):
        out.append((
            "AMD RDNA3/RDNA4 (RX 7000/9000) и старые GCN: драйвера в macOS нет — "
            "нужна Polaris/Vega/Navi 1x–2x.",
            "AMD RDNA3/RDNA4 (RX 7000/9000) and old GCN have no macOS driver — "
            "use Polaris/Vega/Navi 1x–2x."))
        gpu_explained = True

    if dgpu is not None and (dgpu.vendor or "").lower() == "nvidia":
        if major >= 12 and not any("Web Driver" in ru or "Web Driver" in en
                                   for ru, en in out):
            out.append((
                "NVIDIA без драйвера для этой macOS: отключите карту "
                "(-wegnoegpu) и используйте поддерживаемую AMD или iGPU.",
                "NVIDIA has no driver for this macOS: disable the card "
                "(-wegnoegpu) and use a supported AMD GPU or the iGPU."))
        gpu_explained = True

    if not gpu_explained:
        accel = False
        if dgpu is not None and (dgpu.vendor or "").lower() == "amd":
            accel = amd_gpu_supported(getattr(dgpu, "device_id", ""),
                                      getattr(dgpu, "name", ""))
        if igpu is not None and (igpu.vendor or "").lower() == "intel":
            accel = accel or (2 <= gen <= 10)
        if igpu is not None and (igpu.vendor or "").lower() == "amd":
            accel = accel or nootedred_supported(cpu.name)
        if not accel:
            out.append((
                "Нет GPU с драйвером macOS: система не получит ускорения — "
                "нужна AMD Polaris/Vega/Navi или Intel iGPU до Comet Lake.",
                "No GPU with a macOS driver: there will be no acceleration — "
                "use AMD Polaris/Vega/Navi or an Intel iGPU up to Comet Lake."))

    # --- Wi-Fi без штатного драйвера ---
    net = getattr(profile, "net", None)
    if net is not None:
        chip = (getattr(net, "wifi_chipset", "") or "").lower()
        if chip and wifi_unsupported(chip, getattr(net, "wifi_name", "") or ""):
            out.append((
                f"Wi-Fi ({chip}) не поддерживается macOS: замените модуль на "
                "Intel AX200/AX210 (itlwm) или BCM94360.",
                f"Wi-Fi ({chip}) is not supported by macOS: replace the module "
                "with Intel AX200/AX210 (itlwm) or BCM94360."))

    # --- SATA/USB-контроллеры без драйвера (PCI-ID из knowledge/pci_db) ---
    sata = [str(s) for s in (getattr(profile, "sata_unsupported", None) or [])]
    if sata:
        out.append((
            "SATA-контроллер без драйвера macOS (" + ", ".join(sata[:3]) +
            "): поставьте CtlnaAHCIPort, иначе диск может не определиться.",
            "SATA controller without a macOS driver (" + ", ".join(sata[:3]) +
            "): add CtlnaAHCIPort or the disk may not show up."))
    usb = [str(s) for s in (getattr(profile, "usb_unsupported", None) or [])]
    if usb:
        out.append((
            "USB-контроллер без драйвера macOS (" + ", ".join(usb[:3]) +
            "): нужен XHCI-unsupported или GenericUSBXHCI — USB может не работать.",
            "USB controller without a macOS driver (" + ", ".join(usb[:3]) +
            "): XHCI-unsupported or GenericUSBXHCI is required, or USB may not work."))
    return out

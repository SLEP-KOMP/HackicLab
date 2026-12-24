const APP_ID = "54934688";
const COMMUNITY_URL = "https://vk.ru/hackiclab";
const GITHUB_URL = "https://github.com/SLEP-KOMP/HackicLab";

const MACOS = [
  { id: "high-sierra", label: "macOS 10.13 High Sierra", short: "High Sierra", rank: 0 },
  { id: "mojave", label: "macOS 10.14 Mojave", short: "Mojave", rank: 1 },
  { id: "catalina", label: "macOS 10.15 Catalina", short: "Catalina", rank: 2 },
  { id: "big-sur", label: "macOS 11 Big Sur", short: "Big Sur", rank: 3 },
  { id: "monterey", label: "macOS 12 Monterey", short: "Monterey", rank: 4 },
  { id: "ventura", label: "macOS 13 Ventura", short: "Ventura", rank: 5 },
  { id: "sonoma", label: "macOS 14 Sonoma", short: "Sonoma", rank: 6 },
  { id: "sequoia", label: "macOS 15 Sequoia", short: "Sequoia", rank: 7 },
  { id: "tahoe", label: "macOS 26 Tahoe", short: "Tahoe", rank: 8 }
];

const MAC_BY_ID = Object.fromEntries(MACOS.map((item) => [item.id, item]));
const MAC_BY_NAME = Object.fromEntries(MACOS.map((item) => [item.short.toLowerCase(), item]));

const INTEL_MAX = {
  2: "High Sierra", 3: "Catalina", 4: "Monterey", 5: "Monterey",
  6: "Monterey", 7: "Ventura", 8: "Sequoia", 9: "Sequoia",
  10: "Tahoe", 11: "Sequoia", 12: "Tahoe", 13: "Tahoe",
  14: "Tahoe", 15: "Sequoia"
};

function intel(id, label, gen, platform, codename, note = "") {
  return {
    id, label, gen, platform, codename, note,
    vendor: "intel",
    family: platform === "laptop" ? "laptop" : "desktop",
    max: INTEL_MAX[gen] || "Sequoia"
  };
}

function amd(id, label, gen, platform, family, codename, note = "") {
  return {
    id, label, gen, platform, family, codename, note,
    vendor: "amd",
    max: "Tahoe"
  };
}

const CPU_GROUPS = [
  {
    label: "Intel · настольные",
    items: [
      intel("intel-2d", "Intel Core i3/i5/i7-2xxx — Sandy Bridge", 2, "desktop", "Sandy Bridge"),
      intel("intel-3d", "Intel Core i3/i5/i7-3xxx — Ivy Bridge", 3, "desktop", "Ivy Bridge"),
      intel("intel-4d", "Intel Core i3/i5/i7-4xxx — Haswell", 4, "desktop", "Haswell"),
      intel("intel-5d", "Intel Core i5/i7-5xxx — Broadwell", 5, "desktop", "Broadwell"),
      intel("intel-6d", "Intel Core i3/i5/i7-6xxx — Skylake", 6, "desktop", "Skylake"),
      intel("intel-7d", "Intel Core i3/i5/i7-7xxx — Kaby Lake", 7, "desktop", "Kaby Lake"),
      intel("intel-8d", "Intel Core i3/i5/i7/i9-8xxx — Coffee Lake", 8, "desktop", "Coffee Lake"),
      intel("intel-9d", "Intel Core i5/i7/i9-9xxx — Coffee Lake Refresh", 9, "desktop", "Coffee Lake Refresh"),
      intel("intel-10d", "Intel Core i3/i5/i7/i9-10xxx — Comet Lake", 10, "desktop", "Comet Lake"),
      intel("intel-11d", "Intel Core i5/i7/i9-11xxx — Rocket Lake", 11, "desktop", "Rocket Lake", "UHD 750 не поддерживается macOS — нужна дискретная AMD."),
      intel("intel-12d", "Intel Core i3/i5/i7/i9-12xxx — Alder Lake", 12, "desktop", "Alder Lake", "UHD 770 не поддерживается — нужна дискретная AMD."),
      intel("intel-13d", "Intel Core i5/i7/i9-13xxx — Raptor Lake", 13, "desktop", "Raptor Lake", "UHD 770 не поддерживается — нужна дискретная AMD."),
      intel("intel-14d", "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh", 14, "desktop", "Raptor Lake Refresh", "UHD 770 не поддерживается — нужна дискретная AMD."),
      intel("intel-15d", "Intel Core Ultra 200S — Arrow Lake", 15, "desktop", "Arrow Lake", "Официальной поддержки macOS нет; iGPU Xe2 без драйвера.")
    ]
  },
  {
    label: "Intel · ноутбуки",
    items: [
      intel("intel-2m", "Intel Core i5/i7-2xxx — Sandy Bridge", 2, "laptop", "Sandy Bridge"),
      intel("intel-3m", "Intel Core i5/i7-3xxx — Ivy Bridge", 3, "laptop", "Ivy Bridge"),
      intel("intel-4m", "Intel Core i5/i7-4xxx — Haswell", 4, "laptop", "Haswell"),
      intel("intel-5m", "Intel Core i5/i7-5xxx — Broadwell", 5, "laptop", "Broadwell"),
      intel("intel-6m", "Intel Core i3/i5/i7-6xxx — Skylake", 6, "laptop", "Skylake"),
      intel("intel-7m", "Intel Core i3/i5/i7-7xxx — Kaby Lake", 7, "laptop", "Kaby Lake"),
      intel("intel-8kr", "Intel Core i5/i7-8xxx U — Kaby Lake-R", 8, "laptop", "Kaby Lake-R"),
      intel("intel-8wl", "Intel Core i5/i7-8xxx U — Whiskey Lake", 8, "laptop", "Whiskey Lake"),
      intel("intel-8cl", "Intel Core i7/i9-8xxx H — Coffee Lake-H", 8, "laptop", "Coffee Lake-H"),
      intel("intel-9m", "Intel Core i5/i7/i9-9xxx H — Coffee Lake Refresh", 9, "laptop", "Coffee Lake Refresh"),
      intel("intel-10cm", "Intel Core i3/i5/i7-10xxx H — Comet Lake-H", 10, "laptop", "Comet Lake-H"),
      intel("intel-10il", "Intel Core i3/i5/i7-10xxx U/Y — Ice Lake", 10, "laptop", "Ice Lake"),
      intel("intel-11tl", "Intel Core i5/i7-11xxx — Tiger Lake", 11, "laptop", "Tiger Lake", "iGPU Xe не поддерживается — нужна дискретная AMD или OCLP."),
      intel("intel-12m", "Intel Core i5/i7-12xxx — Alder Lake", 12, "laptop", "Alder Lake", "iGPU Xe не поддерживается — нужна дискретная AMD или OCLP."),
      intel("intel-13m", "Intel Core i5/i7/i9-13xxx — Raptor Lake", 13, "laptop", "Raptor Lake", "iGPU Xe не поддерживается — нужна дискретная AMD или OCLP."),
      intel("intel-14m", "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh", 14, "laptop", "Raptor Lake Refresh", "iGPU Xe не поддерживается — нужна дискретная AMD или OCLP."),
      intel("intel-15m", "Intel Core Ultra 200H — Arrow Lake", 15, "laptop", "Arrow Lake", "Официальной поддержки macOS нет; iGPU Xe2 без драйвера.")
    ]
  },
  {
    label: "AMD · настольные",
    items: [
      amd("amd-zen1d", "AMD Ryzen 3/5/7 1xxx — Zen", 8, "desktop", "desktop", "Zen"),
      amd("amd-zenpd", "AMD Ryzen 3/5/7 2xxx — Zen+", 9, "desktop", "desktop", "Zen+"),
      amd("amd-zen2d", "AMD Ryzen 5/7/9 3xxx — Zen 2", 10, "desktop", "desktop", "Zen 2"),
      amd("amd-zen3d", "AMD Ryzen 5/7/9 5xxx — Zen 3", 11, "desktop", "desktop", "Zen 3"),
      amd("amd-zen4d", "AMD Ryzen 5/7/9 7xxx — Zen 4", 12, "desktop", "desktop", "Zen 4"),
      amd("amd-zen5d", "AMD Ryzen 5/7/9 9xxx — Zen 5", 13, "desktop", "desktop", "Zen 5", "AMD Vanilla заявлен до Zen 4: для Zen 5 загрузка не гарантирована.")
    ]
  },
  {
    label: "AMD · HEDT",
    items: [
      amd("amd-tr1", "AMD Threadripper 1xxx — Zen (HEDT)", 8, "desktop", "hedt", "Zen"),
      amd("amd-tr2", "AMD Threadripper 2xxx — Zen+ (HEDT)", 8, "desktop", "hedt", "Zen+"),
      amd("amd-tr3", "AMD Threadripper 3xxx — Zen 2 (HEDT)", 10, "desktop", "hedt", "Zen 2"),
      amd("amd-trpro", "AMD Threadripper PRO 3000/5000 — Zen 2/Zen 3 (WRX80)", 11, "desktop", "hedt", "Zen 3"),
      amd("amd-tr5", "AMD Threadripper 5xxx — Zen 3 (HEDT)", 11, "desktop", "hedt", "Zen 3")
    ]
  },
  {
    label: "AMD · APU / ноутбуки",
    items: [
      amd("amd-zen1m", "AMD Ryzen 3/5/7 2xxx U — Zen APU", 8, "laptop", "apu", "Zen"),
      amd("amd-zenpm", "AMD Ryzen 3/5/7 3xxx U — Zen+ APU", 9, "laptop", "apu", "Zen+"),
      amd("amd-zen2m", "AMD Ryzen 4xxx/5xxx U — Zen 2 APU", 10, "laptop", "apu", "Zen 2"),
      amd("amd-zen3m", "AMD Ryzen 5xxx / PRO 5xxx — Zen 3 APU", 11, "laptop", "apu", "Zen 3"),
      amd("amd-zen3pm", "AMD Ryzen 6xxx — Zen 3+ APU", 11, "laptop", "apu", "Zen 3+"),
      amd("amd-zen4m", "AMD Ryzen 7xxx / AI 3xx — Zen 4 APU", 12, "laptop", "apu", "Zen 4"),
      amd("amd-zen5m", "AMD Ryzen AI 3xx / 9xxx — Zen 5 APU", 13, "laptop", "apu", "Zen 5")
    ]
  }
];

const CPU_BY_ID = Object.fromEntries(CPU_GROUPS.flatMap((group) => group.items).map((item) => [item.id, item]));
const CPU_LIST = Object.values(CPU_BY_ID);

const GPU_GROUPS = [
  {
    label: "Встроенная графика",
    items: [
      { id: "igpu-intel", label: "Intel HD / UHD / Iris — iGPU (2–10 поколения)", kind: "igpu-intel", vendor: "intel", status: "igpu", max: "Tahoe", note: "Intel 2–10-го поколения нативно; для 11+ выберите WhateverXe." },
      { id: "igpu-intel-xe", label: "Intel Iris Xe / UHD 11–15 поколений — WhateverXe (экспериментально)", kind: "igpu-intel-xe", vendor: "intel", status: "kext", max: "Tahoe", kext: "WhateverXe", note: "Экспериментальный WhateverXe: нужен Intel 11+; возможны ограничения и OCLP." },
      { id: "apu-vega", label: "AMD Radeon Vega APU (Ryzen 2000–5000)", kind: "apu", vendor: "amd", status: "kext", max: "Tahoe", kext: "NootedRed", note: "NootedRed поддерживает Vega APU (Ryzen 2000–5000); Big Sur–Tahoe." },
      { id: "apu-rdna2", label: "AMD Radeon 660M/680M — RDNA2 APU (Ryzen 6000/7035)", kind: "apu", vendor: "amd", status: "kext", max: "Sequoia", kext: "Radeonized", note: "Экспериментальный Radeonized; исследовательский профиль для Ryzen 6000/7035." },
      { id: "apu-rdna3", label: "AMD Radeon 760M/780M — RDNA3 APU (Ryzen 7040/8040, 8600G/8700G)", kind: "apu", vendor: "amd", status: "kext", max: "Tahoe", kext: "NullArc", note: "Экспериментальный NullArc/PhxBringup; исследовательский профиль, Tahoe." }
    ]
  },
  {
    label: "AMD · дискретные",
    items: [
      { id: "polaris", label: "AMD RX 470 / 480 / 570 / 580 — Polaris", kind: "amd", vendor: "amd", status: "native", max: "Tahoe", note: "Polaris работает нативно; проверьте framebuffer и питание." },
      { id: "rx580-2048", label: "AMD RX 580 2048SP — 6FDF", kind: "amd", vendor: "amd", status: "patch", max: "Tahoe", note: "Нужна подмена device-id 6FDF → 67DF и правка VBIOS." },
      { id: "vega", label: "AMD Vega 56 / 64 / Radeon VII", kind: "amd", vendor: "amd", status: "native", max: "Tahoe", note: "Vega 20 — iMacPro1,1; следите за питанием и framebuffer." },
      { id: "navi1", label: "AMD RX 5500 / 5600 / 5700 — Navi 1x", kind: "amd", vendor: "amd", status: "native", max: "Tahoe", note: "Нужен agdpmod=pikera; macOS 10.15.4+." },
      { id: "navi2", label: "AMD RX 6600 / 6650 / 6700 / 6750 — Navi 2x", kind: "amd", vendor: "amd", status: "kext", max: "Tahoe", kext: "NootRX", note: "NootRX вместо WhateverGreen; agdpmod=pikera." },
      { id: "navi21", label: "AMD RX 6800 / 6800 XT / 6900 XT — Navi 21", kind: "amd", vendor: "amd", status: "native", max: "Tahoe", note: "Нативно с macOS 12.1; agdpmod=pikera." },
      { id: "navi24", label: "AMD RX 6400 / 6500 XT — Navi 24", kind: "amd", vendor: "amd", status: "unsupported", max: "none", note: "Драйвера в macOS нет." },
      { id: "rdna3", label: "AMD RX 7600 / 7800 / 7900 — RDNA3", kind: "amd", vendor: "amd", status: "unsupported", max: "none", note: "Драйвера в macOS нет." }
    ]
  },
  {
    label: "NVIDIA",
    items: [
      { id: "nvidia-kepler", label: "NVIDIA Kepler — GTX 6xx / 7xx", kind: "nvidia", vendor: "nvidia", status: "legacy", max: "High Sierra", note: "Только High Sierra и старые Web Drivers; для новых macOS не подходит." },
      { id: "nvidia-modern", label: "NVIDIA Maxwell / Pascal / Turing / RTX", kind: "nvidia", vendor: "nvidia", status: "unsupported", max: "none", note: "Для macOS нет драйверов; карту нужно отключить или заменить на AMD." }
    ]
  },
  {
    label: "Без отдельной видеокарты",
    items: [
      { id: "none", label: "Нет дискретной — использовать iGPU", kind: "none", vendor: "", status: "none", max: "Tahoe", note: "Подходит только если iGPU процессора поддерживается macOS." }
    ]
  }
];

const GPU_BY_ID = Object.fromEntries(GPU_GROUPS.flatMap((group) => group.items).map((item) => [item.id, item]));

const WIFI = [
  { id: "none", label: "Нет / не важно", status: "none", kexts: [] },
  { id: "intel", label: "Intel AX210 / AX211 / AX200 / AX201 / 9560 / 9260 / 8265 / 7260", status: "kext", kexts: ["itlwm", "IntelBluetoothFirmware"], note: "itlwm + HeliPort; AirportItlwm доступен только до Sonoma 14.4." },
  { id: "broadcom-native", label: "Broadcom BCM94360 / BCM943602 — нативная", status: "native", kexts: [], note: "До Ventura нативно; на Sonoma/Sequoia нужен набор OCLP, на Tahoe — отдельный root-патч." },
  { id: "broadcom-kext", label: "Broadcom BCM94352 / BCM94350 — через kext", status: "kext", kexts: ["AirportBrcmFixup", "BrcmPatchRAM3"], note: "Нужен AirportBrcmFixup; Bluetooth — BrcmPatchRAM3." },
  { id: "atheros", label: "Atheros AR9280 / 9285 / 9287 / 9462 / 9485 / 9565", status: "legacy", kexts: ["ATH9KFixup"], note: "Поддержка ограничена High Sierra–Mojave." },
  { id: "mediatek", label: "MediaTek MT7921 / MT7922 / MT7925", status: "unsupported", kexts: [], note: "Драйвера нет; нужна замена модуля или USB-адаптер." },
  { id: "realtek", label: "Realtek RTL8821 / 8822 / 8852", status: "unsupported", kexts: [], note: "PCIe-карты не заводятся; только USB-пакет chris1111." },
  { id: "qualcomm", label: "Qualcomm Atheros QCA6174 / QCA9377", status: "unsupported", kexts: [], note: "Штатного драйвера нет; только экспериментальный Ath10kMac." }
];

const ETHERNET = [
  { id: "none", label: "Нет / не знаю", kexts: [] },
  { id: "rtl8111", label: "Realtek RTL8111 / RTL8168", kexts: ["RealtekRTL8111"] },
  { id: "rtl8125", label: "Realtek RTL8125 2.5G", kexts: ["RTL812xLucy"] },
  { id: "rtl8100", label: "Realtek RTL8100 Fast Ethernet", kexts: ["RealtekRTL8100"] },
  { id: "i219", label: "Intel I219-V / I219-LM", kexts: ["IntelMausi"] },
  { id: "intel-legacy", label: "Intel 82579 / 82578 / 82577", kexts: ["IntelMausi"] },
  { id: "i210", label: "Intel I210-AT", kexts: ["AppleIGB"] },
  { id: "i211", label: "Intel I211-AT", kexts: ["AppleIGB"] },
  { id: "i350", label: "Intel I350", kexts: ["AppleIGB"] },
  { id: "i225", label: "Intel I225-V 2.5G", kexts: ["AppleIGC"] },
  { id: "i226", label: "Intel I226-V 2.5G", kexts: ["AppleIGC"] },
  { id: "intel-10g", label: "Intel 10GbE (X520 / X540 / X550 / 82599)", kexts: ["IntelLucy"] },
  { id: "killer", label: "Killer / Atheros E2200 / E2400 / E2500 (AR816x/817x)", kexts: ["AtherosE2200Ethernet"] }
];

const AUDIO = [
  { id: "", label: "Не знаю / не проверял" },
  { id: "alc887", label: "Realtek ALC887" },
  { id: "alc892", label: "Realtek ALC892" },
  { id: "alc897", label: "Realtek ALC897" },
  { id: "alc1150", label: "Realtek ALC1150" },
  { id: "alc1200", label: "Realtek ALC1200" },
  { id: "alc1220", label: "Realtek ALC1220" },
  { id: "alc256", label: "Realtek ALC256" },
  { id: "alc257", label: "Realtek ALC257" },
  { id: "alc269", label: "Realtek ALC269" },
  { id: "alc285", label: "Realtek ALC285" },
  { id: "alc295", label: "Realtek ALC295" },
  { id: "alc298", label: "Realtek ALC298" }
];

const TOUCHPAD = [
  { id: "ps2", label: "PS/2" },
  { id: "i2c", label: "I2C (VoodooI2C)" },
  { id: "none", label: "Нет / не используется" }
];

const SMB_SUPPORT = {
  "iMac13,1": [0, 2], "iMac14,2": [0, 2], "iMac15,1": [0, 4],
  "iMac17,1": [0, 4], "iMac18,3": [0, 5], "iMac19,1": [1, 7],
  "iMac20,1": [2, 8], "iMacPro1,1": [0, 7], "MacPro7,1": [2, 8],
  "MacBookPro14,1": [0, 5], "MacBookPro15,2": [1, 7],
  "MacBookPro16,1": [2, 8], "MacBookPro16,2": [2, 8]
};

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
}

function macRank(name) {
  const item = MAC_BY_NAME[String(name || "").toLowerCase()];
  return item ? item.rank : -1;
}

function macShort(id) {
  return MAC_BY_ID[id]?.short || "Sonoma";
}

function smbiosFor(cpu, platform, target) {
  const rank = macRank(target);
  if (platform === "laptop") {
    if (cpu.vendor === "amd") return rank > 7 ? "MacBookPro16,1" : "MacBookPro15,2";
    if (cpu.gen <= 7) return rank > 5 ? "MacBookPro15,2" : "MacBookPro14,1";
    if (cpu.gen <= 9) return rank > 7 ? "MacBookPro16,1" : "MacBookPro15,2";
    if (cpu.gen === 10) return "MacBookPro16,2";
    return "MacBookPro16,1";
  }
  if (cpu.vendor === "amd") return rank > 7 ? "MacPro7,1" : "iMacPro1,1";
  if (cpu.gen <= 3) return rank > 2 ? "iMac19,1" : "iMac14,2";
  if (cpu.gen <= 5) return rank > 4 ? "iMac19,1" : "iMac17,1";
  if (cpu.gen === 6) return "iMac17,1";
  if (cpu.gen === 7) return "iMac18,3";
  if (cpu.gen <= 9) return "iMac19,1";
  if (cpu.gen === 10) return "iMac20,1";
  return "MacPro7,1";
}

function smbiosValid(model, target) {
  const range = SMB_SUPPORT[model];
  const rank = macRank(target);
  return !range || (rank >= range[0] && rank <= range[1]);
}

function addKexts(target, list) {
  for (const item of list) if (item) target.add(item);
}

function analyze(state) {
  const cpu = CPU_BY_ID[state.cpuId] || CPU_LIST[0];
  const gpu = GPU_BY_ID[state.gpuId] || GPU_BY_ID.none;
  const target = MAC_BY_ID[state.macId] || MAC_BY_ID.sonoma;
  const wifi = WIFI.find((item) => item.id === state.wifi) || WIFI[0];
  const eth = ETHERNET.find((item) => item.id === state.ethernet) || ETHERNET[0];
  const touchpad = TOUCHPAD.find((item) => item.id === state.touchpad) || TOUCHPAD[0];
  const errors = [];
  const warnings = [];
  const info = [];
  const checks = [];
  const kexts = new Set(["Lilu"]);
  const ssdts = new Set();

  const cpuMax = cpu.max;
  const gpuMax = gpu.max || "Tahoe";
  const targetOverCpu = target.rank > macRank(cpuMax);
  const targetOverGpu = gpuMax !== "none" && target.rank > macRank(gpuMax);
  const noAccel = [];

  if (cpu.vendor === "intel" && cpu.gen <= 2) {
    kexts.add("FakeSMC");
  } else {
    kexts.add("VirtualSMC");
  }

  if (cpu.vendor === "amd") {
    addKexts(kexts, ["AppleMCEReporterDisabler", "SMCAMDProcessor", "CryptexFixup", "RestrictEvents"]);
    info.push("AMD: нужны патчи AMD Vanilla и AppleMCEReporterDisabler.");
    if (cpu.codename === "Zen 5") {
      warnings.push("Ryzen 9000 / Zen 5: AMD Vanilla заявлен до Zen 4 — загрузка не гарантирована.");
    }
  } else {
    addKexts(kexts, ["RestrictEvents", "CPUFriend"]);
    if (cpu.gen >= 12 && cpu.codename !== "Arrow Lake") kexts.add("CpuTopologyRebuild");
    if (cpu.codename === "Arrow Lake") {
      warnings.push("Arrow Lake: официальной поддержки macOS нет; iGPU Xe2 без драйвера.");
    }
  }

  if (gpu.id === "igpu-intel") {
    if (cpu.vendor !== "intel" || cpu.gen < 2 || cpu.gen > 10) {
      errors.push("Выбрана встроенная графика Intel 2–10-го поколения, но у этого процессора её нет или macOS её не поддерживает.");
    } else {
      kexts.add("WhateverGreen");
      info.push("Для Intel iGPU проверьте ig-platform-id, framebuffer и видеовыходы.");
    }
  } else if (gpu.id === "igpu-intel-xe") {
    if (cpu.vendor !== "intel" || cpu.gen < 11 || cpu.gen > 15) {
      errors.push("WhateverXe рассчитан на Intel 11–15 поколений; у этого процессора нет подходящей встроенной графики.");
    } else {
      kexts.add("WhateverXe");
      warnings.push("Intel iGPU 11+ через WhateverXe — экспериментальный режим; возможны ограничения и OCLP.");
      info.push("WhateverXe заменяет WhateverGreen; проверьте iGPU-память, framebuffer и видеовыходы.");
    }
  } else if (gpu.id === "apu-vega") {
    if (cpu.vendor !== "amd" || cpu.family !== "apu") {
      errors.push("Radeon Vega APU выбрана для процессора без подходящего APU.");
    } else {
      addKexts(kexts, ["NootedRed", "RadeonSensor"]);
      info.push("NootedRed заменяет WhateverGreen; проверьте iGPU-память и сон.");
    }
  } else if (gpu.id === "apu-rdna2" || gpu.id === "apu-rdna3") {
    if (cpu.vendor !== "amd") {
      errors.push("Radeon RDNA APU выбрана для процессора не AMD.");
    } else {
      addKexts(kexts, [gpu.kext, "RadeonSensor"]);
      warnings.push(`${gpu.label}: поддержка экспериментальная (${gpu.kext}); возможны ограничения.`);
      info.push("APU RDNA2/RDNA3: исследовательский профиль; проверьте iGPU-память, сон и видеовыходы.");
    }
  } else if (gpu.id === "none") {
    if (cpu.vendor === "intel" && cpu.gen >= 2 && cpu.gen <= 10) {
      kexts.add("WhateverGreen");
      info.push("Отдельной видеокарты нет — сборка опирается на iGPU Intel.");
    } else if (cpu.vendor === "intel") {
      errors.push("У Intel 11+ iGPU нет штатного драйвера; выберите WhateverXe или дискретную AMD.");
    } else {
      errors.push("У AMD нет поддерживаемой iGPU для macOS — нужна дискретная AMD.");
    }
  } else if (gpu.status === "unsupported") {
    errors.push(`${gpu.label}: драйвера в macOS нет — нужна поддерживаемая AMD или iGPU с драйвером.`);
  } else if (gpu.status === "legacy") {
    kexts.add("WhateverGreen");
    if (target.rank > 0) errors.push("NVIDIA Kepler работает только до High Sierra; для новых macOS нужна AMD.");
    else info.push("Для NVIDIA Kepler нужны старые Web Drivers и отключение SIP-проверок.");
  } else {
    if (gpu.kext) kexts.add(gpu.kext);
    if (gpu.id === "rx580-2048") {
      warnings.push("RX 580 2048SP: подмена device-id 6FDF → 67DF и правка VBIOS.");
    }
    if (["navi1", "navi2", "navi21"].includes(gpu.id)) info.push("Для Navi нужен agdpmod=pikera.");
    if (gpu.kext !== "NootRX") kexts.add("WhateverGreen");
  }

  if (targetOverCpu) {
    errors.push(`Для ${target.short} потолок этого CPU — ${cpuMax}. Нужны патчи/OCLP, это не гарантированная конфигурация.`);
  }
  if (targetOverGpu && !errors.length) {
    errors.push(`Для ${target.short} выбранная видеокарта не подходит: её потолок — ${gpuMax}.`);
  }
  if (gpuMax === "none" && !errors.length) {
    errors.push("У выбранной видеокарты нет драйвера macOS.");
  }

  if (wifi.status === "unsupported") {
    errors.push(`${wifi.label}: нет драйвера macOS. Замените модуль на Intel AX200/AX210 или BCM94360.`);
  } else if (wifi.status === "legacy" && target.rank > 1) {
    warnings.push("Atheros поддерживается только до Mojave; для новых macOS нужна замена.");
  } else if (wifi.status === "kext" || wifi.status === "native") {
    addKexts(kexts, wifi.kexts);
    if (wifi.id === "intel" && target.rank > 6) info.push("Intel Wi-Fi: AirportItlwm нет для Sequoia/Tahoe — используется itlwm + HeliPort.");
    if (wifi.id === "broadcom-native" && target.rank >= 6) {
      warnings.push(target.rank >= 8
        ? "Broadcom BCM94360 на Tahoe: набор OCLP не работает, нужен отдельный root-патч Wi-Fi."
        : "Broadcom BCM94360 на Sonoma/Sequoia: нужен набор OCLP (AMFIPass, IOSkywalkFamily, IO80211FamilyLegacy).");
      if (target.rank <= 7) addKexts(kexts, ["AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"]);
    }
    if (wifi.id === "broadcom-kext") kexts.add("AirportBrcmFixup");
  }
  addKexts(kexts, eth.kexts);
  if (eth.id !== "none") info.push("Ethernet: проверьте точный chipset и kext после установки.");

  if (state.audio) {
    kexts.add("AppleALC");
    info.push(`Audio: начните с layout-id для ${state.audio}; подбирайте alcid при отсутствии звука.`);
  } else {
    warnings.push("Аудиокодек не выбран: layout-id/alcid нужно подобрать вручную.");
  }

  if (state.nvme && target.rank >= 4) {
    kexts.add("NVMeFix");
    info.push("NVMe: добавлен NVMeFix; проверьте APST и совместимость контроллера.");
  }
  if (state.thunderbolt) {
    info.push("Thunderbolt: проверьте BIOS, IOMMU и TB-контроллер; горячее подключение не гарантировано.");
  }

  if (state.platform === "laptop") {
    addKexts(kexts, ["VoodooPS2Controller", "SMCBatteryManager", "BrightnessKeys"]);
    if (touchpad.id === "i2c") addKexts(kexts, ["VoodooI2C", "VoodooI2CHID"]);
    if (touchpad.id === "none") info.push("Тачпад отключён — macOS не будет его использовать.");
    info.push("Ноутбук: обязательны патчи EC, USB, батареи и яркости.");
  } else {
    ssdts.add("SSDT-PLUG");
    ssdts.add("SSDT-EC");
    ssdts.add("SSDT-USBX");
    ssdts.add("SSDT-AWAC");
    ssdts.add("SSDT-PMC");
  }
  if (state.platform === "laptop") {
    ["SSDT-PLUG", "SSDT-EC-USBX", "SSDT-PNLF", "SSDT-GPRW", "SSDT-HPET", "SSDT-XOSI", "SSDT-GPI0"].forEach((name) => ssdts.add(name));
  }
  ssdts.add("SSDT-USB-Reset");

  if (target.rank >= 6) {
    info.push("OTA и обновления: RestrictEvents, revpatch=sbvmm и SecureBootModel Disabled (или iBridged).");
  }
  if (target.rank >= 8) {
    warnings.push("Tahoe: AppleHDA удалён — AppleALC/alcid не дают аналоговый звук. Нужен VoodooHDA или root-патч.");
    if (gpu.vendor === "amd") warnings.push("Tahoe + AMD: WhateverGreen может конфликтовать; при панике — agdpmod=pikera через Kernel → Patch.");
  }
  if (cpu.gen <= 4 && target.rank >= 4) {
    warnings.push("Haswell и старше на Monterey+ требуют CryptexFixup/OCLP: без патчей не загрузятся.");
  }

  const smbios = smbiosFor(cpu, state.platform, target.short);
  if (!smbiosValid(smbios, target.short)) {
    warnings.push(`SMBIOS ${smbios} не поддерживает ${target.short}; модель будет заменена на ближайшую.`);
  }

  if (!errors.length) checks.push({ level: "good", title: "Железо", text: "Критических блокеров не найдено." });
  else checks.push({ level: "bad", title: "Железо", text: `${errors.length} блокирующих замечаний.` });
  checks.push({ level: targetOverCpu ? "bad" : "good", title: "macOS", text: targetOverCpu ? `Потолок CPU — ${cpuMax}.` : `В пределах потолка ${cpuMax}.` });
  const gpuExperimental = ["WhateverXe", "Radeonized", "NullArc"].includes(gpu.kext);
  checks.push({ level: gpu.status === "unsupported" ? "bad" : gpuExperimental || gpu.status === "patch" || gpu.status === "legacy" ? "warn" : "good", title: "Графика", text: gpu.status === "unsupported" ? "Нет драйвера macOS." : `${gpu.label}.` });
  checks.push({ level: wifi.status === "unsupported" ? "bad" : wifi.status === "legacy" ? "warn" : "good", title: "Сеть", text: wifi.status === "unsupported" ? "Wi-Fi без драйвера." : wifi.status === "legacy" ? "Только старые macOS." : "Есть рабочий путь." });
  checks.push({ level: "info", title: "EFI", text: "config.plist, kext и ACPI проверяются в HackicLab." });

  let score = 100;
  score -= errors.length * 28;
  score -= warnings.length * 7;
  if (gpuMax === "none") score = Math.min(score, 15);
  if (targetOverCpu || targetOverGpu) score = Math.min(score, 45);
  score = Math.max(0, Math.min(100, score));

  let level = "good";
  let badge = "Хорошие шансы";
  let title = "Конфигурация выглядит рабочей";
  if (errors.length || score < 55) {
    level = "bad";
    badge = "Высокий риск";
    title = "Нужно менять конфигурацию";
  } else if (warnings.length || score < 82) {
    level = "warn";
    badge = "С оговорками";
    title = "Сборка возможна, но потребует настройки";
  }

  return {
    cpu, gpu, target, wifi, eth, touchpad,
    platform: state.platform,
    smbios,
    cpuMax,
    gpuMax,
    score,
    level,
    badge,
    title,
    errors,
    warnings,
    info,
    checks,
    kexts: Array.from(kexts),
    ssdts: Array.from(ssdts),
    summary: `${cpu.label} · ${gpu.label} · ${target.label}`
  };
}

function init() {
  const form = document.getElementById("checker");
  const cpuSelect = document.getElementById("cpu");
  const gpuSelect = document.getElementById("gpu");
  const macSelect = document.getElementById("macos");
  const result = document.getElementById("result");
  const shareButton = document.getElementById("share");
  const resetButton = document.getElementById("reset");
  const bridge = window.vkBridge;
  let lastResult = null;

  function platform() {
    return form.querySelector('input[name="platform"]:checked').value;
  }

  function renderCpus() {
    const current = cpuSelect.value;
    const laptop = platform() === "laptop";
    const groups = CPU_GROUPS.map((group) => ({
      ...group,
      items: group.items.filter((item) => (laptop ? item.platform === "laptop" : item.platform === "desktop"))
    })).filter((group) => group.items.length);
    cpuSelect.innerHTML = groups.map((group) =>
      `<optgroup label="${esc(group.label)}">${group.items.map((item) =>
        `<option value="${esc(item.id)}">${esc(item.label)}</option>`).join("")}</optgroup>`
    ).join("");
    const values = [...cpuSelect.options].map((option) => option.value);
    cpuSelect.value = values.includes(current) ? current : values[0];
  }

  function renderGpus() {
    gpuSelect.innerHTML = GPU_GROUPS.map((group) =>
      `<optgroup label="${esc(group.label)}">${group.items.map((item) =>
        `<option value="${esc(item.id)}">${esc(item.label)}</option>`).join("")}</optgroup>`
    ).join("");
  }

  function renderMacos() {
    macSelect.innerHTML = MACOS.map((item) => `<option value="${esc(item.id)}">${esc(item.label)}</option>`).join("");
    macSelect.value = "sonoma";
  }

  function renderOptions(id, items, selected) {
    const select = document.getElementById(id);
    select.innerHTML = items.map((item) =>
      `<option value="${esc(item.id)}">${esc(item.label)}</option>`
    ).join("");
    if (selected && items.some((item) => item.id === selected)) select.value = selected;
  }

  function renderResult(data) {
    document.getElementById("statusBadge").className = `badge ${data.level}`;
    document.getElementById("statusBadge").textContent = data.badge;
    document.getElementById("scoreText").textContent = `${data.score}/100 · предварительная оценка`;
    document.getElementById("resultTitle").textContent = data.title;
    document.getElementById("resultSummary").textContent = data.summary;

    document.getElementById("smbios").textContent = data.smbios;
    document.getElementById("cpuMax").textContent = data.cpuMax;
    document.getElementById("kextCount").textContent = String(data.kexts.length);
    document.getElementById("ssdtCount").textContent = String(data.ssdts.length);

    document.getElementById("kexts").innerHTML = data.kexts.map((item) => `<span class="chip">${esc(item)}</span>`).join("");
    document.getElementById("ssdts").innerHTML = data.ssdts.map((item) => `<span class="chip chip-acpi">${esc(item)}</span>`).join("");

    const blockers = data.errors.length
      ? data.errors.map((item) => `<li class="sev-bad">${esc(item)}</li>`).join("")
      : `<li class="sev-good">Блокирующих ограничений не найдено.</li>`;
    const warnings = data.warnings.length
      ? data.warnings.map((item) => `<li class="sev-warn">${esc(item)}</li>`).join("")
      : `<li class="sev-good">Дополнительных предупреждений нет.</li>`;
    document.getElementById("blockers").innerHTML = blockers;
    document.getElementById("warnings").innerHTML = warnings;
    document.getElementById("checks").innerHTML = data.checks.map((item) =>
      `<li class="check ${item.level}"><b>${esc(item.title)}</b><span>${esc(item.text)}</span></li>`
    ).join("");
    document.getElementById("infoNotes").innerHTML = data.info.length
      ? data.info.map((item) => `<li>${esc(item)}</li>`).join("")
      : `<li>Дополнительных замечаний нет.</li>`;

    const summary = `HackicLab: ${data.cpu.label}, ${data.gpu.label}, ${data.target.short}. SMBIOS ${data.smbios}, оценка ${data.score}/100.`;
    document.getElementById("shareText").dataset.text = summary;
    result.classList.remove("hidden");
    result.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  form.addEventListener("change", (event) => {
    if (event.target.name === "platform") {
      renderCpus();
      const laptop = platform() === "laptop";
      document.getElementById("touchpadField").classList.toggle("hidden", !laptop);
    }
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    lastResult = analyze({
      platform: platform(),
      cpuId: cpuSelect.value,
      gpuId: gpuSelect.value,
      macId: macSelect.value,
      wifi: document.getElementById("wifi").value,
      ethernet: document.getElementById("ethernet").value,
      audio: document.getElementById("audio").value,
      nvme: document.getElementById("nvme").checked,
      thunderbolt: document.getElementById("thunderbolt").checked,
      touchpad: document.getElementById("touchpad").value
    });
    renderResult(lastResult);
  });

  resetButton.addEventListener("click", () => {
    form.reset();
    renderCpus();
    renderGpus();
    renderMacos();
    document.getElementById("touchpadField").classList.toggle("hidden", true);
    result.classList.add("hidden");
  });

  shareButton.addEventListener("click", async () => {
    const link = `https://vk.com/app${APP_ID}`;
    const text = document.getElementById("shareText").dataset.text || "Проверка совместимости Hackintosh";
    try {
      if (bridge) await bridge.send("VKWebAppShare", { link });
      else if (navigator.share) await navigator.share({ title: "HackicLab", text, url: link });
      else {
        await navigator.clipboard.writeText(`${text}\n${link}`);
        shareButton.textContent = "Ссылка скопирована";
        setTimeout(() => { shareButton.textContent = "Поделиться результатом"; }, 1800);
      }
    } catch (error) {
      shareButton.textContent = "Ссылка: vk.com/app54934688";
    }
  });

  if (bridge) {
    bridge.send("VKWebAppInit").catch(() => {});
    bridge.subscribe((event) => {
      if (event.detail.type !== "VKWebAppUpdateConfig") return;
      const scheme = event.detail.data.scheme;
      document.documentElement.style.colorScheme = scheme === "light" ? "light" : "dark";
    });
  }

  renderCpus();
  renderGpus();
  renderMacos();
  renderOptions("wifi", WIFI, "none");
  renderOptions("ethernet", ETHERNET, "none");
  renderOptions("audio", AUDIO, "");
  renderOptions("touchpad", TOUCHPAD, "ps2");
  document.getElementById("touchpadField").classList.add("hidden");
}

if (typeof document !== "undefined") init();

if (typeof module !== "undefined" && module.exports) {
  module.exports = { analyze, CPU_GROUPS, GPU_GROUPS, MACOS, smbiosFor };
}

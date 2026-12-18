const APP_ID = "54934688";
const COMMUNITY_URL = "https://vk.ru/hackiclab";
const GITHUB_URL = "https://github.com/SLEP-KOMP/HackicLab";
const RELEASES_URL = `${GITHUB_URL}/releases`;
const LATEST_RELEASE_URL = `${RELEASES_URL}/latest`;

const DATA = HACKICLAB_DATA;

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

const CPU_GROUPS = DATA.cpuGroups;
const CPU_BY_ID = Object.fromEntries(CPU_GROUPS.flatMap((group) => group.items)
  .map((item) => [item.id, { ...item, family: item.family || "desktop" }]));
const CPU_LIST = Object.values(CPU_BY_ID);

const GPU_GROUPS = DATA.gpuGroups;
const GPU_BY_ID = Object.fromEntries(GPU_GROUPS.flatMap((group) => group.items)
  .map((item) => [item.id, item]));

const WIFI = DATA.wifiModels;
const ETHERNET = DATA.ethernet;
const AUDIO = DATA.audio;
const TOUCHPAD = DATA.touchpad;
const CHIPSETS = DATA.chipsets;
const CHIPSET_BY_ID = Object.fromEntries(CHIPSETS.map((item) => [item.id, item]));
const SMB_SUPPORT = DATA.smbiosSupport || {};

const TB = DATA.thunderbolt;
const TB_GROUPS = [
  {
    label: "Thunderbolt",
    items: [
      { id: "none", label: "Нет / не используется" },
      { id: "unknown", label: "Thunderbolt есть — модель не знаю" }
    ]
  },
  {
    label: "Контроллеры Thunderbolt",
    items: TB.controllers.map((item) => ({ id: item.id, label: item.label }))
  },
  {
    label: "Карты расширения Thunderbolt",
    items: TB.cards.map((item) => ({ id: item.id, label: item.label }))
  },
  {
    label: "Материнские платы со встроенным Thunderbolt",
    items: TB.boards.map((item) => ({ id: item.id, label: item.label }))
  }
];
const TB_BY_ID = {
  none: { kind: "none" },
  unknown: { kind: "unknown" },
  ...Object.fromEntries(TB.controllers.map((item) => [item.id, { ...item, kind: "controller" }])),
  ...Object.fromEntries(TB.cards.map((item) => [item.id, { ...item, kind: "card" }])),
  ...Object.fromEntries(TB.boards.map((item) => [item.id, { ...item, kind: "board" }]))
};

const CHIPSET_GROUPS = [];
for (const chip of CHIPSETS) {
  let group = CHIPSET_GROUPS.find((entry) => entry.label === chip.group);
  if (!group) {
    group = { label: chip.group, items: [] };
    CHIPSET_GROUPS.push(group);
  }
  group.items.push({ id: chip.id, label: `${chip.label} · ${chip.socket}` });
}

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
}

function macRank(name) {
  const bare = String(name || "").replace(/^macOS\s+/i, "").trim().toLowerCase();
  const item = MAC_BY_NAME[bare];
  if (item) return item.rank;
  const numeric = bare.match(/\b(\d+(?:\.\d+)?)\b/);
  if (numeric) {
    const found = MACOS.find((entry) => entry.label.includes(`macOS ${numeric[1]}`));
    if (found) return found.rank;
  }
  return -1;
}

function smbiosValid(model, target) {
  const range = SMB_SUPPORT[model];
  if (!range) return true;
  const rank = macRank(target);
  if (rank < 0) return true;
  return rank >= range.low && rank <= range.high;
}

const LAPTOP_BASE = {
  1: "MacBookPro8,1", 2: "MacBookPro8,1", 3: "MacBookPro9,2",
  4: "MacBookPro11,1", 5: "MacBookPro12,1", 6: "MacBookPro13,1",
  7: "MacBookPro14,1", 8: "MacBookPro15,2", 9: "MacBookPro16,1",
  10: "MacBookPro16,2", 11: "MacBookPro16,1", 12: "MacBookPro16,1",
  13: "MacBookPro16,1", 14: "MacBookPro16,1", 15: "MacBookPro16,1"
};
const DESKTOP_BASE = {
  0: "iMac10,1", 1: "iMac10,1", 2: "iMac12,2", 3: "iMac13,1",
  4: "iMac15,1", 5: "iMac16,2", 6: "iMac17,1", 7: "iMac18,3",
  8: "iMac19,1", 9: "iMac19,1", 10: "iMac20,1", 11: "MacPro7,1",
  12: "MacPro7,1", 13: "MacPro7,1", 14: "MacPro7,1", 15: "MacPro7,1"
};
const DESKTOP_MAX = {
  "iMac10,1": 0, "iMac12,2": 0, "iMac13,1": 2, "iMac14,2": 2,
  "iMac15,1": 3, "iMac16,2": 4, "iMac17,1": 4, "iMac18,3": 5,
  "iMac19,1": 7, "iMac20,1": 8, "MacPro7,1": 8,
  "Macmini5,3": 0, "Macmini6,2": 2, "Macmini7,1": 4, "Macmini8,1": 7
};
const LAPTOP_LADDER = ["MacBookPro14,1", "MacBookPro15,2", "MacBookPro16,1"];

function smbiosFor(cpu, platform, target) {
  const rank = macRank(target);
  if (platform === "laptop") {
    const base = cpu.vendor === "amd" ? "MacBookPro15,2" : (LAPTOP_BASE[cpu.gen] || "MacBookPro15,2");
    if (smbiosValid(base, target)) return base;
    return LAPTOP_LADDER.find((model) => smbiosValid(model, target)) || LAPTOP_LADDER[LAPTOP_LADDER.length - 1];
  }
  if (cpu.vendor === "amd") return rank <= 6 ? "iMacPro1,1" : "MacPro7,1";
  const base = DESKTOP_BASE[cpu.gen] || "MacPro7,1";
  if (DESKTOP_MAX[base] === undefined || DESKTOP_MAX[base] >= rank) return base;
  const candidates = Object.entries(DESKTOP_MAX)
    .filter(([model]) => !model.startsWith("Macmini"))
    .filter(([, max]) => max >= rank)
    .sort((a, b) => a[1] - b[1]);
  return candidates.length ? candidates[0][0] : "MacPro7,1";
}

function addKexts(target, list) {
  for (const item of list || []) if (item) target.add(item);
}

function parseMultiLabel(value, map) {
  const bracket = String(value || "").match(/\(([^()]*)\)/);
  if (!bracket) return "";
  for (const part of bracket[1].split("/")) {
    const key = part.trim().toLowerCase();
    if (map[key]) return map[key];
  }
  return "";
}

const TB_STATUS_LABELS = {
  native: "поддерживается",
  cold: "только холодная загрузка",
  legacy: "только старые системы",
  unknown: "поддержка не подтверждена",
  unsupported: "не поддерживается",
  verified: "проверено",
  compatible: "совместимо",
  experimental: "экспериментально"
};

function analyze(state) {
  const cpu = CPU_BY_ID[state.cpuId] || CPU_LIST[0];
  const gpu = GPU_BY_ID[state.gpuId] || GPU_BY_ID.auto || GPU_LIST()[0];
  const target = MAC_BY_ID[state.macId] || MAC_BY_ID.sonoma;
  const wifi = WIFI.find((item) => item.id === state.wifi) || WIFI[0];
  const eth = ETHERNET.find((item) => item.id === state.ethernet) || ETHERNET[0];
  const audio = AUDIO.find((item) => item.id === state.audio) || AUDIO[0];
  const touchpad = TOUCHPAD.find((item) => item.id === state.touchpad) || TOUCHPAD[0];
  const chipset = state.chipset ? CHIPSET_BY_ID[state.chipset] : null;
  const tb = TB_BY_ID[state.thunderbolt] || TB_BY_ID.none;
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
  const platform = state.platform === "laptop" ? "laptop" : "desktop";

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
    if (cpu.gen >= 12 && !/meteor/i.test(cpu.codename || "")) kexts.add("CpuTopologyRebuild");
    if (cpu.codename === "Arrow Lake") {
      warnings.push("Arrow Lake: официальной поддержки macOS нет; iGPU Xe2 без драйвера.");
    }
    if (cpu.gen === 11) {
      warnings.push("Tiger Lake / Rocket Lake: iGPU без драйвера macOS — нужна дискретная AMD.");
    }
  }

  if (gpu.status === "auto") {
    if (cpu.vendor === "intel" && cpu.gen >= 2 && cpu.gen <= 10) {
      kexts.add("WhateverGreen");
      info.push("Отдельной видеокарты нет — сборка опирается на iGPU Intel.");
    } else if (cpu.vendor === "intel") {
      errors.push("У этого Intel iGPU без драйвера macOS, а дискретная карта не выбрана.");
    } else {
      errors.push("У AMD нет поддерживаемой iGPU для macOS — нужна дискретная AMD.");
    }
  } else if (gpu.status === "igpu") {
    if (cpu.vendor !== "intel" || cpu.gen < 2 || cpu.gen > 10) {
      errors.push("Выбрана встроенная графика Intel, но у этого процессора её нет или macOS её не поддерживает.");
    } else {
      kexts.add("WhateverGreen");
      info.push("Для Intel iGPU проверьте ig-platform-id, framebuffer и видеовыходы.");
      if (gpu.note) info.push(`${gpu.label}: ${gpu.note}`);
    }
  } else if (gpu.status === "kext") {
    if (["vega-apu", "rdna2-apu", "rdna3-apu"].includes(gpu.id)) {
      if (cpu.vendor !== "amd") {
        errors.push("Графика AMD APU выбрана для процессора Intel — выберите дискретную AMD или iGPU Intel.");
      } else {
        if (cpu.family !== "apu") {
          info.push("Выбрана графика APU — убедитесь, что у процессора действительно есть встроенная AMD-графика.");
        }
        addKexts(kexts, [gpu.kext, "RadeonSensor", "SMCRadeonGPU"]);
        if (gpu.minMac && target.rank < macRank(gpu.minMac)) {
          errors.push(`${gpu.label}: ${gpu.kext} рассчитан на ${gpu.minMac} и новее — для ${target.short} не подойдёт.`);
        } else {
          if (gpu.experimental) {
            warnings.push(`${gpu.label}: ${gpu.kext} — экспериментальный драйвер; стабильность и внешние дисплеи не гарантированы.`);
          }
          info.push(`${gpu.label}: ускорение через ${gpu.kext} (${gpu.note || "проверьте память iGPU и сон"}).`);
          if (gpu.id === "vega-apu") info.push("NootedRed заменяет WhateverGreen; проверьте iGPU-память и сон.");
        }
      }
    } else if (gpu.kext === "NootRX") {
      addKexts(kexts, ["NootRX", "RadeonSensor", "SMCRadeonGPU"]);
      info.push("Для Navi 22/23 нужен NootRX (вместо WhateverGreen) и agdpmod=pikera.");
      if (gpu.note) info.push(`${gpu.label}: ${gpu.note}`);
    } else {
      if (gpu.kext) kexts.add(gpu.kext);
      if (gpu.vendor === "amd") addKexts(kexts, ["RadeonSensor", "SMCRadeonGPU"]);
      kexts.add("WhateverGreen");
      if (gpu.note) info.push(`${gpu.label}: ${gpu.note}`);
    }
  } else if (gpu.status === "patch") {
    addKexts(kexts, ["WhateverGreen", "RadeonSensor", "SMCRadeonGPU"]);
    warnings.push("RX 580 2048SP: подмена device-id 6FDF → 67DF и правка VBIOS (или прошивка RX 570).");
    if (gpu.note) info.push(`${gpu.label}: ${gpu.note}`);
  } else if (gpu.status === "unsupported") {
    errors.push(`${gpu.label}: драйвера в macOS нет — нужна AMD Polaris/Vega/Navi 1x–2x или отключение карты.`);
  } else if (gpu.vendor === "amd") {
    if (gpu.kext) kexts.add(gpu.kext);
    kexts.add("WhateverGreen");
    if (gpu.note) info.push(`${gpu.label}: ${gpu.note}`);
  }

  if (targetOverCpu) {
    errors.push(`Для ${target.short} потолок этого CPU — ${cpuMax}. Нужны патчи/OCLP, это не гарантированная конфигурация.`);
  }
  if (targetOverGpu && !errors.length) {
    errors.push(`Для ${target.short} выбранная видеокарта не подходит: её потолок — ${gpuMax}.`);
  }
  if (gpuMax === "none" && gpu.status !== "unsupported") {
    errors.push("У выбранной видеокарты нет драйвера macOS.");
  }

  if (wifi.status === "unsupported") {
    errors.push(`${wifi.label}: нет драйвера macOS. Замените модуль на Intel AX200/AX210 или BCM94360.`);
  } else if (wifi.status === "legacy") {
    if (wifi.max && target.rank > macRank(wifi.max)) {
      errors.push(`${wifi.label}: работает только до ${wifi.max} — на ${target.short} не заведётся. Замените модуль.`);
    } else {
      addKexts(kexts, wifi.kexts);
      warnings.push(`${wifi.label}: поддержка ограничена ${wifi.max || "старыми macOS"}; на новых системах нужна замена.`);
    }
  } else if (wifi.status === "kext" || wifi.status === "native") {
    if (wifi.max && target.rank > macRank(wifi.max)) {
      errors.push(`${wifi.label}: работает только до ${wifi.max} — на ${target.short} не заведётся.`);
    }
    addKexts(kexts, wifi.kexts);
    if (wifi.family === "intel") {
      if (wifi.cnvio && cpu.vendor === "amd") {
        errors.push(`${wifi.label}: CNVio2 требует Intel PCH — на AMD Wi-Fi не заведётся.`);
      }
      if (target.rank > 6) info.push("Intel Wi-Fi: AirportItlwm нет для Sequoia/Tahoe — используется itlwm + HeliPort.");
      if (wifi.note) info.push(`${wifi.label}: ${wifi.note}`);
    }
    if (wifi.family === "broadcom") {
      if (target.rank >= 8) {
        warnings.push("Broadcom на Tahoe: набор OCLP не работает, нужен отдельный root-патч Wi-Fi.");
      } else if (target.rank >= 6) {
        addKexts(kexts, ["AMFIPass", "IOSkywalkFamily", "IO80211FamilyLegacy"]);
        warnings.push("Broadcom на Sonoma/Sequoia: нужен root patch OCLP (AMFIPass, IOSkywalkFamily, IO80211FamilyLegacy).");
      } else {
        info.push("Broadcom: до Ventura работает нативно; на Sonoma и новее потребуется OCLP.");
      }
      if (wifi.note) info.push(`${wifi.label}: ${wifi.note}`);
    }
  }

  if (eth.id !== "none") {
    if (eth.legacyKext) {
      if (target.rank >= 4) kexts.add(eth.kext);
      else kexts.add(eth.legacyKext);
    } else if (eth.kext) {
      kexts.add(eth.kext);
    }
    if (eth.id === "i350" && target.rank < 4) {
      warnings.push("Intel I350: AppleIGB рассчитан на Monterey и новее — на старых macOS сеть может не завестись.");
    }
    info.push("Ethernet: проверьте точный чипсет и kext после установки.");
    if (eth.note) info.push(`${eth.label}: ${eth.note}`);
  }

  if (state.audio) {
    kexts.add("AppleALC");
    if (audio.layout !== null && audio.layout !== undefined) {
      const variants = (audio.layouts || []).filter((value) => value !== audio.layout).slice(0, 6);
      info.push(`Audio: для ${audio.id} начните с layout-id ${audio.layout}` +
        (variants.length ? ` (варианты: ${variants.join(", ")})` : "") +
        "; подбирайте alcid при отсутствии звука.");
    } else {
      info.push(`Audio: начните с layout-id для ${state.audio}; подбирайте alcid при отсутствии звука.`);
    }
  } else {
    warnings.push("Аудиокодек не выбран: layout-id/alcid нужно подобрать вручную.");
  }

  if (state.nvme) {
    kexts.add("NVMeFix");
    info.push("NVMe: добавлен NVMeFix; проверьте APST и совместимость контроллера.");
  }
  if (state.storage === "emmc") {
    warnings.push("eMMC/MMC-накопители: штатного драйвера macOS нет — только экспериментальный EmeraldSDHC, установка не гарантируется.");
  } else if (state.storage === "raid") {
    errors.push("Аппаратные RAID/SAS-контроллеры (MegaRAID, Adaptec, HighPoint, LSI SAS) macOS не поддерживает — нужны порты чипсета или простой AHCI.");
  } else if (state.storage === "sata_unsupported") {
    kexts.add("CtlnaAHCIPort");
    info.push("SATA-контроллер без драйвера macOS: добавлен CtlnaAHCIPort.");
  }

  if (tb.kind && tb.kind !== "none") {
    if (state.platform === "laptop") {
      info.push("Ноутбук с Thunderbolt: проверьте BIOS, IOMMU и TB-контроллер; hot-plug не гарантирован.");
    }
    if (tb.kind === "controller") {
      const status = TB_STATUS_LABELS[tb.status] || tb.status;
      info.push(`Thunderbolt: ${tb.label} — ${status}. ${tb.ru}`);
      if (["cold", "legacy", "unknown", "unsupported"].includes(tb.status)) {
        warnings.push(`Thunderbolt: ${tb.label} — ${status}; не рассчитывайте на полную поддержку в macOS.`);
      }
    } else if (tb.kind === "card") {
      info.push(`Thunderbolt: ${tb.label} — ${TB_STATUS_LABELS[tb.status] || tb.status}. ${tb.ru}`);
      if (["experimental", "unsupported"].includes(tb.status)) {
        warnings.push(`Thunderbolt: карта ${tb.label} — статус «${TB_STATUS_LABELS[tb.status] || tb.status}». ${tb.ru}`);
      }
    } else if (tb.kind === "board") {
      info.push(`Материнская плата ${tb.label}: ${tb.ru}`);
      if (tb.ssdt) info.push(`Thunderbolt: для платы есть SSDT ${tb.ssdt}.`);
      if (["experimental", "unsupported"].includes(tb.status)) {
        warnings.push(`Thunderbolt на плате ${tb.label}: статус «${TB_STATUS_LABELS[tb.status] || tb.status}».`);
      }
    } else {
      info.push("Thunderbolt: проверьте BIOS, IOMMU и TB-контроллер; горячее подключение не гарантировано.");
      info.push("Thunderbolt: нужны контроллер на плате или совместимая PCIe-карта, SSDT под root port и DisplayPort IN для видео.");
    }
    if (cpu.vendor === "amd") {
      info.push("AMD + Thunderbolt: нужен AppleVTD — VT-d включён, DisableIoMapper выключен.");
    }
  }

  if (chipset) {
    info.push(`Чипсет ${chipset.label} (${chipset.socket}): ${chipset.cpu}. ${chipset.note}`);
    if (chipset.quirks && chipset.quirks.length) {
      info.push(`Особенности чипсета: ${chipset.quirks.join(", ")}.`);
    }
    if (/не рекомендуется|подтверждённых сборок нет|macOS не поддерживает/i.test(`${chipset.note} ${chipset.quirks.join(" ")}`)) {
      warnings.push(`Чипсет ${chipset.label}: ${chipset.note}`);
    }
    const chipLaptop = chipset.platform === "laptop";
    if (chipLaptop !== (platform === "laptop")) {
      warnings.push(`Чипсет ${chipset.label} предназначен для ${chipLaptop ? "ноутбуков" : "настольных систем"} — проверьте выбор.`);
    }
  }

  if (platform === "laptop") {
    if (touchpad.id === "i2c") addKexts(kexts, ["VoodooI2C", "VoodooI2CHID", "VoodooInput"]);
    if (touchpad.id === "ps2") addKexts(kexts, ["VoodooPS2Controller", "VoodooInput"]);
    if (touchpad.id === "none") info.push("Тачпад отключён — macOS не будет его использовать.");
    if (!(cpu.vendor === "intel" && cpu.gen <= 2)) kexts.add("SMCBatteryManager");
    kexts.add("ECEnabler");
    info.push("Ноутбук: обязательны патчи EC, USB, батареи и яркости.");
  }

  const amd = cpu.vendor === "amd";
  if (amd) ssdts.add("SSDT-CPUR");
  else if (cpu.gen >= 12) ssdts.add("SSDT-PLUG-ALT");
  else ssdts.add("SSDT-PLUG");
  if (platform === "laptop") {
    ["SSDT-EC-USBX", "SSDT-PNLF", "SSDT-GPRW", "SSDT-HPET", "SSDT-XOSI", "SSDT-GPI0"].forEach((name) => ssdts.add(name));
  } else {
    ["SSDT-EC", "SSDT-USBX"].forEach((name) => ssdts.add(name));
    if (!amd) {
      ssdts.add("SSDT-AWAC");
      ssdts.add("SSDT-PMC");
    }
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

  const smbios = smbiosFor(cpu, platform, target.short);
  if (!smbiosValid(smbios, target.short)) {
    warnings.push(`SMBIOS ${smbios} не поддерживает ${target.short}; модель будет заменена на ближайшую.`);
  }

  if (!errors.length) checks.push({ level: "good", title: "Железо", text: "Критических блокеров не найдено." });
  else checks.push({ level: "bad", title: "Железо", text: `${errors.length} блокирующих замечаний.` });
  checks.push({ level: targetOverCpu ? "bad" : "good", title: "macOS", text: targetOverCpu ? `Потолок CPU — ${cpuMax}.` : `В пределах потолка ${cpuMax}.` });
  checks.push({
    level: gpu.status === "unsupported" ? "bad" : gpu.status === "patch" || gpu.status === "legacy" || gpu.experimental ? "warn" : "good",
    title: "Графика",
    text: gpu.status === "unsupported" ? "Нет драйвера macOS." : `${gpu.label}.`
  });
  checks.push({ level: wifi.status === "unsupported" ? "bad" : wifi.status === "legacy" ? "warn" : "good", title: "Сеть", text: wifi.status === "unsupported" ? "Wi-Fi без драйвера." : wifi.status === "legacy" ? "Только старые macOS." : "Есть рабочий путь." });
  if (chipset) {
    checks.push({ level: /не рекомендуется|подтверждённых сборок нет/i.test(`${chipset.note} ${chipset.quirks.join(" ")}`) ? "warn" : "info", title: "Чипсет", text: `${chipset.label} · ${chipset.socket}.` });
  }
  if (tb.kind && tb.kind !== "none") {
    const badTb = ["unsupported", "unknown", "cold", "legacy"].includes(tb.status || "");
    checks.push({ level: badTb ? "warn" : "info", title: "Thunderbolt", text: tb.label || "Thunderbolt есть." });
  }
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
    cpu, gpu, target, wifi, eth, audio, touchpad, chipset, tb,
    platform,
    smbios,
    cpuMax,
    gpuMax,
    rawScore: score,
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

function GPU_LIST() {
  return Object.values(GPU_BY_ID);
}

function init() {
  const form = document.getElementById("checker");
  const cpuSelect = document.getElementById("cpu");
  const gpuSelect = document.getElementById("gpu");
  const macSelect = document.getElementById("macos");
  const chipsetSelect = document.getElementById("chipset");
  const thunderboltSelect = document.getElementById("thunderbolt");
  const result = document.getElementById("result");
  const shareButton = document.getElementById("share");
  const resetButton = document.getElementById("reset");
  const bridge = window.vkBridge;

  function platform() {
    return form.querySelector('input[name="platform"]:checked').value;
  }

  function fillGroupedSelect(select, groups, placeholder) {
    const current = select.value;
    let html = placeholder !== undefined ? `<option value="">${esc(placeholder)}</option>` : "";
    html += groups.map((group) =>
      `<optgroup label="${esc(group.label)}">${group.items.map((item) =>
        `<option value="${esc(item.id)}">${esc(item.label)}</option>`).join("")}</optgroup>`
    ).join("");
    select.innerHTML = html;
    const values = [...select.options].map((option) => option.value);
    if (current && values.includes(current)) select.value = current;
    else if (!current && values.includes("") && placeholder !== undefined) select.value = "";
    else if (select.value && !values.includes(select.value)) select.value = values[0] || "";
  }

  function renderCpus() {
    const current = cpuSelect.value;
    const laptop = platform() === "laptop";
    const groups = CPU_GROUPS.map((group) => ({
      ...group,
      items: group.items.filter((item) => (laptop ? item.platform === "laptop" : item.platform === "desktop"))
    })).filter((group) => group.items.length);
    fillGroupedSelect(cpuSelect, groups);
    const values = [...cpuSelect.options].map((option) => option.value);
    cpuSelect.value = values.includes(current) ? current : values[0];
  }

  function renderGpus() {
    const current = gpuSelect.value;
    fillGroupedSelect(gpuSelect, GPU_GROUPS);
    const values = [...gpuSelect.options].map((option) => option.value);
    gpuSelect.value = values.includes(current) ? current : "auto";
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
    if (selected !== undefined && items.some((item) => item.id === selected)) select.value = selected;
  }

  function renderAllOptions() {
    renderOptions("wifi", WIFI, "none");
    renderOptions("ethernet", ETHERNET, "none");
    renderOptions("audio", AUDIO, "");
    renderOptions("touchpad", TOUCHPAD, "ps2");
    fillGroupedSelect(chipsetSelect, CHIPSET_GROUPS, "Не знаю / не указан");
    chipsetSelect.value = "";
    fillGroupedSelect(thunderboltSelect, TB_GROUPS);
    thunderboltSelect.value = "none";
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
      renderGpus();
      const laptop = platform() === "laptop";
      document.getElementById("touchpadField").classList.toggle("hidden", !laptop);
    }
  });

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = analyze({
      platform: platform(),
      cpuId: cpuSelect.value,
      gpuId: gpuSelect.value,
      macId: macSelect.value,
      wifi: document.getElementById("wifi").value,
      ethernet: document.getElementById("ethernet").value,
      audio: document.getElementById("audio").value,
      nvme: document.getElementById("storage").value === "nvme",
      storage: document.getElementById("storage").value,
      thunderbolt: thunderboltSelect.value,
      chipset: chipsetSelect.value,
      touchpad: document.getElementById("touchpad").value
    });
    const ceiling = analyze({
      platform: platform(),
      cpuId: cpuSelect.value,
      gpuId: gpuSelect.value,
      macId: (MACOS.find((item) => item.short === data.cpuMax) || MAC_BY_ID.sonoma).id,
      wifi: "none",
      ethernet: "none",
      audio: "alc1220",
      nvme: true,
      storage: "nvme",
      thunderbolt: "none",
      chipset: "",
      touchpad: "none"
    });
    if (data.score < 82 && ceiling.rawScore >= 82 && !data.errors.length) {
      data.level = "good";
      data.badge = "Хорошие шансы";
      data.title = "Конфигурация выглядит рабочей — с учётом ограничений";
    }
    const baseline = analyze({
      platform: platform(),
      cpuId: cpuSelect.value,
      gpuId: gpuSelect.value,
      macId: macSelect.value,
      wifi: "none",
      ethernet: "none",
      audio: "alc1220",
      nvme: true,
      storage: "nvme",
      thunderbolt: "none",
      chipset: "",
      touchpad: "none"
    });
    const noise = (list) => list.filter((item) => !baseline.warnings.includes(item));
    data.warnings = noise(data.warnings);
    data.errors = noise(data.errors);
    if (!data.errors.length && !data.warnings.length && data.level !== "good" && data.rawScore >= 55) {
      data.level = "good";
      data.badge = "Хорошие шансы";
      data.title = "Конфигурация выглядит рабочей";
    }
    renderResult(data);
  });

  resetButton.addEventListener("click", () => {
    form.reset();
    renderCpus();
    renderGpus();
    renderMacos();
    renderAllOptions();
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
  renderAllOptions();
  document.getElementById("touchpadField").classList.add("hidden");
}

if (typeof document !== "undefined") init();

if (typeof module !== "undefined" && module.exports) {
  module.exports = { analyze, CPU_GROUPS, GPU_GROUPS, MACOS, smbiosFor, WIFI, ETHERNET, CHIPSETS };
}

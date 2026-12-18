/* Файл собран автоматически: python tools/build_vk_mini_data.py.
   Источник: hackiclab/knowledge (ручной выбор, чипсеты, платы, Thunderbolt). */
var HACKICLAB_DATA = {
  "meta": {
    "cpuCount": 49,
    "gpuCount": 38,
    "wifiCount": 40,
    "ethernetCount": 12,
    "chipsetCount": 79,
    "configCount": 85,
    "buildCount": 718,
    "boardCount": 8,
    "tbControllerCount": 8,
    "tbCardCount": 5
  },
  "cpuGroups": [
    {
      "label": "Intel · настольные",
      "items": [
        {
          "id": "intel-2",
          "label": "Intel Core i3/i5/i7-2xxx — Sandy Bridge",
          "vendor": "intel",
          "gen": 2,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Sandy Bridge",
          "note": "",
          "max": "High Sierra"
        },
        {
          "id": "intel-3",
          "label": "Intel Core i3/i5/i7-3xxx — Ivy Bridge",
          "vendor": "intel",
          "gen": 3,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Ivy Bridge",
          "note": "",
          "max": "Catalina"
        },
        {
          "id": "intel-4",
          "label": "Intel Core i3/i5/i7-4xxx — Haswell",
          "vendor": "intel",
          "gen": 4,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Haswell",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-5d",
          "label": "Intel Core i5/i7-5xxx — Broadwell",
          "vendor": "intel",
          "gen": 5,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Broadwell",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-6d",
          "label": "Intel Core i3/i5/i7-6xxx — Skylake",
          "vendor": "intel",
          "gen": 6,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Skylake",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-7d",
          "label": "Intel Core i3/i5/i7-7xxx — Kaby Lake",
          "vendor": "intel",
          "gen": 7,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Kaby Lake",
          "note": "",
          "max": "Ventura"
        },
        {
          "id": "intel-8d",
          "label": "Intel Core i3/i5/i7/i9-8xxx — Coffee Lake",
          "vendor": "intel",
          "gen": 8,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Coffee Lake",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-9d",
          "label": "Intel Core i5/i7/i9-9xxx — Coffee Lake Refresh",
          "vendor": "intel",
          "gen": 9,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Coffee Lake Refresh",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-10d",
          "label": "Intel Core i3/i5/i7/i9-10xxx — Comet Lake",
          "vendor": "intel",
          "gen": 10,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Comet Lake",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "intel-11d",
          "label": "Intel Core i5/i7/i9-11xxx — Rocket Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 11,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Rocket Lake",
          "note": "UHD 750 не поддерживается macOS — нужна dGPU AMD",
          "max": "Sequoia"
        },
        {
          "id": "intel-12d",
          "label": "Intel Core i3/i5/i7/i9-12xxx — Alder Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 12,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Alder Lake",
          "note": "UHD 770 не поддерживается — нужна dGPU AMD",
          "max": "Tahoe"
        },
        {
          "id": "intel-13d",
          "label": "Intel Core i5/i7/i9-13xxx — Raptor Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 13,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Raptor Lake",
          "note": "UHD 770 не поддерживается — нужна dGPU AMD",
          "max": "Tahoe"
        },
        {
          "id": "intel-14d",
          "label": "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 14,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Raptor Lake Refresh",
          "note": "UHD 770 не поддерживается — нужна dGPU AMD",
          "max": "Tahoe"
        },
        {
          "id": "intel-15d",
          "label": "Intel Core Ultra 200S — Arrow Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 15,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Arrow Lake",
          "note": "Xe2 без драйвера — нужна dGPU AMD; macOS 26 требует патчей",
          "max": "Sequoia"
        }
      ]
    },
    {
      "label": "Intel · ноутбуки",
      "items": [
        {
          "id": "intel-2m",
          "label": "Intel Core i5/i7-2xxx — Sandy Bridge (ноутбук)",
          "vendor": "intel",
          "gen": 2,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Sandy Bridge",
          "note": "",
          "max": "High Sierra"
        },
        {
          "id": "intel-3m",
          "label": "Intel Core i5/i7-3xxx — Ivy Bridge (ноутбук)",
          "vendor": "intel",
          "gen": 3,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Ivy Bridge",
          "note": "",
          "max": "Catalina"
        },
        {
          "id": "intel-4m",
          "label": "Intel Core i5/i7-4xxx — Haswell (ноутбук)",
          "vendor": "intel",
          "gen": 4,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Haswell",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-5m",
          "label": "Intel Core i5/i7-5xxx — Broadwell (ноутбук)",
          "vendor": "intel",
          "gen": 5,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Broadwell",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-6m",
          "label": "Intel Core i3/i5/i7-6xxx — Skylake (ноутбук)",
          "vendor": "intel",
          "gen": 6,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Skylake",
          "note": "",
          "max": "Monterey"
        },
        {
          "id": "intel-7m",
          "label": "Intel Core i3/i5/i7-7xxx — Kaby Lake (ноутбук)",
          "vendor": "intel",
          "gen": 7,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Kaby Lake",
          "note": "",
          "max": "Ventura"
        },
        {
          "id": "intel-8kr",
          "label": "Intel Core i5/i7-8xxx U — Kaby Lake-R (ноутбук)",
          "vendor": "intel",
          "gen": 8,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Kaby Lake-R",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-8wl",
          "label": "Intel Core i5/i7-8xxx U — Whiskey Lake (ноутбук)",
          "vendor": "intel",
          "gen": 8,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Whiskey Lake",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-8cl",
          "label": "Intel Core i7/i9-8xxx H — Coffee Lake-H (ноутбук)",
          "vendor": "intel",
          "gen": 8,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Coffee Lake-H",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-9m",
          "label": "Intel Core i5/i7/i9-9xxx H — Coffee Lake Refresh (ноутбук)",
          "vendor": "intel",
          "gen": 9,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Coffee Lake Refresh",
          "note": "",
          "max": "Sequoia"
        },
        {
          "id": "intel-10cm",
          "label": "Intel Core i3/i5/i7-10xxx H — Comet Lake-H (ноутбук)",
          "vendor": "intel",
          "gen": 10,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Comet Lake-H",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "intel-10il",
          "label": "Intel Core i3/i5/i7-10xxx U/Y — Ice Lake, Iris Plus (ноутбук)",
          "vendor": "intel",
          "gen": 10,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Ice Lake",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "intel-11tl",
          "label": "Intel Core i5/i7-11xxx — Tiger Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 11,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Tiger Lake",
          "note": "iGPU Xe не поддерживается macOS — нужен dGPU или OCLP",
          "max": "Sequoia"
        },
        {
          "id": "intel-12m",
          "label": "Intel Core i5/i7-12xxx — Alder Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 12,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Alder Lake",
          "note": "iGPU Xe не поддерживается macOS — нужен dGPU или OCLP",
          "max": "Tahoe"
        },
        {
          "id": "intel-13m",
          "label": "Intel Core i5/i7/i9-13xxx — Raptor Lake (iGPU без драйвера) (ноутбук)",
          "vendor": "intel",
          "gen": 13,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Raptor Lake",
          "note": "iGPU Xe не поддерживается macOS — нужен dGPU или OCLP",
          "max": "Tahoe"
        },
        {
          "id": "intel-14m",
          "label": "Intel Core i5/i7/i9-14xxx — Raptor Lake Refresh (iGPU без драйвера) (ноутбук)",
          "vendor": "intel",
          "gen": 14,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Raptor Lake Refresh",
          "note": "iGPU Xe не поддерживается macOS — нужен dGPU или OCLP",
          "max": "Tahoe"
        },
        {
          "id": "intel-15m",
          "label": "Intel Core Ultra 200H — Arrow Lake (iGPU без драйвера)",
          "vendor": "intel",
          "gen": 15,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Arrow Lake",
          "note": "Xe2 без драйвера — нужен dGPU или OCLP",
          "max": "Sequoia"
        }
      ]
    },
    {
      "label": "AMD · настольные",
      "items": [
        {
          "id": "amd-zen1d",
          "label": "AMD Ryzen 3/5/7 1xxx — Zen",
          "vendor": "amd",
          "gen": 8,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zenpd",
          "label": "AMD Ryzen 3/5/7 2xxx — Zen+",
          "vendor": "amd",
          "gen": 8,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen+",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen2d",
          "label": "AMD Ryzen 5/7/9 3xxx — Zen 2",
          "vendor": "amd",
          "gen": 10,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen 2",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen3d",
          "label": "AMD Ryzen 5/7/9 5xxx — Zen 3",
          "vendor": "amd",
          "gen": 11,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen 3",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen4d",
          "label": "AMD Ryzen 5/7/9 7xxx — Zen 4 (AM5)",
          "vendor": "amd",
          "gen": 12,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen 4",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen5d",
          "label": "AMD Ryzen 5/7/9 9xxx — Zen 5 (AM5)",
          "vendor": "amd",
          "gen": 12,
          "platform": "desktop",
          "family": "desktop",
          "codename": "Zen 5",
          "note": "",
          "max": "Tahoe"
        }
      ]
    },
    {
      "label": "AMD · HEDT / Threadripper",
      "items": [
        {
          "id": "amd-tr1",
          "label": "AMD Threadripper 1xxx — Zen (HEDT)",
          "vendor": "amd",
          "gen": 8,
          "platform": "desktop",
          "family": "hedt",
          "codename": "Zen",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-tr2",
          "label": "AMD Threadripper 2xxx — Zen+ (HEDT)",
          "vendor": "amd",
          "gen": 8,
          "platform": "desktop",
          "family": "hedt",
          "codename": "Zen+",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-tr3",
          "label": "AMD Threadripper 3xxx — Zen 2 (HEDT)",
          "vendor": "amd",
          "gen": 10,
          "platform": "desktop",
          "family": "hedt",
          "codename": "Zen 2",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-trpro",
          "label": "AMD Threadripper PRO 3000/5000 — Zen 2/Zen 3 (WRX80)",
          "vendor": "amd",
          "gen": 11,
          "platform": "desktop",
          "family": "hedt",
          "codename": "Zen 3",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-tr5",
          "label": "AMD Threadripper 5xxx — Zen 3 (HEDT)",
          "vendor": "amd",
          "gen": 11,
          "platform": "desktop",
          "family": "hedt",
          "codename": "Zen 3",
          "note": "",
          "max": "Tahoe"
        }
      ]
    },
    {
      "label": "AMD · APU / ноутбуки",
      "items": [
        {
          "id": "amd-zen1m",
          "label": "AMD Ryzen 3/5/7 2xxx U — Zen (APU)",
          "vendor": "amd",
          "gen": 8,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zenpm",
          "label": "AMD Ryzen 3/5/7 3xxx U — Zen+ (APU)",
          "vendor": "amd",
          "gen": 8,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen+",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen2m",
          "label": "AMD Ryzen 4xxx/5xxx U — Zen 2 (APU)",
          "vendor": "amd",
          "gen": 10,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen 2",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen3m",
          "label": "AMD Ryzen 5xxx / PRO 5xxx — Zen 3 (APU)",
          "vendor": "amd",
          "gen": 11,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen 3",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen3pm",
          "label": "AMD Ryzen 6xxx — Zen 3+ (APU)",
          "vendor": "amd",
          "gen": 11,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen 3+",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen4m",
          "label": "AMD Ryzen 7xxx / AI 3xx — Zen 4 (APU)",
          "vendor": "amd",
          "gen": 12,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen 4",
          "note": "",
          "max": "Tahoe"
        },
        {
          "id": "amd-zen5m",
          "label": "AMD Ryzen AI 3xx / 9xxx — Zen 5 (APU)",
          "vendor": "amd",
          "gen": 12,
          "platform": "laptop",
          "family": "laptop",
          "codename": "Zen 5",
          "note": "",
          "max": "Tahoe"
        }
      ]
    }
  ],
  "gpuGroups": [
    {
      "key": "auto",
      "label": "Без отдельной видеокарты (iGPU процессора)",
      "items": [
        {
          "id": "auto",
          "label": "Авто / как iGPU процессора",
          "vendor": "",
          "deviceId": "",
          "integrated": false,
          "note": "",
          "platform": "",
          "status": "auto",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        }
      ]
    },
    {
      "key": "intel",
      "label": "Встроенная графика Intel",
      "items": [
        {
          "id": "5916",
          "label": "Intel HD 620 (Kaby Lake)",
          "vendor": "intel",
          "deviceId": "5916",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "591b",
          "label": "Intel HD 630 (Kaby Lake, ноутбук)",
          "vendor": "intel",
          "deviceId": "591B",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "5917",
          "label": "Intel HD 620 (Kaby Lake-R)",
          "vendor": "intel",
          "deviceId": "5917",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "3ea0",
          "label": "Intel UHD 620 (Whiskey Lake)",
          "vendor": "intel",
          "deviceId": "3EA0",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "3e98",
          "label": "Intel UHD 630 (Coffee Lake)",
          "vendor": "intel",
          "deviceId": "3E98",
          "integrated": true,
          "note": "",
          "platform": "desktop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "9bca",
          "label": "Intel UHD 620 (Comet Lake)",
          "vendor": "intel",
          "deviceId": "9BCA",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "9bc4",
          "label": "Intel UHD 630 (Comet Lake)",
          "vendor": "intel",
          "deviceId": "9BC4",
          "integrated": true,
          "note": "",
          "platform": "desktop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "0166",
          "label": "Intel HD 4000 (Ivy Bridge)",
          "vendor": "intel",
          "deviceId": "0166",
          "integrated": true,
          "note": "",
          "platform": "desktop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "0416",
          "label": "Intel HD 4600 (Haswell)",
          "vendor": "intel",
          "deviceId": "0416",
          "integrated": true,
          "note": "",
          "platform": "desktop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "1916",
          "label": "Intel HD 520 (Skylake)",
          "vendor": "intel",
          "deviceId": "1916",
          "integrated": true,
          "note": "",
          "platform": "laptop",
          "status": "igpu",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        }
      ]
    },
    {
      "key": "apu",
      "label": "AMD APU (встроенная графика)",
      "items": [
        {
          "id": "vega-apu",
          "label": "AMD Radeon Vega 8/7 (APU Ryzen 2000–5000)",
          "vendor": "amd",
          "deviceId": "1638",
          "integrated": true,
          "note": "Графика APU: ускорение через NootedRed",
          "platform": "",
          "status": "kext",
          "kext": "NootedRed",
          "minMac": "Big Sur",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "rdna2-apu",
          "label": "AMD Radeon 660M/680M (APU Ryzen 6000/7035)",
          "vendor": "amd",
          "deviceId": "1681",
          "integrated": true,
          "note": "RDNA2 APU: экспериментальный Radeonized",
          "platform": "",
          "status": "kext",
          "kext": "Radeonized",
          "minMac": "Sequoia",
          "max": "Tahoe",
          "experimental": true,
          "hidden": false
        },
        {
          "id": "rdna3-apu",
          "label": "AMD Radeon 760M/780M (APU Ryzen 7040/8040)",
          "vendor": "amd",
          "deviceId": "15BF",
          "integrated": true,
          "note": "RDNA3 APU: экспериментальный nullarc",
          "platform": "",
          "status": "kext",
          "kext": "NullArc",
          "minMac": "Tahoe",
          "max": "Tahoe",
          "experimental": true,
          "hidden": false
        }
      ]
    },
    {
      "key": "amd",
      "label": "AMD · дискретные",
      "items": [
        {
          "id": "amd",
          "label": "AMD Radeon (iGPU или дискретная)",
          "vendor": "amd",
          "deviceId": "",
          "integrated": false,
          "note": "",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "6fdf",
          "label": "AMD Radeon RX 580 2048SP",
          "vendor": "amd",
          "deviceId": "6FDF",
          "integrated": false,
          "note": "Нет драйвера: патч device-id или правка VBIOS на RX 570",
          "platform": "",
          "status": "patch",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "731f",
          "label": "AMD Radeon RX 5700 XT (Navi 10)",
          "vendor": "amd",
          "deviceId": "731F",
          "integrated": false,
          "note": "Navi 10: нужен agdpmod=pikera",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "66af",
          "label": "AMD Radeon VII (Vega 20)",
          "vendor": "amd",
          "deviceId": "66AF",
          "integrated": false,
          "note": "Vega 20: нативно, SMBIOS iMacPro1,1",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "7340",
          "label": "AMD Radeon RX 5500 XT (Navi 14)",
          "vendor": "amd",
          "deviceId": "7340",
          "integrated": false,
          "note": "Navi 14: macOS 10.15.4+",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73bf",
          "label": "AMD Radeon RX 6800 / 6800 XT / 6900 XT (Navi 21)",
          "vendor": "amd",
          "deviceId": "73BF",
          "integrated": false,
          "note": "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73df",
          "label": "AMD Radeon RX 6700 / 6750 XT (Navi 22)",
          "vendor": "amd",
          "deviceId": "73DF",
          "integrated": false,
          "note": "Navi 22: NootRX, нужен agdpmod=pikera",
          "platform": "",
          "status": "kext",
          "kext": "NootRX",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73ff",
          "label": "AMD Radeon RX 6600 / 6650 XT (Navi 23)",
          "vendor": "amd",
          "deviceId": "73FF",
          "integrated": false,
          "note": "Navi 23: NootRX, нужен agdpmod=pikera",
          "platform": "",
          "status": "kext",
          "kext": "NootRX",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73ef",
          "label": "AMD Radeon RX 6650 XT / 6700S / 6800S (Navi 23)",
          "vendor": "amd",
          "deviceId": "73EF",
          "integrated": false,
          "note": "Navi 23: NootRX, нужен agdpmod=pikera",
          "platform": "",
          "status": "kext",
          "kext": "NootRX",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73e3",
          "label": "AMD Radeon PRO W6600 (Navi 23)",
          "vendor": "amd",
          "deviceId": "73E3",
          "integrated": false,
          "note": "Navi 23: NootRX, нужен agdpmod=pikera",
          "platform": "",
          "status": "kext",
          "kext": "NootRX",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73a5",
          "label": "AMD Radeon RX 6950 XT (Navi 21)",
          "vendor": "amd",
          "deviceId": "73A5",
          "integrated": false,
          "note": "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "73a3",
          "label": "AMD Radeon PRO W6800 (Navi 21)",
          "vendor": "amd",
          "deviceId": "73A3",
          "integrated": false,
          "note": "Navi 21: нативно с macOS 12.1, нужен agdpmod=pikera",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "67df",
          "label": "AMD Radeon RX 470 / 480 / 570 / 580 / 590 (Polaris 10/20)",
          "vendor": "amd",
          "deviceId": "67DF",
          "integrated": false,
          "note": "Нативно. Вариант 2048SP (6FDF) — только прошивка VBIOS",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "67ff",
          "label": "AMD Radeon RX 550 / 560 (Polaris 11, Baffin)",
          "vendor": "amd",
          "deviceId": "67FF",
          "integrated": false,
          "note": "Нативно (Baffin); Lexa-варианты требуют спуф на Baffin",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "67c4",
          "label": "AMD Radeon Pro WX 7100 (Polaris 10)",
          "vendor": "amd",
          "deviceId": "67C4",
          "integrated": false,
          "note": "Нативно",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "67c7",
          "label": "AMD Radeon Pro WX 5100 (Polaris 10)",
          "vendor": "amd",
          "deviceId": "67C7",
          "integrated": false,
          "note": "Нативно",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "67e3",
          "label": "AMD Radeon Pro WX 4100 (Polaris 11)",
          "vendor": "amd",
          "deviceId": "67E3",
          "integrated": false,
          "note": "Нативно",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "687f",
          "label": "AMD Radeon RX Vega 56 / 64 (Vega 10)",
          "vendor": "amd",
          "deviceId": "687F",
          "integrated": false,
          "note": "Нативно; SMBIOS iMacPro1,1",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "6861",
          "label": "AMD Radeon Pro WX 9100 (Vega 10)",
          "vendor": "amd",
          "deviceId": "6861",
          "integrated": false,
          "note": "Нативно; SMBIOS iMacPro1,1",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        },
        {
          "id": "6868",
          "label": "AMD Radeon Pro WX 8200 (Vega 10)",
          "vendor": "amd",
          "deviceId": "6868",
          "integrated": false,
          "note": "Нативно; SMBIOS iMacPro1,1",
          "platform": "",
          "status": "native",
          "kext": "",
          "minMac": "",
          "max": "Tahoe",
          "experimental": false,
          "hidden": false
        }
      ]
    },
    {
      "key": "unsupported",
      "label": "Без драйвера macOS (для предупреждения)",
      "items": [
        {
          "id": "743f",
          "label": "AMD Radeon RX 6400 / 6500 XT (Navi 24)",
          "vendor": "amd",
          "deviceId": "743F",
          "integrated": false,
          "note": "Драйвера нет: macOS не поддерживает Navi 24",
          "platform": "",
          "status": "unsupported",
          "kext": "",
          "minMac": "",
          "max": "none",
          "experimental": false,
          "hidden": true
        },
        {
          "id": "744c",
          "label": "AMD Radeon RX 7900 XTX (Navi 31)",
          "vendor": "amd",
          "deviceId": "744C",
          "integrated": false,
          "note": "Драйвера нет: macOS не поддерживает Navi 31",
          "platform": "",
          "status": "unsupported",
          "kext": "",
          "minMac": "",
          "max": "none",
          "experimental": false,
          "hidden": true
        },
        {
          "id": "7480",
          "label": "AMD Radeon RX 7600 (Navi 33)",
          "vendor": "amd",
          "deviceId": "7480",
          "integrated": false,
          "note": "Драйвера нет: macOS не поддерживает Navi 33",
          "platform": "",
          "status": "unsupported",
          "kext": "",
          "minMac": "",
          "max": "none",
          "experimental": false,
          "hidden": true
        },
        {
          "id": "nvidia",
          "label": "NVIDIA (macOS не поддерживает)",
          "vendor": "nvidia",
          "deviceId": "",
          "integrated": false,
          "note": "Драйверов для macOS нет; карту нужно отключить в BIOS или заменить на AMD.",
          "platform": "",
          "status": "unsupported",
          "kext": "",
          "minMac": "",
          "max": "none",
          "experimental": false,
          "hidden": true
        }
      ]
    }
  ],
  "wifiModels": [
    {
      "id": "none",
      "label": "Нет",
      "family": "none",
      "max": "",
      "bt": "",
      "status": "none",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": ""
    },
    {
      "id": "intel-ax210",
      "label": "Intel AX210",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-ax200",
      "label": "Intel AX200",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-ax201",
      "label": "Intel AX201 (CNVio2 — нужен Intel PCH)",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": true,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4. AX201/AX211/AX411 (CNVio2) требуют Intel PCH."
    },
    {
      "id": "intel-ax211",
      "label": "Intel AX211 (CNVio2 — нужен Intel PCH)",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": true,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4. AX201/AX211/AX411 (CNVio2) требуют Intel PCH."
    },
    {
      "id": "intel-ax411",
      "label": "Intel AX411 (CNVio2 — нужен Intel PCH)",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": true,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4. AX201/AX211/AX411 (CNVio2) требуют Intel PCH."
    },
    {
      "id": "intel-ax101",
      "label": "Intel AX101",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-9560",
      "label": "Intel Wireless-AC 9560",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-9260",
      "label": "Intel Wireless-AC 9260",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-9462",
      "label": "Intel Wireless-AC 9462",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-9461",
      "label": "Intel Wireless-AC 9461",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-8275",
      "label": "Intel Wireless-AC 8275",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-8265",
      "label": "Intel Wireless-AC 8265",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-8260",
      "label": "Intel Wireless-AC 8260",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-7265",
      "label": "Intel Dual Band Wireless-AC 7265",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-7260",
      "label": "Intel Dual Band Wireless-AC 7260",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-3168",
      "label": "Intel Dual Band Wireless-AC 3168",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-3165",
      "label": "Intel Dual Band Wireless-AC 3165",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-3160",
      "label": "Intel Dual Band Wireless-AC 3160",
      "family": "intel",
      "max": "",
      "bt": "intel",
      "status": "kext",
      "kexts": [
        "itlwm",
        "IntelBluetoothFirmware",
        "IntelBTPatcher",
        "BlueToolFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "intel-centrino",
      "label": "Intel Centrino / WiFi Link 1000–6300",
      "family": "intel",
      "max": "",
      "bt": "",
      "status": "kext",
      "kexts": [
        "itlwm"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "itlwm + HeliPort работает на всех версиях; AirportItlwm доступен только до Sonoma 14.4."
    },
    {
      "id": "bcm4360",
      "label": "Broadcom BCM4360 (PCI 14e4:43a0)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94360cd",
      "label": "BCM94360CD (Apple, BT 20702B0)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm943602cdp",
      "label": "BCM943602CDP (Apple, BT 20703A1/20703A2)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94360cs2",
      "label": "BCM94360CS2 (Apple, BT 05ac:821f)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm943602cs",
      "label": "BCM943602CS (Apple, BT 20703A1)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94360cs",
      "label": "BCM94360CS (Apple, BT 20702B0)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94360csax",
      "label": "BCM94360CSAX (Apple, BT 05ac:828c)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94360ng",
      "label": "BCM94360NG (Apple-совместимый)",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "fenvi-t919",
      "label": "Fenvi FV-T919 / FV-HB1200",
      "family": "broadcom",
      "max": "",
      "bt": "native",
      "status": "native",
      "kexts": [],
      "oclp": true,
      "cnvio": false,
      "note": "Нативный Apple AirPort: до Ventura без кекстов; на Sonoma и Sequoia — root patch OCLP Modern Wireless; на Tahoe — отдельный root-патч."
    },
    {
      "id": "bcm94352",
      "label": "BCM94352Z / Dell DW1560",
      "family": "broadcom",
      "max": "",
      "bt": "broadcom",
      "status": "kext",
      "kexts": [
        "AirportBrcmFixup",
        "BlueToolFixup",
        "BrcmPatchRAM3",
        "BrcmFirmwareData"
      ],
      "oclp": true,
      "cnvio": false,
      "note": "Wi-Fi через AirportBrcmFixup; с Sonoma 14+ нужен root patch OCLP."
    },
    {
      "id": "bcm94350",
      "label": "BCM94350ZAE / Dell DW1820A",
      "family": "broadcom",
      "max": "",
      "bt": "broadcom",
      "status": "kext",
      "kexts": [
        "AirportBrcmFixup",
        "BlueToolFixup",
        "BrcmPatchRAM3",
        "BrcmFirmwareData"
      ],
      "oclp": true,
      "cnvio": false,
      "note": "Wi-Fi через AirportBrcmFixup; с Sonoma 14+ нужен root patch OCLP."
    },
    {
      "id": "bcm94331cd",
      "label": "BCM94331CD (до Catalina)",
      "family": "broadcom",
      "max": "Catalina",
      "bt": "native",
      "status": "legacy",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до Catalina; на новых macOS не заведётся."
    },
    {
      "id": "bcm943224",
      "label": "BCM943224HMB / BCM943225HMB (до Catalina)",
      "family": "broadcom",
      "max": "Catalina",
      "bt": "broadcom",
      "status": "legacy",
      "kexts": [
        "AirportBrcmFixup",
        "BlueToolFixup",
        "BrcmPatchRAM3",
        "BrcmFirmwareData"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до Catalina; на новых macOS не заведётся."
    },
    {
      "id": "ar9280",
      "label": "AR9280 (AR5BHB92)",
      "family": "atheros",
      "max": "High Sierra",
      "bt": "",
      "status": "legacy",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до High Sierra; на новых macOS нужна замена."
    },
    {
      "id": "ar9285",
      "label": "AR9285 (AR5BHB95)",
      "family": "atheros",
      "max": "High Sierra",
      "bt": "",
      "status": "legacy",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до High Sierra; на новых macOS нужна замена."
    },
    {
      "id": "ar9287",
      "label": "AR9287 (AR5BHB97)",
      "family": "atheros",
      "max": "High Sierra",
      "bt": "",
      "status": "legacy",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до High Sierra; на новых macOS нужна замена."
    },
    {
      "id": "ar9380",
      "label": "AR9380 (AR5BXB112)",
      "family": "atheros",
      "max": "High Sierra",
      "bt": "",
      "status": "legacy",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Нативно до High Sierra; на новых macOS нужна замена."
    },
    {
      "id": "ar9462",
      "label": "AR9462 / AR9463 (до Mojave)",
      "family": "atheros",
      "max": "Mojave",
      "bt": "",
      "status": "legacy",
      "kexts": [
        "ATH9KFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "До Mojave через ATH9KFixup; на новых macOS нужна замена."
    },
    {
      "id": "ar9485",
      "label": "AR9485 (до Mojave)",
      "family": "atheros",
      "max": "Mojave",
      "bt": "",
      "status": "legacy",
      "kexts": [
        "ATH9KFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "До Mojave через ATH9KFixup; на новых macOS нужна замена."
    },
    {
      "id": "ar9565",
      "label": "AR9565 / AR5B22 (до Mojave)",
      "family": "atheros",
      "max": "Mojave",
      "bt": "",
      "status": "legacy",
      "kexts": [
        "ATH9KFixup"
      ],
      "oclp": false,
      "cnvio": false,
      "note": "До Mojave через ATH9KFixup; на новых macOS нужна замена."
    },
    {
      "id": "mediatek",
      "label": "MediaTek MT7921 / MT7922 / MT7925",
      "family": "unsupported",
      "max": "none",
      "bt": "",
      "status": "unsupported",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Драйвера нет; нужна замена модуля или USB-адаптер."
    },
    {
      "id": "realtek",
      "label": "Realtek RTL8821 / 8822 / 8852",
      "family": "unsupported",
      "max": "none",
      "bt": "",
      "status": "unsupported",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "PCIe-карты не заводятся; только USB-пакет chris1111."
    },
    {
      "id": "qualcomm",
      "label": "Qualcomm Atheros QCA6174 / QCA9377",
      "family": "unsupported",
      "max": "none",
      "bt": "",
      "status": "unsupported",
      "kexts": [],
      "oclp": false,
      "cnvio": false,
      "note": "Штатного драйвера нет; только экспериментальный Ath10kMac."
    }
  ],
  "ethernet": [
    {
      "id": "none",
      "label": "Нет / неизвестно",
      "kext": "",
      "note": ""
    },
    {
      "id": "rtl8111",
      "label": "Realtek RTL8111 / RTL8168",
      "kext": "RealtekRTL8111",
      "note": ""
    },
    {
      "id": "rtl8125",
      "label": "Realtek RTL8125 (2.5G)",
      "kext": "LucyRTL8125Ethernet",
      "note": "Для 2.5GbE используется LucyRTL8125Ethernet."
    },
    {
      "id": "rtl8100",
      "label": "Realtek RTL8100 (Fast Ethernet)",
      "kext": "RealtekRTL8100",
      "note": ""
    },
    {
      "id": "i219",
      "label": "Intel I219-V / I219-LM",
      "kext": "IntelMausiEthernet",
      "note": ""
    },
    {
      "id": "i210",
      "label": "Intel I210-AT",
      "kext": "AppleIGB",
      "note": "До Monterey — AppleIntelI210Ethernet, с Monterey — AppleIGB.",
      "legacyKext": "AppleIntelI210Ethernet"
    },
    {
      "id": "i211",
      "label": "Intel I211-AT",
      "kext": "AppleIGB",
      "note": "До Monterey — AppleIntelI210Ethernet, с Monterey — AppleIGB.",
      "legacyKext": "AppleIntelI210Ethernet"
    },
    {
      "id": "i350",
      "label": "Intel I350",
      "kext": "AppleIGB",
      "note": "AppleIGB рассчитан на Monterey и новее."
    },
    {
      "id": "i225",
      "label": "Intel I225-V (2.5G)",
      "kext": "AppleIGC",
      "note": "Часто требует отключения энергосбережения в BIOS."
    },
    {
      "id": "i226",
      "label": "Intel I226-V (2.5G)",
      "kext": "AppleIGC",
      "note": "Часто требует отключения энергосбережения в BIOS."
    },
    {
      "id": "intel-10g",
      "label": "Intel 10GbE (X520 / X540 / X550 / 82599)",
      "kext": "IntelLucy",
      "note": ""
    },
    {
      "id": "killer",
      "label": "Killer / Atheros E2200 / E2400 / E2500 (AR816x/817x)",
      "kext": "AtherosE2200Ethernet",
      "note": ""
    }
  ],
  "touchpad": [
    {
      "id": "ps2",
      "label": "PS/2"
    },
    {
      "id": "i2c",
      "label": "I2C (VoodooI2C)"
    },
    {
      "id": "none",
      "label": "Нет"
    }
  ],
  "audio": [
    {
      "id": "",
      "label": "Не знаю / не проверял",
      "layout": null,
      "layouts": []
    },
    {
      "id": "AD1884",
      "label": "AD1884",
      "layout": 11,
      "layouts": [
        11
      ]
    },
    {
      "id": "AD1984",
      "label": "AD1984",
      "layout": 11,
      "layouts": [
        11
      ]
    },
    {
      "id": "AD1984A",
      "label": "AD1984A",
      "layout": 11,
      "layouts": [
        11,
        13,
        44
      ]
    },
    {
      "id": "AD1988A",
      "label": "AD1988A",
      "layout": 12,
      "layouts": [
        12
      ]
    },
    {
      "id": "AD1988B",
      "label": "AD1988B",
      "layout": 7,
      "layouts": [
        5,
        7,
        12
      ]
    },
    {
      "id": "AD2000B",
      "label": "AD2000B",
      "layout": 7,
      "layouts": [
        5,
        7
      ]
    },
    {
      "id": "ALC1150",
      "label": "ALC1150",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        99
      ]
    },
    {
      "id": "ALC1200",
      "label": "ALC1200",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        4,
        5,
        7,
        11,
        27,
        28,
        29
      ]
    },
    {
      "id": "ALC1220",
      "label": "ALC1220",
      "layout": 7,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        11,
        13,
        15,
        16,
        17,
        18,
        20,
        21,
        25,
        27,
        28,
        29,
        30,
        34,
        35,
        69,
        98,
        99,
        100
      ]
    },
    {
      "id": "ALC215",
      "label": "ALC215",
      "layout": 18,
      "layouts": [
        18
      ]
    },
    {
      "id": "ALC221",
      "label": "ALC221",
      "layout": 11,
      "layouts": [
        11,
        15,
        88
      ]
    },
    {
      "id": "ALC222",
      "label": "ALC222",
      "layout": 11,
      "layouts": [
        11,
        12
      ]
    },
    {
      "id": "ALC225",
      "label": "ALC225",
      "layout": 28,
      "layouts": [
        28,
        30,
        33,
        90
      ]
    },
    {
      "id": "ALC230",
      "label": "ALC230",
      "layout": 13,
      "layouts": [
        13,
        20
      ]
    },
    {
      "id": "ALC233",
      "label": "ALC233",
      "layout": 13,
      "layouts": [
        3,
        4,
        5,
        13,
        21,
        27,
        28,
        29,
        32,
        33
      ]
    },
    {
      "id": "ALC235",
      "label": "ALC235",
      "layout": 11,
      "layouts": [
        3,
        8,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        20,
        21,
        22,
        24,
        28,
        29,
        33,
        35,
        36,
        37,
        55,
        72,
        88,
        99
      ]
    },
    {
      "id": "ALC236",
      "label": "ALC236",
      "layout": 11,
      "layouts": [
        3,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        23,
        36,
        54,
        55,
        68,
        69,
        99
      ]
    },
    {
      "id": "ALC245",
      "label": "ALC245",
      "layout": 11,
      "layouts": [
        11,
        12,
        13
      ]
    },
    {
      "id": "ALC255",
      "label": "ALC255",
      "layout": 3,
      "layouts": [
        3,
        11,
        12,
        13,
        15,
        17,
        18,
        20,
        21,
        22,
        23,
        27,
        28,
        29,
        30,
        31,
        37,
        66,
        69,
        71,
        80,
        82,
        86,
        89,
        96,
        99,
        100,
        255
      ]
    },
    {
      "id": "ALC256",
      "label": "ALC256",
      "layout": 11,
      "layouts": [
        5,
        11,
        12,
        13,
        14,
        16,
        17,
        19,
        20,
        21,
        22,
        23,
        24,
        28,
        33,
        38,
        41,
        48,
        49,
        56,
        57,
        66,
        67,
        68,
        69,
        70,
        76,
        77,
        88,
        95,
        97,
        99,
        100
      ]
    },
    {
      "id": "ALC257",
      "label": "ALC257",
      "layout": 11,
      "layouts": [
        11,
        18,
        86,
        96,
        97,
        99,
        100,
        101
      ]
    },
    {
      "id": "ALC260",
      "label": "ALC260",
      "layout": 11,
      "layouts": [
        11,
        12
      ]
    },
    {
      "id": "ALC262",
      "label": "ALC262",
      "layout": 7,
      "layouts": [
        7,
        11,
        12,
        13,
        14,
        28,
        66
      ]
    },
    {
      "id": "ALC268",
      "label": "ALC268",
      "layout": 11,
      "layouts": [
        3,
        11
      ]
    },
    {
      "id": "ALC269",
      "label": "ALC269",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        20,
        21,
        22,
        23,
        24,
        25,
        26,
        27,
        28,
        29,
        30,
        32,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        44,
        45,
        47,
        55,
        58,
        66,
        69,
        76,
        77,
        88,
        89,
        91,
        93,
        99,
        100,
        111,
        120,
        127,
        128,
        138,
        188
      ]
    },
    {
      "id": "ALC270",
      "label": "ALC270",
      "layout": 3,
      "layouts": [
        3,
        4,
        21,
        27,
        28
      ]
    },
    {
      "id": "ALC271X",
      "label": "ALC271X",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        20,
        21,
        22,
        23,
        24,
        25,
        26,
        27,
        28,
        29,
        30,
        32,
        33,
        34,
        35,
        36,
        37,
        38,
        39,
        40,
        44,
        45,
        47,
        55,
        58,
        66,
        69,
        76,
        77,
        88,
        89,
        91,
        93,
        99,
        100,
        111,
        120,
        127,
        128,
        138,
        188
      ]
    },
    {
      "id": "ALC272",
      "label": "ALC272",
      "layout": 3,
      "layouts": [
        3,
        12,
        18,
        21
      ]
    },
    {
      "id": "ALC274",
      "label": "ALC274",
      "layout": 11,
      "layouts": [
        11,
        21,
        28,
        35,
        39
      ]
    },
    {
      "id": "ALC275",
      "label": "ALC275",
      "layout": 13,
      "layouts": [
        3,
        13,
        15,
        28
      ]
    },
    {
      "id": "ALC280",
      "label": "ALC280",
      "layout": 11,
      "layouts": [
        3,
        4,
        11,
        13,
        15,
        16,
        17,
        18,
        21
      ]
    },
    {
      "id": "ALC282",
      "label": "ALC282",
      "layout": 13,
      "layouts": [
        3,
        4,
        13,
        21,
        22,
        27,
        28,
        29,
        30,
        41,
        43,
        51,
        69,
        76,
        86,
        127
      ]
    },
    {
      "id": "ALC283",
      "label": "ALC283",
      "layout": 1,
      "layouts": [
        1,
        3,
        11,
        12,
        13,
        15,
        44,
        45,
        66,
        73,
        88
      ]
    },
    {
      "id": "ALC284",
      "label": "ALC284",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "ALC285",
      "label": "ALC285",
      "layout": 11,
      "layouts": [
        11,
        21,
        31,
        33,
        52,
        61,
        66,
        71,
        88
      ]
    },
    {
      "id": "ALC286",
      "label": "ALC286",
      "layout": 11,
      "layouts": [
        3,
        11,
        69
      ]
    },
    {
      "id": "ALC287",
      "label": "ALC287",
      "layout": 11,
      "layouts": [
        11,
        13,
        21
      ]
    },
    {
      "id": "ALC288",
      "label": "ALC288",
      "layout": 13,
      "layouts": [
        3,
        13,
        23
      ]
    },
    {
      "id": "ALC289",
      "label": "ALC289",
      "layout": 11,
      "layouts": [
        11,
        12,
        13,
        15,
        23,
        33,
        68,
        69,
        87,
        93,
        99
      ]
    },
    {
      "id": "ALC290",
      "label": "ALC290",
      "layout": 3,
      "layouts": [
        3,
        4,
        10,
        15,
        28
      ]
    },
    {
      "id": "ALC292",
      "label": "ALC292",
      "layout": 12,
      "layouts": [
        12,
        15,
        18,
        28,
        32,
        55,
        59
      ]
    },
    {
      "id": "ALC293",
      "label": "ALC293",
      "layout": 11,
      "layouts": [
        11,
        28,
        29,
        30,
        31
      ]
    },
    {
      "id": "ALC294",
      "label": "ALC294",
      "layout": 11,
      "layouts": [
        11,
        12,
        13,
        15,
        21,
        22,
        24,
        28,
        44,
        66,
        99
      ]
    },
    {
      "id": "ALC295",
      "label": "ALC295",
      "layout": 3,
      "layouts": [
        1,
        3,
        11,
        13,
        14,
        15,
        21,
        22,
        23,
        24,
        28,
        33,
        69,
        75,
        77
      ]
    },
    {
      "id": "ALC298",
      "label": "ALC298",
      "layout": 11,
      "layouts": [
        3,
        11,
        13,
        15,
        16,
        17,
        21,
        22,
        25,
        28,
        29,
        30,
        32,
        33,
        47,
        66,
        69,
        72,
        94,
        98,
        99
      ]
    },
    {
      "id": "ALC299",
      "label": "ALC299",
      "layout": 21,
      "layouts": [
        21,
        22
      ]
    },
    {
      "id": "ALC3234",
      "label": "ALC3234",
      "layout": 11,
      "layouts": [
        3,
        11,
        12,
        13,
        15,
        17,
        18,
        20,
        21,
        22,
        23,
        27,
        28,
        29,
        30,
        31,
        37,
        66,
        69,
        71,
        80,
        82,
        86,
        89,
        96,
        99,
        100,
        255
      ]
    },
    {
      "id": "ALC3236",
      "label": "ALC3236",
      "layout": 13,
      "layouts": [
        3,
        4,
        5,
        13,
        21,
        27,
        28,
        29,
        32,
        33
      ]
    },
    {
      "id": "ALC3241",
      "label": "ALC3241",
      "layout": 3,
      "layouts": [
        3,
        4,
        10,
        15,
        28
      ]
    },
    {
      "id": "ALC3246",
      "label": "ALC3246",
      "layout": 11,
      "layouts": [
        5,
        11,
        12,
        13,
        14,
        16,
        17,
        19,
        20,
        21,
        22,
        23,
        24,
        28,
        33,
        38,
        41,
        48,
        49,
        56,
        57,
        66,
        67,
        68,
        69,
        70,
        76,
        77,
        88,
        95,
        97,
        99,
        100
      ]
    },
    {
      "id": "ALC3253",
      "label": "ALC3253",
      "layout": 28,
      "layouts": [
        28,
        30,
        33,
        90
      ]
    },
    {
      "id": "ALC623",
      "label": "ALC623",
      "layout": 13,
      "layouts": [
        13,
        21
      ]
    },
    {
      "id": "ALC662",
      "label": "ALC662",
      "layout": 5,
      "layouts": [
        5,
        7,
        11,
        12,
        13,
        15,
        16,
        17,
        18,
        19,
        66
      ]
    },
    {
      "id": "ALC663",
      "label": "ALC663",
      "layout": 3,
      "layouts": [
        3,
        4,
        15,
        28,
        99
      ]
    },
    {
      "id": "ALC665",
      "label": "ALC665",
      "layout": 13,
      "layouts": [
        12,
        13
      ]
    },
    {
      "id": "ALC668",
      "label": "ALC668",
      "layout": 3,
      "layouts": [
        3,
        20,
        27,
        28,
        29
      ]
    },
    {
      "id": "ALC670",
      "label": "ALC670",
      "layout": 12,
      "layouts": [
        12
      ]
    },
    {
      "id": "ALC671",
      "label": "ALC671",
      "layout": 12,
      "layouts": [
        12,
        15,
        16,
        88
      ]
    },
    {
      "id": "ALC700",
      "label": "ALC700",
      "layout": 11,
      "layouts": [
        11,
        22
      ]
    },
    {
      "id": "ALC867",
      "label": "ALC867",
      "layout": 11,
      "layouts": [
        11,
        13
      ]
    },
    {
      "id": "ALC882",
      "label": "ALC882",
      "layout": 7,
      "layouts": [
        5,
        7
      ]
    },
    {
      "id": "ALC883",
      "label": "ALC883",
      "layout": 7,
      "layouts": [
        7,
        20
      ]
    },
    {
      "id": "ALC885",
      "label": "ALC885",
      "layout": 1,
      "layouts": [
        1,
        12,
        13,
        15,
        48,
        50,
        53,
        56,
        58,
        60,
        62,
        63,
        64,
        65,
        67,
        70,
        73,
        74
      ]
    },
    {
      "id": "ALC887",
      "label": "ALC887",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        11,
        12,
        13,
        17,
        18,
        20,
        33,
        40,
        50,
        52,
        53,
        87,
        99
      ]
    },
    {
      "id": "ALC888",
      "label": "ALC888",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        4,
        5,
        7,
        11,
        27,
        28,
        29
      ]
    },
    {
      "id": "ALC889",
      "label": "ALC889",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        11,
        12
      ]
    },
    {
      "id": "ALC891",
      "label": "ALC891",
      "layout": 11,
      "layouts": [
        11,
        13
      ]
    },
    {
      "id": "ALC892",
      "label": "ALC892",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        4,
        5,
        7,
        11,
        12,
        15,
        16,
        17,
        18,
        20,
        21,
        22,
        23,
        28,
        31,
        32,
        66,
        90,
        92,
        97,
        99,
        100
      ]
    },
    {
      "id": "ALC897",
      "label": "ALC897",
      "layout": 11,
      "layouts": [
        11,
        12,
        13,
        21,
        22,
        23,
        31,
        66,
        69,
        77,
        97,
        98,
        99
      ]
    },
    {
      "id": "ALC898",
      "label": "ALC898",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        11,
        13,
        64,
        65,
        66,
        98,
        99,
        101
      ]
    },
    {
      "id": "ALC899",
      "label": "ALC899",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        11,
        13,
        64,
        65,
        66,
        98,
        99,
        101
      ]
    },
    {
      "id": "ALCS1200A",
      "label": "ALCS1200A",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        7,
        11,
        12,
        23,
        31,
        49,
        50,
        51,
        52,
        69
      ]
    },
    {
      "id": "ALCS1220A",
      "label": "ALCS1220A",
      "layout": 1,
      "layouts": [
        1,
        2,
        3,
        5,
        7,
        8,
        11,
        13,
        15,
        20,
        21,
        88,
        89,
        99
      ]
    },
    {
      "id": "CA0132",
      "label": "CA0132",
      "layout": 1,
      "layouts": [
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        9,
        10,
        11,
        12,
        99
      ]
    },
    {
      "id": "CS4206",
      "label": "CS4206",
      "layout": 1,
      "layouts": [
        1,
        3,
        9,
        11,
        13,
        18,
        24,
        28,
        29,
        31,
        32,
        33,
        35,
        39,
        61,
        71,
        75,
        76,
        77,
        78,
        79,
        81,
        84,
        91,
        98,
        99
      ]
    },
    {
      "id": "CS4210",
      "label": "CS4210",
      "layout": 13,
      "layouts": [
        13
      ]
    },
    {
      "id": "CS4213",
      "label": "CS4213",
      "layout": 28,
      "layouts": [
        28
      ]
    },
    {
      "id": "CX11880",
      "label": "CX11880",
      "layout": 15,
      "layouts": [
        15,
        21
      ]
    },
    {
      "id": "CX20561",
      "label": "CX20561",
      "layout": 11,
      "layouts": [
        11
      ]
    },
    {
      "id": "CX20583",
      "label": "CX20583",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "CX20585",
      "label": "CX20585",
      "layout": 13,
      "layouts": [
        3,
        13
      ]
    },
    {
      "id": "CX20588",
      "label": "CX20588",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "CX20590",
      "label": "CX20590",
      "layout": 13,
      "layouts": [
        3,
        12,
        13,
        14,
        28
      ]
    },
    {
      "id": "CX20632",
      "label": "CX20632",
      "layout": 20,
      "layouts": [
        20,
        21,
        23,
        28
      ]
    },
    {
      "id": "CX20641",
      "label": "CX20641",
      "layout": 11,
      "layouts": [
        11,
        13
      ]
    },
    {
      "id": "CX20642",
      "label": "CX20642",
      "layout": 11,
      "layouts": [
        11,
        13
      ]
    },
    {
      "id": "CX20722",
      "label": "CX20722",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "CX20724",
      "label": "CX20724",
      "layout": 13,
      "layouts": [
        3,
        13
      ]
    },
    {
      "id": "CX20751",
      "label": "CX20751",
      "layout": 3,
      "layouts": [
        3,
        21,
        28
      ]
    },
    {
      "id": "CX20752",
      "label": "CX20752",
      "layout": 3,
      "layouts": [
        3,
        21,
        28
      ]
    },
    {
      "id": "CX20753",
      "label": "CX20753",
      "layout": 3,
      "layouts": [
        3,
        14,
        15,
        21
      ]
    },
    {
      "id": "CX20754",
      "label": "CX20754",
      "layout": 3,
      "layouts": [
        3,
        14,
        15,
        21
      ]
    },
    {
      "id": "CX20755",
      "label": "CX20755",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "CX20756",
      "label": "CX20756",
      "layout": 13,
      "layouts": [
        3,
        13
      ]
    },
    {
      "id": "CX20757",
      "label": "CX20757",
      "layout": 3,
      "layouts": [
        3,
        28
      ]
    },
    {
      "id": "CX8050",
      "label": "CX8050",
      "layout": 13,
      "layouts": [
        3,
        13
      ]
    },
    {
      "id": "CX8070",
      "label": "CX8070",
      "layout": 15,
      "layouts": [
        15,
        21
      ]
    },
    {
      "id": "CX8150",
      "label": "CX8150",
      "layout": 21,
      "layouts": [
        21,
        22
      ]
    },
    {
      "id": "CX8200",
      "label": "CX8200",
      "layout": 3,
      "layouts": [
        3,
        15,
        21,
        23,
        80
      ]
    },
    {
      "id": "CX8400",
      "label": "CX8400",
      "layout": 13,
      "layouts": [
        12,
        13,
        14
      ]
    },
    {
      "id": "IDT92HD66C3",
      "label": "IDT92HD66C3",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "IDT92HD71B7X",
      "label": "IDT92HD71B7X",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "IDT92HD73C1X5",
      "label": "IDT92HD73C1X5",
      "layout": 19,
      "layouts": [
        19,
        21
      ]
    },
    {
      "id": "IDT92HD73E1X5",
      "label": "IDT92HD73E1X5",
      "layout": 15,
      "layouts": [
        15
      ]
    },
    {
      "id": "IDT92HD75B2X5",
      "label": "IDT92HD75B2X5",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "IDT92HD75B3X5",
      "label": "IDT92HD75B3X5",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "IDT92HD81B1C5",
      "label": "IDT92HD81B1C5",
      "layout": 11,
      "layouts": [
        3,
        11
      ]
    },
    {
      "id": "IDT92HD81B1X5",
      "label": "IDT92HD81B1X5",
      "layout": 11,
      "layouts": [
        3,
        11,
        12,
        20,
        21,
        28,
        76
      ]
    },
    {
      "id": "IDT92HD87B1",
      "label": "IDT92HD87B1",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "IDT92HD87B2",
      "label": "IDT92HD87B2",
      "layout": 13,
      "layouts": [
        13
      ]
    },
    {
      "id": "IDT92HD90BXX",
      "label": "IDT92HD90BXX",
      "layout": 3,
      "layouts": [
        3,
        12
      ]
    },
    {
      "id": "IDT92HD91BXX",
      "label": "IDT92HD91BXX",
      "layout": 13,
      "layouts": [
        3,
        12,
        13,
        33,
        84
      ]
    },
    {
      "id": "IDT92HD93BXX",
      "label": "IDT92HD93BXX",
      "layout": 12,
      "layouts": [
        12
      ]
    },
    {
      "id": "IDT92HD95",
      "label": "IDT92HD95",
      "layout": 11,
      "layouts": [
        11,
        12,
        14
      ]
    },
    {
      "id": "IDT92HD99BXX",
      "label": "IDT92HD99BXX",
      "layout": 3,
      "layouts": [
        3
      ]
    },
    {
      "id": "STAC9200",
      "label": "STAC9200",
      "layout": 11,
      "layouts": [
        11
      ]
    },
    {
      "id": "STAC9205",
      "label": "STAC9205",
      "layout": 11,
      "layouts": [
        11
      ]
    },
    {
      "id": "STAC9872AK",
      "label": "STAC9872AK",
      "layout": 12,
      "layouts": [
        12
      ]
    },
    {
      "id": "VT1705",
      "label": "VT1705",
      "layout": 21,
      "layouts": [
        21
      ]
    },
    {
      "id": "VT1802",
      "label": "VT1802",
      "layout": 3,
      "layouts": [
        3,
        33,
        35,
        65
      ]
    },
    {
      "id": "VT2020",
      "label": "VT2020",
      "layout": 7,
      "layouts": [
        5,
        7,
        9,
        13
      ]
    },
    {
      "id": "VT2021",
      "label": "VT2021",
      "layout": 7,
      "layouts": [
        5,
        7,
        9,
        13
      ]
    }
  ],
  "chipsets": [
    {
      "id": "intel_z68",
      "label": "Intel Z68",
      "vendor": "intel",
      "socket": "LGA1155",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 2xxx/3xxx (Sandy/Ivy Bridge)",
      "note": "HD 3000 без драйвера — нужна дискретная AMD/NVIDIA; NVRAM эмулируется OpenCore",
      "quirks": [
        "NVRAM: OpenCore",
        "SSDT-EC"
      ]
    },
    {
      "id": "intel_z77",
      "label": "Intel Z77",
      "vendor": "intel",
      "socket": "LGA1155",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 3xxx (Ivy Bridge)",
      "note": "HD 4000 работает; NVRAM не нативный — эмулируется OpenCore",
      "quirks": [
        "NVRAM: OpenCore",
        "SSDT-EC"
      ]
    },
    {
      "id": "intel_h97",
      "label": "Intel H97",
      "vendor": "intel",
      "socket": "LGA1150",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 4xxx/5xxx (Haswell/Broadwell)",
      "note": "HD 4600 работает; NVRAM эмулируется",
      "quirks": [
        "NVRAM: OpenCore",
        "SSDT-PLUG"
      ]
    },
    {
      "id": "intel_z97",
      "label": "Intel Z97",
      "vendor": "intel",
      "socket": "LGA1150",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 4xxx/5xxx (Haswell/Broadwell)",
      "note": "HD 4600 работает; NVRAM эмулируется, разгон доступен",
      "quirks": [
        "NVRAM: OpenCore",
        "SSDT-PLUG"
      ]
    },
    {
      "id": "intel_h110",
      "label": "Intel H110",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 6xxx (Skylake)",
      "note": "HD 530 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b150",
      "label": "Intel B150",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 6xxx (Skylake)",
      "note": "HD 530 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_h170",
      "label": "Intel H170",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 6xxx (Skylake)",
      "note": "HD 530 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_z170",
      "label": "Intel Z170",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 6xxx (Skylake)",
      "note": "HD 530 работает; NVRAM нативный, разгон",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b250",
      "label": "Intel B250",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 7xxx (Kaby Lake)",
      "note": "HD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_h270",
      "label": "Intel H270",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 7xxx (Kaby Lake)",
      "note": "HD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_z270",
      "label": "Intel Z270",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 7xxx (Kaby Lake)",
      "note": "HD 630 работает; NVRAM нативный, разгон",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_h310",
      "label": "Intel H310",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный, но на H310 мало USB-портов и нет разгона — для macOS достаточно",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b360",
      "label": "Intel B360",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b365",
      "label": "Intel B365",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный, удобен для Windows 7/10 в мультизагрузке",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_h370",
      "label": "Intel H370",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_z370",
      "label": "Intel Z370",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный, разгон CPU/RAM",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_z390",
      "label": "Intel Z390",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 8–9 gen",
      "note": "UHD 630 работает; NVRAM нативный, самый распространённый чипсет для Coffee Lake",
      "quirks": [
        "USB-карта обязательна",
        "NVRAM нативный"
      ]
    },
    {
      "id": "intel_h410",
      "label": "Intel H410",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10 gen",
      "note": "UHD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b460",
      "label": "Intel B460",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10 gen",
      "note": "UHD 630 работает; NVRAM нативный, памяти выше 2666 MT/s нет — на macOS не мешает",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_h470",
      "label": "Intel H470",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10 gen",
      "note": "UHD 630 работает; NVRAM нативный",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_z490",
      "label": "Intel Z490",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10 gen",
      "note": "UHD 630 работает; NVRAM нативный, разгон",
      "quirks": [
        "USB-карта обязательна",
        "Resizable BAR выключать"
      ]
    },
    {
      "id": "intel_h510",
      "label": "Intel H510",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10–11 gen",
      "note": "На 11 gen iGPU без драйвера — нужна дискретная AMD; на 10 gen UHD 630 работает",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_b560",
      "label": "Intel B560",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10–11 gen",
      "note": "На 11 gen iGPU без драйвера — нужна дискретная AMD; Resizable BAR выключать",
      "quirks": [
        "Resizable BAR: Disabled"
      ]
    },
    {
      "id": "intel_h570",
      "label": "Intel H570",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10–11 gen",
      "note": "На 11 gen iGPU без драйвера — нужна дискретная AMD",
      "quirks": [
        "Resizable BAR: Disabled"
      ]
    },
    {
      "id": "intel_z590",
      "label": "Intel Z590",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 10–11 gen",
      "note": "Rocket Lake: iGPU UHD 750 без драйвера, вывод только через AMD dGPU; на 10 gen работает UHD 630",
      "quirks": [
        "Resizable BAR: Disabled",
        "agdpmod=pikera для Navi"
      ]
    },
    {
      "id": "intel_h610",
      "label": "Intel H610",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–13 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild обязателен; iGPU UHD 730/770 без драйвера — нужна дискретная AMD",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo"
      ]
    },
    {
      "id": "intel_b660",
      "label": "Intel B660",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–13 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild; iGPU без драйвера — нужна AMD dGPU",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo"
      ]
    },
    {
      "id": "intel_h670",
      "label": "Intel H670",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–13 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild; iGPU без драйвера",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo"
      ]
    },
    {
      "id": "intel_z690",
      "label": "Intel Z690",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–13 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild; iGPU без драйвера — нужна AMD dGPU, Resizable BAR выключать",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo",
        "Resizable BAR: Disabled"
      ]
    },
    {
      "id": "intel_b760",
      "label": "Intel B760",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–14 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild; iGPU без драйвера",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo"
      ]
    },
    {
      "id": "intel_z790",
      "label": "Intel Z790",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–14 gen",
      "note": "Гибридные ядра: CpuTopologyRebuild; iGPU без драйвера — нужна AMD dGPU",
      "quirks": [
        "Kernel: ProvideCurrentCpuInfo",
        "Resizable BAR: Disabled"
      ]
    },
    {
      "id": "intel_x79",
      "label": "Intel X79",
      "vendor": "intel",
      "socket": "LGA2011",
      "platform": "hedt",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Core i7-39xx/49xx (Sandy/Ivy Bridge-E), Xeon E5 v1–v2",
      "note": "Без AVX2: потолок Monterey 12 (Ventura+ не поддерживается); часто нужен npci=0x2000, SSDT-UNC и CpuTscSync; SMBIOS MacPro6,1",
      "quirks": [
        "npci=0x2000",
        "SSDT-UNC",
        "CpuTscSync"
      ]
    },
    {
      "id": "intel_x99",
      "label": "Intel X99",
      "vendor": "intel",
      "socket": "LGA2011-3",
      "platform": "hedt",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Core i7 Haswell-E / Broadwell-E, Xeon E5 v3–v4",
      "note": "Нет iGPU; часто нужен npci=0x2000, SSDT-UNC и CPU-PM; SMBIOS MacPro6,1",
      "quirks": [
        "npci=0x2000",
        "SSDT-UNC",
        "CPU-PM",
        "CpuTscSync"
      ]
    },
    {
      "id": "intel_x299",
      "label": "Intel X299",
      "vendor": "intel",
      "socket": "LGA2066",
      "platform": "hedt",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Core i9 Skylake-X / Cascade Lake-X",
      "note": "Нет iGPU; CpuTscSync и SMBIOS iMacPro1,1 или MacPro7,1",
      "quirks": [
        "CpuTscSync",
        "AppleMCEReporterDisabler для двух сокетов"
      ]
    },
    {
      "id": "intel_w480",
      "label": "Intel W480",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon W-1200/1300",
      "note": "Как Z490, но с Xeon: iGPU нет у части моделей — проверяйте вывод",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_w580",
      "label": "Intel W580",
      "vendor": "intel",
      "socket": "LGA1200",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon W-1300",
      "note": "Rocket Lake-эра: iGPU нет, нужна дискретная AMD",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_hm370",
      "label": "Intel HM370",
      "vendor": "intel",
      "socket": "BGA1151",
      "platform": "laptop",
      "group": "Intel · ноутбуки",
      "cpu": "Core 8–9 gen U/H",
      "note": "Тачпад через VoodooI2C, сон — SSDT-GPRW; Wi-Fi Intel через itlwm",
      "quirks": [
        "SSDT-PNLF",
        "SSDT-GPRW",
        "VoodooI2C"
      ]
    },
    {
      "id": "intel_hm470",
      "label": "Intel HM470",
      "vendor": "intel",
      "socket": "BGA1200",
      "platform": "laptop",
      "group": "Intel · ноутбуки",
      "cpu": "Core 10 gen U/H",
      "note": "Как HM370; на части ноутбуков нужен XhciPortLimit до Monterey",
      "quirks": [
        "SSDT-PNLF",
        "USB-карта"
      ]
    },
    {
      "id": "intel_hm570",
      "label": "Intel HM570",
      "vendor": "intel",
      "socket": "BGA1200",
      "platform": "laptop",
      "group": "Intel · ноутбуки",
      "cpu": "Core 11 gen U/H",
      "note": "Iris Xe без нативного драйвера — WhateverXe; без него нужна внешняя AMD",
      "quirks": [
        "WhateverXe",
        "SSDT-PNLF"
      ]
    },
    {
      "id": "intel_hm670",
      "label": "Intel HM670",
      "vendor": "intel",
      "socket": "BGA1700",
      "platform": "laptop",
      "group": "Intel · ноутбуки",
      "cpu": "Core 12–13 gen U/H",
      "note": "Гибридные ядра и Iris Xe: CpuTopologyRebuild + WhateverXe",
      "quirks": [
        "CpuTopologyRebuild",
        "WhateverXe"
      ]
    },
    {
      "id": "amd_a320",
      "label": "AMD A320",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 1000–3000",
      "note": "AMD-патчи ядра обязательны; iGPU APU — только NootedRed на поддерживаемых APU",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_b350",
      "label": "AMD B350",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 1000–2000",
      "note": "AMD-патчи; NVRAM зависит от платы — чаще работает",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_x370",
      "label": "AMD X370",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 1000–2000",
      "note": "AMD-патчи; лучший выбор для Zen 1",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_b450",
      "label": "AMD B450",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 2000–5000",
      "note": "AMD-патчи; на B450 обычно нужен SSDT-CPUR только для B550/A520 — здесь нет",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_x470",
      "label": "AMD X470",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 2000–5000",
      "note": "AMD-патчи; стабильная база для Zen+ и Zen 2",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_a520",
      "label": "AMD A520",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 3000–5000",
      "note": "AMD-патчи и SSDT-CPUR; без разгона",
      "quirks": [
        "AMD kernel patches",
        "SSDT-CPUR"
      ]
    },
    {
      "id": "amd_b550",
      "label": "AMD B550",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 3000–5000",
      "note": "AMD-патчи и SSDT-CPUR; iGPU APU (5600G/5700G) через NootedRed",
      "quirks": [
        "AMD kernel patches",
        "SSDT-CPUR",
        "NootedRed для APU"
      ]
    },
    {
      "id": "amd_x570",
      "label": "AMD X570",
      "vendor": "amd",
      "socket": "AM4",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 3000–5000",
      "note": "AMD-патчи; чипсет с активным охлаждением, USB-карта обязательна",
      "quirks": [
        "AMD kernel patches",
        "USB-карта"
      ]
    },
    {
      "id": "amd_b650",
      "label": "AMD B650",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000–9000",
      "note": "AMD-патчи; iGPU Raphael без драйвера — нужна дискретная AMD",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_b650e",
      "label": "AMD B650E",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000–9000",
      "note": "Как B650, PCIe 5.0 на слот видеокарты",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_x670",
      "label": "AMD X670",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000–9000",
      "note": "AMD-патчи; два чипсета, больше USB-контроллеров — карта портов важна",
      "quirks": [
        "AMD kernel patches",
        "USB-карта"
      ]
    },
    {
      "id": "amd_x670e",
      "label": "AMD X670E",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000–9000",
      "note": "Как X670, плюс PCIe 5.0 для GPU и SSD",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_trx40",
      "label": "AMD TRX40",
      "vendor": "amd",
      "socket": "sTRX4",
      "platform": "hedt",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "Ryzen Threadripper 3000",
      "note": "AMD-патчи; iGPU нет; много USB — карта портов обязательна",
      "quirks": [
        "AMD kernel patches",
        "USB-карта"
      ]
    },
    {
      "id": "amd_wrx80",
      "label": "AMD WRX80",
      "vendor": "amd",
      "socket": "sWRX8",
      "platform": "workstation",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "Threadripper PRO 3000/5000",
      "note": "AMD-патчи; iGPU нет; серверные платы часто требуют npci=0x2000",
      "quirks": [
        "AMD kernel patches",
        "npci=0x2000"
      ]
    },
    {
      "id": "intel_h770",
      "label": "Intel H770",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core 12–14 gen",
      "note": "UHD 770 работает; NVRAM нативный, разгона нет — для macOS достаточно",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_w680",
      "label": "Intel W680",
      "vendor": "intel",
      "socket": "LGA1700",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Core 12–14 gen, Xeon E-2400",
      "note": "UHD 770 работает, ECC и vPro; хорошая плата для рабочей станции",
      "quirks": [
        "USB-карта обязательна",
        "NVRAM: нативный"
      ]
    },
    {
      "id": "intel_c232",
      "label": "Intel C232",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon E3-1200 v5/v6, Core 6–7 gen",
      "note": "Как Z170/Z270, но под Xeon E3: ECC; USB-карта обязательна",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_c236",
      "label": "Intel C236",
      "vendor": "intel",
      "socket": "LGA1151",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon E3-1200 v5/v6, Core 6–7 gen",
      "note": "Как C232, но с большим числом линий; ECC; USB-карта обязательна",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_c242",
      "label": "Intel C242",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon E-2100/E-2200 (Coffee Lake)",
      "note": "Как C246: UHD 630 у Core, у Xeon iGPU нет — нужна дискретная AMD",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_c246",
      "label": "Intel C246",
      "vendor": "intel",
      "socket": "LGA1151v2",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon E-2100/2200, Core 8–9 gen",
      "note": "UHD 630 работает; ECC, но iGPU у Xeon отключён — нужна дискретная AMD",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "intel_c621",
      "label": "Intel C621",
      "vendor": "intel",
      "socket": "LGA3647",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon Scalable 1–2 gen",
      "note": "iGPU нет; нужны патчи Xeon и npci=0x2000, ECC работает",
      "quirks": [
        "npci=0x2000",
        "SSDT-PLUG"
      ]
    },
    {
      "id": "intel_c622",
      "label": "Intel C622",
      "vendor": "intel",
      "socket": "LGA3647",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon Scalable 1–2 gen (Cascade Lake-SP)",
      "note": "Как C621: iGPU нет; есть сообщественный опыт на Cascade Lake, Tahoe не подтверждён; npci=0x2000, ECC",
      "quirks": [
        "npci=0x2000",
        "SSDT-PLUG"
      ]
    },
    {
      "id": "intel_c624",
      "label": "Intel C624",
      "vendor": "intel",
      "socket": "LGA4189",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon Scalable 3 gen (Ice Lake-SP / Cooper Lake)",
      "note": "iGPU нет; публичных подтверждённых сборок под macOS нет — не рекомендуется",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "intel_c422",
      "label": "Intel C422",
      "vendor": "intel",
      "socket": "LGA2066",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon W-2100/2200",
      "note": "iGPU нет; плата под Xeon W — нужна дискретная AMD, ECC",
      "quirks": [
        "SSDT-PLUG"
      ]
    },
    {
      "id": "intel_w790",
      "label": "Intel W790",
      "vendor": "intel",
      "socket": "LGA4677",
      "platform": "workstation",
      "group": "Intel · HEDT и рабочие станции",
      "cpu": "Xeon W-2400/3400",
      "note": "macOS не поддерживает Sapphire Rapids — только экспериментально; iGPU нет",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "intel_z890",
      "label": "Intel Z890",
      "vendor": "intel",
      "socket": "LGA1851",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core Ultra 200 (Arrow Lake)",
      "note": "macOS не поддерживает Arrow Lake: только экспериментально, iGPU без драйвера",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "intel_b860",
      "label": "Intel B860",
      "vendor": "intel",
      "socket": "LGA1851",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core Ultra 200 (Arrow Lake)",
      "note": "macOS не поддерживает Arrow Lake: только экспериментально, iGPU без драйвера, нужна дискретная AMD",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "intel_h810",
      "label": "Intel H810",
      "vendor": "intel",
      "socket": "LGA1851",
      "platform": "desktop",
      "group": "Intel · настольные",
      "cpu": "Core Ultra 200 (Arrow Lake)",
      "note": "macOS не поддерживает Arrow Lake: только экспериментально, iGPU без драйвера, нужна дискретная AMD",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "intel_hm770",
      "label": "Intel HM770",
      "vendor": "intel",
      "socket": "BGA1700",
      "platform": "laptop",
      "group": "Intel · ноутбуки",
      "cpu": "Core 13–14 gen HX",
      "note": "UHD работает, но дискретная NVIDIA в ноутбуках без драйвера — нужен режим dGPU off",
      "quirks": [
        "USB-карта обязательна"
      ]
    },
    {
      "id": "amd_a620",
      "label": "AMD A620",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000/8000/9000",
      "note": "AMD-патчи; разгона нет, iGPU RDNA2 только через NootedRed (не все модели)",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_b840",
      "label": "AMD B840",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000/9000",
      "note": "AMD-патчи; PCIe 3.0 и без разгона CPU — публичных подтверждённых сборок нет, гарантий нет",
      "quirks": [
        "AMD kernel patches"
      ]
    },
    {
      "id": "amd_b850",
      "label": "AMD B850",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000/8000/9000 (Zen 4/Zen 5)",
      "note": "AMD-патчи; подтверждено сборками Ryzen 9000 (Sequoia); при USB4/Thunderbolt проверьте карту портов",
      "quirks": [
        "AMD kernel patches",
        "USB-карта обязательна"
      ]
    },
    {
      "id": "amd_x870",
      "label": "AMD X870",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000/8000/9000",
      "note": "AMD-патчи; USB4 обязателен — проверьте USB-карту после сборки",
      "quirks": [
        "AMD kernel patches",
        "USB-карта обязательна"
      ]
    },
    {
      "id": "amd_x870e",
      "label": "AMD X870E",
      "vendor": "amd",
      "socket": "AM5",
      "platform": "desktop",
      "group": "AMD · настольные",
      "cpu": "Ryzen 7000/8000/9000",
      "note": "AMD-патчи; два чипсета и USB4 — больше контроллеров, чем драйверов macOS",
      "quirks": [
        "AMD kernel patches",
        "USB-карта обязательна"
      ]
    },
    {
      "id": "amd_x399",
      "label": "AMD X399",
      "vendor": "amd",
      "socket": "sTR4",
      "platform": "hedt",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "Threadripper 1000/2000",
      "note": "AMD-патчи для HEDT; iGPU нет, часто нужен npci=0x2000",
      "quirks": [
        "AMD kernel patches",
        "npci=0x2000"
      ]
    },
    {
      "id": "amd_trx50",
      "label": "AMD TRX50",
      "vendor": "amd",
      "socket": "sTR5",
      "platform": "hedt",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "Threadripper 7000",
      "note": "Zen 4 вне поддержки AMD Vanilla (до Zen 3) — загрузка не гарантирована",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "amd_wrx90",
      "label": "AMD WRX90",
      "vendor": "amd",
      "socket": "sTR5",
      "platform": "workstation",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "Threadripper PRO 7000/9000 (Zen 4/Zen 5)",
      "note": "iGPU нет; подтверждённых сборок под macOS нет — не рекомендуется",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "amd_sp3",
      "label": "AMD SP3",
      "vendor": "amd",
      "socket": "SP3",
      "platform": "workstation",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "EPYC 7001/7002/7003 (Naples/Rome/Milan, Zen 1–3)",
      "note": "iGPU нет; публичных подтверждённых сборок под macOS нет — не рекомендуется",
      "quirks": [
        "не рекомендуется"
      ]
    },
    {
      "id": "amd_sp5",
      "label": "AMD SP5",
      "vendor": "amd",
      "socket": "SP5",
      "platform": "workstation",
      "group": "AMD · HEDT и рабочие станции",
      "cpu": "EPYC 9004/9005 (Genoa/Turin, Zen 4/Zen 5)",
      "note": "iGPU нет; публичных подтверждённых сборок под macOS нет — не рекомендуется",
      "quirks": [
        "не рекомендуется"
      ]
    }
  ],
  "smbiosSupport": {
    "MacBookPro9,1": {
      "low": 0,
      "high": 2
    },
    "MacBookPro16,4": {
      "low": 2,
      "high": 7
    },
    "Macmini5,3": {
      "low": 0,
      "high": 0
    },
    "Macmini6,2": {
      "low": 0,
      "high": 2
    },
    "Macmini7,1": {
      "low": 0,
      "high": 4
    },
    "Macmini8,1": {
      "low": 1,
      "high": 7
    },
    "MacBookPro8,1": {
      "low": 0,
      "high": 0
    },
    "MacBookPro9,2": {
      "low": 0,
      "high": 2
    },
    "MacBookPro11,1": {
      "low": 0,
      "high": 3
    },
    "MacBookPro12,1": {
      "low": 0,
      "high": 4
    },
    "MacBookPro13,1": {
      "low": 0,
      "high": 5
    },
    "MacBookPro14,1": {
      "low": 0,
      "high": 5
    },
    "MacBookPro15,2": {
      "low": 1,
      "high": 7
    },
    "MacBookPro16,1": {
      "low": 2,
      "high": 8
    },
    "MacBookPro16,2": {
      "low": 2,
      "high": 8
    },
    "iMac10,1": {
      "low": 0,
      "high": 0
    },
    "iMac12,2": {
      "low": 0,
      "high": 0
    },
    "iMac16,2": {
      "low": 0,
      "high": 4
    },
    "iMac13,1": {
      "low": 0,
      "high": 2
    },
    "iMac14,2": {
      "low": 0,
      "high": 2
    },
    "iMac15,1": {
      "low": 0,
      "high": 3
    },
    "iMac17,1": {
      "low": 0,
      "high": 4
    },
    "iMac18,3": {
      "low": 0,
      "high": 5
    },
    "iMac19,1": {
      "low": 1,
      "high": 7
    },
    "iMac20,1": {
      "low": 2,
      "high": 8
    },
    "iMac20,2": {
      "low": 2,
      "high": 8
    },
    "iMacPro1,1": {
      "low": 0,
      "high": 7
    },
    "MacPro7,1": {
      "low": 2,
      "high": 8
    }
  },
  "thunderbolt": {
    "controllers": [
      {
        "id": "ctrl:titan-ridge",
        "key": "titan-ridge",
        "label": "Titan Ridge (JHL7540 / JHL7440 / JHL7340, Thunderbolt 3)",
        "name": "Titan Ridge (JHL7540 / JHL7440 / JHL7340, Thunderbolt 3)",
        "status": "native",
        "ids": [
          "15e7",
          "15e8",
          "15e9",
          "15ea",
          "15eb",
          "15ec",
          "15ef",
          "15f0"
        ],
        "ru": "Titan Ridge работает в macOS; для hot-plug нужен SSDT под root port. JHL7540 — хост, JHL7440/JHL7340 — мостовые/док-варианты. Для видео нужен кабель DP → «DP IN» карты; в BIOS Security Level = Disabled, GPIO Force PWR = On."
      },
      {
        "id": "ctrl:alpine-ridge",
        "key": "alpine-ridge",
        "label": "Alpine Ridge (JHL6540 / JHL6340 / JHL6240, Thunderbolt 3)",
        "name": "Alpine Ridge (JHL6540 / JHL6340 / JHL6240, Thunderbolt 3)",
        "status": "native",
        "ids": [
          "15bf",
          "15c0",
          "15c1",
          "15d2",
          "15d3",
          "15d4",
          "15d9",
          "15da"
        ],
        "ru": "Alpine Ridge работает, но Dortania предупреждает: hot-plug и сон нестабильны (возможны kernel panic и отказ USB-C после сна). Hot-plug требует SSDT; без него устройства видны только при загрузке с подключённым устройством. JHL6240 (Alpine Ridge LP) — 15bf/15c0/15c1."
      },
      {
        "id": "ctrl:maple-ridge",
        "key": "maple-ridge",
        "label": "Maple Ridge (JHL8540, Thunderbolt 4)",
        "name": "Maple Ridge (JHL8540, Thunderbolt 4)",
        "status": "cold",
        "ids": [
          "1133",
          "1134",
          "1135",
          "1136",
          "1137",
          "1138"
        ],
        "ru": "Thunderbolt 4 в macOS: работает холодная загрузка с подключённым устройством, hot-plug обычно нет. Дерево шины требует правки прошивки карты."
      },
      {
        "id": "ctrl:goshen-ridge",
        "key": "goshen-ridge",
        "label": "Goshen Ridge (JHL8440, Thunderbolt 4 hub)",
        "name": "Goshen Ridge (JHL8440, Thunderbolt 4 hub)",
        "status": "unknown",
        "ids": [
          "0b26"
        ],
        "ru": "Goshen Ridge — хаб/периферия Thunderbolt 4, а не хост; поддержка в macOS не подтверждена. 15c0/15c1 — это Alpine Ridge LP, не Goshen Ridge."
      },
      {
        "id": "ctrl:light-ridge",
        "key": "light-ridge",
        "label": "Light Ridge (Thunderbolt 1)",
        "name": "Light Ridge (Thunderbolt 1)",
        "status": "legacy",
        "ids": [
          "1513"
        ],
        "ru": "Thunderbolt 1 (Light Ridge): драйверы Apple оставались в системе, но для OpenCore это отдельный старый сценарий без подтверждённых сборок."
      },
      {
        "id": "ctrl:cactus-ridge",
        "key": "cactus-ridge",
        "label": "Cactus Ridge DSL3510 / DSL3310 (Thunderbolt 1)",
        "name": "Cactus Ridge DSL3510 / DSL3310 (Thunderbolt 1)",
        "status": "legacy",
        "ids": [
          "1547",
          "1548"
        ],
        "ru": "Cactus Ridge (DSL3510/DSL3310, Thunderbolt 1, 2012): старые платы расширения; поддержка ограничена старыми macOS, в OpenCore не подтверждена."
      },
      {
        "id": "ctrl:falcon-ridge",
        "key": "falcon-ridge",
        "label": "Falcon Ridge DSL5520 (Thunderbolt 2)",
        "name": "Falcon Ridge DSL5520 (Thunderbolt 2)",
        "status": "legacy",
        "ids": [
          "156c",
          "156d"
        ],
        "ru": "Falcon Ridge (DSL5520, Thunderbolt 2, 2013): отдельного решения для Hackintosh не описано; считать не подтверждённым."
      },
      {
        "id": "ctrl:barlow-ridge",
        "key": "barlow-ridge",
        "label": "Barlow Ridge (JHL9580/JHL9540/JHL9480/JHL9440, Thunderbolt 5)",
        "name": "Barlow Ridge (JHL9580/JHL9540/JHL9480/JHL9440, Thunderbolt 5)",
        "status": "unsupported",
        "ids": [
          "5781",
          "5784",
          "5786",
          "57a4"
        ],
        "ru": "Thunderbolt 5 (Barlow Ridge): официальных подтверждений работы в macOS и Hackintosh нет — не рассчитывайте на поддержку."
      }
    ],
    "cards": [
      {
        "id": "card:gc-titan-ridge",
        "key": "gc-titan-ridge",
        "label": "Gigabyte GC-TITAN RIDGE (Rev. 2.0)",
        "vendor": "Gigabyte",
        "name": "GC-TITAN RIDGE (Rev. 2.0)",
        "controller": "titan-ridge",
        "generation": "tb3",
        "status": "verified",
        "ru": "Titan Ridge (JHL7540), 2× TB3 Type-C, DP IN. Нужны слот PCIe x4, Thunderbolt header (THB_C), кабель DP IN от видеокарты, SSDT под root port (есть в utopia-team/Thunderbolt), BIOS Security Level = Disabled и GPIO Force PWR = On. Часто требуется прошивка NVM."
      },
      {
        "id": "card:gc-alpine-ridge",
        "key": "gc-alpine-ridge",
        "label": "Gigabyte GC-ALPINE RIDGE (Rev. 2.0)",
        "vendor": "Gigabyte",
        "name": "GC-ALPINE RIDGE (Rev. 2.0)",
        "controller": "alpine-ridge",
        "generation": "tb3",
        "status": "compatible",
        "ru": "Alpine Ridge (JHL6540), TB3. Нужны THB_C (или перемычка пинов 3–5), DP IN, SSDT и часто прошивка NVM. Как и все Alpine Ridge, hot-plug и сон нестабильны."
      },
      {
        "id": "card:asus-thunderboltex-3",
        "key": "asus-thunderboltex-3",
        "label": "ASUS ThunderboltEX 3",
        "vendor": "ASUS",
        "name": "ThunderboltEX 3",
        "controller": "alpine-ridge",
        "generation": "tb3",
        "status": "compatible",
        "ru": "Alpine Ridge (JHL6540), TB3. Требует TB header ASUS (TB_HEADER) и DP IN; работает ограниченно, hot-plug через SSDT. Есть прошивки NVM18 (Rev B) и NVM26 (Rev C)."
      },
      {
        "id": "card:asrock-tb3-aic",
        "key": "asrock-tb3-aic",
        "label": "ASRock Thunderbolt 3 AIC R2.0",
        "vendor": "ASRock",
        "name": "Thunderbolt 3 AIC R2.0",
        "controller": "alpine-ridge",
        "generation": "tb3",
        "status": "compatible",
        "ru": "Alpine Ridge (JHL6540), 2× TB3 Type-C, DP IN + mDP IN, TBT header. Совместимость зависит от платы ASRock с Thunderbolt header; как Alpine Ridge — ограниченная стабильность сна и hot-plug."
      },
      {
        "id": "card:gc-maple-ridge",
        "key": "gc-maple-ridge",
        "label": "Gigabyte GC-MAPLE RIDGE (Rev. 1.0)",
        "vendor": "Gigabyte",
        "name": "GC-MAPLE RIDGE (Rev. 1.0)",
        "controller": "maple-ridge",
        "generation": "tb4",
        "status": "experimental",
        "ru": "Maple Ridge (JHL8540), Thunderbolt 4, 2× TB4 Type-C, DP 1.4, PD до 97 Вт. Нужны THB_C и DP IN; hot-plug требует SSDT. Экспериментально: macOS видит контроллер с Big Sur+, но полной гарантии нет."
      }
    ],
    "boards": [
      {
        "id": "board:gigabyte_z390_designare",
        "key": "gigabyte_z390_designare",
        "label": "Gigabyte Z390 DESIGNARE",
        "vendor": "Gigabyte",
        "name": "Z390 DESIGNARE",
        "chipset": "intel_z390",
        "socket": "LGA1151",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Titan Ridge (JHL7540)",
        "status": "verified",
        "ssdt": "SSDT-Z390-DESIGNARE-TB3HP-V4.aml",
        "ru": "Встроенный Thunderbolt 3 (Titan Ridge, JHL7540). Известная Hackintosh-плата: SSDT и прошивка NVM из utopia-team/Thunderbolt; замените RPxx в SSDT под свой root port, в BIOS Security Level = Disabled. Для видео — DisplayPort IN от видеокарты."
      },
      {
        "id": "board:gigabyte_z490_vision_d",
        "key": "gigabyte_z490_vision_d",
        "label": "Gigabyte Z490 VISION D",
        "vendor": "Gigabyte",
        "name": "Z490 VISION D",
        "chipset": "intel_z490",
        "socket": "LGA1200",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Titan Ridge",
        "status": "verified",
        "ssdt": "SSDT-Gigabyte-Z490-Vision-D-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (Titan Ridge), 2× TB3 Type-C. Есть SSDT для платы и прошивка NVM (Vision D); hot-plug требует SSDT под свой root port, в BIOS Security Level = Disabled."
      },
      {
        "id": "board:gigabyte_b550_vision_d",
        "key": "gigabyte_b550_vision_d",
        "label": "Gigabyte B550 VISION D",
        "vendor": "Gigabyte",
        "name": "B550 VISION D",
        "chipset": "amd_b550",
        "socket": "AM4",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Titan Ridge",
        "status": "verified",
        "ssdt": "SSDT-Gigabyte-B550-Vision-D-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (Titan Ridge) на AM4. Есть SSDT для платы; на AMD Thunderbolt работает через AppleVTD, поэтому VT-d должен быть включён, а DisableIoMapper — выключен."
      },
      {
        "id": "board:gigabyte_x299x_designare_10g",
        "key": "gigabyte_x299x_designare_10g",
        "label": "Gigabyte X299X DESIGNARE 10G",
        "vendor": "Gigabyte",
        "name": "X299X DESIGNARE 10G",
        "chipset": "intel_x299",
        "socket": "LGA2066",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Thunderbolt 3 (точная модель не подтверждена)",
        "status": "compatible",
        "ssdt": "SSDT-Gigabyte-Designare-X299X-10G-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (2× Type-C, 2× DisplayPort In) на X299. Есть SSDT для платы; точный контроллер на спецификации не указан — проверьте фактический PCI ID через сканер."
      },
      {
        "id": "board:asrock_z390_phantom_itx_ac",
        "key": "asrock_z390_phantom_itx_ac",
        "label": "ASRock Z390 Phantom Gaming-ITX/ac",
        "vendor": "ASRock",
        "name": "Z390 Phantom Gaming-ITX/ac",
        "chipset": "intel_z390",
        "socket": "LGA1151",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Thunderbolt 3 (точная модель не подтверждена)",
        "status": "compatible",
        "ssdt": "SSDT-ASRock-Z390-Z370-ITX-ac-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (1× Type-C), Mini-ITX. Есть общий SSDT для Z390/Z370 ITX/ac (упоминается и Fatal1ty Z370 Gaming-ITX/ac); контроллер проверьте по PCI ID. Hot-plug требует SSDT."
      },
      {
        "id": "board:asrock_z490_phantom_itx_tb3",
        "key": "asrock_z490_phantom_itx_tb3",
        "label": "ASRock Z490 Phantom Gaming-ITX/TB3",
        "vendor": "ASRock",
        "name": "Z490 Phantom Gaming-ITX/TB3",
        "chipset": "intel_z490",
        "socket": "LGA1200",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Titan Ridge LP (15e7)",
        "status": "compatible",
        "ssdt": "SSDT-ASRock-Z490-ITX-ac-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (1× Type-C), Mini-ITX на Z490. По README utopia-team используется Titan Ridge LP (device ID 15e7); есть SSDT для платы и прошивка NVM."
      },
      {
        "id": "board:asus_proart_z490_creator_10g",
        "key": "asus_proart_z490_creator_10g",
        "label": "ASUS ProArt Z490-CREATOR 10G",
        "vendor": "ASUS",
        "name": "ProArt Z490-CREATOR 10G",
        "chipset": "intel_z490",
        "socket": "LGA1200",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Thunderbolt 3 (точная модель не подтверждена)",
        "status": "compatible",
        "ssdt": "SSDT-ASUS-Z490-ProArt-Creator-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (2× Type-C) на Z490. Есть SSDT для платы; точный контроллер на спецификации не подтверждён — проверьте PCI ID. Hot-plug и сон требуют SSDT и настройки BIOS."
      },
      {
        "id": "board:gigabyte_z390_aorus_xtreme",
        "key": "gigabyte_z390_aorus_xtreme",
        "label": "Gigabyte Z390 AORUS XTREME",
        "vendor": "Gigabyte",
        "name": "Z390 AORUS XTREME",
        "chipset": "intel_z390",
        "socket": "LGA1151",
        "thunderbolt": "Thunderbolt 3",
        "controller": "Intel Titan Ridge",
        "status": "compatible",
        "ssdt": "SSDT-Gigabyte-Z390-AORUS-Xtreme-TB3.aml",
        "ru": "Встроенный Thunderbolt 3 (2× Type-C) на Z390. Есть SSDT для платы и прошивка NVM (Z390 AORUS XTREME NVM33); hot-plug требует SSDT."
      }
    ],
    "requirements": [
      {
        "key": "controller",
        "text": "Контроллер Thunderbolt на самой плате или совместимая PCIe-карта"
      },
      {
        "key": "header",
        "text": "Разъём Thunderbolt header (THB_C/TBT) — обязателен для карт расширения"
      },
      {
        "key": "bios",
        "text": "Поддержка контроллера в BIOS: Security Level = Disabled, GPIO Force PWR = On"
      },
      {
        "key": "pcie",
        "text": "Свободный слот PCIe x4 (не только x16/PEG) и свободные линии PCIe"
      },
      {
        "key": "dp_in",
        "text": "DisplayPort IN от видеокарты — для вывода изображения через Thunderbolt-порт"
      },
      {
        "key": "acpi",
        "text": "ACPI/SSDT под свой root port (RPxx), например из utopia-team/Thunderbolt"
      },
      {
        "key": "hotplug_sleep",
        "text": "Hot-plug и сон: Alpine Ridge проблемный, обычно нужен компромисс (SSDT, отключение TB в BIOS или загрузка с подключённым устройством)"
      },
      {
        "key": "devices",
        "text": "Внешние накопители, док-станции, аудиоинтерфейсы и мониторы — проверять отдельно после настройки шины"
      }
    ]
  }
};

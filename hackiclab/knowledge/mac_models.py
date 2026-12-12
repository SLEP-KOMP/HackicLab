"""Модели Mac, которые мы выдаём как SMBIOS: железо и последняя macOS.

Зачем таблица: пользователь видит «SMBIOS: iMac19,1» и не понимает, почему
именно эта модель и до какой системы она доживает. Здесь лежат год, CPU,
GPU и последняя поддерживаемая macOS — этого достаточно, чтобы объяснить
выбор и сразу показать потолок.

Источники (проверено 2026-12):
* Apple Support, «macOS Tahoe 26 is compatible with these computers» (122867)
  и «macOS Sequoia is compatible with these computers» (120282) — списки
  моделей для текущих систем;
* Apple Support, архивные списки Big Sur/Monterey/Ventura/Sonoma — границы
  поддержки старых моделей (Monterey: iMac Late 2015+, Big Sur: iMac 2014+,
  MacBook Pro Late 2013+);
* Dortania, OpenCore Install Guide, раздел SMBIOS — какие модели принято
  выбирать под какое железо;
* каталог моделей OpCore-Simplify (BSD-3, © 2024 lzhoang2601) — сверка
  «поколение → модель → последняя Darwin».

Правило: если сомневаешься в границе поддержки — ставь более старую macOS.
Ошибка в сторону «новее» даёт неподдерживаемую модель, а это не загрузка.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MacModel:
    name: str       # SMBIOS-идентификатор: iMac19,1
    title: str      # человеческое имя модели
    year: int
    kind: str       # laptop / desktop / hedt / workstation
    cpu: str
    gpu: str
    low: str        # первая macOS с этой моделью
    high: str       # последняя macOS, где модель ещё есть в списке Apple
    note: str = ""


MAC_MODELS: tuple[MacModel, ...] = (
    MacModel("MacBookPro9,1", "MacBook Pro 15″ (середина 2012)", 2012,
             "laptop", "Intel Core i7 (Ivy Bridge)", "Intel HD Graphics 4000 "
             "и NVIDIA GT 650M", "Mountain Lion", "Catalina",
             "Optimus: дискретная NVIDIA в macOS не работает."),
    MacModel("MacBookPro16,4", "MacBook Pro 13″ (2020, 4 × Thunderbolt)", 2020,
             "laptop", "Intel Core i5/i7 (Comet Lake)",
             "Intel UHD Graphics 630", "Catalina", "Sequoia", ""),

    # --- Mac mini: SMBIOS для мини-ПК (NUC, DeskMini, Beelink и т.п.) ---
    MacModel("Macmini5,3", "Mac mini (середина 2011)", 2011, "mini",
             "Intel Core i5/i7 (Sandy Bridge)",
             "Intel HD Graphics 3000 и AMD Radeon HD 6630M",
             "Lion", "High Sierra"),
    MacModel("Macmini6,2", "Mac mini (конец 2012)", 2012, "mini",
             "Intel Core i5/i7 (Ivy Bridge)", "Intel HD Graphics 4000",
             "Mountain Lion", "Catalina"),
    MacModel("Macmini7,1", "Mac mini (конец 2014)", 2014, "mini",
             "Intel Core i5/i7 (Haswell)", "Intel Iris Graphics 5100",
             "Yosemite", "Monterey"),
    MacModel("Macmini8,1", "Mac mini (2018)", 2018, "mini",
             "Intel Core i3/i5/i7 (Coffee Lake)", "Intel UHD Graphics 630",
             "Mojave", "Sequoia",
             "В Tahoe не входит: Intel-мини остались на Sequoia."),

    # --- ноутбуки ---
    MacModel("MacBookPro8,1", "MacBook Pro 13″ (начало 2011)", 2011, "laptop",
             "Intel Core i5/i7 (Sandy Bridge)", "Intel HD 3000",
             "High Sierra", "High Sierra"),
    MacModel("MacBookPro9,2", "MacBook Pro 13″ (середина 2012)", 2012, "laptop",
             "Intel Core i5/i7 (Ivy Bridge)", "Intel HD 4000",
             "Mountain Lion", "Catalina"),
    MacModel("MacBookPro11,1", "MacBook Pro 13″ Retina (конец 2013)", 2013, "laptop",
             "Intel Core i5/i7 (Haswell)", "Intel Iris 5100",
             "Mavericks", "Big Sur"),
    MacModel("MacBookPro12,1", "MacBook Pro 13″ (начало 2015)", 2015, "laptop",
             "Intel Core i5/i7 (Broadwell)", "Intel Iris 6100",
             "Yosemite", "Monterey"),
    MacModel("MacBookPro13,1", "MacBook Pro 13″ (2016, два порта TB3)", 2016,
             "laptop", "Intel Core i5/i7 (Skylake)", "Intel Iris 540",
             "Sierra", "Ventura"),
    MacModel("MacBookPro14,1", "MacBook Pro 13″ (2017, два порта TB3)", 2017,
             "laptop", "Intel Core i5/i7 (Kaby Lake)", "Intel Iris Plus 640",
             "Sierra", "Ventura"),
    MacModel("MacBookPro15,2", "MacBook Pro 13″ (2018, четыре порта TB3)", 2018,
             "laptop", "Intel Core i5/i7 (Coffee Lake)", "Intel Iris Plus 655",
             "Mojave", "Sequoia"),
    MacModel("MacBookPro16,1", "MacBook Pro 16″ (2019)", 2019, "laptop",
             "Intel Core i7/i9 (Coffee Lake-H)", "AMD Radeon Pro 5300M/5500M",
             "Catalina", "Tahoe"),
    MacModel("MacBookPro16,2", "MacBook Pro 13″ (2020, четыре порта TB3)", 2020,
             "laptop", "Intel Core i5/i7 (Ice Lake)", "Intel Iris Plus",
             "Catalina", "Tahoe"),

    # --- настольные iMac ---
    MacModel("iMac10,1", "iMac 21.5″/27″ (конец 2009)", 2009, "desktop",
             "Intel Core 2 Duo (Wolfdale)", "NVIDIA GeForce 9400M/ATI Radeon HD 4670",
             "Snow Leopard", "High Sierra"),
    MacModel("iMac12,2", "iMac 27″ (середина 2011)", 2011, "desktop",
             "Intel Core i5/i7 (Sandy Bridge)", "AMD Radeon HD 6770M/6970M",
             "Lion", "High Sierra"),
    MacModel("iMac16,2", "iMac Retina 4K 21.5″ (конец 2015)", 2015, "desktop",
             "Intel Core i5/i7 (Broadwell)", "Intel Iris Pro Graphics 6200",
             "El Capitan", "Monterey"),
    MacModel("iMac13,1", "iMac 21.5″ (конец 2012)", 2012, "desktop",
             "Intel Core i5/i7 (Ivy Bridge)", "NVIDIA GeForce GT 640M/650M",
             "Mountain Lion", "Catalina"),
    MacModel("iMac14,2", "iMac 27″ (конец 2013)", 2013, "desktop",
             "Intel Core i5/i7 (Haswell)", "NVIDIA GeForce GTX 755M/775M",
             "Mavericks", "Catalina"),
    MacModel("iMac15,1", "iMac Retina 5K 27″ (конец 2014)", 2014, "desktop",
             "Intel Core i5/i7 (Haswell)", "AMD Radeon R9 M290X/M295X",
             "Yosemite", "Big Sur"),
    MacModel("iMac17,1", "iMac Retina 5K 27″ (2015)", 2015, "desktop",
             "Intel Core i5/i7 (Skylake)", "AMD Radeon R9 M380/M390/M395",
             "El Capitan", "Monterey"),
    MacModel("iMac18,3", "iMac Retina 5K 27″ (2017)", 2017, "desktop",
             "Intel Core i5/i7 (Kaby Lake)", "AMD Radeon Pro 570/575/580",
             "Sierra", "Ventura"),
    MacModel("iMac19,1", "iMac Retina 5K 27″ (2019)", 2019, "desktop",
             "Intel Core i5/i9 (Coffee Lake)", "AMD Radeon Pro 570X/580X",
             "Mojave", "Sequoia"),
    MacModel("iMac20,1", "iMac Retina 5K 27″ (2020)", 2020, "desktop",
             "Intel Core i5/i7/i9 (Comet Lake)", "AMD Radeon Pro 5300/5500 XT",
             "Catalina", "Tahoe"),
    MacModel("iMac20,2", "iMac Retina 5K 27″ (2020, топ)", 2020, "desktop",
             "Intel Core i7/i9 (Comet Lake)", "AMD Radeon Pro 5700/5700 XT",
             "Catalina", "Tahoe"),

    # --- рабочие станции ---
    MacModel("iMacPro1,1", "iMac Pro (2017)", 2017, "workstation",
             "Intel Xeon W (Skylake-W)", "AMD Radeon Pro Vega 56/64",
             "High Sierra", "Sequoia"),
    MacModel("MacPro7,1", "Mac Pro (2019)", 2019, "hedt",
             "Intel Xeon W (Cascade Lake-W)", "AMD Radeon Pro 580X/Vega II",
             "Catalina", "Tahoe"),
)

#: Идентификатор -> модель.
BY_NAME: dict[str, MacModel] = {model.name: model for model in MAC_MODELS}


def get(name: str) -> MacModel | None:
    """Модель по SMBIOS-идентификатору («iMac19,1»)."""
    return BY_NAME.get((name or "").strip())


def last_macos(name: str) -> str:
    """Последняя macOS модели; пустая строка, если модель неизвестна."""
    model = get(name)
    return model.high if model is not None else ""


def summary(name: str, english: bool = False) -> str:
    """Короткая подпись для строки SMBIOS: модель, железо и потолок macOS."""
    model = get(name)
    if model is None:
        return ""
    # В названии модели год уже есть («Mac Pro (2019)») — второй раз не пишем.
    label = model.title if str(model.year) in model.title \
        else f"{model.title} ({model.year})"
    if english:
        return f"Apple model: {label} · last macOS {model.high}"
    # «Модель Apple» снимает путаницу «почему Intel, если у меня AMD»:
    # SMBIOS — это всегда настоящий Mac, а не ярлык нашего процессора.
    return f"Модель Apple: {label} · {model.cpu} · до {model.high}"

"""Диапазоны macOS для SMBIOS-моделей, которые мы выдаём.

Модель обязана существовать в выбранной macOS: iMac19,1 не появится в
High Sierra, а iMacPro1,1 не «доживает» до Tahoe (iMac Pro 2017 есть в
Sequoia, но уже вычеркнут из списка Tahoe). Таблица — только те
модели, которые встречаются в SMBIOS_MAP/_AMD_DESKTOP_SMBIOS; сверять с
официальными списками Apple при добавлении новых.

Golden Gate (27) здесь не встречается ни у одной модели: система ставится
только на Apple Silicon, Intel-модели (и MacPro7,1 в том числе) в ней
отсутствуют. Поэтому потолок у всех — Tahoe, а подробности для пользователя
пишет ``mac_range``.
"""

from __future__ import annotations

from .mac_models import MAC_MODELS

#: Модель -> (первая macOS, последняя macOS). Источник — knowledge/mac_models.
SUPPORT: dict[str, tuple[str, str]] = {
    model.name: (model.low, model.high) for model in MAC_MODELS
}

#: Порядок версий: индекс = «новее».
ORDER: tuple[str, ...] = (
    "Mountain Lion", "Mavericks", "Yosemite", "El Capitan", "Sierra",
    "High Sierra", "Mojave", "Catalina", "Big Sur", "Monterey",
    "Ventura", "Sonoma", "Sequoia", "Tahoe", "Golden Gate",
)


def _bare(name: str) -> str:
    return (name or "").replace("macOS ", "").strip()


def index_of(name: str) -> int:
    bare = _bare(name)
    return ORDER.index(bare) if bare in ORDER else -1


def support(model: str) -> tuple[str, str] | None:
    """Диапазон модели или None, если модели нет в таблице."""
    return SUPPORT.get(model or "")


#: Поколение Intel -> модель MacBook Pro той же поры.
_LAPTOP: dict[int, str] = {
    1: "MacBookPro8,1", 2: "MacBookPro8,1", 3: "MacBookPro9,2",
    4: "MacBookPro11,1", 5: "MacBookPro12,1", 6: "MacBookPro13,1",
    7: "MacBookPro14,1", 8: "MacBookPro15,2", 9: "MacBookPro16,1",
    10: "MacBookPro16,2", 11: "MacBookPro16,1", 12: "MacBookPro16,1",
    13: "MacBookPro16,1", 14: "MacBookPro16,1", 15: "MacBookPro16,1",
}


#: Поколение Intel -> модели iMac той же поры, от новой к старой: первая,
#: которая держит целевую macOS, и выигрывает (Haswell на Big Sur — iMac15,1,
#: а не iMac14,2, который остался на Catalina).
_DESKTOP: dict[int, tuple[str, ...]] = {
    0: ("iMac10,1",), 1: ("iMac10,1",), 2: ("iMac12,2",),
    3: ("iMac13,1",), 4: ("iMac15,1", "iMac14,2"),
    5: ("iMac16,2",), 6: ("iMac17,1",), 7: ("iMac18,3",),
    8: ("iMac19,1",), 9: ("iMac19,1",), 10: ("iMac20,2", "iMac20,1"),
}


#: Поколение Intel -> модель Mac mini той же поры. Мини-ПК (NUC, DeskMini,
#: Beelink) выдают себя за Mac mini: у них та же компоновка и нет dGPU.
_MINI: dict[int, tuple[str, ...]] = {
    2: ("Macmini5,3",), 3: ("Macmini6,2",),
    4: ("Macmini7,1",), 5: ("Macmini7,1",),
    6: ("Macmini7,1",), 7: ("Macmini7,1",),
    8: ("Macmini8,1",), 9: ("Macmini8,1",), 10: ("Macmini8,1",),
}


def supports(model: str, macos: str) -> bool:
    """Поддерживает ли модель указанную macOS (неизвестная модель — да).

    Разрыв в списке версий — это отсутствие модели в этой системе, а не
    «поддерживается»: иначе iMacPro1,1 считался бы живым в Golden Gate.
    """
    rng = support(model)
    if rng is None:
        return True
    need = index_of(macos)
    if need < 0:
        return True
    lo, hi = index_of(rng[0]), index_of(rng[1])
    if hi < 0:
        # Неизвестный потолок (модель новее нашего списка версий) — не спорим.
        return True
    if lo < 0:
        # Модель вышла до Mountain Lion (Lion, Snow Leopard): нижняя граница
        # просто вне нашего списка, а не «любая версия подходит».
        lo = 0
    return lo <= need <= hi


def pick(candidates: list[str], macos: str) -> str:
    """Первая модель из списка, которая держит нужную macOS; иначе последняя."""
    for model in candidates:
        if supports(model, macos):
            return model
    return candidates[-1] if candidates else ""


def suggest_for(profile, macos: str = "") -> str:
    """Рекомендуемая модель SMBIOS под профиль железа и целевую macOS.

    Логика простая и объяснимая: ноутбуки — MacBookPro16,x, HEDT — iMacPro1,1
    или MacPro7,1, настольные AMD и системы с дискретной картой — MacPro7,1,
    а Intel без dGPU получает iMac по поколению. Финальную проверку делает
    :func:`supports`: если выбранная модель не держит целевой macOS, берётся
    MacPro7,1 — самый долгоживущий вариант.
    """
    if profile is None:
        return pick(["MacPro7,1", "iMac19,1"], macos)
    cpu = getattr(profile, "cpu", None)
    vendor = str(getattr(cpu, "vendor", "") or "").lower()
    generation = int(getattr(cpu, "generation", 0) or 0)
    codename = str(getattr(cpu, "codename", "") or "").lower()
    platform = str(getattr(profile, "platform", "") or "desktop").lower()
    has_dgpu = getattr(profile, "dgpu", None) is not None

    if platform == "laptop":
        # Ноутбук по поколению: 2014 год не должен притворяться MacBook Pro
        # 2019-го, иначе на Big Sur получится модель, которой там не было.
        base = _LAPTOP.get(generation, "MacBookPro16,1")
        if vendor == "amd":
            base = "MacBookPro16,2"
    elif platform == "workstation" or "skylake-x" in codename:
        base = "MacPro7,1" if has_dgpu else "iMacPro1,1"
    elif platform == "mini" and vendor != "amd":
        # Сначала Mac mini своего поколения, затем iMac (если машина тянет
        # macOS новее, чем эта модель), и только потом MacPro7,1.
        candidates = (_MINI.get(generation, ()) + _DESKTOP.get(generation, ())
                      + ("MacPro7,1",))
        base = pick(list(candidates), macos) if macos else candidates[0]
    elif vendor == "amd":
        base = "MacPro7,1"
    elif has_dgpu and generation >= 10:
        # Старому десктопу с дискретной картой нужен iMac его поры: MacPro7,1
        # появился только в Catalina и в High Sierra его просто нет.
        base = "MacPro7,1"
    else:
        base = pick(list(_DESKTOP.get(generation, ("MacPro7,1",))), macos)
    if supports(base, macos):
        return base
    return pick(["MacPro7,1", "iMac20,1", "iMac19,1", "iMacPro1,1"], macos)

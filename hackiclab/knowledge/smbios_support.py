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

#: Модель -> (минимальная macOS, максимальная macOS).
SUPPORT: dict[str, tuple[str, str]] = {
    "MacBookPro8,1": ("High Sierra", "High Sierra"),
    "MacBookPro9,2": ("High Sierra", "Catalina"),
    "MacBookPro11,1": ("High Sierra", "Catalina"),
    "MacBookPro12,1": ("High Sierra", "Monterey"),
    "MacBookPro13,1": ("High Sierra", "Ventura"),
    "MacBookPro14,1": ("High Sierra", "Ventura"),
    "MacBookPro15,2": ("Mojave", "Sequoia"),
    "MacBookPro16,1": ("Catalina", "Tahoe"),
    "MacBookPro16,2": ("Catalina", "Tahoe"),
    "iMac13,1": ("High Sierra", "Catalina"),
    "iMac14,2": ("High Sierra", "Catalina"),
    "iMac15,1": ("High Sierra", "Monterey"),
    "iMac17,1": ("High Sierra", "Monterey"),
    "iMac18,3": ("High Sierra", "Ventura"),
    "iMac19,1": ("Mojave", "Sequoia"),
    "iMac20,1": ("Catalina", "Tahoe"),
    "iMacPro1,1": ("High Sierra", "Sequoia"),
    "MacPro7,1": ("Catalina", "Tahoe"),
}

#: Порядок версий: индекс = «новее».
ORDER: tuple[str, ...] = (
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
    if lo < 0 or hi < 0:
        return True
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
        base = "MacBookPro16,2" if vendor == "amd" else "MacBookPro16,1"
    elif platform == "workstation" or "skylake-x" in codename:
        base = "MacPro7,1" if has_dgpu else "iMacPro1,1"
    elif vendor == "amd" or has_dgpu:
        base = "MacPro7,1"
    else:
        base = {
            10: "iMac20,1",
            9: "iMac19,1",
            8: "iMac19,1",
            7: "iMac18,3",
            6: "iMac17,1",
        }.get(generation, "MacPro7,1")
    if supports(base, macos):
        return base
    return pick(["MacPro7,1", "iMac20,1", "iMac19,1", "iMacPro1,1"], macos)

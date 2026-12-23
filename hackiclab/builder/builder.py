"""Оркестратор сборки EFI: связывает загрузку, генерацию конфига и раскладку.

Основной класс EFIBuilder — высокоуровневый конвейер сборки целевой папки EFI.
"""

from __future__ import annotations

import os
import plistlib
import shutil
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Optional

from ..knowledge import netboot
from ..knowledge.kexts import select_kexts, smbios_model_for
from ..knowledge.ssdt_logics import required_ssdts
from ..scanner.models import HardwareProfile
from .config_gen import BuildOptions, _patch_on, generate_config_plist
from .efi_layout import EFIBuildResult, EFILayout
from .fetcher import GitHubFetcher, download_asset
from .smbios_gen import SMBIOSData, generate_smbios
from .ssdt_factory import SSDTFactory, compile_dsl, find_iasl, irq_conflict_devices

#: Сетевой стек для OpenNetworkBoot. Порядок важен: протоколы (SNP/MNP/IP/
#: UDP/TCP/DNS/HTTP/TLS) регистрируются раньше самого плагина загрузки.
#: Список строится в ``knowledge/netboot.py`` по выбранному режиму.
_NETWORK_BOOT_DRIVERS = netboot.drivers(netboot.NetbootConfig(enabled=True))


def netboot_config(options):
    """Конфигурация сетевой загрузки из настроек сборки (или None)."""
    cfg = getattr(options, "netboot", None)
    if cfg is not None and getattr(cfg, "enabled", False):
        return cfg
    # Старый флаг: сборки и сохранённые профили до переезда в «Админ».
    if getattr(options, "network_boot", False):
        return netboot.NetbootConfig(enabled=True)
    return None


def want_drivers(options) -> list:
    """UEFI-драйверы, которые кладём в EFI/OC/Drivers.

    ResetNvram/ToggleSip — штатные точки меню OpenCore: сброс NVRAM и
    переключение SIP без правки config.plist вручную. OpenCanopy (графическое
    меню) подключается отдельно, потому что требует EFI/OC/Resources.
    """
    names = ["OpenRuntime.efi", "OpenHfsPlus.efi",
             "ResetNvramEntry.efi", "ToggleSipEntry.efi"]
    if getattr(options, "dual_boot", "") in ("linux", "both"):
        names.append("OpenLinuxBoot.efi")
    if getattr(options, "gui_picker", False):
        names.append("OpenCanopy.efi")
    if getattr(options, "audio_dxe", False):
        names.append("AudioDxe.efi")
    cfg = netboot_config(options)
    if cfg is not None:
        names.extend(netboot.drivers(cfg))
    return names


def kext_bundle_ok(folder: Path) -> bool:
    """Целый ли kext: объявленный исполняемый файл реально лежит внутри.

    Копирование/распаковка могут оборваться, и папка останется с одним
    ``Info.plist``. Такой кекст нельзя писать в config.plist: OpenCore получит
    пустой ``ExecutablePath``, а ocvalidate — ошибку.
    """
    info = folder / "Contents" / "Info.plist"
    if not info.is_file():
        return False
    try:
        data = plistlib.loads(info.read_bytes())
    except Exception:
        return False
    exe = str(data.get("CFBundleExecutable") or "")
    if not exe:
        return True
    return (folder / "Contents" / "MacOS" / exe).is_file()


@dataclass
class BuildPlan:
    profile: HardwareProfile
    options: BuildOptions = None              # type: ignore[assignment]
    smbios: Optional[SMBIOSData] = None
    kext_names: list = field(default_factory=list)
    ssdt_names: list = field(default_factory=list)
    target_dir: Path = None                   # type: ignore[assignment]

    def __post_init__(self):
        if self.options is None:
            self.options = BuildOptions()
        if getattr(self.options, "audio_dxe", None) is None:
            from .config_gen import _want_audio
            self.options.audio_dxe = _want_audio(self.options, self.profile)
        if self.smbios is None:
            model = self.options.smbios_model or smbios_model_for(
                self.profile, self.options.target_macos)
            self.smbios = generate_smbios(model)
        if not self.kext_names:
            for e in select_kexts(self.profile, self.options.wifi_kext_mode,
                                  target_macos=self.options.target_macos):
                self.kext_names.append(e.name)


class EFIBuilder:
    """Выполняет сборку EFI по плану."""

    OPEN_CORE_REPO = "acidanthera/OpenCorePkg"

    def __init__(self, plan: BuildPlan, on_progress=None):
        self.plan = plan
        self.log: list[str] = []
        self.on_progress = on_progress
        self._last_percent = 0

    def _log(self, msg: str):
        self.log.append(msg)

    def _step(self, percent: int, msg: str):
        """Пишет шаг в журнал и сразу отдаёт его с процентом в интерфейс."""
        self._log(msg)
        # прогресс не должен идти назад: карточка с яблоком показывает проценты
        value = max(0, min(100, int(percent)))
        if value < self._last_percent:
            value = self._last_percent
        self._last_percent = value
        if self.on_progress is not None:
            try:
                self.on_progress(value, msg)
            except Exception:
                pass

    def _netboot_arguments(self) -> dict | None:
        """``Arguments`` для OpenNetworkBoot.efi (только когда он включён)."""
        cfg = netboot_config(self.plan.options)
        if cfg is None:
            return None
        args = netboot.driver_arguments(cfg)
        if not args:
            return None
        return {netboot.PLUGIN: args}

    def fetch_open_core(self, dest: Path) -> Optional[Path]:
        """Скачивает и распаковывает релиз OpenCorePkg. Возвращает путь к OpenCore.efi."""
        release = GitHubFetcher.latest_release(self.OPEN_CORE_REPO)
        if not release:
            self._log("OpenCore: не удалось получить релиз")
            return None
        zip_asset = GitHubFetcher.find_asset(release, ".zip")
        if not zip_asset:
            self._log("OpenCore: не найден zip")
            return None
        name = zip_asset.get("name")
        if not name:
            self._log("OpenCore: у zip-ассета нет имени")
            return None
        zip_path = download_asset(release, name, dest, cache_name="opencore")
        if not zip_path:
            return None
        extract = dest / "opencore_extracted"
        if extract.exists():
            shutil.rmtree(str(extract), ignore_errors=True)
        # извлечение zip
        try:
            with zipfile.ZipFile(str(zip_path)) as z:
                z.extractall(str(extract))
        except Exception as e:
            self._log(f"OpenCore: распаковка не удалась: {e}")
            return None
        return extract

    def build(self, target_dir: Optional[Path] = None) -> EFIBuildResult:
        """Главный метод сборки: структура + реальное скачивание OpenCore/kext."""
        target = target_dir or self.plan.target_dir
        if target is None:
            return EFIBuildResult(root=Path(), ok=False, errors=["нет целевой папки"])
        target = Path(target)
        target.mkdir(parents=True, exist_ok=True)

        layout = EFILayout(target)
        layout.create()
        res = EFIBuildResult(root=target, ok=True)
        self._step(2, f"Целевая папка: {target}")

        # --- Реальное скачивание компонентов ---
        from .downloader import Downloader
        dl = Downloader()
        tmp = target / ".downloads"
        tmp.mkdir(parents=True, exist_ok=True)

        # 1) OpenCore
        oc_zip = dl.download_open_core(tmp)
        extract: Path | None = None
        if oc_zip:
            self._step(16, "Распаковываю OpenCore…")
            try:
                extract = tmp / "oc_extracted"
                if extract.exists():
                    shutil.rmtree(str(extract), ignore_errors=True)
                with zipfile.ZipFile(str(oc_zip)) as z:
                    z.extractall(str(extract))
                # 64-битная ветка релиза: X64/EFI (IA32 не подходит)
                x64_efi = None
                for cand in extract.rglob("EFI"):
                    if (cand.is_dir() and "IA32" not in str(cand).upper()
                            and (cand / "OC" / "OpenCore.efi").exists()
                            and (cand / "BOOT" / "BOOTx64.efi").exists()):
                        x64_efi = cand
                        break
                if x64_efi:
                    layout.place_opencore(x64_efi / "OC" / "OpenCore.efi")
                    layout.place_bootx64(x64_efi / "BOOT" / "BOOTx64.efi")
                    self._step(26, "  OpenCore.efi → EFI/OC, BOOTx64.efi → EFI/BOOT")
                    res.stats["opencore"] = "OK"
                else:
                    self._log("  OpenCore.efi/BOOTx64.efi не найдены в архиве")
                # обязательные UEFI-драйверы: OpenRuntime + OpenHfsPlus;
                # для Linux в мультизагрузке добавляем OpenLinuxBoot
                placed_drivers = []
                drivers_dir = (x64_efi / "OC" / "Drivers") if x64_efi else (extract / "Drivers")
                gui_picker = bool(getattr(self.plan.options, "gui_picker", False))
                wanted = want_drivers(self.plan.options)
                for drv in wanted:
                    src = drivers_dir / drv
                    if not src.exists():
                        src = next(extract.rglob(drv), None)
                    if src is not None and src.exists():
                        # битый/обрезанный драйвер (0–4 КБ) в EFI не кладём:
                        # OpenCore не загрузит такой драйвер и не скажет почему
                        if src.stat().st_size < 4096:
                            layout.warnings.append(
                                f"{drv}: файл подозрительно мал "
                                f"({src.stat().st_size} байт) — пропущен")
                            continue
                        layout.place_driver(src)
                        placed_drivers.append(drv)
                        self._log(f"  {drv} → Drivers")
                res.stats["drivers_placed"] = placed_drivers
                audio_dxe = bool(getattr(self.plan.options, "audio_dxe", False))
                if gui_picker or audio_dxe:
                    # OpenCanopy без Resources показывает пустое меню, а архив
                    # OpenCore приходит с пустыми папками — иконки и шрифты
                    # докачиваются из официального OcBinaryData. Для звука
                    # загрузчика Resources/Audio нужна даже в текстовом меню.
                    from .canopy import ensure_resources, has_real_files
                    dst_res = layout.oc / "Resources"
                    res_src = (x64_efi / "OC" / "Resources") if x64_efi else None
                    if has_real_files(res_src):
                        shutil.rmtree(str(dst_res), ignore_errors=True)
                        shutil.copytree(str(res_src), str(dst_res))
                        self._log("  Resources → EFI/OC/Resources (из архива OpenCore)")
                    else:
                        written = ensure_resources(dst_res, log=self._log)
                        if written:
                            self._log("  Resources → EFI/OC/Resources (OcBinaryData)")
                        elif gui_picker:
                            layout.warnings.append(
                                "OpenCanopy: иконки не скачаны — меню будет без "
                                "графики, положите Resources в EFI/OC вручную")
                    if not gui_picker and dst_res.is_dir():
                        # Текстовому меню иконки не нужны — оставляем только звук.
                        for child in list(dst_res.iterdir()):
                            if child.name != "Audio":
                                if child.is_dir():
                                    shutil.rmtree(str(child), ignore_errors=True)
                                else:
                                    child.unlink(missing_ok=True)
                    if gui_picker:
                        from ..knowledge import themes as theme_knowledge
                        chosen = getattr(self.plan.options, "themes", None)
                        # Современные сторонние темы скачиваются по требованию
                        # из исходных GitHub-репозиториев и кладутся в кэш/EFI.
                        if chosen:
                            from .cache_manager import cache_dir
                            from .canopy import ensure_theme
                            cache_res = cache_dir() / "canopy" / "Resources"
                            for item in sorted(chosen):
                                if not theme_knowledge.is_remote(item):
                                    continue
                                got = ensure_theme(item, log=self._log)
                                if not got:
                                    layout.warnings.append(
                                        f"OpenCanopy: тема {item} не скачана — "
                                        "проверьте интернет или выберите другую тему")
                                    continue
                                src_dir = theme_knowledge.variant_dir(cache_res, item)
                                dst_dir = theme_knowledge.variant_dir(dst_res, item)
                                if src_dir.is_dir() and not dst_dir.is_dir():
                                    dst_dir.parent.mkdir(parents=True, exist_ok=True)
                                    shutil.copytree(str(src_dir), str(dst_dir))
                        # Оставляем только отмеченные варианты темы: меньше файлов в EFI.
                        keep = (set(chosen) if chosen
                                else set(theme_knowledge.variant_ids()))
                        theme_knowledge.prune_image(dst_res, keep)
                        if chosen:
                            self._log("  Темы меню: " + ", ".join(sorted(keep)))
                        # Сторонние темы из папок: копируем целиком в Resources/Image.
                        custom = getattr(self.plan.options, "custom_themes", None) or {}
                        for variant, folder in custom.items():
                            if chosen and variant not in chosen:
                                continue
                            name = str(variant).replace("/", "\\").split("\\")[-1]
                            if not name or not Path(folder).is_dir():
                                continue
                            target = theme_knowledge.variant_dir(dst_res, variant)
                            shutil.rmtree(str(target), ignore_errors=True)
                            target.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copytree(str(folder), str(target))
                            self._log(f"  Тема меню «{name}» → Resources/Image")
                        # Проверяем, что графическому меню хватает файлов.
                        from .canopy import missing_parts
                        variant = (getattr(self.plan.options, "picker_variant", "")
                                   or "Acidanthera\\GoldenGate")
                        missing = missing_parts(dst_res, variant)
                        if missing:
                            layout.warnings.append(
                                "OpenCanopy: в Resources нет " + ", ".join(missing)
                                + " — меню может остаться без графики или подписей")
                    if audio_dxe and not (dst_res / "Audio").is_dir():
                        layout.warnings.append(
                            "AudioDxe: в Resources нет папки Audio — звук меню не заиграет")
                if not any(d.lower() in ("openhfsplus.efi", "hfsplus.efi")
                           for d in placed_drivers):
                    layout.warnings.append(
                        "HFS+ driver (OpenHfsPlus.efi) не найден в архиве OpenCore")
                # Платформы поколения Core 2/Nehalem грузятся через BIOS, а не
                # UEFI. Легаси-загрузку мы убрали (см. docs/backlog-bios-legacy.md):
                # честно предупреждаем, а не отдаём молча нерабочую EFI.
                generation = int(getattr(self.plan.profile.cpu, "generation", 0) or 0)
                if self.plan.profile.platform != "laptop" and generation <= 1:
                    self._log("  Платформа старше Sandy Bridge: BIOS-загрузка "
                              "не поддерживается")
                    layout.warnings.append(
                        "Платформа старше Sandy Bridge (Core 2 / Nehalem): "
                        "нужна BIOS-загрузка, которую инструмент не собирает — "
                        "нужен компьютер с UEFI и Sandy Bridge или новее")
                # сохраняем ocvalidate в кэш, иначе после очистки .downloads
                # валидация не сможет найти утилиту
                ocv_exe = next((p for p in extract.rglob("ocvalidate.exe")
                                if p.is_file()), None)
                if ocv_exe:
                    from .cache_manager import cache_dir
                    tools = cache_dir() / "tools"
                    tools.mkdir(parents=True, exist_ok=True)
                    cached_ocv = tools / "ocvalidate.exe"
                    # Уже лежащий рабочий файл не перезаписываем: параллельные
                    # сборки не должны отбирать его друг у друга.
                    if (not cached_ocv.is_file()
                            or cached_ocv.stat().st_size != ocv_exe.stat().st_size):
                        tmp_ocv = tools / ".ocvalidate.tmp.exe"
                        shutil.copy2(str(ocv_exe), str(tmp_ocv))
                        try:
                            os.replace(str(tmp_ocv), str(cached_ocv))
                        except OSError:
                            tmp_ocv.unlink(missing_ok=True)
                    self._log("  ocvalidate → кэш инструментов")
            except Exception as e:
                self._log(f"OpenCore: распаковка не удалась: {e}")
        else:
            self._step(26, "OpenCore: не удалось скачать")

        # 2) Кексты по профилю
        from ..knowledge.kexts import efi_component_names, find_kext_conflicts, select_kexts
        selected = select_kexts(self.plan.profile, self.plan.options.wifi_kext_mode,
                                self.plan.options.usb_toolbox,
                                self.plan.options.target_macos)
        for a, b in find_kext_conflicts(selected):
            self._log(f"Kexts: конфликт {a} ↔ {b} — проверьте выбор")
        kexts_dir = layout.oc / "Kexts"
        kexts_dir.mkdir(parents=True, exist_ok=True)
        downloaded = []
        missing = []
        total_kexts = max(1, len(selected))
        for index, e in enumerate(selected, 1):
            if e.internal:
                continue  # входят в состав родительского архива
            self._step(30 + int(34 * index / total_kexts), f"Скачиваю {e.name}…")
            seen = len(dl.log)
            try:
                path = dl.download_kext(e, kexts_dir, self.plan.options.target_macos)
            except Exception as ex:
                path = None
                self._log(f"  {e.name}: ошибка ({ex})")
            for line in dl.log[seen:]:
                self._log(f"  {line}")
            if path:
                downloaded.append(e.name)
            else:
                missing.append(e.name)
        res.stats["kexts_downloaded"] = downloaded
        if missing:
            # Молча потерянный кекст — это неполный EFI, о котором пользователь
            # узнает только при загрузке. Говорим сразу и в журнале, и в итоге.
            res.warnings.append("kexts_missing: " + ", ".join(missing))
            self._log("Kexts: не скачались — " + ", ".join(missing))
        res.stats["kexts_missing"] = missing

        # оставляем только выбранные кексты и нужные им внутренние модули;
        # у nullarc/Radeonized имена бандлов отличаются от имени записи, но
        # в EFI идёт только EFI-часть (framebuffer ставится в /Library/Extensions).
        from .downloader import canonical_kext_name
        allowed: set[str] = set()
        for e in selected:
            comps = efi_component_names(e)
            if comps:
                allowed.update(comps)
            else:
                allowed.add(canonical_kext_name(e.bundle_name or e.name))
        if any(e.name == "NullArc" for e in selected):
            allowed.add("PhxBringup.kext")
        if any(e.name == "Radeonized" for e in selected):
            allowed.add("RembrandtGPU.kext")
        # Бандлы NullArc/Radeonized называются иначе, чем запись в базе;
        # bundle_name указывает реальный .kext, который уходит в EFI.
        if any(e.name == "VoodooI2C" for e in selected):
            allowed.update({"VoodooGPIO.kext", "VoodooI2CServices.kext"})
        allowed.add("SMCSuperIO.kext")
        if self.plan.profile.cpu.vendor == "intel":
            allowed.add("SMCProcessor.kext")
        if any(e.name == "RadeonSensor" for e in selected):
            allowed.add("SMCRadeonGPU.kext")
        for child in list(kexts_dir.iterdir()):
            if child.is_dir() and child.name.endswith(".kext") and child.name not in allowed:
                shutil.rmtree(str(child), ignore_errors=True)
            elif child.is_file():
                child.unlink(missing_ok=True)
        if any(e.name == "Radeonized" for e in selected):
            self._log("Radeonized: в EFI идёт RembrandtGPU.kext; "
                      "RBAMDFramebuffer.kext установите вручную в /Library/Extensions")

        # Битая папка (нет исполняемого файла) равносильна отсутствию кекста:
        # убираем её, чтобы config.plist не получил пустой ExecutablePath.
        broken = []
        for child in list(kexts_dir.iterdir()):
            if child.is_dir() and child.name.endswith(".kext") and not kext_bundle_ok(child):
                broken.append(child.name[:-len(".kext")])
                shutil.rmtree(str(child), ignore_errors=True)
        if broken:
            self._log("Kexts: повреждены — " + ", ".join(broken))
            missing = list(dict.fromkeys([*missing, *broken]))

        # Кекст засчитывается только если его папка реально оказалась в EFI:
        # архив может скачаться, но не содержать нужного .kext (BrcmPatchRAM
        # везёт BlueToolFixup, а имя папки в архиве бывает другим).
        really_missing = [
            name for name in missing
            if not (kexts_dir / canonical_kext_name(name + ".kext")).is_dir()
            and not (kexts_dir / (name + ".kext")).is_dir()
        ]
        if really_missing:
            # Обрыв сети — самая частая причина: один повтор обычно спасает
            # сборку, иначе EFI остаётся без обязательного кекста.
            retried = []
            for name in list(really_missing):
                entry = next((e for e in selected if e.name == name), None)
                if entry is None or entry.internal:
                    continue
                try:
                    picked = dl.download_kext(entry, kexts_dir,
                                              self.plan.options.target_macos)
                except Exception as exc:
                    picked = None
                    self._log(f"  {name}: повторная ошибка ({exc})")
                if picked:
                    retried.append(name)
                    self._log(f"Kexts: {name} скачан со второй попытки")
            if retried:
                really_missing = [n for n in really_missing if n not in retried]
        if not really_missing and missing:
            res.warnings[:] = [w for w in res.warnings
                               if not w.startswith("kexts_missing:")]
            res.stats["kexts_missing"] = []
            self._log("Kexts: внутренние модули уже лежат в EFI — пропусков нет")
        elif really_missing:
            res.stats["kexts_missing"] = really_missing
            res.warnings[:] = [w for w in res.warnings
                               if not w.startswith("kexts_missing:")]
            res.warnings.append("kexts_missing: " + ", ".join(really_missing))
            # Без Lilu/VirtualSMC macOS не загрузится: это не предупреждение,
            # а неполный EFI — сборку не отдаём как готовую.
            critical = [n for n in really_missing if n in ("Lilu", "VirtualSMC")]
            if critical:
                res.ok = False
                res.errors.append(
                    "Не скачались обязательные кексты: " + ", ".join(critical)
                    + " — пересоберите EFI при рабочей сети.")

        # Манифест установки кекстов (KEXT_DB v2): что попало в EFI, а что
        # ставится вручную (например, RBAMDFramebuffer.kext).
        try:
            import json

            manifest_kexts = []
            for e in selected:
                comps = []
                for comp in (e.components or ()):
                    install_target = getattr(comp, "install_target", "efi")
                    present = (kexts_dir / comp.name).is_dir()
                    if install_target == "efi":
                        status = "installed" if present else "missing"
                    elif install_target == "generated":
                        status = "generated"
                    else:
                        status = "manual_required"
                    comps.append({
                        "name": comp.name,
                        "install_target": install_target,
                        "required": bool(getattr(comp, "required", True)),
                        "status": status,
                    })
                manifest_kexts.append({
                    "name": e.name,
                    "source_type": e.source_type,
                    "stability": e.stability,
                    "components": comps,
                })
            (layout.oc / "kext-install-manifest.json").write_text(
                json.dumps({"schema_version": 2, "kexts": manifest_kexts},
                           ensure_ascii=False, indent=2),
                encoding="utf-8")
            self._log("Kexts: записан kext-install-manifest.json")
        except Exception as exc:
            self._log(f"Kexts: манифест установки пропущен ({exc})")

        # 2.6) Wi-Fi-профили Windows → WiFiConfig.plist для itlwm
        if (self.plan.options.wifi_kext_mode == "itlwm"
                and (kexts_dir / "itlwm.kext").is_dir()):
            try:
                from .wifi_profiles import export_windows_profiles, write_wifi_config
                entries = export_windows_profiles()
                cfg = write_wifi_config(kexts_dir / "itlwm.kext", entries)
                if cfg:
                    res.stats["wifi_profiles"] = len(entries)
                    self._log(f"Wi-Fi: профилей {len(entries)} → WiFiConfig.plist")
            except Exception as ex:
                self._log(f"Wi-Fi-профили: пропущено ({ex})")

        # USBToolBox без карты портов бесполезен: либо строим UTBMap, либо убираем
        if any(e.name == "USBToolBox" for e in selected):
            self._step(66, "Строю карту USB-портов…")
            map_kext = None
            try:
                from .usb_map import filter_ports, generate_auto_map, write_map_kext
                map_plist = generate_auto_map(tmp, log=self._log)
                # Выбор из мастера: оставляем только отмеченные порты.
                if map_plist and getattr(self.plan.options, "usb_ports", None):
                    filtered = filter_ports(map_plist, self.plan.options.usb_ports)
                    if filtered:
                        map_plist = filtered
                if map_plist:
                    map_kext = write_map_kext(map_plist, kexts_dir)
            except Exception as ex:
                self._log(f"USB-карта: ошибка ({ex})")
            if map_kext:
                self._step(68, "USB: карта UTBMap.kext собрана")
            else:
                self._log("USB: карту построить не удалось — USBToolBox убран, "
                          "порты macOS определит сама")
                shutil.rmtree(str(kexts_dir / "USBToolBox.kext"), ignore_errors=True)

        # 3) SSDT генерация (via SSDTFactory + iasl)
        self._step(72, "Готовлю SSDT…")
        dsdt_text = ""
        try:
            from .usb_map import decompile_dsdt, dump_dsdt
            dsdt_dir = tmp / "dsdt"
            dsdt_dir.mkdir(parents=True, exist_ok=True)
            dsdt_aml = dump_dsdt(dsdt_dir)
            if dsdt_aml:
                dsdt_text = decompile_dsdt(dsdt_aml, dsdt_dir, log=self._log) or ""
                if dsdt_text:
                    self._log("DSDT: прочитан для таблиц по железу")
                else:
                    self._log("DSDT: декомпилировать не удалось — SSDT по DSDT пропущены")
            else:
                self._log("DSDT: дамп недоступен — SSDT по DSDT пропущены")
        except Exception as exc:
            self._log(f"DSDT: ошибка ({exc})")
        if dsdt_text:
            conflicts = irq_conflict_devices(dsdt_text)
            if conflicts:
                self._log("SSDT-HPET: занятые IRQ у " + ", ".join(conflicts)
                          + " — без их снятия macOS не стартует")
        try:
            ssdt_out = target / ".ssdt"
            ssdt_out.mkdir(parents=True, exist_ok=True)
            factory = SSDTFactory(self.plan.profile, dsdt_text=dsdt_text)
            ssdt_results = factory.generate_all(ssdt_out)
            # SSDT-HPET строится по DSDT: снимаем IRQNoFlags у HPET/RTC/TIMR
            if dsdt_text and irq_conflict_devices(dsdt_text):
                from .ssdt_factory import build_hpet_fix
                dsl, irq_patches = build_hpet_fix(dsdt_text)
                aml = compile_dsl(dsl, ssdt_out, "SSDT-HPET") if dsl else None
                if aml:
                    ssdt_results.append({"name": "SSDT-HPET", "path": str(aml),
                                         "status": "compiled"})
                    if self.plan.options is not None:
                        self.plan.options.extra_acpi_patches = list(irq_patches)
                    self._log("SSDT-HPET: собран по DSDT, IRQ сняты у "
                              + ", ".join(p["Comment"].split("(")[-1].rstrip(")")
                                          for p in irq_patches))
                else:
                    self._log("SSDT-HPET: собрать не удалось — нужен готовый .aml "
                              "из SSDTTime")
            # попытка подтянуть iasl и перекомпилировать, если не собралось
            if not find_iasl(ensure=True):
                self._log("SSDT: iasl не найден/не скачан — .dsl остаются шаблонами")
            else:
                for r in ssdt_results:
                    if r["status"] == "template-only":
                        from .ssdt_factory import generate_ssdt
                        aml = generate_ssdt(r["name"], self.plan.profile, ssdt_out,
                                            dsdt_text=dsdt_text)
                        if aml:
                            r["status"] = "compiled"
                            r["path"] = str(aml)
            # раскладываем .aml в EFI/OC/ACPI
            acpi_dir = layout.oc / "ACPI"
            acpi_dir.mkdir(parents=True, exist_ok=True)
            placed = []
            missing = []
            for r in ssdt_results:
                if r["path"] and Path(r["path"]).exists():
                    shutil.copy2(str(r["path"]), str(acpi_dir / Path(r["path"]).name))
                    placed.append(r["name"])
                else:
                    missing.append(r["name"])
            self._step(80, f"SSDT в ACPI: {placed if placed else 'нет готовых .aml'}")
            if missing:
                self._log("SSDT: не собрались — " + ", ".join(missing))
                if "SSDT-USB-Reset" in missing:
                    self._log("SSDT: USB-Reset строится по DSDT и нужен только "
                              "при наличии RHUB — его отсутствие нормально")
                others = [n for n in missing if n != "SSDT-USB-Reset"]
                if others:
                    self._log("SSDT: этим таблицам нужен готовый .aml "
                              "(соберите в SSDTTime и положите в assets/acpi)")
            res.stats["ssdt_placed"] = placed
            res.stats["ssdt_missing"] = missing
            # SSDT-XOSI работает только вместе с переименованием _OSI в DSDT.
            # Без патча таблица объявляет XOSI, который никто не вызывает:
            # macOS получает ответы штатного _OSI, и подмена версии не работает.
            if "SSDT-XOSI" in placed and self.plan.options is not None:
                from .config_gen import acpi_rename

                extra = list(getattr(self.plan.options, "extra_acpi_patches", []) or [])
                if not any(p.get("Find") == b"_OSI" for p in extra):
                    extra.insert(0, acpi_rename(
                        "Rename _OSI to XOSI (SSDT-XOSI)", b"_OSI", b"XOSI"))
                    self.plan.options.extra_acpi_patches = extra
                    self._log("SSDT-XOSI: добавлено переименование _OSI → XOSI")
        except Exception as e:
            self._log(f"SSDT: ошибка генерации ({e})")
            res.stats["ssdt_placed"] = []

        # 4) config.plist с SMBIOS
        opts = self.plan.options or BuildOptions()
        opts = replace(opts, custom_smbios=self.plan.smbios)
        self._step(86, "Формирую config.plist…")
        data = generate_config_plist(self.plan.profile, opts)
        # впишем реально скачанные kext в Kernel/Add (пути BundlePath относительно OC/)
        kexts_placed = [x.name for x in kexts_dir.iterdir() if x.is_dir() and x.name.endswith('.kext')]
        amd_patches = None
        if (self.plan.profile.cpu.vendor == "amd"
                and _patch_on(opts, "cpu_amd")):
            from .amd_patches import fetch_amd_patches
            amd_patches = fetch_amd_patches(log=self._log)
            self._log(f"AMD kernel patches: {len(amd_patches) if amd_patches else 0}")
            if not amd_patches:
                res.errors.append(
                    "AMD kernel patches недоступны: EFI не загрузится на Ryzen")
                res.ok = False
            else:
                # Перекрытие вариантов одной функции ломает загрузку молча,
                # поэтому сообщаем о нём до записи config.plist.
                from .patch_check import find_conflicts

                for conflict in find_conflicts(amd_patches):
                    res.warnings.append("patches_overlap: " + conflict.describe())
                    self._log("  ! " + conflict.describe())
        # config.plist пишется всегда: иначе на Intel остаются пустые Kernel/Add
        # и ACPI/Add — EFI без кекстов и таблиц.
        layout.write_plist_with_kexts(data, kexts_placed,
        driver_names=res.stats.get("drivers_placed", []),
            kernel_patches=amd_patches,
            acpi_names=res.stats.get("ssdt_placed", []),
            gui_picker=gui_picker,
            driver_arguments=self._netboot_arguments())

        # Запись в локальную базу отчётов: и удачные, и неудачные сборки.
        # Из неё же строится страница новой задачи GitHub для общей базы.
        try:
            from ..knowledge import community
            cfg_bytes = (layout.oc / "config.plist").read_bytes()
            record = community.record_from_result(self.plan.profile, opts, res,
                                                  kexts=kexts_placed, config=cfg_bytes)
            res.stats["community_record"] = str(record)
            self._log(f"Отчёт о сборке сохранён: {record.name}")
        except Exception as exc:
            self._log(f"Отчёт о сборке не сохранён ({exc})")

        # 4.5) HeliPort для режима itlwm: без него в macOS нет меню Wi-Fi
        if (self.plan.options.wifi_kext_mode == "itlwm"
                and (self.plan.profile.net.wifi_chipset or "").lower() == "intel"):
            self._step(88, "Скачиваю HeliPort для itlwm…")
            extras = target / "EFI" / "HackicLab-Extras"
            heliport = dl.download_heliport(extras)
            if heliport:
                res.stats["heliport"] = heliport.name
                self._log(f"  HeliPort → {heliport}")
            else:
                self._log("  HeliPort: не скачан — интернет через itlwm будет, "
                          "но меню Wi-Fi в macOS не появится")

        # 5) ocvalidate финального config.plist
        cfg_path = layout.oc / "config.plist"
        from ..builder.ocvalidate import find_ocvalidate, run_ocvalidate
        ocv_tool = (find_ocvalidate(in_open_core_root=extract) if extract
                    else find_ocvalidate())
        self._step(93, "Проверяю config.plist через ocvalidate…")
        ocv = run_ocvalidate(cfg_path, ocvalidate=ocv_tool)
        res.stats["ocvalidate_ok"] = ocv.ok
        res.stats["ocvalidate_errors"] = ocv.errors
        res.stats["ocvalidate_warnings"] = ocv.warnings
        self._log(f"ocvalidate: {'OK' if ocv.ok else 'НАЙДЕНЫ ПРОБЛЕМЫ'} ({len(ocv.warnings)} warn, {len(ocv.errors)} err)")
        for e in ocv.errors[:20]:
            self._log(f"  [err] {e}")
        for w in ocv.warnings[:20]:
            self._log(f"  [warn] {w}")
        if not ocv.ok and ocv.errors:
            res.ok = False

        if layout.errors:
            res.errors.extend(layout.errors)
            res.ok = False

        # пустая папка Tools только путает: OpenCore её не требует
        tools_dir = layout.oc / "Tools"
        try:
            if tools_dir.is_dir() and not any(tools_dir.iterdir()):
                tools_dir.rmdir()
        except OSError:
            pass

        # чистим временные папки, чтобы не мусорить в выбранной директории
        shutil.rmtree(str(tmp), ignore_errors=True)
        shutil.rmtree(str(target / ".ssdt"), ignore_errors=True)

        # манифест целостности: позже аудит покажет, изменили ли EFI после сборки
        from .integrity_manifest import write_manifest
        manifest = write_manifest(target)
        if manifest is not None:
            self._step(99, "Записан манифест целостности EFI")

        res.stats = {
            "kexts": self.plan.kext_names,
            "kexts_downloaded": downloaded,
            "kexts_missing": res.stats.get("kexts_missing", []),
            "kexts_placed": kexts_placed,
            "ssdts": self.plan.ssdt_names or [s.name for s in required_ssdts(self.plan.profile)],
            "ssdt_placed": res.stats.get("ssdt_placed", []),
            "smbios": self.plan.smbios.model if self.plan.smbios else "",
            "opencore": res.stats.get("opencore", "skip"),
            "drivers_placed": res.stats.get("drivers_placed", []),
            "ocvalidate_ok": ocv.ok,
            "ocvalidate_errors": ocv.errors,
            "ocvalidate_warnings": ocv.warnings,
            "manifest": str(manifest) if manifest is not None else "",
            "dir": str(target),
        }
        # Журнал загрузок — это не предупреждения: иначе UI показывал каждую
        # строку «скачано …» как проблему сборки. Оставляем его в статистике.
        # При этом уже собранные предупреждения (например, kexts_missing)
        # нельзя затирать: иначе EFI без обязательного кекста считался бы
        # полностью успешным.
        res.stats["download_log"] = list(dl.log)
        res.warnings = list(dict.fromkeys(
            [*res.warnings, *layout.warnings]
        ))
        try:
            from .history import record_build
            record_build(self.plan, res)
        except Exception:
            pass
        self._step(100, "Сборка завершена")
        return res





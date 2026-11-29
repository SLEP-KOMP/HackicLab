"""Сетевая загрузка OpenCore (OpenNetworkBoot): параметры и проверка.

Модуль не знает про интерфейс: он собирает `Arguments` для
``OpenNetworkBoot.efi``, решает, какие драйверы сетевого стека нужны,
проверяет ввод и пишет инструкцию для сервера PXE/HTTP.

Синтаксис ключей — из OpenCore Configuration (раздел OpenNetworkBoot):
``pxe``, ``http``, ``https``, ``ipv4``, ``ipv6``, ``aux``, ``uri:…``,
``static4:MAC="IP,MASK,GATEWAY[,DNS]"``, ``enroll-cert="PEM"``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

#: Порядок важен: протоколы регистрируются раньше плагина загрузки.
STACK_PXE = [
    "SnpDxe.efi", "MnpDxe.efi", "ArpDxe.efi", "Dhcp4Dxe.efi", "Ip4Dxe.efi",
    "Udp4Dxe.efi", "Mtftp4Dxe.efi", "UefiPxeBcDxe.efi",
]
STACK_PXE6 = ["Dhcp6Dxe.efi", "Ip6Dxe.efi", "Udp6Dxe.efi", "Mtftp6Dxe.efi"]
STACK_HTTP = [
    "TcpDxe.efi", "DnsDxe.efi", "HttpDxe.efi", "HttpUtilitiesDxe.efi",
    "HttpBootDxe.efi", "TlsDxe.efi",
]
PLUGIN = "OpenNetworkBoot.efi"

PROTOCOLS = ("both", "pxe", "http")

_MAC_CLEAN = re.compile(r"[^0-9a-f]")
_IPV4 = re.compile(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$")


@dataclass
class NetbootConfig:
    """Что админ выбрал на вкладке. Пустые поля — «по умолчанию»."""

    enabled: bool = False
    protocol: str = "both"          # both / pxe / http
    https_only: bool = False
    ipv6: bool = True
    uri: str = ""
    mac: str = ""
    ip: str = ""
    mask: str = "255.255.255.0"
    gateway: str = ""
    dns: str = ""
    cert_pem: str = ""              # содержимое PEM (кладётся в NVRAM драйвером)
    aux: bool = False
    extra_flags: list = field(default_factory=list)

    @property
    def wants_http(self) -> bool:
        return self.protocol in ("both", "http")

    @property
    def wants_pxe(self) -> bool:
        return self.protocol in ("both", "pxe") and not self.https_only

    @property
    def has_static(self) -> bool:
        return bool(self.mac and self.ip and self.mask and self.gateway)


def normalize_mac(value: str) -> str:
    """MAC без разделителей, строчными: ``AA:BB:…`` → ``aabbcc…``."""
    return _MAC_CLEAN.sub("", (value or "").lower())


def ipv4_ok(value: str) -> bool:
    match = _IPV4.match((value or "").strip())
    if not match:
        return False
    return all(0 <= int(part) <= 255 for part in match.groups())


def validate(cfg: NetbootConfig) -> list[str]:
    """Ошибки, из-за которых кекст/драйвер не заработает (пусто — всё ок)."""
    errors: list[str] = []
    uri = (cfg.uri or "").strip()
    if uri:
        if not uri.startswith(("http://", "https://")):
            errors.append("URI должен начинаться с http:// или https://")
        if cfg.https_only and not uri.startswith("https://"):
            errors.append("выбран только HTTPS, а URI начинается не с https://")
        if not cfg.wants_http:
            errors.append("URI задан, но HTTP(S) Boot отключён — выберите «оба» "
                          "или «HTTP(S)»")
    if cfg.https_only and not cfg.wants_http:
        errors.append("«только HTTPS» несовместимо с режимом «только PXE»")
    # Маска по умолчанию заполнена всегда, поэтому «попыткой статики» считаем
    # MAC, IP, шлюз или DNS — иначе пустая форма ругалась бы на пустое поле.
    static_attempt = any([cfg.mac, cfg.ip, cfg.gateway, cfg.dns.strip()])
    if static_attempt:
        if not all([cfg.mac, cfg.ip, cfg.mask, cfg.gateway]):
            errors.append("для статического адреса нужны MAC, IP, маска и шлюз")
        mac = normalize_mac(cfg.mac)
        if len(mac) != 12:
            errors.append("MAC-адрес должен содержать 12 hex-цифр")
        for label, value in (("IP", cfg.ip), ("маску", cfg.mask),
                             ("шлюз", cfg.gateway)):
            if value and not ipv4_ok(value):
                errors.append(f"неверный {label}: {value}")
        if cfg.dns and not all(ipv4_ok(part) for part in cfg.dns.split()):
            errors.append("DNS-серверы перечисляются через пробел, каждый — IPv4")
    if cfg.cert_pem and not cfg.wants_http:
        errors.append("сертификат нужен только для HTTPS Boot")
    return errors


def driver_arguments(cfg: NetbootConfig) -> str:
    """Строка `Arguments` для OpenNetworkBoot.efi."""
    parts: list[str] = []
    if cfg.https_only:
        parts.append("https")
    elif cfg.wants_http and cfg.wants_pxe:
        parts.extend(["pxe", "http"])
    elif cfg.wants_http:
        parts.append("http")
    else:
        parts.append("pxe")
    if cfg.ipv6:
        parts.extend(["ipv4", "ipv6"])
    else:
        parts.append("ipv4")
    if cfg.aux:
        parts.append("aux")
    uri = (cfg.uri or "").strip()
    if uri and cfg.wants_http:
        parts.append(f"uri:{uri}")
    if cfg.has_static:
        mac = normalize_mac(cfg.mac)
        address = ",".join([cfg.ip.strip(), cfg.mask.strip(), cfg.gateway.strip()])
        if cfg.dns.strip():
            address += "," + " ".join(cfg.dns.split())
        parts.append(f'static4:{mac}="{address}"')
    pem = (cfg.cert_pem or "").strip()
    if pem and cfg.wants_http:
        parts.append(f'enroll-cert="{pem}"')
    return " ".join(parts)


def drivers(cfg: NetbootConfig) -> list[str]:
    """Драйверы EFI: только PXE — короче, HTTP(S) — весь стек."""
    names: list[str] = []
    if cfg.wants_pxe:
        names.extend(STACK_PXE)
        if cfg.ipv6:
            names.extend(STACK_PXE6)
    if cfg.wants_http:
        names.extend(["SnpDxe.efi", "MnpDxe.efi"])
        if "Dhcp4Dxe.efi" not in names:
            names.extend(["Dhcp4Dxe.efi", "Ip4Dxe.efi", "Udp4Dxe.efi"])
        if cfg.ipv6:
            for name in STACK_PXE6:
                if name not in names:
                    names.append(name)
        names.extend(STACK_HTTP)
    ordered: list[str] = []
    for name in names:
        if name not in ordered:
            ordered.append(name)
    ordered.append(PLUGIN)
    return ordered


def server_instructions(cfg: NetbootConfig) -> str:
    """Готовая памятка: что настроить на сервере под выбранный режим."""
    lines = ["HackicLab — сетевая загрузка (OpenNetworkBoot)", ""]
    lines.append("Режим: " + {"both": "PXE и HTTP(S)",
                              "pxe": "только PXE",
                              "http": "только HTTP(S)"}[cfg.protocol]
                 + (" (только HTTPS)" if cfg.https_only else ""))
    if cfg.uri.strip():
        lines.append(f"URI образа: {cfg.uri.strip()}")
    if cfg.has_static:
        lines.append("Статический адрес: "
                     f"{normalize_mac(cfg.mac)} → {cfg.ip}/{cfg.mask}, "
                     f"шлюз {cfg.gateway}"
                     + (f", DNS {cfg.dns}" if cfg.dns.strip() else ""))
    lines.append("")
    lines.append("1. Что положить на сервер")
    lines.append("   - PXE: EFI-файл загрузчика (например BOOTX64.EFI или OpenCore.efi) "
                 "в корне TFTP.")
    lines.append("   - HTTP(S): тот же файл либо образ macOS: пара recovery.dmg + "
                 "recovery.dmg.chunklist в одном каталоге, URI указывает на .dmg.")
    lines.append("")
    lines.append("2. DHCP (вариант для dnsmasq)")
    lines.append("   dhcp-boot=BOOTX64.EFI,pxe.lan,192.168.1.10")
    lines.append("   dhcp-option=66,192.168.1.10     # адрес сервера")
    lines.append("   dhcp-option=67,BOOTX64.EFI      # имя файла в TFTP-корне")
    if cfg.wants_http:
        lines.append("   для HTTP Boot: dhcp-option=67,"
                     + (cfg.uri.strip() or "http://pxe.lan/images/recovery.dmg"))
    lines.append("")
    lines.append("3. TFTP и HTTP")
    lines.append("   TFTP: корень с загрузчиком, права на чтение.")
    lines.append("   HTTP: обычный статический сервер; для HTTPS — доверенный")
    lines.append("   сертификат, который вы указали для enroll-cert.")
    lines.append("")
    lines.append("4. Проверка")
    lines.append("   В меню OpenCore появится пункт NETB с адресом карты. Если пункта")
    lines.append("   нет — прошивка не отдала сетевой адаптер: проверьте, что карта")
    lines.append("   видна в UEFI и что драйверы из EFI/OC/Drivers загрузились.")
    lines.append("")
    lines.append("5. Важно")
    lines.append("   - Обычной установке с флешки сеть не нужна: всё это не влияет")
    lines.append("     на загрузку, если сервер не отвечает.")
    lines.append("   - enroll-cert записывается в NVRAM и остаётся там; чтобы убрать")
    lines.append("     сертификат, нужен delete-cert/delete-all-certs.")
    if cfg.has_static:
        lines.append("   - static4 тоже пишется в NVRAM: смена адреса требует новой")
        lines.append("     записи, а не удаления ключа.")
    return "\n".join(lines) + "\n"

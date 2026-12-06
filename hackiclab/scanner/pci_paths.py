"""UEFI-пути PCI-устройств через PnP: PciRoot(0x0)/Pci(dev,func)/…

OpenCore адресует устройства путём UEFI, а не именем в Windows. Собираем его
из дерева PnP: у каждого PCI-устройства берём адрес (device<<16 | function)
и родителя, затем идём к корню. Так получается тот же путь, который видит
прошивка: ``PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x4)``.

Адрес и родитель читаются отдельным запросом на устройство: пакетный вызов
``Get-PnpDeviceProperty -InstanceId $ids`` на длинном списке периодически
возвращает данные не для всех устройств, и путь молча получался неверным.
Таблица кэшируется на процесс, чтобы аудио, сеть и GPU в одном сканировании
брались из одного и того же снимка дерева.
"""

from __future__ import annotations

import json
import subprocess
import time
from typing import Optional

#: Опрос только присутствующих устройств пакетами по 8 с добивкой пропусков:
#: пакетный вызов на 40+ устройствах иногда терял свойства, а поштучный опрос
#: занимал почти минуту. Свойства, которых не хватило, дочитываются по одному.
_PS_SCRIPT = r"""
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'SilentlyContinue'
$devs = @(Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'PCI\*' })
$ids = @($devs.InstanceId)
$map = @{}
foreach ($d in $devs) { $map[$d.InstanceId] = @{ id = $d.InstanceId; name = $d.FriendlyName; addr = $null; parent = $null } }
for ($i = 0; $i -lt $ids.Count; $i += 8) {
  $chunk = @($ids[$i..([Math]::Min($i + 7, $ids.Count - 1))])
  Get-PnpDeviceProperty -InstanceId $chunk -KeyName 'DEVPKEY_Device_Address', 'DEVPKEY_Device_Parent' |
    ForEach-Object {
      $row = $map[$_.InstanceId]
      if ($null -ne $row) {
        if ($_.KeyName -eq 'DEVPKEY_Device_Address' -and $null -eq $row.addr) { $row.addr = $_.Data }
        elseif ($_.KeyName -eq 'DEVPKEY_Device_Parent' -and $null -eq $row.parent) { $row.parent = $_.Data }
      }
    }
}
foreach ($id in $ids) {
  $row = $map[$id]
  if ($null -eq $row.addr) {
    $row.addr = (Get-PnpDeviceProperty -InstanceId $id -KeyName 'DEVPKEY_Device_Address').Data
  }
  if ($null -eq $row.parent) {
    $row.parent = (Get-PnpDeviceProperty -InstanceId $id -KeyName 'DEVPKEY_Device_Parent').Data
  }
}
ConvertTo-Json -InputObject @($map.Values) -Compress
"""

#: Снимок дерева PnP: один опрос на сканирование, но не дольше минуты.
_CACHE: dict = {"at": 0.0, "rows": None}


def _run_ps() -> str:
    from ..proc import run  # локальный импорт: модуль не должен тянуть Qt

    done = run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS_SCRIPT],
               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    return done.stdout or ""


def collect(fresh: bool = False) -> list[dict]:
    """Список PCI-устройств с адресом и родителем (пусто при сбое)."""
    if not fresh and _CACHE["rows"] is not None and time.time() - _CACHE["at"] < 60:
        return list(_CACHE["rows"])
    try:
        raw = _run_ps()
        data = json.loads(raw) if raw and raw.strip() else []
    except (OSError, ValueError, subprocess.SubprocessError):
        return []
    if isinstance(data, dict):
        data = [data]
    rows = [item for item in data if isinstance(item, dict) and item.get("id")]
    _CACHE["rows"] = rows
    _CACHE["at"] = time.time()
    return list(rows)


def clear_cache() -> None:
    _CACHE["rows"] = None
    _CACHE["at"] = 0.0


def _addr_of(row: dict) -> Optional[tuple[int, int]]:
    """(device, function) из DEVPKEY_Device_Address; None — адрес не прочитан."""
    raw = row.get("addr")
    if isinstance(raw, str):
        raw = int(raw, 0) if raw.lower().startswith("0x") else raw
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    dev, func = value >> 16, value & 0xFFFF
    if not (0 <= dev <= 0x1F and 0 <= func <= 7):
        return None
    return dev, func


def compose_path(instance: str, table: dict[str, dict], limit: int = 8) -> str:
    """UEFI-путь устройства по таблице PnP; пустая строка, если цепочка рвётся."""
    chain: list[tuple[int, int]] = []
    cur = table.get((instance or "").lower())
    steps = 0
    while cur and steps < limit:
        addr = _addr_of(cur)
        if addr is None:
            # Нет адреса — путь не строим: ложный Pci(0,0) хуже отсутствия.
            return ""
        chain.append(addr)
        cur = table.get(str(cur.get("parent") or "").lower())
        steps += 1
    if not chain:
        return ""
    if len(chain) == 1 and chain[0] == (0, 0):
        # одинокий адрес 0x0,0x0 — адрес не прочитался, путь бесполезен
        return ""
    chain.reverse()
    return "PciRoot(0x0)" + "".join(f"/Pci(0x{d:x},0x{f:x})" for d, f in chain)


def table(items: Optional[list[dict]] = None) -> dict[str, dict]:
    """Таблица PnP по ключу instance (в нижнем регистре)."""
    rows = collect() if items is None else items
    return {str(row.get("id", "")).lower(): row for row in rows}


def paths(items: Optional[list[dict]] = None) -> dict[str, str]:
    """Пути для всех устройств: instance -> PciRoot-путь."""
    rows = collect() if items is None else items
    lookup = table(rows)
    result = {}
    for row in rows:
        instance = str(row.get("id", ""))
        path = compose_path(instance, lookup)
        if path:
            result[instance.lower()] = path
    return result

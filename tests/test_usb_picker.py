"""Тесты интерактивного выбора USB-портов (UsbPortPicker) и опции сборки."""

from __future__ import annotations

import unittest

import _bootstrap  # noqa: F401

from hackiclab.builder.config_gen import BuildOptions
from hackiclab.builder.usb_map import (
    MAX_PORTS_PER_CONTROLLER,
    build_map_plist,
    count_ports,
    port_rows,
)


def _controller(name: int, count: int) -> dict:
    return {
        "identifiers": {"bdf": [0, name, 0]},
        "ports": [{"index": i, "type": 3, "class": "SuperSpeed", "guessed": 3}
                  for i in range(1, count + 1)],
    }


class BuildOptionsUsbTests(unittest.TestCase):
    def test_usb_ports_defaults_to_auto(self):
        self.assertIsNone(BuildOptions().usb_ports)

    def test_usb_ports_keeps_selection(self):
        sel = {("0-20-0", "HS01")}
        self.assertEqual(BuildOptions(usb_ports=sel).usb_ports, sel)


class PickerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def _picker(self):
        from hackiclab.ui.usb_picker import UsbPortPicker

        picker = UsbPortPicker()
        plist = build_map_plist([_controller(20, 20)], limit=None)
        assert plist is not None
        picker.set_plist(plist)
        return picker

    def test_default_checks_fifteen_ports(self):
        picker = self._picker()
        self.assertEqual(len(picker.selection()), MAX_PORTS_PER_CONTROLLER)

    def test_summary_reports_count(self):
        picker = self._picker()
        self.assertIn("15", picker.summary.text())

    def test_filtered_map_matches_selection(self):
        picker = self._picker()
        filtered = picker.filtered()
        assert filtered is not None
        self.assertEqual(count_ports(filtered),
                         {"0-20-0": MAX_PORTS_PER_CONTROLLER})

    def test_unchecking_port_shrinks_map(self):
        from PySide6.QtCore import Qt

        picker = self._picker()
        group = picker.tree.topLevelItem(0)
        group.child(0).setCheckState(0, Qt.CheckState.Unchecked)
        self.assertEqual(len(picker.selection()), MAX_PORTS_PER_CONTROLLER - 1)
        filtered = picker.filtered()
        assert filtered is not None
        self.assertEqual(count_ports(filtered),
                         {"0-20-0": MAX_PORTS_PER_CONTROLLER - 1})

    def test_over_limit_is_flagged(self):
        from PySide6.QtCore import Qt

        picker = self._picker()
        group = picker.tree.topLevelItem(0)
        group.child(MAX_PORTS_PER_CONTROLLER).setCheckState(0, Qt.CheckState.Checked)
        self.assertIn("macOS", picker.summary.text())
        self.assertEqual(picker.summary.property("tone"), "err")

    def test_restore_selection_from_state(self):
        picker = self._picker()
        keep = {("0-20-0", "SS01")}
        picker.set_plist(picker.plist(), selected=keep)
        self.assertEqual(picker.selection(), keep)

    def test_connected_ports_are_checked_first(self):
        """Занятые порты остаются в галочках, даже если их индекс за пределами 15."""
        from PySide6.QtCore import Qt

        from hackiclab.ui.usb_picker import UsbPortPicker

        ports = []
        for index in range(1, 23):
            ports.append({
                "index": index, "type": 3, "guessed": 3,
                "status": "DeviceConnected" if index in (17, 18, 22) else "NoDeviceConnected",
            })
        plist = build_map_plist([{"identifiers": {"bdf": [2, 0, 0]}, "ports": ports}], limit=None)
        assert plist is not None
        picker = UsbPortPicker()
        picker.set_plist(plist)
        names = {name for _ctrl, name in picker.selection()}
        expected = {row["name"] for row in port_rows(plist) if row["index"] in (17, 18, 22)}
        self.assertEqual(len(expected), 3)
        self.assertTrue(expected <= names, (expected, names))
        self.assertEqual(len(picker.selection()), MAX_PORTS_PER_CONTROLLER)
        # снятые порты остаются в дереве с галочкой «выкл» и известным типом
        from hackiclab.i18n import tr

        group = picker.tree.topLevelItem(0)
        self.assertEqual(group.childCount(), 22)
        child = group.child(15)
        self.assertEqual(child.checkState(0), Qt.CheckState.Unchecked)
        self.assertNotIn(tr.t("usbmap.conn_unknown"), child.text(1))
        self.assertTrue(child.text(1).strip())


class UnknownConnectorTests(unittest.TestCase):
    """Порт без подключённого устройства не должен выдаваться за USB 2.0."""

    def test_empty_port_has_no_type(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertIsNone(_guess_port_type({"status": "NoDeviceConnected"}))

    def test_connected_superspeed_is_usb3(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertEqual(_guess_port_type({
            "status": "DeviceConnected", "class": "SuperSpeed",
            "type_c": False, "user_connectable": True}), 3)

    def test_connected_highspeed_is_usb2(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertEqual(_guess_port_type({
            "status": "DeviceConnected", "class": "HighSpeed",
            "type_c": False, "user_connectable": True}), 0)

    def _unknown_plist(self):
        from hackiclab.builder.usb_map import build_map_plist

        return build_map_plist([{
            "identifiers": {"bdf": [2, 0, 0]},
            "ports": [{"index": 1, "type": None, "guessed": None,
                       "status": "NoDeviceConnected", "class": "Unknown",
                       "type_c": False, "user_connectable": True}],
        }], limit=None)

    def test_map_omits_connector_when_unknown(self):
        from hackiclab.builder.usb_map import port_rows

        rows = port_rows(self._unknown_plist())
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["type_known"])

    def test_known_connector_keeps_flag(self):
        from hackiclab.builder.usb_map import port_rows

        plist = build_map_plist([_controller(20, 2)], limit=None)
        self.assertTrue(all(row["type_known"] for row in port_rows(plist)))

    def test_picker_shows_unknown_type_and_hint(self):
        from hackiclab.ui.usb_picker import UsbPortPicker

        picker = UsbPortPicker()
        picker.set_plist(self._unknown_plist())
        self.assertIn("не определён", picker.tree.topLevelItem(0).child(0).text(1))
        self.assertIn("3.0", picker.hint.text())


class SpeedClassTests(unittest.TestCase):
    """Скорость берём из ConnectionInfo.Speed, а не только из флагов протоколов."""

    def test_super_speed_by_speed_field(self):
        from hackiclab.builder.usb_map import _port_speed_class

        self.assertEqual(_port_speed_class({"ConnectionInfo": {"Speed": 3}}), "SuperSpeed")

    def test_high_speed_by_speed_field(self):
        from hackiclab.builder.usb_map import _port_speed_class

        self.assertEqual(_port_speed_class({"ConnectionInfo": {"Speed": 2}}), "HighSpeed")

    def test_falls_back_to_protocol_flags(self):
        from hackiclab.builder.usb_map import _port_speed_class

        port = {"ConnectionInfoV2": {"SupportedUsbProtocols": {"Usb300": 1}}}
        self.assertEqual(_port_speed_class(port), "SuperSpeed")

    def test_unknown_without_data(self):
        from hackiclab.builder.usb_map import _port_speed_class

        self.assertEqual(_port_speed_class({}), "Unknown")


class PortTypeFromUsbdumpTests(unittest.TestCase):
    """Тип разъёма берётся из протоколов порта, а не только из скорости."""

    def _controller(self, ports):
        return [{"identifiers": {"bdf": [2, 0, 0]}, "ports": ports}]

    def test_empty_port_with_usb3_protocol_is_usb3(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertEqual(_guess_port_type({
            "status": "NoDeviceConnected", "class": "Unknown",
            "type_c": False, "user_connectable": True,
            "supports_usb3": True, "supports_usb2": False}), 3)

    def test_empty_port_with_usb2_protocol_is_usb2(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertEqual(_guess_port_type({
            "status": "NoDeviceConnected", "class": "Unknown",
            "type_c": False, "user_connectable": True,
            "supports_usb3": False, "supports_usb2": True}), 0)

    def test_type_c_is_detected_for_empty_port(self):
        from hackiclab.builder.usb_map import _guess_port_type

        self.assertEqual(_guess_port_type({
            "status": "NoDeviceConnected", "class": "Unknown",
            "type_c": True, "user_connectable": True,
            "supports_usb3": False, "supports_usb2": True}), 9)

    def test_serialize_hub_reads_connector_props_without_device(self):
        from hackiclab.builder.usb_map import _serialize_hub

        hub = {"HubPorts": [{
            "ConnectionInfo": {"ConnectionIndex": 3, "ConnectionStatus": "NoDeviceConnected"},
            "ConnectionInfoV2": {"ConnectionIndex": 3,
                                 "SupportedUsbProtocols": {"Usb300": 0, "Usb200": 1, "Usb110": 1}},
            "PortConnectorProps": {
                "ConnectionIndex": 3,
                "UsbPortProperties": {"PortConnectorIsTypeC": 1, "PortIsUserConnectable": 1},
                "CompanionPortNumber": 9,
            },
        }]}
        ports = _serialize_hub(hub)["ports"]
        self.assertEqual(len(ports), 1)
        self.assertTrue(ports[0]["type_c"])
        self.assertTrue(ports[0]["user_connectable"])
        self.assertEqual(ports[0]["companion"], 9)
        self.assertEqual(_serialize_hub(hub)["ports"][0]["index"], 3)

    def test_companion_ports_share_type(self):
        from hackiclab.builder import usb_map

        ports = [
            {"index": 1, "status": "NoDeviceConnected", "class": "Unknown",
             "type_c": False, "user_connectable": True, "companion": 2,
             "supports_usb3": False, "supports_usb2": True},
            {"index": 2, "status": "NoDeviceConnected", "class": "Unknown",
             "type_c": False, "user_connectable": True, "companion": 1,
             "supports_usb3": True, "supports_usb2": False},
        ]
        usb_map._merge_companions(ports)
        self.assertTrue(ports[0]["supports_usb3"])
        self.assertTrue(ports[1]["supports_usb2"])
        self.assertEqual(usb_map._guess_port_type(ports[0]), 3)
        self.assertEqual(usb_map._guess_port_type(ports[1]), 3)

    def test_auto_map_keeps_connected_ports_and_strips_ui_meta(self):
        import plistlib
        import tempfile
        from pathlib import Path

        from hackiclab.builder.usb_map import write_map_kext

        ports = [
            {"index": i, "type": 0, "guessed": 0,
             "status": "DeviceConnected" if i == 22 else "NoDeviceConnected"}
            for i in range(1, 23)
        ]
        plist = build_map_plist(self._controller(ports))
        assert plist is not None
        rows = port_rows(plist)
        self.assertEqual(len(rows), MAX_PORTS_PER_CONTROLLER)
        self.assertTrue(any(row["connected"] and row["index"] == 22 for row in rows))
        self.assertIn("_hackiclab_connected", plist)
        with tempfile.TemporaryDirectory() as tmp:
            kext = write_map_kext(plist, Path(tmp))
            raw = plistlib.loads((kext / "Contents" / "Info.plist").read_bytes())
        self.assertFalse([k for k in raw if str(k).startswith("_")])


class DsdtPortParseTests(unittest.TestCase):
    """Разбор _UPC из декомпилированного DSDT (iasl вставляет комментарии)."""

    DSL = """
    Device (PTXH) {
        Name (_ADR, Zero)
        Device (RHUB) {
            Name (_ADR, Zero)
            Device (POT1) {
                Name (_ADR, 0x01)
                Name (_UPC, Package (0x04)  // _UPC: USB Port Capabilities
                {
                    0xFF,
                    0x0A,
                    Zero,
                    Zero
                })
            }
            Device (POT2) {
                Name (_ADR, 0x02)
                Name (_UPC, Package (0x04)  // _UPC: USB Port Capabilities
                {
                    0xFF,
                    0x03,
                    Zero,
                    Zero
                })
            }
        }
    }
    """

    def test_connector_type_is_read_from_annotated_upc(self):
        from hackiclab.builder.usb_map import parse_dsdt_ports

        ports = parse_dsdt_ports(self.DSL)["PTXH"]
        by_index = {p["index"]: p["type"] for p in ports}
        self.assertEqual(by_index[1], 9)   # 0x0A в DSDT -> Type-C
        self.assertEqual(by_index[2], 0)   # 0x03 в DSDT -> USB-A


class UsbMapPanelTests(unittest.TestCase):
    """Панель сборки: авто по умолчанию, ручной выбор — только по просьбе."""

    @classmethod
    def setUpClass(cls):
        try:
            from PySide6.QtWidgets import QApplication
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest(f"PySide6 недоступен: {exc}") from None
        cls.app = QApplication.instance() or QApplication([])

    def _panel(self):
        from hackiclab.ui.usb_picker import UsbMapPanel

        panel = UsbMapPanel()
        plist = build_map_plist([_controller(20, 20)], limit=None)
        assert plist is not None
        panel.picker.set_plist(plist)
        return panel

    def test_auto_mode_returns_no_ports(self):
        panel = self._panel()
        self.assertTrue(panel.enabled())
        self.assertEqual(panel.mode(), "auto")
        self.assertIsNone(panel.ports())

    def test_manual_mode_returns_selection(self):
        panel = self._panel()
        panel.mode_combo.setCurrentIndex(1)
        ports = panel.ports()
        self.assertIsInstance(ports, set)
        self.assertEqual(len(ports), MAX_PORTS_PER_CONTROLLER)

    def test_disabled_map_returns_none(self):
        panel = self._panel()
        panel.mode_combo.setCurrentIndex(1)
        panel.enable_chk.setChecked(False)
        self.assertIsNone(panel.ports())

    def test_set_state_restores_mode_and_selection(self):
        panel = self._panel()
        first = sorted(panel.picker.selection())[0]
        panel.set_state(True, "manual", {first})
        self.assertEqual(panel.mode(), "manual")
        self.assertEqual(panel.ports(), {first})

    def test_selection_survives_until_map_appears(self):
        from hackiclab.ui.usb_picker import UsbMapPanel

        panel = UsbMapPanel()
        panel.mode_combo.setCurrentIndex(1)
        panel.set_state(True, "manual", {("0-20-0", "SS01")})
        self.assertIsNone(panel.ports())  # карты ещё нет
        plist = build_map_plist([_controller(20, 20)], limit=None)
        panel.picker.set_plist(plist)
        self.assertEqual(panel.ports(), {("0-20-0", "SS01")})


if __name__ == "__main__":
    unittest.main()

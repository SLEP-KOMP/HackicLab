import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "usbPage"
    readonly property var s: bridge.strings
    readonly property var devices: bridge.usbDevices
    readonly property var log: bridge.usbLog
    readonly property var defaults: bridge.usbDefaults

    property string source: defaults.source || ""
    property string device: ""
    property string mode: defaults.mode || "full"
    property bool recovery: defaults.recovery === true
    property bool makeMap: defaults.map === true
    property string recoveryVersion: ""
    property string verifyResult: ""

    readonly property var selected: {
        for (let i = 0; i < devices.length; i++)
            if (devices[i].device === page.device) return devices[i]
        return null
    }
    readonly property string phrase: page.device ? bridge.confirmPhrase(page.device) : ""
    readonly property bool isRaw: selected !== null && selected.raw === true

    readonly property string modeDescription: {
        if (page.mode === "formatted") return page.s["usb.warn_formatted"] || ""
        if (page.mode === "repair") return page.s["usb.warn_repair"] || ""
        return page.s["usb.warn_erase"] || ""
    }

    function persist() {
        bridge.saveUsbSettings(page.mode, page.recovery, page.source, page.makeMap)
    }

    function openConfirm() {
        phraseInput.text = ""
        confirmDialog.open()
    }

    function deviceLabel(item) {
        const name = item.model || item.label || "USB"
        const letter = item.letter || ("DISK " + item.disk_number)
        return letter + " · " + name + " · " + item.size
    }

    // Список флешек читается только когда страница реально открыта: запуск
    // PowerShell при старте приложения тормозил бы загрузку окна.
    function refreshDevices(force) {
        if (!force && page.devicesLoaded) return
        page.devicesLoaded = true
        bridge.refreshUsb()
    }

    property bool devicesLoaded: false

    Component.onCompleted: {
        if (bridge.buildDir !== "")
            page.source = page.source || bridge.buildDir
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Источник и носитель ----------
        ScrollView {
            id: leftScroll
            Layout.fillHeight: true
            Layout.preferredWidth: 430
            clip: true
            contentWidth: availableWidth
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: leftScroll.availableWidth
                spacing: theme.space_m

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["usb.source"] || "Источник EFI"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["usb.source_hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppField {
                            accessibleLabel: (page.s["usb.source"] || "Источник EFI")
                            Layout.fillWidth: true
                            text: page.source
                            placeholderText: bridge.defaultDir
                            onTextChanged: page.source = text
                            onEditingFinished: page.persist()
                        }
                        AppButton {
                            ghost: true
                            text: "…"
                            onClicked: sourceDialog.open()
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            ghost: true
                            text: page.s["usb.source_last"] || "Папка последней сборки"
                            visible: bridge.buildDir !== ""
                            onClicked: {
                                page.source = bridge.buildDir
                                page.persist()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            visible: bridge.buildDir === ""
                            text: page.s["usb.source_last_none"] || ""
                            color: theme.muted
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 0
                            text: page.s["usb.title"] || "Запись на USB"
                            color: theme.text
                            font.pixelSize: theme.font_h2
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }
                        AppButton {
                            ghost: true
                            text: page.s["usb.refresh"] || "Обновить"
                            onClicked: page.refreshDevices(true)
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.devices.length === 0
                        text: page.s["usb.no_devices"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_body
                        wrapMode: Text.WordWrap
                    }

                }

                Repeater {
                    model: page.devices

                    delegate: Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 56
                        radius: theme.radius_m
                        color: page.device === modelData.device
                               ? theme.panel
                               : (rowHover.hovered ? theme.hover : "transparent")
                        border.width: page.device === modelData.device ? 2 : 1
                        border.color: page.device === modelData.device
                                      ? theme.accent : theme.border

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: theme.space_s
                            spacing: 1
                            RowLayout {
                                Layout.fillWidth: true
                                spacing: theme.space_s
                                Text {
                                    text: modelData.letter
                                          || ("DISK " + modelData.disk_number)
                                    color: theme.text
                                    font.pixelSize: theme.font_body
                                    font.weight: Font.DemiBold
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: (modelData.model || modelData.label || "USB")
                                          + " \u00b7 " + modelData.size
                                    color: theme.muted
                                    font.pixelSize: theme.font_small
                                    elide: Text.ElideRight
                                }
                                Text {
                                    visible: modelData.raw
                                    text: "RAW"
                                    color: theme.warn
                                    font.pixelSize: theme.font_small
                                    font.weight: Font.DemiBold
                                }
                            }
                            Text {
                                Layout.fillWidth: true
                                visible: modelData.raw
                                text: (page.s["usb.raw_note"] || "")
                                    .replace("{letter}", "\u2014")
                                color: theme.muted
                                font.pixelSize: theme.font_small
                                elide: Text.ElideRight
                            }
                        }

                        HoverHandler { id: rowHover; cursorShape: Qt.PointingHandCursor }
                        TapHandler {
                            onTapped: {
                                page.device = modelData.device
                                page.verifyResult = ""
                            }
                        }
                    }
                }
            }
        }

        // ---------- Режим, запись, журнал ----------
        ScrollView {
            id: rightScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: rightScroll.availableWidth
                spacing: theme.space_m

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["usb.mode_title"] || "Режим записи"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s

                        Repeater {
                            model: [
                                { key: "full", title: page.s["usb.mode_full"] || "Полная запись",
                                  desc: page.s["usb.warn_erase"] || "" },
                                { key: "formatted", title: page.s["usb.mode_formatted"] || "Флешка уже FAT32",
                                  desc: page.s["usb.warn_formatted"] || "" },
                                { key: "repair", title: page.s["usb.mode_repair"] || "Починка EFI",
                                  desc: page.s["usb.warn_repair"] || "" }
                            ]
                            delegate: Rectangle {
                                id: modeCard
                                Layout.fillWidth: true
                                implicitHeight: modeBody.implicitHeight + theme.space_s * 2
                                radius: theme.radius_m
                                color: page.mode === modelData.key
                                       ? theme.panel
                                       : (modeHover.hovered ? theme.hover : "transparent")
                                border.width: page.mode === modelData.key ? 2 : 1
                                border.color: page.mode === modelData.key
                                              ? theme.accent : theme.border

                                ColumnLayout {
                                    id: modeBody
                                    anchors.fill: parent
                                    anchors.margins: theme.space_s
                                    spacing: 2
                                    Text {
                                        Layout.fillWidth: true
                                        text: modelData.title
                                        color: theme.text
                                        font.pixelSize: theme.font_body
                                        font.weight: Font.DemiBold
                                        wrapMode: Text.WordWrap
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        Layout.preferredWidth: 0
                                        text: modelData.desc
                                        color: theme.muted
                                        font.pixelSize: theme.font_small
                                        wrapMode: Text.WordWrap
                                    }
                                }

                                HoverHandler { id: modeHover; cursorShape: Qt.PointingHandCursor }
                                TapHandler {
                                    onTapped: {
                                        page.mode = modelData.key
                                        page.persist()
                                    }
                                }
                            }
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppSwitch {
                            accessibleLabel: page.s["usb.include_recovery"] || "Добавить установщик Recovery"
                            checked: page.recovery
                            onToggled: {
                                page.recovery = checked
                                page.persist()
                            }
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text {
                                Layout.fillWidth: true
                                text: page.s["usb.include_recovery"] || "Добавить установщик Recovery"
                                color: theme.text
                                font.pixelSize: theme.font_body
                            }
                            Text {
                                Layout.fillWidth: true
                                text: page.s["usb.include_recovery_desc"] || ""
                                color: theme.muted
                                font.pixelSize: theme.font_small
                                wrapMode: Text.WordWrap
                            }
                        }
                    }

                    AppCombo {
                        accessibleLabel: (page.s["usb.recovery_version"] || "Версия macOS")
                        Layout.fillWidth: true
                        enabled: page.recovery
                        options: bridge.recoveryVersions
                        currentKey: page.recoveryVersion
                        onPicked: function (key) { page.recoveryVersion = key }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppSwitch {
                            accessibleLabel: page.s["usb.map_label"] || "UTBMap"
                            checked: page.makeMap
                            onToggled: {
                                page.makeMap = checked
                                page.persist()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.s["usb.map_label"] || "UTBMap"
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.device ? (page.s["usb.selected"] || "Выбрано")
                                          : (page.s["usb.choose"] || "Выберите флешку")
                        color: theme.text
                        font.pixelSize: theme.font_body
                        font.weight: Font.DemiBold
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: page.selected !== null
                        text: page.selected ? page.deviceLabel(page.selected) : ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s

                        AppButton {
                            text: page.s["usb.start"] || "Записать"
                            enabled: !bridge.usbBusy && page.device !== ""
                                     && page.source !== ""
                            onClicked: {
                                phraseInput.text = ""
                                confirmDialog.open()
                            }
                        }
                        AppButton {
                            ghost: true
                            text: page.s["usb.verify"] || "Проверить флешку"
                            enabled: page.selected !== null && !bridge.usbBusy
                            onClicked: {
                                const letter = page.selected ? page.selected.letter : ""
                                if (!letter) {
                                    page.verifyResult = page.s["usb.verify_need_device"] || ""
                                    return
                                }
                                page.verifyResult = bridge.verifyUsb(letter + ":\\")
                            }
                        }
                        BusyIndicator {
                            running: bridge.usbBusy
                            visible: running
                            implicitWidth: 22
                            implicitHeight: 22
                        }
                        Item { Layout.fillWidth: true }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.verifyResult !== ""
                        text: page.verifyResult
                        color: theme.text
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["usb.verify_hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_xs

                    RowLayout {
                        Layout.fillWidth: true
                        Text {
                            Layout.fillWidth: true
                            text: page.s["usb.log"] || "Журнал"
                            color: theme.text
                            font.pixelSize: theme.font_h2
                            font.weight: Font.DemiBold
                        }
                        AppButton {
                            ghost: true
                            text: page.s["usb.log_clear"] || "Очистить"
                            onClicked: bridge.clearUsbLog()
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.log.length === 0
                        text: "—"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 0
                        Repeater {
                            model: page.log
                            delegate: Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 0
                                text: modelData
                                color: theme.text
                                font.pixelSize: theme.font_small
                                font.family: "Consolas, Cascadia Mono, monospace"
                                wrapMode: Text.WrapAnywhere
                            }
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: confirmDialog
        modal: true
        anchors.centerIn: Overlay.overlay
        width: 480
        padding: 0
        closePolicy: Popup.CloseOnEscape

        background: Rectangle {
            color: theme.surface
            radius: theme.radius_l
            border.width: 1
            border.color: theme.border
        }

        contentItem: ColumnLayout {
            spacing: theme.space_s
            Layout.margins: theme.space_l

            Text {
                Layout.fillWidth: true
                Layout.margins: theme.space_l
                Layout.bottomMargin: 0
                text: page.s["usb.confirm_title"] || "Подтверждение записи"
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
            }
            Text {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                text: (page.s["usb.confirm_target"] || "Куда") + ": "
                      + (page.selected ? page.deviceLabel(page.selected) : "—")
                color: theme.text
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                text: (page.s["usb.confirm_action"] || "Что будет") + ": "
                      + (page.mode === "full" ? (page.s["usb.mode_full"] || "")
                         : page.mode === "formatted" ? (page.s["usb.mode_formatted"] || "")
                         : (page.s["usb.mode_repair"] || ""))
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                text: "⚠ " + page.modeDescription
                color: page.mode === "full" ? theme.danger : theme.warn
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                text: (page.s["usb.confirm_phrase"] || "") + ":  " + page.phrase
                color: theme.accent
                font.pixelSize: theme.font_body
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
            AppField {
                accessibleLabel: (page.s["usb.confirm_phrase"] || "Чтобы продолжить, введите")
                id: phraseInput
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                placeholderText: page.phrase
            }
            RowLayout {
                Layout.fillWidth: true
                Layout.margins: theme.space_l
                Layout.topMargin: theme.space_s
                AppButton {
                    ghost: true
                    text: page.s["usb.cancel"] || "Отмена"
                    onClicked: confirmDialog.close()
                }
                Item { Layout.fillWidth: true }
                AppButton {
                    text: page.s["usb.proceed"] || "Записать"
                    enabled: phraseInput.text.trim().toUpperCase() === page.phrase.toUpperCase()
                             && phraseInput.text !== ""
                    onClicked: {
                        const request = {
                            "source": page.source,
                            "device": page.device,
                            "mode": page.mode,
                            "phrase": phraseInput.text,
                            "recovery": page.recovery ? page.recoveryVersion : "",
                            "map": page.makeMap
                        }
                        confirmDialog.close()
                        bridge.writeUsb(request)
                    }
                }
            }
        }
    }

    FolderDialog {
        id: sourceDialog
        title: page.s["usb.source"] || "Источник EFI"
        onAccepted: {
            page.source = selectedFolder.toString().replace("file:///", "")
            page.persist()
        }
    }
}

import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "usbMapPage"
    readonly property var s: bridge.strings
    readonly property var ports: bridge.usbMapPorts
    readonly property var log: bridge.usbMapLog
    readonly property int limit: 15

    // Выбранные порты: ключ = контроллер + "\u0001" + имя порта.
    property var selection: ({})
    property int primed: -1
    property string saveResult: ""

    readonly property string storageText: {
        const items = bridge.storageWarnings
        if (items.length === 0)
            return page.s["storage.none"] || ""
        return items.join("\n")
    }
    readonly property string diskWarnText: bridge.diskMapWarnings.join("\n")

    function keyOf(controller, name) {
        return controller + "\u0001" + name
    }

    function isOn(controller, name) {
        return page.selection[page.keyOf(controller, name)] === true
    }

    function setOn(controller, name, value) {
        const next = {}
        for (const key in page.selection)
            next[key] = page.selection[key]
        const key = page.keyOf(controller, name)
        if (value)
            next[key] = true
        else
            delete next[key]
        page.selection = next
    }

    // По умолчанию — первые 15 портов контроллера, как видит macOS.
    function prime() {
        const next = {}
        const used = {}
        for (let i = 0; i < page.ports.length; i++) {
            const item = page.ports[i]
            const count = used[item.controller] || 0
            if (count < page.limit) {
                next[page.keyOf(item.controller, item.name)] = true
                used[item.controller] = count + 1
            }
        }
        page.selection = next
        page.primed = page.ports.length
    }

    function selectedList() {
        const out = []
        for (let i = 0; i < page.ports.length; i++) {
            const item = page.ports[i]
            if (page.isOn(item.controller, item.name))
                out.push({ "controller": item.controller, "name": item.name })
        }
        return out
    }

    function save(folder) {
        page.saveResult = bridge.saveUsbMap(page.selectedList(), folder)
    }

    // Плоский список: заголовок контроллера, затем его порты.
    readonly property var rows: {
        const order = []
        const groups = {}
        for (let i = 0; i < page.ports.length; i++) {
            const item = page.ports[i]
            let group = groups[item.controller]
            if (!group) {
                group = { name: item.controller, items: [] }
                groups[item.controller] = group
                order.push(group)
            }
            group.items.push(item)
        }
        const flat = []
        for (let j = 0; j < order.length; j++) {
            const group = order[j]
            let count = 0
            for (let k = 0; k < group.items.length; k++)
                if (page.isOn(group.name, group.items[k].name))
                    count++
            flat.push({ "header": true, "controller": group.name,
                        "count": count, "over": count > page.limit })
            for (let k = 0; k < group.items.length; k++) {
                const item = group.items[k]
                flat.push({ "header": false, "controller": item.controller,
                            "name": item.name, "index": item.index,
                            "text": item.connector_text, "known": item.known })
            }
        }
        return flat
    }

    readonly property int selectedCount: {
        let count = 0
        for (const key in page.selection)
            if (page.selection[key])
                count++
        return count
    }

    readonly property var overList: {
        const out = []
        for (let i = 0; i < page.rows.length; i++) {
            const row = page.rows[i]
            if (row.header && row.over)
                out.push(row.controller)
        }
        return out
    }

    readonly property string summary: {
        if (page.ports.length === 0)
            return page.s["usbmap.hint_types"] || ""
        if (page.overList.length > 0)
            return (page.s["usbmap.over_limit"] || "")
                .replace("{controllers}", page.overList.join(", "))
                .replace("{limit}", page.limit)
        return (page.s["usbmap.found"] || "")
            .replace("{ports}", page.selectedCount)
            .replace("{controllers}", page.rows.length > 0 ? page.countControllers() : 0)
    }

    function countControllers() {
        let count = 0
        for (let i = 0; i < page.rows.length; i++)
            if (page.rows[i].header)
                count++
        return count
    }

    Connections {
        target: bridge
        function onUsbMapChanged() {
            if (page.ports.length !== page.primed)
                page.prime()
        }
    }

    Component.onCompleted: {
        if (page.ports.length > 0 && page.ports.length !== page.primed)
            page.prime()
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Лимит, порты, журнал ----------
        ScrollView {
            id: leftScroll
            Layout.fillHeight: true
            Layout.preferredWidth: 470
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
                        text: page.s["usbmap.limit_title"] || "Лимит macOS"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["usbmap.limit_text"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["usbmap.ports_title"] || "USB-порты (UTBMap)"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["usbmap.ports_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            text: bridge.usbMapBusy ? (page.s["usbmap.running"] || "…")
                                                    : (page.s["usbmap.run"] || "Определить порты")
                            enabled: !bridge.usbMapBusy
                            onClicked: {
                                page.saveResult = ""
                                bridge.runUsbMap()
                            }
                        }
                        BusyIndicator {
                            running: bridge.usbMapBusy
                            visible: running
                            implicitWidth: 22
                            implicitHeight: 22
                        }
                        Item { Layout.fillWidth: true }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.ports.length > 0
                        text: page.summary
                        color: page.overList.length > 0 ? theme.danger : theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: page.ports.length === 0
                        text: bridge.usbMapBusy ? (page.s["usbmap.running"] || "")
                                                : (page.s["usbmap.log_hint"] || "")
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                Repeater {
                    model: page.rows

                    delegate: Item {
                        id: row
                        readonly property bool isHeader: modelData.header === true
                        readonly property string controller: modelData.controller || ""
                        readonly property string portName: modelData.name || ""
                        readonly property int portIndex: modelData.index === undefined
                                                         ? 0 : modelData.index
                        readonly property string connector: modelData.text || ""
                        readonly property bool known: modelData.known !== false

                        Layout.fillWidth: true
                        Layout.preferredHeight: isHeader ? 26 : (known ? 32 : 46)

                        Text {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            visible: row.isHeader
                            text: (page.s["usbmap.count"] || "{controller}: {count} из {limit}")
                                  .replace("{controller}", row.controller)
                                  .replace("{count}", "" + (modelData.count || 0))
                                  .replace("{limit}", "" + page.limit)
                            color: modelData.over === true ? theme.danger : theme.text
                            font.pixelSize: theme.font_small
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }

                        Rectangle {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.rightMargin: theme.space_s
                            visible: !row.isHeader
                            height: row.known ? 30 : 44
                            radius: theme.radius_m
                            color: rowHover.hovered ? theme.hover : "transparent"
                            border.width: 1
                            border.color: theme.border

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: theme.space_s
                                anchors.rightMargin: theme.space_s
                                spacing: theme.space_s

                                Rectangle {
                                    Layout.alignment: Qt.AlignVCenter
                                    width: 18
                                    height: 18
                                    radius: 4
                                    readonly property bool picked: page.isOn(row.controller, row.portName)
                                    color: picked ? theme.accent : "transparent"
                                    border.width: 1
                                    border.color: picked ? theme.accent : theme.border

                                    Text {
                                        anchors.centerIn: parent
                                        visible: parent.picked
                                        text: "\u2713"
                                        color: theme.accent_text
                                        font.pixelSize: theme.font_small
                                        font.weight: Font.Bold
                                    }
                                }

                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 0

                                    Text {
                                        Layout.fillWidth: true
                                        text: (page.s["usbmap.port_no"] || "порт {index}")
                                              .replace("{index}", "" + row.portIndex)
                                              + "  ·  " + row.portName
                                        color: theme.text
                                        font.pixelSize: theme.font_small
                                        elide: Text.ElideRight
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        text: row.connector
                                        color: theme.muted
                                        font.pixelSize: theme.font_small
                                        elide: Text.ElideRight
                                    }
                                }
                            }

                            HoverHandler { id: rowHover; cursorShape: Qt.PointingHandCursor }
                            TapHandler {
                                onTapped: page.setOn(row.controller, row.portName,
                                                     !page.isOn(row.controller, row.portName))
                            }
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_s
                    visible: page.ports.length > 0

                    AppButton {
                        text: page.s["usbmap.save"] || "Сохранить UTBMap.kext…"
                        enabled: page.selectedCount > 0
                        onClicked: mapDialog.open()
                    }
                    Item { Layout.fillWidth: true }
                }

                Text {
                    Layout.fillWidth: true
                    visible: page.saveResult !== ""
                    text: page.saveResult
                    color: theme.text
                    font.pixelSize: theme.font_small
                    wrapMode: Text.WordWrap
                }

                Text {
                    Layout.fillWidth: true
                    text: page.s["usbmap.dsdt_note"] || ""
                    color: theme.muted
                    font.pixelSize: theme.font_small
                    wrapMode: Text.WordWrap
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_xs
                    visible: page.log.length > 0

                    Text {
                        Layout.fillWidth: true
                        text: page.s["usbmap.log_title"] || "Журнал определения портов"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.log.join("\n")
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        font.family: "Consolas, Cascadia Mono, monospace"
                        wrapMode: Text.WrapAnywhere
                    }
                }
            }
        }

        // ---------- Накопители и карта дисков ----------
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
                        text: page.s["storage.title"] || "Накопители"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["storage.desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.storageText
                        color: theme.text
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["diskmap.title"] || "Карта дисков"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["diskmap.desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            ghost: true
                            text: bridge.diskMapBusy ? (page.s["diskmap.running"] || "…")
                                                     : (page.s["diskmap.scan"] || "Сканировать диски")
                            enabled: !bridge.diskMapBusy
                            onClicked: bridge.runDiskMap()
                        }
                        BusyIndicator {
                            running: bridge.diskMapBusy
                            visible: running
                            implicitWidth: 22
                            implicitHeight: 22
                        }
                        Item { Layout.fillWidth: true }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.diskWarnText !== ""
                        text: page.diskWarnText
                        color: theme.warn
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: bridge.diskMapText === "" && !bridge.diskMapBusy
                        text: page.s["diskmap.hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 320
                        visible: bridge.diskMapText !== ""
                        radius: theme.radius_m
                        color: theme.input_bg
                        border.width: 1
                        border.color: theme.border
                        clip: true

                        ScrollView {
                            anchors.fill: parent
                            anchors.margins: theme.space_s
                            contentWidth: availableWidth
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                            Text {
                                width: Math.max(implicitWidth, parent.width)
                                text: bridge.diskMapText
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

    FolderDialog {
        id: mapDialog
        title: page.s["usbmap.save"] || "Сохранить UTBMap.kext"
        onAccepted: page.save(selectedFolder.toString().replace("file:///", ""))
    }
}

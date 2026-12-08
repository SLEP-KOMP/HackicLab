import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "manualPage"
    readonly property var s: bridge.strings

    // --- выбор железа ---
    property bool laptop: false
    property string cpuKey: "intel-8d"
    property int cores: 4
    property string gpuKey: ""
    property string audio: ""
    property string ethKey: ""
    property string wifiKey: ""
    property string touchpadKey: "none"
    property string tbKey: ""
    property bool nvme: true
    property bool thunderbolt: false
    property bool airport: false

    // --- сборка ---
    property string macosKey: ""
    property bool macosTouched: false
    property string smbiosKey: ""
    property string folder: ""
    property bool guiPicker: false
    property bool usbToolbox: true

    property var catalog: ({})
    property var review: ({})

    readonly property var cpus: catalog.cpus || []
    readonly property var gpus: catalog.gpus || []
    readonly property var ethernets: catalog.ethernets || []
    readonly property var wifis: catalog.wifis || []
    readonly property var touchpads: catalog.touchpads || []
    readonly property var controllers: catalog.thunderbolt || []
    readonly property var macosList: review.macos || []
    readonly property var smbiosOptions: {
        const names = review.smbiosOptions || []
        const rows = [{ key: "", title: s["manual.smbios_auto"] || "Авто" }]
        for (let i = 0; i < names.length; i++)
            rows.push({ key: names[i], title: names[i] })
        return rows
    }
    readonly property string targetDir: folder !== "" ? folder : bridge.defaultDir

    function selection() {
        return {
            "cpu": page.cpuKey,
            "laptop": page.laptop,
            "cores": page.cores,
            "gpu": page.gpuKey,
            "audio": page.audio,
            "ethernet": page.ethKey,
            "wifi": page.wifiKey,
            "nvme": page.nvme,
            "thunderbolt": page.thunderbolt,
            "tb_model": page.tbKey,
            "touchpad": page.touchpadKey,
            "macos": page.macosKey,
            "smbios": page.smbiosKey,
            "airport": page.airport
        }
    }

    function recompute() {
        page.review = bridge.manualReview(page.selection())
        const list = page.review.macos || []
        let known = false
        let fallback = ""
        for (let i = 0; i < list.length; i++) {
            if (list[i].name === page.macosKey) known = true
            if (list[i].max && fallback === "") fallback = list[i].name
        }
        if (fallback === "" && list.length > 0) fallback = list[0].name
        if (!known || !page.macosTouched)
            page.macosKey = fallback
        if (!page.review.airportApplicable)
            page.airport = false
    }

    function loadCatalog() {
        page.catalog = bridge.manualCatalog(page.laptop)
        const defs = page.catalog.defaults || {}
        let found = false
        for (let i = 0; i < page.cpus.length; i++)
            if (page.cpus[i].key === page.cpuKey) found = true
        if (!found && page.cpus.length > 0)
            page.cpuKey = (defs.cpu && page.cpus.some(function (c) { return c.key === defs.cpu }))
                          ? defs.cpu : page.cpus[0].key
        if (!page.laptop) page.touchpadKey = "none"
        else if (page.touchpadKey === "none") page.touchpadKey = "ps2"
    }

    function applyScan() {
        const values = bridge.manualFromScan()
        if (!values || values.cpu === undefined) return
        page.laptop = values.laptop
        loadCatalog()
        page.cpuKey = values.cpu || page.cpuKey
        page.cores = values.cores || page.cores
        if (values.gpu) page.gpuKey = values.gpu
        page.audio = values.audio || ""
        page.ethKey = values.ethernet || ""
        page.wifiKey = values.wifi || ""
        page.nvme = values.nvme
        page.thunderbolt = values.thunderbolt
        page.tbKey = values.tb_model || ""
        page.touchpadKey = values.touchpad || page.touchpadKey
        page.smbiosKey = ""
        recompute()
    }

    Component.onCompleted: {
        loadCatalog()
        recompute()
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Шаг 1: железо ----------
        ScrollView {
            Layout.fillHeight: true
            Layout.preferredWidth: 420
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            Card {
                width: parent.width
                spacing: theme.space_s

                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_s
                    Text {
                        Layout.fillWidth: true
                        text: page.s["manual.step_hw"] || "Шаг 1. Железо"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    AppButton {
                        ghost: true
                        text: page.s["manual.from_scan"] || "Взять из сканирования"
                        onClicked: page.applyScan()
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_m
                    AppSwitch {
                        accessibleLabel: (page.s["manual.laptop"] || "Ноутбук")
                        checked: page.laptop
                        onToggled: {
                            page.laptop = checked
                            page.loadCatalog()
                            page.recompute()
                        }
                    }
                    Text {
                        text: page.s["manual.laptop"] || "Ноутбук"
                        color: theme.text
                        font.pixelSize: theme.font_body
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: (page.s["manual.cores"] || "Ядра") + ":"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    SpinBox {
                        from: 2
                        to: 64
                        value: page.cores
                        Accessible.role: Accessible.SpinBox
                        Accessible.name: page.s["manual.cores"] || "Ядра"
                        Accessible.focusable: true
                        implicitHeight: 34
                        onValueModified: {
                            page.cores = value
                            page.recompute()
                        }
                    }
                }

                Text { text: page.s["manual.cpu"] || "Процессор"; color: theme.muted; font.pixelSize: theme.font_small }
                AppCombo {
                    accessibleLabel: (page.s["manual.cpu"] || "Процессор")
                    Layout.fillWidth: true
                    options: page.cpus
                    currentKey: page.cpuKey
                    onPicked: function (key) { page.cpuKey = key; page.recompute() }
                }

                Text { text: page.s["manual.gpu"] || "Графика"; color: theme.muted; font.pixelSize: theme.font_small }
                AppCombo {
                    accessibleLabel: (page.s["manual.gpu"] || "Графика")
                    Layout.fillWidth: true
                    options: page.gpus
                    currentKey: page.gpuKey
                    onPicked: function (key) { page.gpuKey = key; page.recompute() }
                }

                Text { text: page.s["manual.audio"] || "Аудиокодек"; color: theme.muted; font.pixelSize: theme.font_small }
                AppField {
                    accessibleLabel: (page.s["manual.audio"] || "Аудиокодек")
                    Layout.fillWidth: true
                    text: page.audio
                    placeholderText: page.s["manual.audio_ph"] || "ALC256"
                    onTextChanged: page.audio = text
                    onEditingFinished: page.recompute()
                }

                Text { text: page.s["manual.eth"] || "Ethernet"; color: theme.muted; font.pixelSize: theme.font_small }
                AppCombo {
                    accessibleLabel: (page.s["manual.eth"] || "Ethernet")
                    Layout.fillWidth: true
                    options: page.ethernets
                    currentKey: page.ethKey
                    onPicked: function (key) { page.ethKey = key; page.recompute() }
                }

                Text { text: page.s["manual.wifi"] || "Wi-Fi"; color: theme.muted; font.pixelSize: theme.font_small }
                AppCombo {
                    accessibleLabel: (page.s["manual.wifi"] || "Wi-Fi")
                    Layout.fillWidth: true
                    options: page.wifis
                    currentKey: page.wifiKey
                    onPicked: function (key) { page.wifiKey = key; page.recompute() }
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_s
                    AppSwitch {
                        accessibleLabel: (page.s["build.wifi_airport_native"] || "AirportItlwm")
                        enabled: page.review.airportApplicable === true
                        checked: page.airport
                        onToggled: {
                            page.airport = checked
                            page.recompute()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["build.wifi_airport_native"] || "AirportItlwm"
                        color: theme.text
                        font.pixelSize: theme.font_small
                        opacity: page.review.airportApplicable === true ? 1.0 : 0.5
                        wrapMode: Text.WordWrap
                    }
                }

                Text {
                    text: page.s["manual.touchpad"] || "Тачпад"
                    visible: page.laptop
                    color: theme.muted
                    font.pixelSize: theme.font_small
                }
                AppCombo {
                    accessibleLabel: (page.s["manual.touchpad"] || "Тачпад")
                    Layout.fillWidth: true
                    visible: page.laptop
                    enabled: page.laptop
                    options: page.touchpads
                    currentKey: page.touchpadKey
                    onPicked: function (key) { page.touchpadKey = key; page.recompute() }
                }

                Text { text: page.s["manual.tb_row"] || "Thunderbolt"; color: theme.muted; font.pixelSize: theme.font_small }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_s
                    AppCombo {
                        accessibleLabel: (page.s["manual.tb_row"] || "Thunderbolt")
                        Layout.fillWidth: true
                        enabled: page.thunderbolt
                        options: page.controllers
                        currentKey: page.tbKey
                        onPicked: function (key) { page.tbKey = key; page.recompute() }
                    }
                    AppSwitch {
                        accessibleLabel: (page.s["manual.tb_row"] || "Thunderbolt")
                        checked: page.thunderbolt
                        onToggled: {
                            page.thunderbolt = checked
                            page.recompute()
                        }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_m
                    AppSwitch {
                        accessibleLabel: (page.s["manual.nvme"] || "NVMe")
                        checked: page.nvme
                        onToggled: {
                            page.nvme = checked
                            page.recompute()
                        }
                    }
                    Text {
                        text: page.s["manual.nvme"] || "NVMe"
                        color: theme.text
                        font.pixelSize: theme.font_body
                    }
                    Item { Layout.fillWidth: true }
                }

                Text { text: page.s["manual.smbios"] || "SMBIOS"; color: theme.muted; font.pixelSize: theme.font_small }
                AppCombo {
                    accessibleLabel: (page.s["manual.smbios"] || "SMBIOS")
                    Layout.fillWidth: true
                    options: page.smbiosOptions
                    currentKey: page.smbiosKey
                    onPicked: function (key) { page.smbiosKey = key; page.recompute() }
                }
            }
        }

        // ---------- Обзор и сборка ----------
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: parent.width
                spacing: theme.space_m

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_xs

                    Text {
                        Layout.fillWidth: true
                        text: page.s["manual.review"] || "Проверка по источникам"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    GridLayout {
                        Layout.fillWidth: true
                        columns: 2
                        columnSpacing: theme.space_l
                        rowSpacing: 2

                        Text { text: page.s["manual.r.gen"] || "Поколение"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            text: (page.review.generation || "—") + " · " + (page.review.codename || "")
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                        Text { text: page.s["manual.r.platform"] || "Платформа"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            text: page.review.platform || "—"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }
                        Text { text: page.s["manual.r.max"] || "Потолок"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            text: page.review.max_macos || "—"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }
                        Text { text: page.s["manual.r.smbios"] || "SMBIOS"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            text: page.review.smbios || "—"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }
                        Text { text: page.s["manual.r.kexts"] || "Kexts"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 0
                            text: (page.review.kext_count || 0) + ": "
                                  + ((page.review.kexts || []).join(", "))
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                        Text { text: page.s["manual.r.ssdts"] || "SSDT"; color: theme.muted; font.pixelSize: theme.font_small }
                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 0
                            text: (page.review.ssdts || []).join(", ") || "—"
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                    }

                    Repeater {
                        model: page.review.issues || []
                        delegate: Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 0
                            text: (modelData.level === "err" ? "✖ "
                                   : modelData.level === "warn" ? "⚠ "
                                   : modelData.level === "ok" ? "✔ " : "ℹ ") + modelData.text
                            color: modelData.level === "err" ? theme.danger
                                   : modelData.level === "warn" ? theme.warn
                                   : modelData.level === "ok" ? theme.ok : theme.muted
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
                        text: page.s["manual.step_build"] || "Шаг 2. Параметры и сборка"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    Text { text: page.s["wizard.sum.macos"] || "macOS"; color: theme.muted; font.pixelSize: theme.font_small }
                    AppCombo {
                        accessibleLabel: (page.s["wizard.sum.macos"] || "macOS")
                        Layout.fillWidth: true
                        options: page.macosList.map(function (item) {
                            return { key: item.name, title: item.name + " · " + item.version }
                        })
                        currentKey: page.macosKey
                        onPicked: function (key) { page.macosKey = key; page.macosTouched = true; page.recompute() }
                    }

                    Text { text: page.s["manual.pick"] || "Куда собрать EFI"; color: theme.muted; font.pixelSize: theme.font_small }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppField {
                            accessibleLabel: (page.s["manual.pick"] || "Куда собрать EFI")
                            Layout.fillWidth: true
                            text: page.folder
                            placeholderText: page.targetDir
                            onTextChanged: page.folder = text
                        }
                        AppButton {
                            ghost: true
                            text: "…"
                            onClicked: folderDialog.open()
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppSwitch {
                            accessibleLabel: (page.s["build.gui_picker"] || "OpenCanopy")
                            checked: page.guiPicker
                            onToggled: page.guiPicker = checked
                        }
                        Text {
                            text: page.s["build.gui_picker"] || "OpenCanopy"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }
                        Item { Layout.fillWidth: true }
                        AppSwitch {
                            accessibleLabel: "UTBMap"
                            checked: page.usbToolbox
                            onToggled: page.usbToolbox = checked
                        }
                        Text {
                            text: "UTBMap"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }
                    }

                    ProgressBar {
                        Layout.fillWidth: true
                        from: 0
                        to: 100
                        value: bridge.progress
                        visible: bridge.busy || bridge.progress > 0
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: bridge.busy
                        text: bridge.status
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppButton {
                            text: page.s["manual.build"] || "Собрать EFI"
                            enabled: !bridge.busy
                            onClicked: bridge.manualBuild(page.selection(),
                                                          page.targetDir,
                                                          page.guiPicker,
                                                          page.usbToolbox, false)
                        }
                        AppButton {
                            ghost: true
                            text: page.s["manual.open"] || "Открыть папку"
                            visible: bridge.buildOk && bridge.buildDir !== ""
                            onClicked: bridge.reveal(bridge.buildDir)
                        }
                        Item { Layout.fillWidth: true }
                        Text {
                            visible: bridge.progress === 100 && !bridge.busy
                            text: bridge.buildOk
                                  ? (page.s["manual.build.ok"] || "")
                                  : (page.s["manual.build.fail"] || "")
                            color: bridge.buildOk ? theme.ok : theme.danger
                            font.pixelSize: theme.font_small
                            font.weight: Font.DemiBold
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: doneText.implicitHeight + theme.space_m * 2
                        radius: theme.radius_m
                        color: theme.input_bg
                        border.width: 1
                        border.color: theme.border
                        visible: bridge.buildOk && bridge.buildDir !== ""

                        Text {
                            id: doneText
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            anchors.margins: theme.space_m
                            text: (page.s["wizard.build.saved"] || "").replace("{path}", bridge.buildDir)
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WrapAnywhere
                        }
                    }
                }
            }
        }
    }

    FolderDialog {
        id: folderDialog
        title: page.s["manual.pick"] || "Куда собрать EFI"
        onAccepted: page.folder = selectedFolder.toString().replace("file:///", "")
    }
}

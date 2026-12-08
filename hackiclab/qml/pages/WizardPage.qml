import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "wizardPage"
    property int step: 0
    property int maxStep: 0
    property string folder: ""
    property bool replaceMode: false
    property bool guiPicker: false
    property bool usbToolbox: true

    readonly property var s: bridge.strings
    readonly property var profile: bridge.profile
    readonly property var macos: bridge.macosList
    readonly property string targetDir: folder !== "" ? folder : bridge.defaultDir
    readonly property string maxName: {
        for (let i = 0; i < macos.length; i++)
            if (macos[i].max) return macos[i].name
        return ""
    }
    readonly property var steps: [
        s["wizard.step.hw"] || "Железо",
        s["wizard.step.macos"] || "macOS",
        s["wizard.step.target"] || "Носитель",
        s["wizard.step.mode"] || "Режим",
        s["wizard.step.wifi"] || "Wi-Fi",
        s["wizard.step.options"] || "Опции",
        s["wizard.step.summary"] || "Сборка"
    ]
    readonly property bool canAdvance: step === 0 ? !!profile.cpu
                                       : step === 1 ? bridge.macosName !== ""
                                       : true
    readonly property string hint: {
        if (step === 0)
            return profile.cpu ? (s["wizard.hint.hw"] || "") : (s["wizard.hint.scan"] || "")
        if (step === 1) return s["wizard.hint.macos"] || ""
        if (step === 2) return s["wizard.hint.target"] || ""
        if (step === 3)
            return replaceMode ? (s["wizard.mode.folder_replace_hint"] || "")
                               : (s["wizard.mode.folder_new_hint"] || "")
        if (step === 5) return s["wizard.hint.options"] || ""
        return ""
    }

    // Шаг сменился — проговариваем номер, название и подсказку: без этого
    // диктор молчал при переходах «Далее»/«Назад».
    function announceStep() {
        const parts = [(page.step + 1) + " / " + page.steps.length, page.steps[page.step]]
        if (page.hint !== "")
            parts.push(page.hint)
        Accessible.announce(parts.join(". "), Accessible.PoliteAnnouncement)
    }
    onStepChanged: page.announceStep()

    function goStep(index) {
        if (index > maxStep) return
        step = index
    }

    function advance() {
        if (!canAdvance || step >= 6) return
        step = step + 1
        maxStep = Math.max(maxStep, step)
    }

    function back() {
        if (step > 0) step = step - 1
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Шаги ----------
        RowLayout {
            Layout.fillWidth: true
            spacing: theme.space_xs
            Repeater {
                model: page.steps
                delegate: StepChip {
                    text: (index + 1) + ". " + modelData
                    active: page.step === index
                    enabled: index <= page.maxStep
                    opacity: enabled ? 1.0 : 0.5
                    onClicked: page.goStep(index)
                }
            }
            Item { Layout.fillWidth: true }
        }

        ScrollView {
            id: scroller
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: scroller.availableWidth
                spacing: theme.space_m

                // ---------- 1. Железо ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 0

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppButton {
                            text: page.s["wizard.hw.scan"] || "Сканировать железо"
                            enabled: !bridge.busy
                            onClicked: bridge.scan()
                        }
                        Text {
                            Layout.fillWidth: true
                            text: bridge.busy ? (bridge.status || "…")
                                  : (profile.cpu ? (page.s["wizard.hint.hw"] || "")
                                                 : (page.s["wizard.hw.empty"] || ""))
                            color: theme.muted
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        height: 1
                        color: theme.border
                        visible: !!profile.cpu
                    }

                    GridLayout {
                        Layout.fillWidth: true
                        visible: !!profile.cpu
                        columns: 2
                        columnSpacing: theme.space_l
                        rowSpacing: theme.space_xs

                        Text { text: "CPU"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.cpu || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                        Text { text: "GPU"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.gpu || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                        Text { text: "Audio"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.audio || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                        Text { text: "Ethernet"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.ethernet || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                        Text { text: "Wi-Fi"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.wifi || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                        Text { text: page.s["hw.smbios"] || "SMBIOS"; color: theme.muted; font.pixelSize: theme.font_muted }
                        Text {
                            Layout.fillWidth: true
                            text: profile.smbios || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                // ---------- 2. macOS ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 1

                    Text {
                        Layout.fillWidth: true
                        text: (page.s["wizard.macos.hint"] || "").replace("{max}", page.maxName)
                        color: theme.muted
                        font.pixelSize: theme.font_body
                        wrapMode: Text.WordWrap
                    }

                    GridLayout {
                        Layout.fillWidth: true
                        columns: 2
                        columnSpacing: theme.space_s
                        rowSpacing: theme.space_s

                        Repeater {
                            model: page.macos
                            delegate: Rectangle {
                                id: option
                                Layout.fillWidth: true
                                implicitHeight: body.implicitHeight + theme.space_m * 2
                                radius: theme.radius_m
                                color: bridge.macosName === modelData.name
                                       ? theme.panel
                                       : (hover.hovered ? theme.hover : "transparent")
                                border.width: bridge.macosName === modelData.name ? 2 : 1
                                border.color: bridge.macosName === modelData.name
                                              ? theme.accent : theme.border

                                ColumnLayout {
                                    id: body
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.verticalCenter: parent.verticalCenter
                                    anchors.margins: theme.space_m
                                    spacing: 1
                                    Text {
                                        Layout.fillWidth: true
                                        text: modelData.name
                                        color: theme.text
                                        font.pixelSize: theme.font_body
                                        font.weight: Font.DemiBold
                                        elide: Text.ElideRight
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        text: modelData.version + " · " + modelData.release
                                        color: theme.muted
                                        font.pixelSize: theme.font_small
                                    }
                                    Text {
                                        Layout.fillWidth: true
                                        visible: modelData.max
                                        text: page.s["wizard.macos.max"] || ""
                                        color: theme.accent
                                        font.pixelSize: theme.font_small
                                    }
                                }

                                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                                TapHandler { onTapped: bridge.setMacos(modelData.name) }
                            }
                        }
                    }
                }

                // ---------- 3. Носитель ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 2

                    Text {
                        Layout.fillWidth: true
                        text: page.s["wizard.target.hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_body
                        wrapMode: Text.WordWrap
                    }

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
                            text: page.s["wizard.target.folder"] || "Выбрать папку…"
                            onClicked: folderDialog.open()
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["wizard.mode.folder_new_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                // ---------- 4. Режим ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 3

                    Text {
                        Layout.fillWidth: true
                        text: page.s["wizard.mode.head_folder"] || ""
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s

                        Repeater {
                            model: [
                                { key: "new",
                                  title: page.s["wizard.mode.folder_new"] || "",
                                  desc: page.s["wizard.mode.folder_new_desc"] || "" },
                                { key: "replace",
                                  title: page.s["wizard.mode.folder_replace"] || "",
                                  desc: page.s["wizard.mode.folder_replace_desc"] || "" }
                            ]
                            delegate: Rectangle {
                                id: modeCard
                                Layout.fillWidth: true
                                implicitHeight: modeBody.implicitHeight + theme.space_m * 2
                                radius: theme.radius_m
                                color: selected ? theme.panel
                                                : (hover.hovered ? theme.hover : "transparent")
                                border.width: selected ? 2 : 1
                                border.color: selected ? theme.accent : theme.border

                                readonly property bool selected:
                                    (modelData.key === "replace") === page.replaceMode

                                ColumnLayout {
                                    id: modeBody
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.verticalCenter: parent.verticalCenter
                                    anchors.margins: theme.space_m
                                    spacing: theme.space_xs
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
                                        text: modelData.desc
                                        color: theme.muted
                                        font.pixelSize: theme.font_small
                                        wrapMode: Text.WordWrap
                                    }
                                }

                                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                                TapHandler {
                                    onTapped: page.replaceMode = modelData.key === "replace"
                                }
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.hint
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                // ---------- 5. Wi-Fi ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 4

                    Text {
                        Layout.fillWidth: true
                        text: profile.wifi && profile.wifi !== ""
                              ? "Wi-Fi: " + profile.wifi
                              : (page.s["wizard.wifi.not_found"] || "")
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["wizard.wifi.hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_body
                        wrapMode: Text.WordWrap
                    }
                }

                // ---------- 6. Опции ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 5

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppSwitch {
                            accessibleLabel: page.s["build.gui_picker"] || "OpenCanopy"
                            checked: page.guiPicker
                            onToggled: page.guiPicker = checked
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text {
                                Layout.fillWidth: true
                                text: page.s["build.gui_picker"] || "OpenCanopy"
                                color: theme.text
                                font.pixelSize: theme.font_body
                            }
                            Text {
                                Layout.fillWidth: true
                                text: page.s["wizard.options.canopy_desc"] || ""
                                color: theme.muted
                                font.pixelSize: theme.font_small
                                wrapMode: Text.WordWrap
                            }
                        }
                    }

                    Rectangle { Layout.fillWidth: true; height: 1; color: theme.border }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_m
                        AppSwitch {
                            accessibleLabel: "UTBMap / USBToolBox"
                            checked: page.usbToolbox
                            onToggled: page.usbToolbox = checked
                        }
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text {
                                Layout.fillWidth: true
                                text: "UTBMap / USBToolBox"
                                color: theme.text
                                font.pixelSize: theme.font_body
                            }
                            Text {
                                Layout.fillWidth: true
                                text: page.s["wizard.options.utb_desc"] || ""
                                color: theme.muted
                                font.pixelSize: theme.font_small
                                wrapMode: Text.WordWrap
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.hint
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                // ---------- 7. Сборка ----------
                Card {
                    Layout.fillWidth: true
                    visible: page.step === 6

                    GridLayout {
                        Layout.fillWidth: true
                        columns: 2
                        columnSpacing: theme.space_l
                        rowSpacing: theme.space_xs

                        Text {
                            text: page.s["wizard.sum.macos"] || "macOS"
                            color: theme.muted
                            font.pixelSize: theme.font_muted
                        }
                        Text {
                            Layout.fillWidth: true
                            text: bridge.macosName || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
                        }

                        Text {
                            text: page.s["wizard.sum.target"] || "Куда"
                            color: theme.muted
                            font.pixelSize: theme.font_muted
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.targetDir
                                  + (page.replaceMode ? "\\EFI" : "\\HackicLab-EFI-…")
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WrapAnywhere
                        }

                        Text {
                            text: page.s["wizard.sum.mode"] || "Режим"
                            color: theme.muted
                            font.pixelSize: theme.font_muted
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.replaceMode
                                  ? (page.s["wizard.mode.folder_replace"] || "")
                                  : (page.s["wizard.mode.folder_new"] || "")
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }

                        Text {
                            text: page.s["wizard.sum.wifi"] || "Wi-Fi"
                            color: theme.muted
                            font.pixelSize: theme.font_muted
                        }
                        Text {
                            Layout.fillWidth: true
                            text: profile.wifi || "—"
                            color: theme.text
                            font.pixelSize: theme.font_body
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
                            text: page.s["wizard.build.start"] || "Собрать EFI"
                            enabled: !bridge.busy && !!profile.cpu && bridge.macosName !== ""
                            onClicked: bridge.build(page.targetDir, page.guiPicker,
                                                    page.usbToolbox, bridge.macosName,
                                                    page.replaceMode)
                        }
                        AppButton {
                            ghost: true
                            text: page.s["wizard.build.open"] || "Открыть папку"
                            visible: bridge.buildOk && bridge.buildDir !== ""
                            onClicked: bridge.reveal(bridge.buildDir)
                        }
                        Item { Layout.fillWidth: true }
                        Text {
                            visible: bridge.progress === 100 && !bridge.busy
                            text: bridge.buildOk
                                  ? (page.s["wizard.build.ok"] || "")
                                  : (page.s["wizard.build.fail"] || "")
                            color: bridge.buildOk ? theme.ok : theme.danger
                            font.pixelSize: theme.font_body
                            font.weight: Font.DemiBold
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.topMargin: theme.space_xs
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

                Item { Layout.fillHeight: true }
            }
        }

        // ---------- Подвал мастера ----------
        RowLayout {
            Layout.fillWidth: true
            spacing: theme.space_m

            AppButton {
                ghost: true
                text: page.s["wizard.back"] || "Назад"
                visible: page.step > 0
                onClicked: page.back()
            }
            Text {
                Layout.fillWidth: true
                text: page.canAdvance ? page.hint
                                      : (page.s["wizard.hw.need_scan"] || "")
                color: theme.muted
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
            AppButton {
                text: page.s["wizard.next"] || "Далее"
                visible: page.step < 6
                enabled: page.canAdvance
                onClicked: page.advance()
            }
        }
    }

    FolderDialog {
        id: folderDialog
        title: page.s["wizard.target.folder"] || "Папка для EFI"
        onAccepted: page.folder = selectedFolder.toString().replace("file:///", "")
    }
}

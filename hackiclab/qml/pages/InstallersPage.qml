import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "installersPage"
    readonly property var s: bridge.strings
    readonly property var versions: bridge.recoveryVersions
    readonly property var log: bridge.installerLog

    property string kind: "recovery"
    property string version: ""

    // Для сценариев: открыть подтверждение полного установщика без скачивания.
    property bool confirmRequest: false
    onConfirmRequestChanged: {
        if (page.confirmRequest) {
            page.kind = "full"
            confirmDialog.open()
            page.confirmRequest = false
        }
    }

    readonly property bool busy: bridge.installerBusy
    readonly property int progress: bridge.installerProgress
    readonly property bool indefinite: busy && progress < 0
    readonly property var kinds: [
        { "key": "recovery", "title": s["installers.kind_recovery"] || "Recovery (~1 ГБ)" },
        { "key": "full", "title": s["installers.kind_full"] || "Полный установщик" }
    ]

    Component.onCompleted: {
        if (page.version === "" && page.versions.length > 0)
            page.version = page.versions[0].key
    }

    function start() {
        if (page.kind === "full") {
            confirmDialog.open()
            return
        }
        bridge.downloadInstaller(page.kind, page.version)
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        ScrollView {
            id: leftScroll
            Layout.fillHeight: true
            Layout.preferredWidth: 480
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
                        text: page.s["installers.kind"] || "Что скачать"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    Repeater {
                        model: page.kinds

                        delegate: Rectangle {
                            id: kindRow
                            readonly property bool active: page.kind === modelData.key
                            Layout.fillWidth: true
                            implicitHeight: 46
                            radius: theme.radius_m
                            color: active ? theme.panel : (kindHover.hovered ? theme.hover : "transparent")
                            border.width: active ? 2 : 1
                            border.color: active ? theme.accent : theme.border

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: theme.space_m
                                anchors.rightMargin: theme.space_m
                                spacing: theme.space_s

                                Rectangle {
                                    Layout.alignment: Qt.AlignVCenter
                                    width: 16
                                    height: 16
                                    radius: 8
                                    color: "transparent"
                                    border.width: kindRow.active ? 5 : 1
                                    border.color: kindRow.active ? theme.accent : theme.border
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.title
                                    color: theme.text
                                    font.pixelSize: theme.font_body
                                    elide: Text.ElideRight
                                }
                            }

                            HoverHandler { id: kindHover; cursorShape: Qt.PointingHandCursor }
                            TapHandler { onTapped: page.kind = modelData.key }
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["installers.version"] || "Версия macOS"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppCombo {
                        accessibleLabel: (page.s["installers.version"] || "Версия macOS")
                        Layout.fillWidth: true
                        options: page.versions
                        currentKey: page.version
                        onPicked: function (key) { page.version = key }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["installers.dest"] || "Папка загрузок"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppField {
                            accessibleLabel: (page.s["installers.dest"] || "Папка загрузок")
                            Layout.fillWidth: true
                            text: bridge.installersDir
                            readOnly: true
                            onEditingFinished: bridge.setInstallersDir(text)
                        }
                        AppButton {
                            ghost: true
                            text: "…"
                            onClicked: destDialog.open()
                        }
                        AppButton {
                            ghost: true
                            text: page.s["installers.open"] || "Открыть папку"
                            onClicked: bridge.openInstallersDir()
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["installers.pick_hint"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            text: page.busy ? (page.s["installers.running"] || "Скачивание…")
                                            : (page.s["installers.download"] || "Скачать")
                            enabled: !page.busy && page.version !== ""
                            onClicked: page.start()
                        }
                        BusyIndicator {
                            running: page.busy
                            visible: running
                            implicitWidth: 22
                            implicitHeight: 22
                        }
                        Item { Layout.fillWidth: true }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["installers.note"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }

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
                        text: bridge.installerStatus !== ""
                              ? bridge.installerStatus
                              : (page.s["installers.subtitle"] || "")
                        color: theme.text
                        font.pixelSize: theme.font_body
                        wrapMode: Text.WordWrap
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: 8
                        visible: page.busy && !page.indefinite
                        radius: 4
                        color: theme.input_bg

                        Rectangle {
                            width: parent.width * Math.max(0, Math.min(100, page.progress)) / 100
                            height: parent.height
                            radius: 4
                            color: theme.accent
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.busy
                        text: (page.s["installers.running"] || "")
                              + (page.indefinite ? "" : "  " + Math.max(0, Math.min(100, page.progress)) + "%")
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Rectangle {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 360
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
                                text: page.log.length > 0 ? page.log.join("\n") : "\u2014"
                                color: page.log.length > 0 ? theme.text : theme.muted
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
        width: 460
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

            Text {
                Layout.fillWidth: true
                Layout.margins: theme.space_l
                Layout.bottomMargin: 0
                text: page.s["installers.title"] || "Установщики macOS"
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
            }
            Text {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_l
                Layout.rightMargin: theme.space_l
                text: (page.s["installers.full_confirm"] || "")
                      .replace("{name}", page.version)
                      .replace("{size}", "10\u201318")
                color: theme.text
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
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
                    text: page.s["installers.download"] || "Скачать"
                    onClicked: {
                        confirmDialog.close()
                        bridge.downloadInstaller("full", page.version)
                    }
                }
            }
        }
    }

    FolderDialog {
        id: destDialog
        title: page.s["installers.pick_title"] || "Куда сохранять установщики"
        currentFolder: "file:///" + bridge.installersDir
        onAccepted: bridge.setInstallersDir(
                        selectedFolder.toString().replace("file:///", ""))
    }
}

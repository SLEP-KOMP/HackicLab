import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "validationPage"
    readonly property var s: bridge.strings
    property string path: ""
    readonly property var counts: bridge.issueCounts
    readonly property int total: bridge.issues.length

    readonly property string summary: {
        const tpl = page.s["validate.audit_summary"] || ""
        return tpl.replace("{e}", counts.err || 0)
                  .replace("{w}", counts.warn || 0)
                  .replace("{i}", counts.info || 0)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Путь и запуск ----------
        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: page.s["validate.audit_title"] || ""
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                text: page.s["validate.audit_hint"] || ""
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s
                AppField {
                    accessibleLabel: (page.s["validate.path"] || "Путь к config.plist")
                    id: pathField
                    Layout.fillWidth: true
                    text: page.path
                    placeholderText: page.s["validate.audit_need_path"] || ""
                    onTextChanged: page.path = text
                    onAccepted: bridge.check(page.path)
                }
                AppButton {
                    ghost: true
                    text: page.s["validate.browse"] || "config.plist…"
                    onClicked: fileDialog.open()
                }
                AppButton {
                    ghost: true
                    text: page.s["validate.pick_folder"] || "Папка EFI…"
                    onClicked: folderDialog.open()
                }
                AppButton {
                    ghost: true
                    text: page.s["validate.last_build_btn"] || "Последняя сборка"
                    visible: bridge.buildDir !== ""
                    onClicked: {
                        page.path = bridge.buildDir
                        bridge.check(page.path)
                    }
                }
                AppButton {
                    text: bridge.checking
                          ? (page.s["validate.audit_running"] || "Аудит EFI…")
                          : (page.s["validate.run"] || "Проверить")
                    enabled: !bridge.checking
                    onClicked: bridge.check(page.path)
                }
            }
        }

        // ---------- Сводка ----------
        Card {
            Layout.fillWidth: true
            visible: page.total > 0

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_l

                Text {
                    text: page.summary
                    color: theme.text
                    font.pixelSize: theme.font_body
                    font.weight: Font.DemiBold
                }
                Item { Layout.fillWidth: true }
                Text {
                    text: page.s["validate.invalid"] || ""
                    visible: (page.counts.err || 0) > 0
                    color: theme.danger
                    font.pixelSize: theme.font_small
                    font.weight: Font.DemiBold
                }
            }
        }

        // ---------- Список замечаний ----------
        ListView {
            id: list
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: page.total > 0
            model: bridge.issues
            spacing: theme.space_s
            clip: true
            boundsBehavior: Flickable.StopAtBounds

            delegate: IssueRow {
                width: list.width
                tone: modelData.tone
                title: modelData.title
                detail: modelData.detail
                fix: modelData.fix
            }
        }

        // ---------- Пустое состояние ----------
        Card {
            Layout.fillWidth: true
            visible: page.total === 0

            Text {
                Layout.fillWidth: true
                text: page.path === ""
                      ? (page.s["validate.no_result"] || "")
                      : (page.s["validate.audit_no_findings"] || "")
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                text: page.s["validate.subtitle"] || ""
                color: theme.muted
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
        }

        Item { Layout.fillHeight: page.total === 0 }
    }

    FileDialog {
        id: fileDialog
        title: page.s["validate.title"] || "config.plist"
        fileMode: FileDialog.OpenFile
        nameFilters: ["config.plist", "*.plist", "*"]
        onAccepted: {
            page.path = selectedFile.toString().replace("file:///", "")
            bridge.check(page.path)
        }
    }

    FolderDialog {
        id: folderDialog
        title: page.s["validate.pick_folder"] || "Папка EFI"
        onAccepted: {
            page.path = selectedFolder.toString().replace("file:///", "")
            bridge.check(page.path)
        }
    }
}

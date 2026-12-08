import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "settingsPage"
    readonly property var s: bridge.strings

    readonly property var themeOptions: [
        { key: "system", title: page.s["settings.theme_system"] || "Системная" },
        { key: "dark", title: page.s["settings.theme_dark"] || "Тёмная" },
        { key: "light", title: page.s["settings.theme_light"] || "Светлая" }
    ]
    readonly property var accents: ["", "#8b5cf6", "#3b82f6", "#06b6d4",
                                    "#10b981", "#f59e0b", "#ef4444", "#ec4899"]

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- Тема ----------
        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: page.s["settings.theme"] || "Тема оформления"
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s

                Repeater {
                    model: page.themeOptions
                    delegate: Rectangle {
                        id: themeTile
                        Layout.fillWidth: true
                        implicitHeight: 46
                        radius: theme.radius_m
                        color: bridge.themeName === modelData.key
                               ? theme.panel : (hover.hovered ? theme.hover : "transparent")
                        border.width: bridge.themeName === modelData.key ? 2 : 1
                        border.color: bridge.themeName === modelData.key
                                      ? theme.accent : theme.border

                        Text {
                            anchors.centerIn: parent
                            text: modelData.title
                            color: bridge.themeName === modelData.key
                                   ? theme.text : theme.muted
                            font.pixelSize: theme.font_body
                            font.weight: bridge.themeName === modelData.key
                                         ? Font.DemiBold : Font.Normal
                        }

                        HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                        TapHandler { onTapped: bridge.setTheme(modelData.key) }
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: page.s["settings.accent"] || "Акцентный цвет"
                color: theme.text
                font.pixelSize: theme.font_body
                font.weight: Font.DemiBold
                Layout.topMargin: theme.space_xs
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s

                Repeater {
                    model: page.accents
                    delegate: Rectangle {
                        id: swatch
                        implicitWidth: modelData === "" ? 92 : 30
                        implicitHeight: 30
                        radius: 8
                        color: modelData === "" ? theme.panel : modelData
                        border.width: bridge.accent === modelData ? 2 : 1
                        border.color: bridge.accent === modelData
                                      ? theme.text : theme.border

                        Text {
                            anchors.centerIn: parent
                            visible: modelData === ""
                            text: page.s["settings.accent_theme"] || "Как в теме"
                            color: theme.text
                            font.pixelSize: theme.font_small
                        }

                        HoverHandler { cursorShape: Qt.PointingHandCursor }
                        TapHandler { onTapped: bridge.setAccent(modelData) }
                    }
                }
                Item { Layout.fillWidth: true }
            }
        }

        // ---------- Язык ----------
        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: page.s["settings.language"] || "Язык интерфейса"
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s

                Repeater {
                    model: bridge.languages
                    delegate: Rectangle {
                        id: langTile
                        Layout.fillWidth: true
                        implicitHeight: 44
                        radius: theme.radius_m
                        color: modelData.active
                               ? theme.panel : (hover.hovered ? theme.hover : "transparent")
                        border.width: modelData.active ? 2 : 1
                        border.color: modelData.active ? theme.accent : theme.border

                        Text {
                            anchors.centerIn: parent
                            text: modelData.native
                            color: theme.text
                            font.pixelSize: theme.font_body
                            font.weight: modelData.active ? Font.DemiBold : Font.Normal
                        }

                        HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                        TapHandler { onTapped: bridge.setLanguage(modelData.code) }
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                text: page.s["settings.subtitle"] || ""
                color: theme.muted
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
        }

        Item { Layout.fillHeight: true }
    }
}

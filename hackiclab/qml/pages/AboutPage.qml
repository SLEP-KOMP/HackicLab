import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "aboutPage"
    readonly property var s: bridge.strings
    readonly property var links: bridge.links

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: "HackicLab"
                color: theme.text
                font.pixelSize: 28
                font.weight: Font.ExtraBold
            }
            Text {
                Layout.fillWidth: true
                text: page.s["about.tagline"] || ""
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s
                Text {
                    text: page.s["about.version"] || "Версия"
                    color: theme.muted
                    font.pixelSize: theme.font_small
                }
                Text {
                    text: bridge.version + " · " + bridge.licenseName
                    color: theme.text
                    font.pixelSize: theme.font_body
                    font.weight: Font.DemiBold
                }
                Item { Layout.fillWidth: true }
            }
        }

        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: page.s["about.whatis"] || ""
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
            }
            Text {
                Layout.fillWidth: true
                text: page.s["about.whatis_text"] || ""
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                text: page.s["about.disc"] || ""
                color: theme.text
                font.pixelSize: theme.font_body
                font.weight: Font.DemiBold
                Layout.topMargin: theme.space_xs
            }
            Text {
                Layout.fillWidth: true
                text: page.s["about.disc_text"] || ""
                color: theme.muted
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
        }

        Card {
            Layout.fillWidth: true

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_s
                AppButton {
                    ghost: true
                    text: page.s["about.link_releases"] || "Релизы"
                    onClicked: bridge.openUrl(page.links.releases)
                }
                AppButton {
                    ghost: true
                    text: page.s["about.link_github"] || "GitHub"
                    onClicked: bridge.openUrl(page.links.github)
                }
                AppButton {
                    ghost: true
                    text: page.s["about.link_issues"] || "Issues"
                    onClicked: bridge.openUrl(page.links.issues)
                }
                Item { Layout.fillWidth: true }
            }
        }

        Item { Layout.fillHeight: true }
    }
}

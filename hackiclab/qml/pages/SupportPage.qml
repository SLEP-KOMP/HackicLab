import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "supportPage"
    readonly property var s: bridge.strings
    readonly property var links: bridge.links
    readonly property bool isRu: bridge.language === "ru"

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        // ---------- ЮMoney: только для российской локализации ----------
        Card {
            Layout.fillWidth: true
            visible: page.isRu

            Text {
                Layout.fillWidth: true
                text: page.s["donate.title"] || ""
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                text: page.s["donate.subtitle"] || ""
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: theme.border }

            RowLayout {
                Layout.fillWidth: true
                spacing: theme.space_m
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    Text {
                        Layout.fillWidth: true
                        text: page.s["donate.wallet"] || "Кошелёк ЮMoney"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.links.wallet
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                }
                AppButton {
                    ghost: true
                    text: page.s["donate.copy"] || "Скопировать номер кошелька"
                    onClicked: bridge.copyText(page.links.wallet)
                }
                AppButton {
                    text: page.s["donate.pay"] || "Открыть страницу перевода"
                    onClicked: bridge.openUrl(page.links.yoomoney)
                }
            }

            Text {
                Layout.fillWidth: true
                text: page.s["donate.legal"] || ""
                color: theme.muted
                font.pixelSize: theme.font_small
                wrapMode: Text.WordWrap
            }
        }

        // ---------- DonationAlerts: есть в обеих локализациях ----------
        Card {
            Layout.fillWidth: true

            Text {
                Layout.fillWidth: true
                text: page.s["donate.da_title"] || ""
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                text: page.s["donate.da_text"] || ""
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            RowLayout {
                Layout.fillWidth: true
                AppButton {
                    text: page.s["donate.da_button"] || "Открыть DonationAlerts"
                    onClicked: bridge.openUrl(page.links.alerts)
                }
                Item { Layout.fillWidth: true }
            }
        }

        Item { Layout.fillHeight: true }
    }
}

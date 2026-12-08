import QtQuick
import QtQuick.Layouts
import "../components"

Item {
    id: page
    property string title: ""
    property string sub: ""

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        Card {
            Layout.fillWidth: true
            Layout.topMargin: theme.space_s
            Text {
                Layout.fillWidth: true
                text: page.title
                color: theme.text
                font.pixelSize: theme.font_h2
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
            Text {
                Layout.fillWidth: true
                visible: text !== ""
                text: page.sub
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
            Rectangle {
                Layout.fillWidth: true
                Layout.topMargin: theme.space_xs
                height: 1
                color: theme.border
            }
            Text {
                Layout.fillWidth: true
                text: "Этот раздел пока работает в классическом интерфейсе. "
                      + "Запустите HackicLab без флага --qml, чтобы открыть его: "
                      + "перенос идёт по одному разделу, чтобы не потерять логику."
                color: theme.muted
                font.pixelSize: theme.font_body
                wrapMode: Text.WordWrap
            }
        }

        Item { Layout.fillHeight: true }
    }
}

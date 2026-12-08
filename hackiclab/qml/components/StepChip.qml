import QtQuick

Rectangle {
    id: chip
    property string text: ""
    property bool active: false
    signal clicked()

    implicitHeight: 30
    implicitWidth: label.implicitWidth + theme.space_l * 2
    radius: 15
    color: chip.active ? theme.accent : (hover.hovered ? theme.panel : "transparent")
    border.width: 1
    border.color: chip.active ? theme.accent : theme.border

    Text {
        id: label
        anchors.centerIn: parent
        text: chip.text
        color: chip.active ? theme.accent_text : theme.muted
        font.pixelSize: theme.font_small
        font.weight: chip.active ? Font.DemiBold : Font.Normal
    }

    HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
    TapHandler { onTapped: chip.clicked() }
}

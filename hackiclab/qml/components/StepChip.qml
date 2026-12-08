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
    border.width: chip.activeFocus ? 2 : 1
    border.color: chip.active ? theme.accent
                  : (chip.activeFocus ? theme.text : theme.border)

    // Шаг мастера — тоже кнопка: с клавиатуры и для скринридера.
    focus: false
    activeFocusOnTab: true
    Accessible.role: Accessible.PageTab
    Accessible.name: chip.text
    Accessible.selected: chip.active
    Accessible.focusable: true
    Accessible.onPressAction: chip.clicked()

    Keys.onPressed: function (event) {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return
                || event.key === Qt.Key_Enter) {
            chip.clicked()
            event.accepted = true
        }
    }

    Text {
        id: label
        anchors.centerIn: parent
        text: chip.text
        color: chip.active ? theme.accent_text : theme.muted
        font.pixelSize: theme.font_small
        font.weight: chip.active ? Font.DemiBold : Font.Normal
    }

    HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
    TapHandler {
        onTapped: {
            chip.forceActiveFocus()
            chip.clicked()
        }
    }
}

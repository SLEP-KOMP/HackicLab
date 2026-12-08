import QtQuick
import QtQuick.Controls

Button {
    id: control
    property bool ghost: false
    property color tone: theme.accent

    implicitHeight: 38
    leftPadding: theme.space_l
    rightPadding: theme.space_l
    font.pixelSize: theme.font_body
    font.weight: Font.DemiBold
    hoverEnabled: true

    contentItem: Text {
        text: control.text
        color: control.ghost ? theme.text : theme.accent_text
        font: control.font
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
        opacity: control.enabled ? 1.0 : 0.45
    }

    HoverHandler { cursorShape: Qt.PointingHandCursor }

    background: Rectangle {
        radius: theme.radius_m
        color: {
            if (!control.enabled)
                return control.ghost ? "transparent" : theme.border
            if (control.ghost)
                return control.down || control.hovered ? theme.hover : "transparent"
            if (control.down)
                return Qt.darker(control.tone, 1.15)
            return control.hovered ? Qt.lighter(control.tone, 1.08) : control.tone
        }
        border.width: control.ghost ? 1 : 0
        border.color: theme.border
    }
}

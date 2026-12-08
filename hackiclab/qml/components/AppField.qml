import QtQuick
import QtQuick.Controls

TextField {
    id: field

    implicitHeight: 38
    leftPadding: theme.space_m
    rightPadding: theme.space_m
    color: theme.text
    placeholderTextColor: theme.muted
    selectionColor: theme.accent
    selectedTextColor: theme.accent_text
    font.pixelSize: theme.font_body
    selectByMouse: true

    background: Rectangle {
        radius: theme.radius_m
        color: theme.input_bg
        border.width: field.activeFocus ? 2 : 1
        border.color: field.activeFocus ? theme.accent : theme.border
    }
}

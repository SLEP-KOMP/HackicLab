import QtQuick
import QtQuick.Controls

TextField {
    id: field

    // Подпись для скринридера: плейсхолдер обычно пример («192.168.1.50»),
    // а не название поля, поэтому диктору нужен отдельный текст.
    property string accessibleLabel: ""

    implicitHeight: 38
    leftPadding: theme.space_m
    rightPadding: theme.space_m
    color: theme.text
    placeholderTextColor: theme.muted
    selectionColor: theme.accent
    selectedTextColor: theme.accent_text
    font.pixelSize: theme.font_body
    selectByMouse: true

    focusPolicy: Qt.StrongFocus
    Accessible.role: Accessible.EditableText
    Accessible.name: field.accessibleLabel !== "" ? field.accessibleLabel
                    : (field.placeholderText !== "" ? field.placeholderText : field.text)
    Accessible.description: field.placeholderText
    Accessible.focusable: true

    background: Rectangle {
        radius: theme.radius_m
        color: theme.input_bg
        border.width: field.activeFocus ? 2 : 1
        border.color: field.activeFocus ? theme.accent : theme.border
    }
}

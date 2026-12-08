import QtQuick
import QtQuick.Controls

Switch {
    id: control

    // Название для скринридера: сам переключатель без подписи читается
    // как «флажок» без пояснений.
    property string accessibleLabel: ""

    implicitWidth: 46
    implicitHeight: 26
    padding: 0
    spacing: 0
    focusPolicy: Qt.StrongFocus

    Accessible.role: Accessible.CheckBox
    Accessible.name: control.accessibleLabel
    Accessible.checked: control.checked
    Accessible.focusable: true
    Accessible.onToggleAction: control.toggle()

    indicator: Rectangle {
        implicitWidth: 44
        implicitHeight: 24
        x: control.leftPadding
        y: parent.height / 2 - height / 2
        radius: 12
        color: control.checked
               ? (control.enabled ? theme.accent : theme.border)
               : (control.enabled ? theme.input_bg : theme.panel)
        border.width: control.activeFocus ? 2 : 1
        border.color: control.activeFocus ? theme.text
                      : (control.checked ? "transparent" : theme.border)

        Rectangle {
            width: 18
            height: 18
            radius: 9
            y: 3
            x: control.checked ? parent.width - width - 3 : 3
            color: control.checked ? theme.accent_text
                                   : (control.enabled ? theme.muted : theme.border)
        }
    }

    contentItem: Item {}

    HoverHandler { cursorShape: control.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor }
}

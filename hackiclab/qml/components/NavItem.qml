import QtQuick
import QtQuick.Controls

Item {
    id: navItem
    property string icon: ""
    property string title: ""
    property string sub: ""
    property bool active: false
    property bool enabledPage: true
    signal clicked()

    implicitHeight: 52

    // Пункт меню должен ловить Tab, Space и Enter: иначе до разделов нельзя
    // добраться с клавиатуры, а скринридер видит только рисунок.
    focus: false
    activeFocusOnTab: navItem.enabledPage
    Accessible.role: Accessible.ListItem
    Accessible.name: navItem.sub !== "" ? navItem.title + ". " + navItem.sub : navItem.title
    Accessible.selected: navItem.active
    Accessible.focusable: navItem.enabledPage
    Accessible.onPressAction: if (navItem.enabledPage) navItem.clicked()

    Keys.onPressed: function (event) {
        if (event.key === Qt.Key_Space || event.key === Qt.Key_Return
                || event.key === Qt.Key_Enter) {
            if (navItem.enabledPage)
                navItem.clicked()
            event.accepted = true
        }
    }

    Rectangle {
        id: pill
        anchors.fill: parent
        radius: theme.radius_m
        color: navItem.active ? theme.accent : (hover.hovered && navItem.enabledPage
                                                ? theme.hover : "transparent")
        opacity: navItem.active ? 0.16 : 1.0
        border.width: navItem.activeFocus ? 2 : 0
        border.color: theme.accent
    }

    Rectangle {
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        width: 3
        height: 24
        radius: 2
        color: theme.accent
        visible: navItem.active
    }

    Row {
        id: row
        anchors.fill: parent
        anchors.leftMargin: theme.space_m
        anchors.rightMargin: theme.space_s
        spacing: theme.space_s

        Item {
            width: 26
            height: 26
            anchors.verticalCenter: parent.verticalCenter
            Rectangle {
                anchors.fill: parent
                radius: 8
                color: navItem.active ? theme.accent : "transparent"
                opacity: navItem.active ? 0.22 : 1
            }
            Text {
                anchors.centerIn: parent
                text: navItem.icon
                font.pixelSize: 13
                color: theme.text
                opacity: navItem.enabledPage ? 1.0 : 0.5
            }
        }

        Column {
            width: row.width - 26 - theme.space_s
            anchors.verticalCenter: parent.verticalCenter
            spacing: 1
            Text {
                width: parent.width
                text: navItem.title
                elide: Text.ElideRight
                color: navItem.active ? theme.text
                                      : (hover.hovered && navItem.enabledPage
                                         ? theme.text : theme.muted)
                font.pixelSize: theme.font_body
                font.weight: navItem.active ? Font.DemiBold : Font.Normal
                opacity: navItem.enabledPage ? 1.0 : 0.72
            }
            Text {
                width: parent.width
                text: navItem.sub
                elide: Text.ElideRight
                visible: navItem.sub !== ""
                color: theme.muted
                font.pixelSize: theme.font_small
                opacity: navItem.enabledPage ? 0.85 : 0.55
            }
        }
    }

    HoverHandler {
        id: hover
        cursorShape: navItem.enabledPage ? Qt.PointingHandCursor : Qt.ArrowCursor
    }

    TapHandler {
        enabled: navItem.enabledPage
        onTapped: {
            navItem.forceActiveFocus()
            navItem.clicked()
        }
    }
}

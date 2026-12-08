import QtQuick
import QtQuick.Controls

Item {
    id: combo
    property var options: []
    property string currentKey: ""
    property bool hoverable: true

    signal picked(string key)

    implicitHeight: 38
    implicitWidth: 220

    readonly property string currentTitle: {
        for (let i = 0; i < options.length; i++)
            if (options[i].key === currentKey) return options[i].title
        return options.length > 0 ? options[0].title : ""
    }

    Rectangle {
        id: box
        anchors.fill: parent
        radius: theme.radius_m
        color: theme.input_bg
        border.width: 1
        border.color: popup.visible ? theme.accent : theme.border
        opacity: combo.enabled ? 1.0 : 0.55

        Text {
            anchors.left: parent.left
            anchors.right: arrow.left
            anchors.leftMargin: theme.space_m
            anchors.rightMargin: theme.space_xs
            anchors.verticalCenter: parent.verticalCenter
            text: combo.currentTitle
            color: theme.text
            font.pixelSize: theme.font_body
            elide: Text.ElideRight
        }

        Text {
            id: arrow
            anchors.right: parent.right
            anchors.rightMargin: theme.space_m
            anchors.verticalCenter: parent.verticalCenter
            text: "▾"
            color: theme.muted
            font.pixelSize: theme.font_body
        }
    }

    HoverHandler { cursorShape: combo.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor }

    TapHandler {
        enabled: combo.enabled
        onTapped: popup.visible ? popup.close() : popup.open()
    }

    Popup {
        id: popup
        width: combo.width
        height: Math.min(list.contentHeight + 8, 340)
        y: combo.height + 4
        padding: 4
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        background: Rectangle {
            color: theme.panel
            radius: theme.radius_m
            border.width: 1
            border.color: theme.border
        }

        contentItem: ListView {
            id: list
            clip: true
            model: combo.options
            boundsBehavior: Flickable.StopAtBounds

            delegate: Rectangle {
                width: ListView.view.width
                height: 32
                radius: theme.radius_s
                color: modelData.key === combo.currentKey
                       ? theme.hover
                       : (itemHover.hovered ? theme.hover : "transparent")

                Text {
                    anchors.fill: parent
                    anchors.leftMargin: theme.space_s
                    anchors.rightMargin: theme.space_s
                    verticalAlignment: Text.AlignVCenter
                    text: modelData.title
                    color: theme.text
                    font.pixelSize: theme.font_small
                    elide: Text.ElideRight
                }

                HoverHandler { id: itemHover; cursorShape: Qt.PointingHandCursor }

                TapHandler {
                    onTapped: {
                        combo.picked(modelData.key)
                        popup.close()
                    }
                }
            }
        }
    }
}

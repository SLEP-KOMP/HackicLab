import QtQuick
import QtQuick.Layouts

Rectangle {
    id: card
    default property alias content: body.data
    property int padding: theme.space_l
    property int spacing: theme.space_s
    property bool outlined: true
    property color fillColor: theme.surface

    color: fillColor
    radius: theme.radius_l
    border.width: outlined ? 1 : 0
    border.color: theme.border

    implicitWidth: body.implicitWidth + padding * 2
    implicitHeight: body.implicitHeight + padding * 2

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: card.padding
        spacing: card.spacing
    }
}

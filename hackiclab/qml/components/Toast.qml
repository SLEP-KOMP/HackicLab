import QtQuick
import QtQuick.Controls

Rectangle {
    id: toast
    property string tone: "info"

    width: Math.min(parent ? parent.width - theme.space_2xl * 2 : 420,
                    Math.max(260, label.implicitWidth + theme.space_2xl))
    height: label.implicitHeight + theme.space_l
    radius: theme.radius_m
    color: theme.panel
    border.width: 1
    border.color: tone === "err" ? theme.danger
                  : tone === "warn" ? theme.warn
                  : tone === "ok" ? theme.ok : theme.accent
    visible: false
    opacity: 0
    z: 1000

    // Всплывающее сообщение должно быть услышано сразу и целиком.
    Accessible.role: Accessible.AlertMessage
    Accessible.name: label.text

    anchors.right: parent ? parent.right : undefined
    anchors.top: parent ? parent.top : undefined
    anchors.rightMargin: theme.space_xl
    anchors.topMargin: theme.space_xl

    Text {
        id: label
        anchors.centerIn: parent
        width: toast.width - theme.space_l * 2
        text: ""
        color: theme.text
        font.pixelSize: theme.font_body
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
    }

    NumberAnimation on opacity { id: fadeIn; to: 1; duration: theme.duration; running: false }
    NumberAnimation on opacity { id: fadeOut; to: 0; duration: theme.duration; running: false }

    Timer { id: hideTimer; interval: 2600; onTriggered: fadeOut.start() }
    onOpacityChanged: if (opacity === 0 && visible) visible = false

    function show(text, tone) {
        label.text = text
        toast.tone = tone || "info"
        visible = true
        fadeOut.stop()
        fadeIn.start()
        hideTimer.restart()
        if (text !== "")
            Accessible.announce(text, toast.tone === "err" ? Accessible.AssertiveAnnouncement
                                                          : Accessible.PoliteAnnouncement)
    }
}

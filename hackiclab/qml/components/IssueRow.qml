import QtQuick
import QtQuick.Layouts

Rectangle {
    id: issueRow
    property string tone: "info"
    property string title: ""
    property string detail: ""
    property string fix: ""

    readonly property color toneColor: tone === "err" ? theme.danger
                                       : tone === "warn" ? theme.warn
                                       : tone === "ok" ? theme.ok : theme.muted

    // Строка отчёта читается целиком, с тоном: цвет полоски диктору не виден.
    readonly property var strings: bridge.strings

    Accessible.role: Accessible.StaticText
    Accessible.name: {
        const s = issueRow.strings
        const tone = issueRow.tone === "err" ? (s["issue.tone_err"] || "Ошибка")
                   : issueRow.tone === "warn" ? (s["issue.tone_warn"] || "Предупреждение")
                   : issueRow.tone === "ok" ? (s["issue.tone_ok"] || "Готово")
                   : (s["issue.tone_info"] || "Сведения")
        let text = tone + ": " + issueRow.title
        if (issueRow.detail !== "")
            text += ". " + issueRow.detail
        if (issueRow.fix !== "")
            text += ". " + (s["issue.fix"] || "Как исправить") + ": " + issueRow.fix
        return text
    }

    implicitHeight: body.implicitHeight + theme.space_m * 2
    radius: theme.radius_m
    color: theme.surface
    border.width: 1
    border.color: theme.border

    Rectangle {
        width: 3
        radius: 2
        height: parent.height - theme.space_m
        anchors.left: parent.left
        anchors.leftMargin: theme.space_xs
        anchors.verticalCenter: parent.verticalCenter
        color: issueRow.toneColor
    }

    ColumnLayout {
        id: body
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: theme.space_l
        anchors.rightMargin: theme.space_m
        spacing: 2

        RowLayout {
            Layout.fillWidth: true
            spacing: theme.space_s
            Text {
                text: issueRow.tone === "err" ? "✖"
                      : issueRow.tone === "warn" ? "⚠" : "ℹ"
                color: issueRow.toneColor
                font.pixelSize: theme.font_small
            }
            Text {
                Layout.fillWidth: true
                text: issueRow.title
                color: theme.text
                font.pixelSize: theme.font_body
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }
        }
        Text {
            Layout.fillWidth: true
            visible: text !== ""
            text: issueRow.detail
            color: theme.muted
            font.pixelSize: theme.font_small
            wrapMode: Text.WordWrap
        }
        Text {
            Layout.fillWidth: true
            visible: issueRow.fix !== ""
            text: "→ " + issueRow.fix
            color: theme.accent
            font.pixelSize: theme.font_small
            wrapMode: Text.WordWrap
        }
    }
}

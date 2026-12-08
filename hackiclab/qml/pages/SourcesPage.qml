import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "sourcesPage"
    readonly property var s: bridge.strings
    readonly property var categories: bridge.sourceCategories
    property var linkGroups: bridge.sourceGroups()
    property var similar: bridge.similarConfigs()

    property string query: ""
    property string category: ""
    property var configs: []
    readonly property bool hasProfile: bridge.profile.cpu !== ""
    property string suggestResult: ""

    function reload() {
        page.configs = bridge.sourceConfigs(page.query, page.category)
    }

    function refreshProfile() {
        page.similar = bridge.similarConfigs()
    }

    Connections {
        target: bridge
        function onProfileChanged() { page.refreshProfile() }
    }

    // Ссылки отбираются по строке поиска так же, как в виджетной вкладке.
    function groupMatches(group) {
        const q = page.query.trim().toLowerCase()
        if (q === "")
            return group.items
        const out = []
        for (let i = 0; i < group.items.length; i++) {
            const item = group.items[i]
            if ((item.title + " " + item.note).toLowerCase().indexOf(q) >= 0)
                out.push(item)
        }
        return out
    }

    property int linkCount: {
        let count = 0
        for (let i = 0; i < page.linkGroups.length; i++)
            count += page.groupMatches(page.linkGroups[i]).length
        return count
    }

    Component.onCompleted: page.reload()

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: theme.space_m
        spacing: theme.space_m

        RowLayout {
            Layout.fillWidth: true
            spacing: theme.space_s

            AppField {
                accessibleLabel: (page.s["sources.search"] || "Поиск")
                Layout.fillWidth: true
                placeholderText: page.s["sources.search"] || "Поиск"
                onTextChanged: {
                    page.query = text
                    page.reload()
                }
            }
            AppCombo {
                accessibleLabel: (page.s["sources.category"] || "Категория")
                Layout.preferredWidth: 250
                options: page.categories
                currentKey: page.category
                onPicked: function (key) {
                    page.category = key
                    page.reload()
                }
            }
        }

        Text {
            Layout.fillWidth: true
            text: (page.s["sources.found"] || "")
                  .replace("{configs}", page.configs.length)
                  .replace("{links}", page.linkCount)
            color: theme.muted
            font.pixelSize: theme.font_small
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: theme.space_m

            ListView {
                id: list
                Layout.fillWidth: true
                Layout.fillHeight: true
                model: page.configs
                spacing: theme.space_s
                clip: true
                boundsBehavior: Flickable.StopAtBounds

                delegate: Card {
                    id: configCard
                    width: list.width
                    spacing: theme.space_xs

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s

                        Text {
                            Layout.fillWidth: true
                            text: modelData.heading
                            color: theme.text
                            font.pixelSize: theme.font_h2
                            font.weight: Font.DemiBold
                            wrapMode: Text.WordWrap
                        }
                        Rectangle {
                            implicitWidth: supportLabel.implicitWidth + theme.space_m * 2
                            implicitHeight: 24
                            radius: 12
                            color: "transparent"
                            border.width: 1
                            border.color: modelData.supportTone === "ok" ? theme.ok
                                          : modelData.supportTone === "warn" ? theme.warn
                                          : theme.danger
                            Text {
                                id: supportLabel
                                anchors.centerIn: parent
                                text: modelData.support
                                color: parent.border.color
                                font.pixelSize: theme.font_small
                            }
                            HoverHandler { id: supportHover }
                            ToolTip.visible: supportHover.hovered
                            ToolTip.text: modelData.supportTip
                        }
                        Rectangle {
                            implicitWidth: statusLabel.implicitWidth + theme.space_m * 2
                            implicitHeight: 24
                            radius: 12
                            color: "transparent"
                            border.width: 1
                            border.color: modelData.statusTone === "ok" ? theme.ok
                                          : modelData.statusTone === "warn" ? theme.warn
                                          : modelData.statusTone === "err" ? theme.danger
                                          : theme.border
                            Text {
                                id: statusLabel
                                anchors.centerIn: parent
                                text: modelData.status
                                color: parent.border.color
                                font.pixelSize: theme.font_small
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: modelData.meta
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: modelData.kexts !== ""
                        text: (page.s["sources.kexts"] || "Кексты") + ": " + modelData.kexts
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: modelData.ssdts !== ""
                        text: (page.s["sources.ssdt"] || "SSDT") + ": " + modelData.ssdts
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: modelData.quirks !== ""
                        text: (page.s["sources.quirks"] || "Квирки") + ": " + modelData.quirks
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        text: modelData.note
                        color: theme.text
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    Flow {
                        Layout.fillWidth: true
                        spacing: theme.space_m

                        Repeater {
                            model: modelData.links

                            delegate: Text {
                                text: modelData.title + " \u2197"
                                color: theme.accent
                                font.pixelSize: theme.font_small
                                HoverHandler { cursorShape: Qt.PointingHandCursor }
                                TapHandler { onTapped: bridge.openUrl(modelData.url) }
                            }
                        }
                    }
                }
            }

            ScrollView {
                id: sideScroll
                Layout.preferredWidth: 360
                Layout.fillHeight: true
                clip: true
                contentWidth: availableWidth
                ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                ColumnLayout {
                    width: sideScroll.availableWidth
                    spacing: theme.space_m

                    Card {
                        Layout.fillWidth: true
                        spacing: theme.space_xs

                        Text {
                            Layout.fillWidth: true
                            text: page.s["sources.for_hw"] || "Для вашего железа"
                            color: theme.text
                            font.pixelSize: theme.font_h2
                            font.weight: Font.DemiBold
                        }

                        Repeater {
                            model: page.similar.length
                            delegate: ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1

                                Text {
                                    Layout.fillWidth: true
                                    text: page.similar[index].heading
                                    color: theme.text
                                    font.pixelSize: theme.font_body
                                    wrapMode: Text.WordWrap
                                }
                                Text {
                                    Layout.fillWidth: true
                                    text: page.similar[index].status + " · "
                                          + page.similar[index].meta
                                    color: page.similar[index].tone === "ok" ? theme.ok
                                          : page.similar[index].tone === "warn" ? theme.warn
                                          : page.similar[index].tone === "err" ? theme.danger
                                          : theme.muted
                                    font.pixelSize: theme.font_small
                                    wrapMode: Text.WordWrap
                                }
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            visible: page.similar.length === 0
                            text: page.s["sources.no_profile"] || ""
                            color: theme.muted
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            Layout.fillWidth: true
                            visible: page.similar.length === 0 && page.hasProfile
                            text: page.s["sources.unknown_title"] || ""
                            color: theme.text
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            Layout.fillWidth: true
                            visible: page.similar.length === 0 && page.hasProfile
                            text: page.s["sources.unknown_hint"] || ""
                            color: theme.muted
                            font.pixelSize: theme.font_small
                            wrapMode: Text.WordWrap
                        }
                        AppButton {
                            ghost: true
                            visible: page.similar.length === 0 && page.hasProfile
                            text: page.s["sources.unknown_suggest"] || "Предложить"
                            onClicked: page.suggestResult = bridge.suggestConfig()
                        }
                    }

                    Repeater {
                        model: page.linkGroups

                        delegate: Item {
                            readonly property var items: page.groupMatches(modelData)
                            Layout.fillWidth: true
                            Layout.preferredHeight: visible ? inner.implicitHeight + theme.space_l * 2 : 0
                            visible: items.length > 0

                            Card {
                                id: inner
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.top: parent.top
                                padding: theme.space_m
                                spacing: theme.space_xs

                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.title
                                    color: theme.text
                                    font.pixelSize: theme.font_h2
                                    font.weight: Font.DemiBold
                                }

                                Repeater {
                                    model: visible ? items : []

                                    delegate: ColumnLayout {
                                        Layout.fillWidth: true
                                        spacing: 0

                                        Text {
                                            Layout.fillWidth: true
                                            text: modelData.title + " \u2197"
                                            color: theme.accent
                                            font.pixelSize: theme.font_small
                                            wrapMode: Text.WordWrap
                                            HoverHandler { cursorShape: Qt.PointingHandCursor }
                                            TapHandler { onTapped: bridge.openUrl(modelData.url) }
                                        }
                                        Text {
                                            Layout.fillWidth: true
                                            visible: modelData.note !== ""
                                            text: modelData.note
                                            color: theme.muted
                                            font.pixelSize: theme.font_small
                                            wrapMode: Text.WordWrap
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

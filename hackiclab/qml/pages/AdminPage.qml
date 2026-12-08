import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import "../components"

Item {
    id: page
    objectName: "adminPage"
    readonly property var s: bridge.strings
    readonly property var nb: bridge.netbootDefaults

    property bool enabled: false
    property string protocol: "both"
    property bool httpsOnly: false
    property bool ipv6: true
    property string uri: ""
    property string mac: ""
    property string ip: ""
    property string mask: "255.255.255.0"
    property string gateway: ""
    property string dns: ""
    property bool aux: false
    property var errors: []
    property string docResult: ""
    property bool ready: false

    Component.onCompleted: {
        page.enabled = page.nb.enabled === true
        page.protocol = page.nb.protocol || "both"
        page.httpsOnly = page.nb.httpsOnly === true
        page.ipv6 = page.nb.ipv6 !== false
        page.uri = page.nb.uri || ""
        page.mac = page.nb.mac || ""
        page.ip = page.nb.ip || ""
        page.mask = page.nb.mask || "255.255.255.0"
        page.gateway = page.nb.gateway || ""
        page.dns = page.nb.dns || ""
        page.aux = page.nb.aux === true
        page.ready = true
    }

    // Любое изменение сразу уходит в состояние: сборка читает его, а не форму.
    function save() {
        if (!page.ready)
            return
        bridge.saveNetboot({
            "enabled": page.enabled,
            "protocol": page.protocol,
            "httpsOnly": page.httpsOnly,
            "ipv6": page.ipv6,
            "uri": page.uri,
            "mac": page.mac,
            "ip": page.ip,
            "mask": page.mask,
            "gateway": page.gateway,
            "dns": page.dns,
            "aux": page.aux
        })
    }

    readonly property bool httpOn: page.enabled
                                  && (page.protocol === "both" || page.protocol === "http")

    readonly property var protocols: [
        { "key": "both", "title": page.s["admin.protocol_both"] || "PXE и HTTP(S)" },
        { "key": "pxe", "title": page.s["admin.protocol_pxe"] || "Только PXE" },
        { "key": "http", "title": page.s["admin.protocol_http"] || "Только HTTP(S)" }
    ]

    RowLayout {
        anchors.fill: parent
        anchors.margins: theme.space_2xl
        anchors.topMargin: 0
        spacing: theme.space_m

        ScrollView {
            id: leftScroll
            Layout.fillHeight: true
            Layout.preferredWidth: 500
            clip: true
            contentWidth: availableWidth
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: leftScroll.availableWidth
                spacing: theme.space_m

                Text {
                    Layout.fillWidth: true
                    text: page.s["admin.intro"] || ""
                    color: theme.muted
                    font.pixelSize: theme.font_small
                    wrapMode: Text.WordWrap
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.netboot_title"] || "Сетевая загрузка"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppSwitch {
                            accessibleLabel: (page.s["admin.enable"] || "Включить сетевую загрузку")
                            checked: page.enabled
                            onToggled: {
                                page.enabled = checked
                                page.save()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.s["admin.enable"] || "Включить сетевую загрузку"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.netboot_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.protocol"] || "Что разрешить"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppCombo {
                        accessibleLabel: (page.s["admin.protocol"] || "Что разрешить")
                        Layout.fillWidth: true
                        options: page.protocols
                        currentKey: page.protocol
                        enabled: page.enabled
                        onPicked: function (key) {
                            page.protocol = key
                            page.save()
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppSwitch {
                            accessibleLabel: (page.s["admin.https_only"] || "Только HTTPS")
                            checked: page.httpsOnly
                            enabled: page.enabled && page.httpOn
                            onToggled: {
                                page.httpsOnly = checked
                                page.save()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.s["admin.https_only"] || "Только HTTPS"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.https_only_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppSwitch {
                            accessibleLabel: (page.s["admin.ipv6"] || "IPv6")
                            checked: page.ipv6
                            enabled: page.enabled
                            onToggled: {
                                page.ipv6 = checked
                                page.save()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.s["admin.ipv6"] || "IPv6"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.uri"] || "Адрес образа (URI)"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.uri"] || "Адрес образа (URI)")
                        Layout.fillWidth: true
                        enabled: page.httpOn
                        text: page.uri
                        placeholderText: page.s["admin.uri_placeholder"] || ""
                        onTextChanged: {
                            page.uri = text
                            page.save()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.uri_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppSwitch {
                            accessibleLabel: (page.s["admin.aux"] || "Дополнительные точки меню")
                            checked: page.aux
                            enabled: page.enabled
                            onToggled: {
                                page.aux = checked
                                page.save()
                            }
                        }
                        Text {
                            Layout.fillWidth: true
                            text: page.s["admin.aux"] || "Дополнительные точки меню"
                            color: theme.text
                            font.pixelSize: theme.font_body
                            wrapMode: Text.WordWrap
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.aux_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    Text {
                        Layout.fillWidth: true
                        text: page.nb.summary || ""
                        color: page.enabled ? theme.text : theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }

        ScrollView {
            id: rightScroll
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            contentWidth: availableWidth
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: rightScroll.availableWidth
                spacing: theme.space_m

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_xs

                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.static_title"] || "Статический IPv4"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.static_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    Text {
                        Layout.fillWidth: true
                        Layout.topMargin: theme.space_xs
                        text: page.s["admin.mac"] || "MAC-адрес"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.mac"] || "MAC-адрес")
                        Layout.fillWidth: true
                        enabled: page.enabled
                        text: page.mac
                        placeholderText: "AA:BB:CC:DD:EE:FF"
                        onTextChanged: {
                            page.mac = text
                            page.save()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.ip"] || "IP-адрес"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.ip"] || "IP-адрес")
                        Layout.fillWidth: true
                        enabled: page.enabled
                        text: page.ip
                        placeholderText: "192.168.1.50"
                        onTextChanged: {
                            page.ip = text
                            page.save()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.mask"] || "Маска"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.mask"] || "Маска")
                        Layout.fillWidth: true
                        enabled: page.enabled
                        text: page.mask
                        placeholderText: "255.255.255.0"
                        onTextChanged: {
                            page.mask = text
                            page.save()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.gateway"] || "Шлюз"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.gateway"] || "Шлюз")
                        Layout.fillWidth: true
                        enabled: page.enabled
                        text: page.gateway
                        placeholderText: "192.168.1.1"
                        onTextChanged: {
                            page.gateway = text
                            page.save()
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.dns"] || "DNS (через пробел)"
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                    AppField {
                        accessibleLabel: (page.s["admin.dns"] || "DNS (через пробел)")
                        Layout.fillWidth: true
                        enabled: page.enabled
                        text: page.dns
                        placeholderText: "192.168.1.1"
                        onTextChanged: {
                            page.dns = text
                            page.save()
                        }
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.cert_title"] || "Сертификат для HTTPS"
                        color: theme.text
                        font.pixelSize: theme.font_h2
                        font.weight: Font.DemiBold
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.s["admin.cert_desc"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            text: page.s["admin.cert_pick"] || "Выбрать сертификат…"
                            enabled: page.httpOn
                            onClicked: certDialog.open()
                        }
                        AppButton {
                            ghost: true
                            text: page.s["admin.cert_clear"] || "Убрать сертификат"
                            enabled: page.httpOn && page.nb.hasCert === true
                            onClicked: bridge.clearNetbootCert()
                        }
                        Item { Layout.fillWidth: true }
                    }
                    Text {
                        Layout.fillWidth: true
                        text: page.nb.certText || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }

                Card {
                    Layout.fillWidth: true
                    spacing: theme.space_s

                    RowLayout {
                        Layout.fillWidth: true
                        spacing: theme.space_s
                        AppButton {
                            text: page.s["admin.check"] || "Проверить параметры"
                            enabled: page.enabled
                            onClicked: page.errors = bridge.checkNetboot()
                        }
                        AppButton {
                            ghost: true
                            text: page.s["admin.save_doc"] || "Сохранить инструкцию…"
                            enabled: page.enabled
                            onClicked: docDialog.open()
                        }
                        Item { Layout.fillWidth: true }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.errors.length > 0
                        text: (page.s["admin.check_bad"] || "") + "\n"
                              + page.errors.map(function (line) { return "· " + line }).join("\n")
                        color: theme.danger
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: page.docResult !== ""
                        text: page.docResult
                        color: theme.text
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: page.enabled && page.errors.length === 0 && page.docResult === ""
                        text: page.s["admin.check_ok"] || ""
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        wrapMode: Text.WordWrap
                    }
                }
            }
        }
    }

    FileDialog {
        id: certDialog
        title: page.s["admin.cert_title"] || "Сертификат"
        nameFilters: (page.s["admin.cert_filter"] || "").split(";;")
        onAccepted: bridge.setNetbootCert(
                        selectedFile.toString().replace("file:///", ""))
    }

    FileDialog {
        id: docDialog
        title: page.s["admin.save_doc"] || "Сохранить инструкцию"
        fileMode: FileDialog.SaveFile
        defaultSuffix: "txt"
        nameFilters: (page.s["admin.doc_filter"] || "").split(";;")
        onAccepted: page.docResult = bridge.saveNetbootDocument(
                        selectedFile.toString().replace("file:///", ""))
    }
}

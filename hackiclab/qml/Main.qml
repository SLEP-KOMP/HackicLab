import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "pages"

ApplicationWindow {
    id: root
    visible: true
    width: 1320
    height: 880
    minimumWidth: 1040
    minimumHeight: 700
    color: theme.bg
    title: pageTitle + " — HackicLab"
    font.family: "Segoe UI Variable Text, Segoe UI"
    font.pixelSize: theme.font_body

    // Индексы страниц совпадают с порядком меню: 0 — мастер, 1 — проверка,
    // дальше разделы, ещё не перенесённые в QML, затем «Настройки» и «О программе».
    property int pageIndex: 0
    readonly property int navCount: nav.items.length
    readonly property int settingsIndex: navCount
    readonly property int aboutIndex: navCount + 1

    readonly property var pageTitles: {
        const out = nav.items.map(function (item) { return item.title })
        out.push(s["nav.settings"] || "Настройки")
        out.push(s["nav.about"] || "О программе")
        return out
    }
    readonly property var pageSubs: {
        const out = nav.items.map(function (item) { return item.sub })
        out.push(s["nav.settings.sub"] || "")
        out.push(s["nav.about.sub"] || "")
        return out
    }
    readonly property string pageTitle: pageTitles[pageIndex] || "HackicLab"
    readonly property string pageSub: pageSubs[pageIndex] || ""

    readonly property var s: bridge.strings

    QtObject {
        id: nav
        readonly property var items: bridge.navItems
        readonly property int count: items.length
    }

    Shortcut { sequences: ["Ctrl+1"]; onActivated: root.pageIndex = 0 }
    Shortcut { sequences: ["Ctrl+2"]; onActivated: root.pageIndex = 2 }
    Shortcut { sequences: ["Ctrl+,"]; onActivated: root.pageIndex = root.settingsIndex }

    // Управление для сценариев и автотестов: свойство страницы и шага мастера.
    property int wizardStep: 0
    property bool manualScanRequest: false
    onWizardStepChanged: root.applyWizardStep()
    onManualScanRequestChanged: if (root.manualScanRequest) root.applyManualScan()
    onPageIndexChanged: {
        if (root.pageIndex === 4) {
            const usb = root.pageItem("usbPage")
            if (usb) usb.refreshDevices(false)
        }
    }

    // Только для сценариев: выбрать флешку и показать экран подтверждения.
    property string usbDeviceRequest: ""
    property bool usbConfirmRequest: false
    onUsbDeviceRequestChanged: {
        const usb = root.pageItem("usbPage")
        if (usb) usb.device = root.usbDeviceRequest
    }
    onUsbConfirmRequestChanged: {
        const usb = root.pageItem("usbPage")
        if (usb && root.usbConfirmRequest) usb.openConfirm()
    }

    function pageItem(name) {
        for (let i = 0; i < stack.children.length; i++) {
            const child = stack.children[i]
            const page = child && child.item ? child.item : child
            if (page && page.objectName === name)
                return page
        }
        return null
    }

    function applyManualScan() {
        const page = root.pageItem("manualPage")
        if (page)
            page.applyScan()
    }

    function applyWizardStep() {
        const page = root.pageItem("wizardPage")
        if (page) {
            page.maxStep = Math.max(page.maxStep, root.wizardStep)
            page.step = root.wizardStep
            return true
        }
        return false
    }

    function wizardStepOf() {
        const page = root.pageItem("wizardPage")
        return page ? page.step : -1
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // ---------- Сайдбар ----------
        Rectangle {
            Layout.preferredWidth: 268
            Layout.fillHeight: true
            color: theme.panel

            Rectangle {
                width: 1
                height: parent.height
                anchors.right: parent.right
                color: theme.border
            }

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: theme.space_l
                spacing: 2

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.bottomMargin: theme.space_l
                    spacing: 2
                    Text {
                        text: "HackicLab"
                        color: theme.text
                        font.pixelSize: 22
                        font.weight: Font.ExtraBold
                    }
                    Text {
                        text: "Hackintosh EFI · " + bridge.version
                        color: theme.muted
                        font.pixelSize: theme.font_small
                    }
                }

                Repeater {
                    model: nav.items
                    delegate: ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 2

                        Text {
                            Layout.fillWidth: true
                            Layout.topMargin: index === 0 ? 0 : theme.space_s
                            Layout.leftMargin: theme.space_m
                            Layout.bottomMargin: theme.space_xs
                            text: modelData.group
                            visible: text !== ""
                            color: theme.muted
                            font.pixelSize: theme.font_small
                            font.weight: Font.DemiBold
                            font.capitalization: Font.AllUppercase
                            font.letterSpacing: 0.6
                        }

                        NavItem {
                            Layout.fillWidth: true
                            icon: modelData.icon
                            title: modelData.title
                            sub: modelData.sub
                            enabledPage: modelData.page !== ""
                            active: root.pageIndex === index
                            onClicked: root.pageIndex = index
                        }
                    }
                }

                Item { Layout.fillHeight: true }

                Rectangle {
                    Layout.fillWidth: true
                    height: 1
                    color: theme.border
                    Layout.bottomMargin: theme.space_xs
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: theme.space_s
                    AppButton {
                        text: s["nav.settings"] || "Настройки"
                        ghost: true
                        Layout.fillWidth: true
                        onClicked: root.pageIndex = root.settingsIndex
                    }
                    AppButton {
                        text: s["nav.about"] || "О программе"
                        ghost: true
                        Layout.fillWidth: true
                        onClicked: root.pageIndex = root.aboutIndex
                    }
                }
            }
        }

        // ---------- Контент ----------
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 0

            ColumnLayout {
                Layout.fillWidth: true
                Layout.leftMargin: theme.space_2xl
                Layout.rightMargin: theme.space_2xl
                Layout.topMargin: theme.space_xl
                Layout.bottomMargin: theme.space_m
                spacing: 2
                Text {
                    Layout.fillWidth: true
                    text: root.pageTitle
                    color: theme.text
                    font.pixelSize: theme.font_h1
                    font.weight: Font.ExtraBold
                    elide: Text.ElideRight
                }
                Text {
                    Layout.fillWidth: true
                    text: root.pageSub
                    color: theme.muted
                    font.pixelSize: theme.font_body
                    elide: Text.ElideRight
                }
            }

            StackLayout {
                id: stack
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: root.pageIndex

                Repeater {
                    model: root.navCount + 2
                    delegate: Loader {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        sourceComponent: index === 0 ? wizardPage
                                       : index === 1 ? manualPage
                                       : index === 2 ? validationPage
                                       : index === 3 ? usbMapPage
                                       : index === 4 ? usbPage
                                       : index === 5 ? installersPage
                                       : index === 6 ? sourcesPage
                                       : index === 7 ? supportPage
                                       : index === 8 ? adminPage
                                       : index === 9 ? settingsPage
                                       : index === 10 ? aboutPage
                                       : placeholderPage
                        onLoaded: {
                            const real = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
                            if (real.indexOf(index) === -1) {
                                item.title = root.pageTitles[index]
                                item.sub = root.pageSubs[index]
                            }
                        }
                    }
                }
            }

            // ---------- Нижняя строка состояния ----------
            Rectangle {
                Layout.fillWidth: true
                height: 34
                color: theme.panel

                Rectangle {
                    width: parent.width
                    height: 1
                    color: theme.border
                }

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: theme.space_2xl
                    anchors.rightMargin: theme.space_2xl
                    spacing: theme.space_m

                    Text {
                        text: bridge.status !== "" ? bridge.status
                              : (bridge.checking ? (s["validate.audit_running"] || "Проверка…")
                                                 : (s["wizard.subtitle"] || ""))
                        color: theme.muted
                        font.pixelSize: theme.font_small
                        elide: Text.ElideRight
                        Layout.fillWidth: true
                    }
                    BusyIndicator {
                        running: bridge.busy || bridge.checking
                        visible: running
                        implicitWidth: 18
                        implicitHeight: 18
                    }
                }
            }
        }
    }

    Component { id: wizardPage; WizardPage {} }
    Component { id: manualPage; ManualPage {} }
    Component { id: validationPage; ValidationPage {} }
    Component { id: usbMapPage; UsbMapPage {} }
    Component { id: usbPage; UsbPage {} }
    Component { id: installersPage; InstallersPage {} }
    Component { id: sourcesPage; SourcesPage {} }
    Component { id: settingsPage; SettingsPage {} }
    Component { id: supportPage; SupportPage {} }
    Component { id: adminPage; AdminPage {} }
    Component { id: aboutPage; AboutPage {} }
    Component { id: placeholderPage; PlaceholderPage {} }

    Toast { id: toast }

    Connections {
        target: bridge
        function onMessage(text, tone) { toast.show(text, tone) }
    }
}

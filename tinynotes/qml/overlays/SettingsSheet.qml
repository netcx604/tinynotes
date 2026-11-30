import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Popup {
    id: sheet
    Shortcut { sequence: "Escape"; enabled: sheet.visible; onActivated: sheet.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 0
    width: 620
    height: Math.min(660, (parent ? parent.height : 660) - 60)
    closePolicy: Popup.CloseOnEscape
    signal aboutRequested()

    property var themeOptions: [
        {id: "system", label: Strings.text.theme_system},
        {id: "dark", label: Strings.text.theme_dark},
        {id: "light", label: Strings.text.theme_light}
    ]

    property var sortOptions: [
        {id: "updated", label: Strings.text.sort_updated},
        {id: "title", label: Strings.text.sort_title},
        {id: "opened", label: Strings.text.sort_opened}
    ]

    property var languageOptions: Object.keys(App.prefs.languages).map(function(code) {
        return {id: code, label: App.prefs.languages[code]}
    })

    function bumpFont(delta) {
        var size = App.prefs.fontSize + delta
        size = Math.max(12, Math.min(22, size))
        App.setPreference("fontSize", size)
    }

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        width: sheet.availableWidth
        height: sheet.availableHeight
        spacing: 0

        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: 22
            Layout.rightMargin: 14
            Layout.topMargin: 18
            Layout.bottomMargin: 10
            height: 34

            Text {
                text: Strings.text.settings_title
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: Theme.fontTitle - 2
            }

            Item { Layout.fillWidth: true }

            IconButton {
                icon: "x"
                size: 30
                iconSize: 15
                onClicked: sheet.close()
            }
        }

        Divider { Layout.fillWidth: true }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.leftMargin: 22
            Layout.rightMargin: 22
            Layout.topMargin: 12
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: sheet.width - 44
                spacing: 10

                Text {
                    text: Strings.text.appearance.toUpperCase()
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: 9
                    font.letterSpacing: 1.2
                }

                Segmented {
                    Layout.fillWidth: true
                    options: sheet.themeOptions
                    value: App.prefs.theme
                    onSelected: function(id) { App.setPreference("theme", id) }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 4
                    spacing: 10

                    Text {
                        text: Strings.text.accent
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                        Layout.preferredWidth: 120
                    }

                    Repeater {
                        model: App.prefs.accents

                        Rectangle {
                            required property var modelData
                            width: 26
                            height: 26
                            radius: 13
                            color: Theme.accents[modelData]
                            border.width: App.prefs.accent === modelData ? 2 : 0
                            border.color: Theme.c.text

                            Icon {
                                anchors.centerIn: parent
                                visible: App.prefs.accent === modelData
                                name: "check"
                                size: 13
                                color: Theme.c.bg
                            }

                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor
                                onClicked: App.setPreference("accent", modelData)
                            }
                        }
                    }

                    Item { Layout.fillWidth: true }
                }

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 10

                    Text {
                        text: Strings.text.font_size
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                        Layout.preferredWidth: 120
                    }

                    IconButton {
                        icon: "chevron-left"
                        size: 28
                        iconSize: 13
                        onClicked: sheet.bumpFont(-1)
                    }

                    Text {
                        text: App.prefs.fontSize + " px"
                        color: Theme.c.muted
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                        horizontalAlignment: Text.AlignHCenter
                        Layout.preferredWidth: 48
                    }

                    IconButton {
                        icon: "chevron-right"
                        size: 28
                        iconSize: 13
                        onClicked: sheet.bumpFont(1)
                    }

                    Item { Layout.fillWidth: true }
                }

                Divider { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 2 }

                Text {
                    text: Strings.text.behavior.toUpperCase()
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: 9
                    font.letterSpacing: 1.2
                }

                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        Layout.fillWidth: true
                        text: Strings.text.language
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                    }
                    Segmented {
                        Layout.preferredWidth: 200
                        options: sheet.languageOptions
                        value: App.prefs.language
                        onSelected: function(id) { App.setPreference("language", id) }
                    }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        Layout.fillWidth: true
                        text: Strings.text.sort
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                    }
                }

                Segmented {
                    Layout.fillWidth: true
                    options: sheet.sortOptions
                    value: App.prefs.sort
                    onSelected: function(id) { App.setPreference("sort", id) }
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 4
                    spacing: 10

                    Text {
                        Layout.fillWidth: true
                        text: Strings.text.confirmations
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                    }

                    Toggle {
                        checked: App.prefs.confirmations
                        onToggled: function(value) { App.setPreference("confirmations", value) }
                    }
                }

                Divider { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 2 }

                Text {
                    text: Strings.text.data.toUpperCase()
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: 9
                    font.letterSpacing: 1.2
                }

                Text {
                    Layout.fillWidth: true
                    text: Strings.text.data_path
                    color: Theme.c.muted
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                }

                TextEdit {
                    Layout.fillWidth: true
                    text: AppDataPath
                    color: Theme.c.text
                    font.family: Theme.monoFamily
                    font.pixelSize: Theme.fontTiny - 1
                    selectByMouse: true
                    readOnly: true
                    wrapMode: TextEdit.WrapAnywhere
                }

                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: 6

                    Text {
                        text: Strings.text.version.replace("{version}", AppVersion)
                        color: Theme.c.faint
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny - 1
                    }

                    Item { Layout.fillWidth: true }

                    TNButton {
                        text: Strings.text.about
                        kind: "ghost"
                        compact: true
                        onClicked: {
                            sheet.close()
                            sheet.aboutRequested()
                        }
                    }
                }
            }
        }
    }
}

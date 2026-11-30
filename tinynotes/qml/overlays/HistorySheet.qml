import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
import "../bus" as Bus

Popup {
    id: sheet
    Shortcut { sequence: "Escape"; enabled: sheet.visible; onActivated: sheet.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 0
    width: 620
    height: Math.min(560, (parent ? parent.height : 560) - 60)
    closePolicy: Popup.CloseOnEscape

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
            Layout.topMargin: 16
            Layout.bottomMargin: 10
            height: 34

            Text {
                text: Strings.text.history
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

        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ListView {
                id: list
                anchors.fill: parent
                anchors.margins: 12
                model: History
                spacing: 8
                clip: true

                ScrollBar.vertical: ScrollBar {
                    policy: list.contentHeight > list.height ? ScrollBar.AsNeeded : ScrollBar.AlwaysOff
                }

                delegate: Rectangle {
                    required property var model
                    width: list.width
                    height: 86
                    radius: Theme.radiusSmall
                    color: Theme.c.card
                    border.width: 1
                    border.color: Theme.c.border

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 11
                        spacing: 2

                        RowLayout {
                            Layout.fillWidth: true

                            Text {
                                Layout.fillWidth: true
                                text: model.title
                                color: Theme.c.text
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny
                                font.weight: Font.DemiBold
                                elide: Text.ElideRight
                            }

                            Text {
                                text: model.label
                                color: Theme.c.faint
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny - 1
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: model.preview
                            color: Theme.c.muted
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny - 1
                            elide: Text.ElideRight
                        }

                        Item { Layout.fillHeight: true }

                        RowLayout {
                            Layout.fillWidth: true

                            Item { Layout.fillWidth: true }

                            TNButton {
                                text: Strings.text.restore_version
                                kind: "ghost"
                                compact: true
                                onClicked: Bus.DialogBus.confirm(
                                    Strings.text.confirm_restore_title,
                                    Strings.text.confirm_restore_text,
                                    Strings.text.restore,
                                    false,
                                    function() {
                                        App.restoreHistory(model.id)
                                        sheet.close()
                                    })
                            }
                        }
                    }
                }
            }

            Text {
                visible: History.count === 0
                anchors.centerIn: parent
                text: Strings.text.no_history
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontSmall
            }
        }
    }
}

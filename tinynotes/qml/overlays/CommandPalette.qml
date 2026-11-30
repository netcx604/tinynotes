import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: palette
    anchors.fill: parent
    visible: false
    z: 90

    function open() {
        openWithQuery("")
    }

    function openWithQuery(query) {
        visible = true
        input.text = query
        App.updatePalette(query)
        list.currentIndex = 0
        input.forceActiveFocus()
    }

    function close() {
        visible = false
        input.text = ""
    }

    function invoke(index) {
        if (index < 0)
            return
        close()
        App.runPalette(index)
    }

    Rectangle {
        anchors.fill: parent
        color: Theme.c.overlay

        MouseArea {
            anchors.fill: parent
            onClicked: palette.close()
        }
    }

    Rectangle {
        id: card
        width: Math.min(640, parent.width - 80)
        height: Math.min(620, parent.height - 120)
        anchors.horizontalCenter: parent.horizontalCenter
        y: 92
        radius: Theme.radiusLarge
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.borderStrong

        MouseArea { anchors.fill: parent }

        ColumnLayout {
            anchors.fill: parent
            spacing: 0

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 54
                color: "transparent"

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 12
                    spacing: 10

                    Icon {
                        name: "command"
                        size: 18
                        color: Theme.c.accent
                    }

                    TextField {
                        id: input
                        objectName: "paletteInput"
                        Layout.fillWidth: true
                        verticalAlignment: TextInput.AlignVCenter
                        color: Theme.c.text
                                                font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontSmall
                        placeholderText: " " + Strings.text.palette_placeholder
                        palette.text: Theme.c.text
                        palette.placeholderText: Theme.c.faint
                        palette.highlight: Theme.c.selection
                        palette.highlightedText: Theme.c.text
                        background: null
                        padding: 0
                        leftPadding: 4
                        onTextEdited: {
                            App.updatePalette(text)
                            list.currentIndex = 0
                        }
                        Keys.onDownPressed: {
                            if (list.count > 0)
                                list.currentIndex = Math.min(list.count - 1, list.currentIndex + 1)
                            list.positionViewAtIndex(list.currentIndex, ListView.Contain)
                        }
                        Keys.onUpPressed: {
                            if (list.count > 0)
                                list.currentIndex = Math.max(0, list.currentIndex - 1)
                            list.positionViewAtIndex(list.currentIndex, ListView.Contain)
                        }
                        Keys.onReturnPressed: palette.invoke(list.currentIndex)
                        Keys.onEnterPressed: palette.invoke(list.currentIndex)
                        Keys.onEscapePressed: palette.close()
                    }

                    Rectangle {
                        width: 38
                        height: 22
                        radius: 6
                        color: Theme.c.bg
                        border.width: 1
                        border.color: Theme.c.border

                        Text {
                            anchors.centerIn: parent
                            text: "Esc"
                            color: Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny - 1
                        }
                    }
                }
            }

            Divider { Layout.fillWidth: true }

            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ListView {
                    id: list
                    anchors.fill: parent
                    anchors.margins: 6
                    model: PaletteModel
                    clip: true
                    spacing: 2
                    currentIndex: 0
                    boundsBehavior: Flickable.StopAtBounds

                    section.property: "section"
                    section.delegate: Item {
                        width: list.width
                        height: 28

                        Text {
                            anchors.left: parent.left
                            anchors.leftMargin: 12
                            anchors.verticalCenter: parent.verticalCenter
                            text: section
                            color: Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: 9
                            font.letterSpacing: 1.2
                        }
                    }

                    delegate: Rectangle {
                        required property var model
                        required property int index
                        width: list.width
                        height: 50
                        radius: Theme.radiusSmall
                        color: index === list.currentIndex ? Theme.c.accentSoft : (itemMouse.containsMouse ? Theme.c.hover : "transparent")

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 12
                            spacing: 10

                            Rectangle {
                                width: 30
                                height: 30
                                radius: 8
                                color: model.kind === "note" ? Theme.c.accentSofter : Theme.c.bg

                                Icon {
                                    anchors.centerIn: parent
                                    name: model.icon
                                    size: 15
                                    color: model.kind === "note" ? Theme.c.accent : Theme.c.muted
                                }
                            }

                            Column {
                                Layout.fillWidth: true
                                spacing: 1

                                Text {
                                    width: parent.width
                                    text: model.title
                                    color: Theme.c.text
                                    font.family: Theme.fontFamily
                                    font.pixelSize: Theme.fontTiny
                                    font.weight: Font.DemiBold
                                    elide: Text.ElideRight
                                }
                                Text {
                                    width: parent.width
                                    visible: model.subtitle !== ""
                                    text: model.subtitle
                                    color: Theme.c.muted
                                    font.family: Theme.fontFamily
                                    font.pixelSize: Theme.fontTiny - 1
                                    elide: Text.ElideRight
                                }
                            }

                            Text {
                                visible: model.shortcut !== ""
                                text: model.shortcut
                                color: Theme.c.faint
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny - 1
                            }
                        }

                        MouseArea {
                            id: itemMouse
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onEntered: list.currentIndex = index
                            onClicked: palette.invoke(index)
                        }
                    }
                }

                Text {
                    visible: PaletteModel.count === 0
                    anchors.centerIn: parent
                    text: Strings.text.palette_empty
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontSmall
                }
            }

            Divider { Layout.fillWidth: true }

            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: 34
                Layout.leftMargin: 16
                Layout.rightMargin: 16

                Text {
                    text: Strings.text.palette_hint
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny - 1
                }

                Item { Layout.fillWidth: true }
            }
        }
    }
}

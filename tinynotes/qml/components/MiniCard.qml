import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: card
    property int noteId: 0
    property string title: ""
    property string previewText: ""
    property string status: "idea"
    property var tagNames: []
    property bool hasDue: false
    property string dueLabel: ""
    property bool pinned: false
    property bool selected: false
    property bool movedByDrag: false

    height: 92

    HoverHandler { id: hover }

    Rectangle {
        anchors.fill: paper
        anchors.topMargin: 4
        anchors.leftMargin: 2
        radius: 4
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.35 : 0.12)
    }

    Rectangle {
        id: paper
        anchors.fill: parent
        radius: 4
        color: selected ? Theme.c.cardHover : (hover.hovered ? Theme.c.cardHover : Theme.c.card)
        border.width: selected || hover.hovered ? 2 : 1
        border.color: selected || hover.hovered ? Theme.c.accent : Theme.c.border

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 11
            spacing: 3

            RowLayout {
                Layout.fillWidth: true
                spacing: 6

                Rectangle {
                    width: 6
                    height: 6
                    radius: 3
                    color: card.status === "done"
                           ? Theme.c.success
                           : (card.status === "doing" ? Theme.c.warning : Theme.c.faint)
                }

                Text {
                    Layout.fillWidth: true
                    text: card.title
                    color: Theme.c.text
                    font.family: Theme.serifFamily
                    font.pixelSize: 16
                    elide: Text.ElideRight
                }

                Icon {
                    visible: card.pinned
                    name: "pin"
                    size: 11
                    color: Theme.c.accent
                }
            }

            Text {
                Layout.fillWidth: true
                visible: card.previewText !== ""
                text: card.previewText
                color: Theme.c.muted
                font.family: Theme.fontFamily
                font.pixelSize: 10
                maximumLineCount: 2
                elide: Text.ElideRight
                wrapMode: Text.Wrap
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                Layout.fillWidth: true
                spacing: 4

                Repeater {
                    model: card.tagNames ? card.tagNames.slice(0, 1) : []
                    TagChip {
                        name: modelData
                        clickable: false
                        implicitHeight: 18
                    }
                }

                Item { Layout.fillWidth: true }

                Text {
                    visible: card.hasDue
                    text: card.dueLabel
                    color: Theme.c.warning
                    font.family: Theme.monoFamily
                    font.pixelSize: 9
                }

                Icon {
                    name: "grip-vertical"
                    size: 12
                    color: Theme.c.faint

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            cardMenu.x = card.width - 190
                            cardMenu.y = card.height - 8
                            cardMenu.open()
                        }
                    }
                }
            }
        }
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        drag.target: card
        drag.threshold: 7
        onPressed: card.movedByDrag = false
        onPositionChanged: if (drag.active) card.movedByDrag = true
        onClicked: function(mouse) {
            if (mouse.button === Qt.RightButton) {
                cardMenu.x = mouse.x
                cardMenu.y = mouse.y
                cardMenu.open()
            } else if (!card.movedByDrag) {
                App.openNote(card.noteId)
            }
        }
    }

    Drag.active: mouseArea.drag.active
    Drag.source: card
    Drag.keys: ["note"]
    Drag.hotSpot.x: width / 2
    Drag.hotSpot.y: height / 2

    TNMenu {
        id: cardMenu

        MenuItem {
            text: Strings.text.open
            icon.name: "file-text"
            onTriggered: App.openNote(card.noteId)
        }
        MenuItem {
            text: Strings.text.status_idea
            icon.name: card.status === "idea" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "idea")
        }
        MenuItem {
            text: Strings.text.status_doing
            icon.name: card.status === "doing" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "doing")
        }
        MenuItem {
            text: Strings.text.status_done
            icon.name: card.status === "done" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "done")
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.archive
            icon.name: "archive"
            onTriggered: App.archiveNote(card.noteId)
        }
        MenuItem {
            text: Strings.text.duplicate
            icon.name: "copy"
            onTriggered: App.duplicateNote(card.noteId)
        }
        MenuItem {
            text: Strings.text.delete
            icon.name: "trash-2"
            onTriggered: App.trashNote(card.noteId)
        }
    }
}

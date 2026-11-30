import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../bus" as Bus

Item {
    id: card
    objectName: "atlasCard"
    property int noteId: 0
    property string title: ""
    property string previewText: ""
    property bool pinned: false
    property string status: "idea"
    property var tagNames: []
    property bool hasDue: false
    property string dueLabel: ""
    property string updatedLabel: ""
    property bool selected: false
    property real baseRotation: 0
    property bool hovered: hover.hovered
    property bool movedByDrag: false

    signal selectRequested()
    signal openRequested()
    signal moved(real nx, real ny)

    width: 286
    height: 196
    rotation: mouseArea.drag.active ? 0 : baseRotation
    z: selected ? 5 : 1

    HoverHandler { id: hover }

    ToolTip.visible: hover.hovered && !mouseArea.drag.active
    ToolTip.text: Strings.text.card_hint
    ToolTip.delay: 900

    Rectangle {
        anchors.fill: paper
        anchors.topMargin: 7
        anchors.leftMargin: 3
        anchors.rightMargin: -1
        radius: 5
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.42 : 0.16)
    }

    Rectangle {
        id: paper
        anchors.fill: parent
        y: hover.hovered && !mouseArea.drag.active ? -3 : 0
        radius: 5
        color: card.selected ? Theme.c.cardHover : Theme.c.card
        border.width: card.selected ? 2 : 1
        border.color: card.selected ? Theme.c.accent : Theme.c.border

        Behavior on y { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
        Behavior on border.color { ColorAnimation { duration: 120 } }

        Rectangle {
            x: 18
            y: 0
            width: 34
            height: 3
            radius: 2
            color: Theme.c.accent
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.leftMargin: 18
            anchors.rightMargin: 18
            anchors.topMargin: 16
            anchors.bottomMargin: 14
            spacing: 7

            RowLayout {
                Layout.fillWidth: true
                spacing: 7

                Rectangle {
                    width: 7
                    height: 7
                    radius: 4
                    color: card.status === "done"
                           ? Theme.c.success
                           : (card.status === "doing" ? Theme.c.warning : Theme.c.faint)
                }

                Text {
                    text: card.updatedLabel
                    color: Theme.c.faint
                    font.family: Theme.monoFamily
                    font.pixelSize: 9
                }

                Item { Layout.fillWidth: true }

                Icon {
                    visible: card.pinned
                    name: "pin"
                    size: 12
                    color: Theme.c.accent
                }
            }

            Text {
                Layout.fillWidth: true
                text: card.title
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: 23
                maximumLineCount: 2
                elide: Text.ElideRight
                wrapMode: Text.WordWrap
            }

            Text {
                Layout.fillWidth: true
                visible: card.previewText !== ""
                text: card.previewText
                color: Theme.c.muted
                font.family: Theme.fontFamily
                font.pixelSize: 11
                lineHeight: 1.3
                maximumLineCount: 2
                elide: Text.ElideRight
                wrapMode: Text.Wrap
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                Layout.fillWidth: true
                spacing: 5

                Repeater {
                    model: card.tagNames ? card.tagNames.slice(0, 2) : []
                    TagChip {
                        name: modelData
                        clickable: false
                        implicitHeight: 20
                    }
                }

                Item { Layout.fillWidth: true }

                Rectangle {
                    visible: card.hasDue
                    height: 20
                    width: dueText.implicitWidth + 16
                    radius: 10
                    color: Theme.c.accentSofter

                    Row {
                        anchors.centerIn: parent
                        spacing: 4

                        Icon {
                            name: "clock"
                            size: 10
                            color: Theme.c.warning
                            anchors.verticalCenter: parent.verticalCenter
                        }

                        Text {
                            id: dueText
                            text: card.dueLabel
                            color: Theme.c.warning
                            font.family: Theme.monoFamily
                            font.pixelSize: 9
                            anchors.verticalCenter: parent.verticalCenter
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
        drag.smoothed: true
        onPressed: card.movedByDrag = false
        onPositionChanged: {
            if (drag.active)
                card.movedByDrag = true
        }
        onClicked: function(mouse) {
            if (mouse.button === Qt.RightButton) {
                cardMenu.x = mouse.x
                cardMenu.y = mouse.y
                cardMenu.open()
            } else if (!card.movedByDrag) {
                card.selectRequested()
            }
        }
        onDoubleClicked: {
            if (!card.movedByDrag)
                card.openRequested()
        }
        onReleased: {
            if (card.movedByDrag) {
                var nx = Math.max(0.02, Math.min(0.98, (card.x + card.width / 2) / parent.width))
                var ny = Math.max(0.02, Math.min(0.98, (card.y + card.height / 2) / parent.height))
                card.x = nx * parent.width - card.width / 2
                card.y = ny * parent.height - card.height / 2
                card.moved(nx, ny)
            }
        }
    }

    TNMenu {
        id: cardMenu

        MenuItem {
            text: Strings.text.open
            icon.name: "file-text"
            onTriggered: card.openRequested()
        }
        MenuItem {
            visible: App.mode !== "trash"
            text: card.pinned ? Strings.text.unpin : Strings.text.pin
            icon.name: "pin"
            onTriggered: App.togglePinFor(card.noteId)
        }
        MenuSeparator { visible: App.mode !== "trash" }
        MenuItem {
            visible: App.mode !== "trash"
            text: Strings.text.status_idea
            icon.name: card.status === "idea" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "idea")
        }
        MenuItem {
            visible: App.mode !== "trash"
            text: Strings.text.status_doing
            icon.name: card.status === "doing" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "doing")
        }
        MenuItem {
            visible: App.mode !== "trash"
            text: Strings.text.status_done
            icon.name: card.status === "done" ? "check" : ""
            onTriggered: App.setStatusFor(card.noteId, "done")
        }
        MenuSeparator { visible: App.mode !== "trash" }
        MenuItem {
            visible: App.mode === "active"
            text: Strings.text.archive
            icon.name: "archive"
            onTriggered: App.archiveNote(card.noteId)
        }
        MenuItem {
            visible: App.mode === "archive"
            text: Strings.text.unarchive
            icon.name: "archive"
            onTriggered: App.unarchiveNote(card.noteId)
        }
        MenuItem {
            visible: App.mode === "trash"
            text: Strings.text.restore
            icon.name: "undo-2"
            onTriggered: App.restoreNote(card.noteId)
        }
        MenuItem {
            visible: App.mode !== "trash"
            text: Strings.text.duplicate
            icon.name: "copy"
            onTriggered: App.duplicateNote(card.noteId)
        }
        MenuItem {
            visible: App.mode !== "trash"
            text: Strings.text.delete
            icon.name: "trash-2"
            onTriggered: App.trashNote(card.noteId)
        }
        MenuItem {
            visible: App.mode === "trash"
            text: Strings.text.delete_forever
            icon.name: "trash-2"
            onTriggered: Bus.DialogBus.confirm(
                Strings.text.confirm_delete_title,
                Strings.text.confirm_delete_text,
                Strings.text.delete_forever,
                true,
                function() { App.deleteForever(card.noteId) })
        }
    }
}

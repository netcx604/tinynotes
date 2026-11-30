import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: tray
    property string status: "idea"
    property string title: ""
    property color accent: Theme.c.faint
    property alias model: list.model

    signal createRequested()

    ColumnLayout {
        anchors.fill: parent
        spacing: 10

        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: 2
            Layout.rightMargin: 2
            height: 34
            spacing: 8

            Rectangle {
                width: 8
                height: 8
                radius: 4
                color: tray.accent
            }

            Text {
                text: tray.title
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: 21
            }

            Text {
                text: list.count
                color: Theme.c.faint
                font.family: Theme.monoFamily
                font.pixelSize: 10
            }

            Item { Layout.fillWidth: true }

            IconButton {
                icon: "plus"
                size: 28
                iconSize: 14
                tip: Strings.text.new_note
                onClicked: tray.createRequested()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radius
            color: Theme.c.surface
            border.width: 1
            border.color: dropArea.containsDrag ? Theme.c.accent : Theme.c.border

            ListView {
                id: list
                anchors.fill: parent
                anchors.margins: 8
                spacing: 7
                clip: true
                boundsBehavior: Flickable.StopAtBounds

                ScrollBar.vertical: ScrollBar {
                    policy: list.contentHeight > list.height ? ScrollBar.AsNeeded : ScrollBar.AlwaysOff
                }

                delegate: MiniCard {
                    required property var model
                    width: list.width
                    noteId: model.noteId
                    title: model.title
                    previewText: model.preview
                    status: model.status
                    tagNames: model.tagNames
                    hasDue: model.hasDue
                    dueLabel: model.dueLabel
                    pinned: model.pinned
                    selected: App.currentNoteId === model.noteId
                }
            }

            Text {
                visible: list.count === 0
                anchors.centerIn: parent
                width: parent.width - 30
                text: Strings.text.empty_board
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
            }
        }
    }

    DropArea {
        id: dropArea
        anchors.fill: parent
        keys: ["note"]
        onDropped: function(drop) {
            if (drop.source && drop.source.noteId)
                App.setStatusFor(drop.source.noteId, tray.status)
        }
    }
}

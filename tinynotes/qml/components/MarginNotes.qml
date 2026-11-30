import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../bus" as Bus

Rectangle {
    id: marginNotes
    objectName: "marginNotes"
    color: Theme.c.surface

    Rectangle {
        width: 1
        height: parent.height
        anchors.left: parent.left
        color: Theme.c.border
    }

    property var statusOptions: [
        {id: "idea", label: Strings.text.status_idea},
        {id: "doing", label: Strings.text.status_doing},
        {id: "done", label: Strings.text.status_done}
    ]

    ScrollView {
        anchors.fill: parent
        anchors.leftMargin: 18
        anchors.rightMargin: 18
        anchors.topMargin: 14
        anchors.bottomMargin: 14
        clip: true
        ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
        ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
        }

        ColumnLayout {
            width: marginNotes.width - 36
            spacing: 12

            RowLayout {
                Layout.fillWidth: true
                height: 30

                Text {
                    text: Strings.text.margin_notes
                    color: Theme.c.text
                    font.family: Theme.serifFamily
                    font.pixelSize: Theme.fontTitle - 8
                }

                Item { Layout.fillWidth: true }
            }

            Divider { Layout.fillWidth: true }

            Text {
                visible: App.mode !== "trash"
                text: Strings.text.status.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            Segmented {
                Layout.fillWidth: true
                visible: App.mode !== "trash"
                options: marginNotes.statusOptions
                value: App.currentMeta.status || "idea"
                onSelected: function(id) { App.setStatus(id) }
            }

            Text {
                text: Strings.text.due.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 6

                Text {
                    Layout.fillWidth: true
                    text: App.currentMeta.dueAt > 0 ? (App.currentMeta.dueLabel || "") : Strings.text.no_due
                    color: App.currentMeta.dueAt > 0 ? Theme.c.warning : Theme.c.muted
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                }

                IconButton {
                    icon: "calendar-days"
                    size: 28
                    iconSize: 14
                    visible: App.mode !== "trash"
                    onClicked: duePicker.openFor(App.currentMeta.dueAt || 0)
                }

                IconButton {
                    icon: "x"
                    size: 28
                    iconSize: 13
                    visible: App.currentMeta.dueAt > 0 && App.mode !== "trash"
                    onClicked: App.setDue(0)
                }
            }

            Divider { Layout.fillWidth: true }

            Text {
                text: Strings.text.tags.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            Flow {
                Layout.fillWidth: true
                spacing: 5

                Repeater {
                    model: App.currentMeta.tags || []
                    TagChip {
                        name: modelData
                        removable: App.mode !== "trash"
                        onClicked: App.setFilterTag(modelData)
                        onRemoved: App.removeTag(modelData)
                    }
                }

                Text {
                    visible: (App.currentMeta.tags || []).length === 0
                    text: Strings.text.no_tags
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                }
            }

            InlineInput {
                id: tagInput
                Layout.fillWidth: true
                visible: App.mode !== "trash"
                placeholder: Strings.text.add_tag
                onAccepted: function(text) {
                    if (text.trim() !== "")
                        App.addTag(text.trim())
                    tagInput.text = ""
                }
            }

            Divider { Layout.fillWidth: true }

            Text {
                text: Strings.text.links.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            Repeater {
                model: Links

                Rectangle {
                    Layout.fillWidth: true
                    height: 30
                    radius: 7
                    color: linkMouse.containsMouse ? Theme.c.hover : "transparent"

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 5
                        anchors.rightMargin: 3
                        spacing: 6

                        Icon {
                            name: model.exists ? "link-2" : "plus"
                            size: 13
                            color: model.exists ? Theme.c.accent : Theme.c.faint
                        }

                        Text {
                            Layout.fillWidth: true
                            text: model.title
                            color: model.exists ? Theme.c.text : Theme.c.muted
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                            elide: Text.ElideRight
                        }

                        Icon {
                            visible: model.exists
                            name: "arrow-right"
                            size: 11
                            color: Theme.c.faint
                        }
                    }

                    MouseArea {
                        id: linkMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: App.openWikiLink(model.title)
                    }
                }
            }

            Text {
                visible: Links.count === 0
                Layout.fillWidth: true
                text: Strings.text.no_links
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
                wrapMode: Text.WordWrap
            }

            TNButton {
                visible: App.mode !== "trash"
                Layout.fillWidth: true
                text: Strings.text.add_link
                icon: "plus"
                kind: "ghost"
                compact: true
                onClicked: Bus.DialogBus.prompt(
                    Strings.text.add_link,
                    Strings.text.link_target,
                    "",
                    function(value) { if (value) App.addLink(value) })
            }

            Text {
                text: Strings.text.backlinks.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            Repeater {
                model: Backlinks

                Rectangle {
                    Layout.fillWidth: true
                    height: 30
                    radius: 7
                    color: backMouse.containsMouse ? Theme.c.hover : "transparent"

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 5
                        anchors.rightMargin: 3
                        spacing: 6

                        Icon {
                            name: "corner-down-left"
                            size: 13
                            color: Theme.c.muted
                        }

                        Text {
                            Layout.fillWidth: true
                            text: model.title
                            color: Theme.c.text
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                            elide: Text.ElideRight
                        }
                    }

                    MouseArea {
                        id: backMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: App.openNote(model.targetId)
                    }
                }
            }

            Text {
                visible: Backlinks.count === 0
                Layout.fillWidth: true
                text: Strings.text.no_backlinks
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
                wrapMode: Text.WordWrap
            }

            Divider { Layout.fillWidth: true }

            Text {
                text: Strings.text.history.toUpperCase()
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                font.letterSpacing: 1.1
            }

            TNButton {
                Layout.fillWidth: true
                text: Strings.text.history
                icon: "history"
                kind: "ghost"
                compact: true
                onClicked: App.showHistory()
            }

            Divider { Layout.fillWidth: true }

            Text {
                text: Strings.text.created + "  ·  " + (App.currentMeta.createdLabel || "")
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
            }
            Text {
                text: Strings.text.updated + "  ·  " + (App.currentMeta.updatedLabel || "")
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
            }
            Text {
                text: (App.currentMeta.wordCount || 0) + " " + Strings.text.words
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
            }

            Divider { Layout.fillWidth: true }

            TNButton {
                Layout.fillWidth: true
                text: Strings.text.duplicate
                icon: "copy"
                kind: "secondary"
                compact: true
                visible: App.mode !== "trash"
                onClicked: App.duplicateCurrent()
            }

            TNButton {
                Layout.fillWidth: true
                text: Strings.text.export
                icon: "download"
                kind: "secondary"
                compact: true
                onClicked: App.exportCurrent()
            }

            TNButton {
                Layout.fillWidth: true
                text: App.mode === "archive" ? Strings.text.unarchive : Strings.text.archive
                icon: "archive"
                kind: "secondary"
                compact: true
                visible: App.mode !== "trash"
                onClicked: {
                    if (App.mode === "archive")
                        App.unarchiveNote(App.currentNoteId)
                    else
                        App.archiveCurrent()
                }
            }

            TNButton {
                Layout.fillWidth: true
                text: Strings.text.delete
                icon: "trash-2"
                kind: "danger"
                compact: true
                visible: App.mode === "active"
                onClicked: App.trashCurrent()
            }

            Item { height: 8 }
        }
    }

    DuePicker { id: duePicker; objectName: "marginDuePicker" }
}

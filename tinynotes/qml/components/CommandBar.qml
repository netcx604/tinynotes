import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    objectName: "commandBar"
    height: 58
    signal paletteRequested(string query)
    signal quitRequested()

    function focusSearch() {
        search.forceActiveFocus()
        search.selectAll()
    }

    Rectangle {
        anchors.fill: panel
        anchors.topMargin: 7
        anchors.leftMargin: 4
        anchors.rightMargin: 4
        radius: Theme.radiusLarge
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.45 : 0.14)
    }

    Rectangle {
        id: panel
        anchors.fill: parent
        radius: Theme.radiusLarge
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.border

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 10
            spacing: 8

            Rectangle {
                width: 30
                height: 30
                radius: 8
                color: Theme.c.accent

                Text {
                    anchors.centerIn: parent
                    text: "T"
                    color: Theme.c.onAccent
                    font.family: Theme.serifFamily
                    font.pixelSize: 21
                }
            }

            Text {
                text: "TinyNotes"
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: 21
            }

            Item {
                visible: App.encrypted
                Layout.preferredWidth: 18
                Layout.preferredHeight: 28

                HoverHandler { id: lockHover }

                Icon {
                    anchors.centerIn: parent
                    name: "lock"
                    size: 14
                    color: Theme.c.muted
                }

                ToolTip.visible: lockHover.hovered
                ToolTip.text: Strings.text.encrypted
                ToolTip.delay: 450
            }

            Rectangle {
                width: 1
                height: 22
                color: Theme.c.border
                Layout.leftMargin: 2
                Layout.rightMargin: 2
            }

            Icon {
                name: "search"
                size: 17
                color: search.activeFocus ? Theme.c.accent : Theme.c.muted
            }

            TextField {
                id: search
                objectName: "searchField"
                Layout.fillWidth: true
                height: 38
                placeholderText: Strings.text.search_placeholder
                color: Theme.c.text
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontSmall
                palette.text: Theme.c.text
                palette.placeholderText: Theme.c.muted
                palette.highlight: Theme.c.selection
                palette.highlightedText: Theme.c.text
                background: null
                padding: 0
                onTextEdited: App.setSearch(text)
                onAccepted: {
                    App.updatePalette(text)
                    root.paletteRequested(text)
                }
                Keys.onDownPressed: {
                    App.updatePalette(text)
                    root.paletteRequested(text)
                }
            }

            TagChip {
                visible: App.filterTag !== ""
                name: App.filterTag
                removable: true
                implicitHeight: 24
                onRemoved: App.setFilterTag(App.filterTag)
            }

            IconButton {
                visible: search.text.length > 0
                icon: "x"
                size: 28
                iconSize: 13
                onClicked: {
                    search.text = ""
                    App.setSearch("")
                }
            }

            Rectangle {
                visible: search.text.length === 0
                width: 46
                height: 22
                radius: 6
                color: Theme.c.bg
                border.width: 1
                border.color: Theme.c.border

                Text {
                    anchors.centerIn: parent
                    text: "Ctrl K"
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny - 1
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.paletteRequested("")
                }
            }

            IconButton {
                icon: "archive"
                tip: Strings.text.view_archive
                active: App.mode === "archive"
                size: 32
                onClicked: App.setMode("archive")
            }

            IconButton {
                icon: "trash-2"
                tip: Strings.text.view_trash
                active: App.mode === "trash"
                size: 32
                onClicked: App.setMode("trash")
            }

            IconButton {
                id: menuButton
                icon: "ellipsis"
                size: 32
                onClicked: {
                    menu.x = menuButton.x - 190
                    menu.y = menuButton.y + 36
                    menu.open()
                }
            }
        }
    }

    Connections {
        target: App
        function onPrefsChanged() {
            if (search.text !== App.search)
                search.text = App.search
        }
    }

    TNMenu {
        id: menu

        MenuItem {
            text: Strings.text.new_note
            icon.name: "file-plus-2"
            onTriggered: App.newNote("idea")
        }
        MenuItem {
            text: Strings.text.quick_capture
            icon.name: "sparkles"
            onTriggered: App.openQuickCapture()
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.cmd_active_view
            icon.name: App.mode === "active" ? "check" : ""
            onTriggered: App.setMode("active")
        }
        MenuItem {
            text: Strings.text.view_archive
            icon.name: App.mode === "archive" ? "check" : ""
            onTriggered: App.setMode("archive")
        }
        MenuItem {
            text: Strings.text.view_trash
            icon.name: App.mode === "trash" ? "check" : ""
            onTriggered: App.setMode("trash")
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.settings
            icon.name: "settings"
            onTriggered: App.openSettingsDialog()
        }
        MenuItem {
            text: Strings.text.markdown_help
            icon.name: "scan-text"
            onTriggered: App.openMarkdownHelpDialog()
        }
        MenuItem {
            text: Strings.text.cmd_md_guide
            icon.name: "notebook-pen"
            onTriggered: App.createMarkdownGuide()
        }
        MenuItem {
            text: Strings.text.keyboard_shortcuts
            icon.name: "keyboard"
            onTriggered: App.openShortcutsDialog()
        }
        MenuItem {
            text: Strings.text.about
            icon.name: "info"
            onTriggered: App.openAboutDialog()
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.quit
            icon.name: "x"
            onTriggered: root.quitRequested()
        }
    }
}

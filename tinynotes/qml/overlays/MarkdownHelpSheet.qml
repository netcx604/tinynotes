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
    width: Math.min(760, (parent ? parent.width : 760) - 60)
    height: Math.min(720, (parent ? parent.height : 720) - 60)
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
                text: Strings.text.markdown_help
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

        Text {
            Layout.fillWidth: true
            Layout.leftMargin: 22
            Layout.rightMargin: 22
            Layout.topMargin: 12
            text: Strings.text.md_intro
            color: Theme.c.muted
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontSmall
            wrapMode: Text.WordWrap
            lineHeight: 1.35
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.leftMargin: 22
            Layout.rightMargin: 22
            Layout.topMargin: 10
            Layout.bottomMargin: 12
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            TextEdit {
                width: sheet.width - 44
                text: Strings.text.md_examples
                readOnly: true
                selectByMouse: true
                wrapMode: TextEdit.Wrap
                color: Theme.c.text
                selectionColor: Theme.c.selection
                font.family: Theme.monoFamily
                font.pixelSize: Theme.fontSmall
                textFormat: TextEdit.PlainText
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.leftMargin: 22
            Layout.rightMargin: 22
            Layout.bottomMargin: 16
            spacing: 8

            TNButton {
                text: Strings.text.open_as_note
                icon: "notebook-pen"
                kind: "secondary"
                compact: true
                onClicked: {
                    sheet.close()
                    App.createMarkdownGuide()
                }
            }

            TNButton {
                text: Strings.text.keyboard_shortcuts
                icon: "keyboard"
                kind: "ghost"
                compact: true
                onClicked: {
                    sheet.close()
                    App.openShortcutsDialog()
                }
            }

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.close
                kind: "secondary"
                compact: true
                onClicked: sheet.close()
            }
        }
    }
}

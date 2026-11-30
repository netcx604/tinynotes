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
    padding: 22
    width: 540
    closePolicy: Popup.CloseOnEscape

    property var rows: [
        {keys: "Ctrl + N", label: Strings.text.shortcut_new},
        {keys: "Ctrl + Shift + N", label: Strings.text.shortcut_capture},
        {keys: "Ctrl + K", label: Strings.text.shortcut_palette},
        {keys: "Ctrl + F", label: Strings.text.shortcut_search},
        {keys: "Ctrl + S", label: Strings.text.shortcut_save},
        {keys: "F11", label: Strings.text.shortcut_zen},
        {keys: "Ctrl + 1 … 4", label: Strings.text.shortcut_views},
        {keys: "Ctrl + Shift + F", label: Strings.text.shortcut_find},
        {keys: "Ctrl + Z / Ctrl + Y", label: Strings.text.shortcut_undo},
        {keys: "Ctrl + ,", label: Strings.text.settings},
        {keys: "Ctrl + Q", label: Strings.text.quit},
        {keys: "Esc", label: Strings.text.shortcut_close}
    ]

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        width: sheet.availableWidth
        spacing: 10

        Text {
            Layout.fillWidth: true
            text: Strings.text.shortcuts_title
            color: Theme.c.text
            font.family: Theme.serifFamily
            font.pixelSize: Theme.fontTitle - 1
        }

        Divider { Layout.fillWidth: true }

        Repeater {
            model: sheet.rows

            RowLayout {
                Layout.fillWidth: true
                height: 30

                Text {
                    text: modelData.keys
                    color: Theme.c.accent
                    font.family: Theme.monoFamily
                    font.pixelSize: Theme.fontTiny
                    Layout.preferredWidth: 190
                }

                Text {
                    Layout.fillWidth: true
                    text: modelData.label
                    color: Theme.c.text
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 8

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

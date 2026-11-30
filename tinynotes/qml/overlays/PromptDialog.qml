import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Popup {
    id: dialog
    Shortcut { sequence: "Escape"; enabled: dialog.visible; onActivated: dialog.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 22
    width: 420
    closePolicy: Popup.CloseOnEscape

    property string dialogTitle: ""
    property string placeholder: ""
    property var callback

    function ask(title, placeholderText, initial, cb) {
        dialogTitle = title
        placeholder = placeholderText
        callback = cb
        input.text = initial
        open()
        Qt.callLater(function() { input.forceActiveFocus() })
    }

    function accept() {
        var cb = callback
        var value = input.text.trim()
        callback = null
        close()
        if (cb && value !== "")
            Qt.callLater(function() { cb(value) })
    }

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        width: dialog.availableWidth
        spacing: 12

        Text {
            Layout.fillWidth: true
            text: dialog.dialogTitle
            color: Theme.c.text
            font.family: Theme.serifFamily
            font.pixelSize: Theme.fontTitle - 2
        }

        InlineInput {
            id: input
            Layout.fillWidth: true
            placeholder: dialog.placeholder
            onAccepted: dialog.accept()
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.cancel
                kind: "ghost"
                compact: true
                onClicked: dialog.close()
            }

            TNButton {
                text: Strings.text.add
                kind: "primary"
                compact: true
                onClicked: dialog.accept()
            }
        }
    }
}

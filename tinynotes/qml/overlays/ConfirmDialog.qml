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
    width: 440
    closePolicy: Popup.CloseOnEscape

    property string dialogTitle: ""
    property string dialogText: ""
    property string okText: ""
    property bool dangerous: false
    property var callback

    function ask(title, text, okLabel, danger, cb) {
        dialogTitle = title
        dialogText = text
        okText = okLabel
        dangerous = danger
        callback = cb
        open()
    }

    function accept() {
        var cb = callback
        callback = null
        close()
        if (cb)
            Qt.callLater(cb)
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
            wrapMode: Text.WordWrap
        }

        Text {
            Layout.fillWidth: true
            text: dialog.dialogText
            color: Theme.c.muted
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontSmall
            lineHeight: 1.4
            wrapMode: Text.WordWrap
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 8
            spacing: 8

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.cancel
                kind: "ghost"
                compact: true
                onClicked: dialog.close()
            }

            TNButton {
                text: dialog.okText !== "" ? dialog.okText : Strings.text.ok
                kind: dialog.dangerous ? "dangerSolid" : "primary"
                compact: true
                onClicked: dialog.accept()
            }
        }
    }
}

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Popup {
    id: about
    Shortcut { sequence: "Escape"; enabled: about.visible; onActivated: about.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 0
    width: 500
    closePolicy: Popup.CloseOnEscape

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        width: about.availableWidth
        spacing: 12

        Item {
            Layout.fillWidth: true
            Layout.topMargin: 26
            height: 66

            Rectangle {
                anchors.centerIn: parent
                width: 60
                height: 60
                radius: 18
                color: Theme.c.accent

                Icon {
                    anchors.centerIn: parent
                    name: "notebook-pen"
                    size: 30
                    color: Theme.c.onAccent
                }
            }
        }

        Text {
            Layout.fillWidth: true
            text: Strings.text.about_title
            horizontalAlignment: Text.AlignHCenter
            color: Theme.c.text
            font.family: Theme.serifFamily
            font.pixelSize: Theme.fontTitle + 4
        }

        Text {
            Layout.fillWidth: true
            text: Strings.text.version.replace("{version}", AppVersion)
            horizontalAlignment: Text.AlignHCenter
            color: Theme.c.faint
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontTiny
        }

        Text {
            Layout.fillWidth: true
            Layout.leftMargin: 26
            Layout.rightMargin: 26
            Layout.topMargin: 4
            text: App.aboutText
            color: Theme.c.muted
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontSmall
            lineHeight: 1.4
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
        }

        Text {
            Layout.fillWidth: true
            Layout.bottomMargin: 8
            text: Strings.text.about_built
            horizontalAlignment: Text.AlignHCenter
            color: Theme.c.faint
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontTiny - 1
        }

        Divider { Layout.fillWidth: true }

        RowLayout {
            Layout.fillWidth: true
            Layout.margins: 16

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.close
                kind: "secondary"
                compact: true
                onClicked: about.close()
            }
        }
    }
}

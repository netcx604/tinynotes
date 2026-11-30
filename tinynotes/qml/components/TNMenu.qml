import QtQuick
import QtQuick.Controls

Menu {
    id: root

    padding: 6
    palette.window: Theme.c.card
    palette.windowText: Theme.c.text
    palette.buttonText: Theme.c.text
    palette.highlight: Theme.c.accentSoft
    palette.highlightedText: Theme.c.accent
    palette.disabled.buttonText: Theme.c.faint

    background: Rectangle {
        implicitWidth: 220
        color: Theme.c.elevated
        radius: Theme.radius
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    delegate: MenuItem {
        id: item
        implicitHeight: 34
        implicitWidth: 208

        contentItem: Row {
            spacing: 9
            leftPadding: 4

            Icon {
                visible: item.icon.name !== ""
                name: item.icon.name
                size: 15
                color: item.enabled ? Theme.c.muted : Theme.c.faint
                anchors.verticalCenter: parent.verticalCenter
            }

            Text {
                text: item.text
                color: item.enabled ? Theme.c.text : Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontSmall
                anchors.verticalCenter: parent.verticalCenter
            }
        }

        background: Rectangle {
            x: 2
            y: 1
            width: item.width - 4
            height: item.height - 2
            radius: 6
            color: item.highlighted ? Theme.c.hover : "transparent"
        }
    }
}

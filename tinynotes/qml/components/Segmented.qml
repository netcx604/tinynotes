import QtQuick

Rectangle {
    id: root
    property var options: []
    property string value: ""
    signal selected(string id)

    implicitHeight: 32
    radius: Theme.radiusSmall
    color: Theme.c.bg
    border.width: 1
    border.color: Theme.c.border

    Row {
        anchors.fill: parent
        anchors.margins: 3
        spacing: 2

        Repeater {
            model: root.options

            Rectangle {
                required property var modelData
                width: (root.width - 8 - (root.options.length - 1) * 2) / Math.max(1, root.options.length)
                height: parent.height
                radius: Theme.radiusSmall - 3
                color: root.value === modelData.id ? Theme.c.accentSoft : (segMouse.containsMouse ? Theme.c.hover : "transparent")
                border.width: root.value === modelData.id ? 1 : 0
                border.color: Theme.c.accent

                Behavior on color { ColorAnimation { duration: 100 } }

                Text {
                    anchors.centerIn: parent
                    text: modelData.label
                    color: root.value === modelData.id ? Theme.c.accent : Theme.c.muted
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                    font.weight: root.value === modelData.id ? Font.DemiBold : Font.Normal
                }

                MouseArea {
                    id: segMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.selected(modelData.id)
                }
            }
        }
    }
}

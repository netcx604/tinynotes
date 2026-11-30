import QtQuick

Rectangle {
    id: root
    property string name: ""
    property bool removable: false
    property bool clickable: true
    signal clicked()
    signal removed()

    implicitWidth: chip.implicitWidth + 18
    implicitHeight: 24
    radius: 12
    color: chipMouse.containsMouse && clickable ? Theme.c.accentSoft : Theme.c.accentSofter
    border.width: 0

    Behavior on color { ColorAnimation { duration: 100 } }

    Row {
        id: chip
        anchors.centerIn: parent
        spacing: 5

        Text {
            text: "#"
            color: Theme.c.accent
            opacity: 0.65
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontTiny
            anchors.verticalCenter: parent.verticalCenter
        }

        Text {
            text: root.name
            color: Theme.c.accent
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontTiny
            font.weight: Font.DemiBold
            anchors.verticalCenter: parent.verticalCenter
        }

        Item {
            visible: root.removable
            width: visible ? 14 : 0
            height: 14
            anchors.verticalCenter: parent.verticalCenter

            Icon {
                anchors.centerIn: parent
                name: "x"
                size: 11
                color: Theme.c.accent
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.removed()
            }
        }
    }

    MouseArea {
        id: chipMouse
        anchors.fill: parent
        enabled: root.clickable
        hoverEnabled: true
        cursorShape: root.clickable ? Qt.PointingHandCursor : Qt.ArrowCursor
        onClicked: root.clicked()
    }
}

import QtQuick
import QtQuick.Controls

Item {
    id: root
    property string icon: "search"
    property string tip: ""
    property bool active: false
    property bool danger: false
    property int size: 36
    property int iconSize: 18
    signal clicked()

    implicitWidth: size
    implicitHeight: size
    opacity: enabled ? 1 : 0.4

    HoverHandler { id: hover }

    Rectangle {
        anchors.fill: parent
        radius: Theme.radiusSmall
        color: root.active
               ? Theme.c.accentSoft
               : (hover.hovered && root.enabled ? Theme.c.hover : "transparent")
        border.width: root.active ? 1 : 0
        border.color: root.active ? Theme.c.accent : "transparent"

        Behavior on color { ColorAnimation { duration: 120 } }
    }

    Icon {
        anchors.centerIn: parent
        name: root.icon
        size: root.iconSize
        color: root.danger
               ? Theme.c.danger
               : (root.active ? Theme.c.accent : (hover.hovered ? Theme.c.text : Theme.c.muted))
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.enabled
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }

    ToolTip.visible: hover.hovered && root.tip !== ""
    ToolTip.text: root.tip
    ToolTip.delay: 450
}

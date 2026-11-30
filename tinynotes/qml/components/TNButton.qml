import QtQuick

Item {
    id: root
    property string text: ""
    property string icon: ""
    property string kind: "secondary" // primary | secondary | ghost | danger
    property bool compact: false
    signal clicked()

    implicitWidth: row.implicitWidth + (compact ? 22 : 30)
    implicitHeight: compact ? 30 : 36
    opacity: enabled ? 1 : 0.45

    HoverHandler { id: hover }

    Rectangle {
        anchors.fill: parent
        radius: Theme.radiusSmall
        color: {
            if (root.kind === "primary")
                return hover.hovered ? Qt.lighter(Theme.c.accent, 1.08) : Theme.c.accent
            if (root.kind === "dangerSolid")
                return hover.hovered ? Qt.darker(Theme.c.danger, 1.08) : Theme.c.danger
            if (root.kind === "danger")
                return hover.hovered ? Qt.rgba(Theme.c.danger.r, Theme.c.danger.g, Theme.c.danger.b, 0.14) : "transparent"
            if (root.kind === "ghost")
                return hover.hovered ? Theme.c.hover : "transparent"
            return hover.hovered ? Theme.c.cardHover : Theme.c.card
        }
        border.width: root.kind === "secondary" || root.kind === "danger" ? 1 : 0
        border.color: root.kind === "danger" ? Qt.rgba(Theme.c.danger.r, Theme.c.danger.g, Theme.c.danger.b, 0.35) : Theme.c.border

        Behavior on color { ColorAnimation { duration: 120 } }
    }

    Row {
        id: row
        anchors.centerIn: parent
        spacing: 7

        Icon {
            visible: root.icon !== ""
            name: root.icon
            size: root.compact ? 15 : 17
            color: root.kind === "primary" || root.kind === "dangerSolid"
                   ? Theme.c.onAccent
                   : (root.kind === "danger" ? Theme.c.danger : Theme.c.text)
            anchors.verticalCenter: parent.verticalCenter
        }

        Text {
            text: root.text
            anchors.verticalCenter: parent.verticalCenter
            color: root.kind === "primary" || root.kind === "dangerSolid"
                   ? Theme.c.onAccent
                   : (root.kind === "danger" ? Theme.c.danger : Theme.c.text)
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontSmall
            font.weight: Font.DemiBold
        }
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.enabled
        cursorShape: Qt.PointingHandCursor
        onClicked: root.clicked()
    }
}

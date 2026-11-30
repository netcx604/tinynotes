import QtQuick

Column {
    id: root
    property string icon: "file-text"
    property string title: ""
    property string body: ""
    property string actionText: ""
    property bool compact: false
    signal action()

    spacing: 12
    width: parent ? Math.min(360, parent.width - 48) : 320
    anchors.horizontalCenter: parent ? parent.horizontalCenter : undefined

    Rectangle {
        width: root.compact ? 52 : 64
        height: width
        radius: width / 2
        color: Theme.c.accentSofter
        anchors.horizontalCenter: parent.horizontalCenter

        Icon {
            anchors.centerIn: parent
            name: root.icon
            size: root.compact ? 22 : 28
            color: Theme.c.accent
        }
    }

    Text {
        width: parent.width
        text: root.title
        horizontalAlignment: Text.AlignHCenter
        color: Theme.c.text
        font.family: Theme.serifFamily
        font.pixelSize: root.compact ? Theme.fontLarge + 2 : Theme.fontTitle + 2
        wrapMode: Text.WordWrap
    }

    Text {
        width: parent.width
        visible: root.body !== ""
        text: root.body
        horizontalAlignment: Text.AlignHCenter
        color: Theme.c.muted
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fontSmall
        lineHeight: 1.35
        wrapMode: Text.WordWrap
    }

    TNButton {
        visible: root.actionText !== ""
        anchors.horizontalCenter: parent.horizontalCenter
        text: root.actionText
        icon: "plus"
        kind: "secondary"
        onClicked: root.action()
    }
}

import QtQuick
import QtQuick.Controls

Rectangle {
    id: root
    property alias text: input.text
    property string placeholder: ""
    signal accepted(string text)

    implicitHeight: 32
    radius: Theme.radiusSmall
    color: Theme.c.bg
    border.width: 1
    border.color: input.activeFocus ? Theme.c.accent : Theme.c.border

    TextField {
        id: input
        anchors.fill: parent
        anchors.leftMargin: 9
        anchors.rightMargin: 9
        verticalAlignment: TextInput.AlignVCenter
        color: Theme.c.text
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fontTiny
        placeholderText: root.placeholder
        palette.text: Theme.c.text
        palette.placeholderText: Theme.c.muted
        palette.highlight: Theme.c.selection
        palette.highlightedText: Theme.c.text
        background: null
        padding: 0
        clip: true
        onAccepted: root.accepted(text)
    }
}

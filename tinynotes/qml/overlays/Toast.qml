import QtQuick
import QtQuick.Layouts
import "../components"

Item {
    id: toast
    z: 120
    width: Math.min(parent ? parent.width - 40 : 500, Math.max(340, textLabel.implicitWidth + 190))
    height: 48
    anchors.horizontalCenter: parent ? parent.horizontalCenter : undefined
    anchors.bottom: parent ? parent.bottom : undefined
    anchors.bottomMargin: 24
    visible: opacity > 0
    opacity: 0

    property string action: ""
    property int actionId: 0

    function show(message, actionLabel, actionName, id) {
        textLabel.text = message
        action = actionName || ""
        actionId = id || 0
        actionButton.text = actionLabel || ""
        actionButton.visible = action !== ""
        opacity = 1
        hideTimer.restart()
    }

    function hide() {
        opacity = 0
        action = ""
    }

    Behavior on opacity { NumberAnimation { duration: 160 } }

    Timer {
        id: hideTimer
        interval: 5000
        onTriggered: toast.hide()
    }

    Rectangle {
        id: bar
        anchors.fill: parent
        radius: Theme.radius
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.borderStrong

        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 16
            anchors.rightMargin: 8
            spacing: 12

            Icon {
                name: "circle-check"
                size: 15
                color: Theme.c.accent
            }

            Text {
                id: textLabel
                Layout.fillWidth: true
                color: Theme.c.text
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
                elide: Text.ElideRight
            }

            TNButton {
                id: actionButton
                kind: "ghost"
                compact: true
                onClicked: {
                    App.runToastAction(toast.actionId, toast.action)
                    toast.hide()
                }
            }
        }
    }
}

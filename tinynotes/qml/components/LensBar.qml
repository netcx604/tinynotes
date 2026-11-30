import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    objectName: "lensBar"
    height: 48
    width: contentRow.implicitWidth + 8

    Rectangle {
        anchors.fill: panel
        anchors.topMargin: 5
        anchors.leftMargin: 3
        anchors.rightMargin: 3
        radius: 24
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.45 : 0.12)
    }

    Rectangle {
        id: panel
        anchors.fill: parent
        radius: 24
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.border

        RowLayout {
            id: contentRow
            anchors.fill: parent
            anchors.margins: 4
            spacing: 2

            Repeater {
                model: [
                    {id: "notes", label: Strings.text.lens_atlas, icon: "map", keys: "Ctrl+1"},
                    {id: "board", label: Strings.text.lens_board, icon: "columns-3", keys: "Ctrl+2"},
                    {id: "calendar", label: Strings.text.lens_calendar, icon: "calendar-days", keys: "Ctrl+3"},
                    {id: "graph", label: Strings.text.lens_web, icon: "network", keys: "Ctrl+4"}
                ]

                Rectangle {
                    required property var modelData
                    Layout.preferredWidth: Math.max(92, label.implicitWidth + 44)
                    Layout.fillHeight: true
                    radius: 20
                    color: App.view === modelData.id ? Theme.c.accent : (lensMouse.containsMouse ? Theme.c.hover : "transparent")

                    Row {
                        anchors.centerIn: parent
                        spacing: 7

                        Icon {
                            name: modelData.icon
                            size: 15
                            color: App.view === modelData.id ? Theme.c.onAccent : Theme.c.muted
                            anchors.verticalCenter: parent.verticalCenter
                        }

                        Text {
                            id: label
                            text: modelData.label
                            color: App.view === modelData.id ? Theme.c.onAccent : Theme.c.text
                            font.family: Theme.serifFamily
                            font.pixelSize: 15
                            anchors.verticalCenter: parent.verticalCenter
                        }
                    }

                    MouseArea {
                        id: lensMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: App.setView(modelData.id)

                        ToolTip.visible: containsMouse
                        ToolTip.text: modelData.label + "  ·  " + modelData.keys
                        ToolTip.delay: 500
                    }
                }
            }
        }
    }
}

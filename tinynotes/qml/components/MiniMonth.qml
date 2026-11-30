import QtQuick
import QtQuick.Layouts

Item {
    id: root
    property int year: new Date().getFullYear()
    property int month: new Date().getMonth() + 1
    property int selectedDay: 0
    property var dueDays: ({})
    signal dayClicked(int day)
    signal navigate(int delta)

    implicitHeight: header.height + weekdays.height + grid.height + 12

    property var cells: []
    property var weekdayLabels: Strings.text.weekdays
    property var monthLabels: Strings.text.months

    function rebuild() {
        var result = []
        var first = new Date(root.year, root.month - 1, 1)
        var offset = (first.getDay() + 6) % 7
        var count = new Date(root.year, root.month, 0).getDate()
        var today = new Date()
        for (var i = 0; i < 42; i++) {
            var day = i - offset + 1
            var inMonth = day >= 1 && day <= count
            result.push({
                day: inMonth ? day : 0,
                inMonth: inMonth,
                isToday: inMonth && today.getFullYear() === root.year
                         && today.getMonth() + 1 === root.month && today.getDate() === day,
                count: inMonth ? (root.dueDays[String(day)] || 0) : 0
            })
        }
        root.cells = result
    }

    onYearChanged: rebuild()
    onMonthChanged: rebuild()
    onDueDaysChanged: rebuild()
    Component.onCompleted: rebuild()

    RowLayout {
        id: header
        width: parent.width
        height: 30
        spacing: 4

        IconButton {
            icon: "chevron-left"
            size: 26
            iconSize: 14
            onClicked: root.navigate(-1)
        }

        Text {
            Layout.fillWidth: true
            text: root.monthLabels[root.month - 1] + " " + root.year
            color: Theme.c.text
            font.family: Theme.fontFamily
            font.pixelSize: Theme.fontSmall
            font.weight: Font.DemiBold
            horizontalAlignment: Text.AlignHCenter
        }

        IconButton {
            icon: "chevron-right"
            size: 26
            iconSize: 14
            onClicked: root.navigate(1)
        }
    }

    Row {
        id: weekdays
        y: header.height + 2
        width: parent.width
        height: 20

        Repeater {
            model: root.weekdayLabels
            Text {
                width: root.width / 7
                text: modelData
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: 9
                horizontalAlignment: Text.AlignHCenter
                anchors.verticalCenter: parent.verticalCenter
            }
        }
    }

    Grid {
        id: grid
        y: header.height + weekdays.height + 4
        width: parent.width
        columns: 7

        Repeater {
            model: root.cells

            Rectangle {
                required property var modelData
                width: grid.width / 7
                height: 31
                radius: 7
                color: !modelData.inMonth
                       ? "transparent"
                       : (root.selectedDay === modelData.day
                          ? Theme.c.accentSoft
                          : (cellMouse.containsMouse ? Theme.c.hover : "transparent"))
                border.width: modelData.isToday ? 1 : 0
                border.color: Theme.c.accent

                Text {
                    anchors.centerIn: parent
                    text: modelData.inMonth ? modelData.day : ""
                    color: !modelData.inMonth
                           ? "transparent"
                           : (root.selectedDay === modelData.day ? Theme.c.accent : Theme.c.text)
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny
                    font.weight: modelData.isToday ? Font.Bold : Font.Normal
                }

                Rectangle {
                    visible: modelData.count > 0
                    width: 4
                    height: 4
                    radius: 2
                    color: Theme.c.accent
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                MouseArea {
                    id: cellMouse
                    anchors.fill: parent
                    enabled: modelData.inMonth
                    hoverEnabled: true
                    cursorShape: modelData.inMonth ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: root.dayClicked(modelData.day)
                }
            }
        }
    }
}

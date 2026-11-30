import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: lens
    objectName: "calendarLens"

    property var cells: []
    property var months: Strings.text.months
    property var weekdays: Strings.text.weekdays

    function rebuild() {
        var result = []
        var first = new Date(App.calendarYear, App.calendarMonth - 1, 1)
        var offset = (first.getDay() + 6) % 7
        var count = new Date(App.calendarYear, App.calendarMonth, 0).getDate()
        var today = new Date()
        for (var i = 0; i < 42; i++) {
            var day = i - offset + 1
            var inMonth = day >= 1 && day <= count
            result.push({
                day: inMonth ? day : 0,
                inMonth: inMonth,
                isToday: inMonth && today.getFullYear() === App.calendarYear
                         && today.getMonth() + 1 === App.calendarMonth && today.getDate() === day,
                count: inMonth ? (App.dueDays[String(day)] || 0) : 0
            })
        }
        cells = result
    }

    function selectedLabel() {
        if (App.selectedDay === 0)
            return ""
        return App.selectedDay + ". " + months[App.calendarMonth - 1] + " " + App.calendarYear
    }

    Component.onCompleted: {
        rebuild()
        if (App.selectedDay === 0)
            App.selectToday()
    }
    onVisibleChanged: {
        if (visible && App.selectedDay === 0)
            App.selectToday()
        rebuild()
    }

    Connections {
        target: App
        function onCalendarChanged() { lens.rebuild() }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 26
        anchors.rightMargin: 26
        anchors.topMargin: 96
        anchors.bottomMargin: 92
        spacing: 8

        RowLayout {
            Layout.fillWidth: true
            height: 42
            spacing: 6

            Text {
                text: lens.months[App.calendarMonth - 1] + " " + App.calendarYear
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: Theme.fontHero
            }

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.today
                kind: "ghost"
                compact: true
                onClicked: App.selectToday()
            }
            IconButton { icon: "chevron-left"; size: 32; onClicked: App.shiftMonth(-1) }
            IconButton { icon: "chevron-right"; size: 32; onClicked: App.shiftMonth(1) }
        }

        Row {
            Layout.fillWidth: true
            height: 20

            Repeater {
                model: lens.weekdays
                Text {
                    width: parent.width / 7
                    text: modelData
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: 9
                    horizontalAlignment: Text.AlignHCenter
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            radius: Theme.radius
            color: Theme.c.surface
            border.width: 1
            border.color: Theme.c.border

            Grid {
                id: monthGrid
                anchors.fill: parent
                anchors.margins: 6
                columns: 7

                Repeater {
                    model: lens.cells

                    Rectangle {
                        required property var modelData
                        width: monthGrid.width / 7
                        height: monthGrid.height / 6
                        color: "transparent"

                        Rectangle {
                            anchors.fill: parent
                            anchors.margins: 2
                            radius: 4
                            color: !modelData.inMonth
                                   ? "transparent"
                                   : (App.selectedDay === modelData.day
                                      ? Theme.c.accentSoft
                                      : (cellMouse.containsMouse ? Theme.c.hover : Theme.c.card))
                            border.width: modelData.inMonth ? 1 : 0
                            border.color: modelData.isToday
                                          ? Theme.c.accent
                                          : (App.selectedDay === modelData.day ? Theme.c.accent : Theme.c.border)

                            Column {
                                anchors.left: parent.left
                                anchors.top: parent.top
                                anchors.leftMargin: 8
                                anchors.topMargin: 6
                                spacing: 2

                                Text {
                                    text: modelData.inMonth ? modelData.day : ""
                                    color: modelData.inMonth ? Theme.c.text : "transparent"
                                    font.family: Theme.monoFamily
                                    font.pixelSize: 10
                                    font.weight: modelData.isToday ? Font.Bold : Font.Normal
                                }

                                Rectangle {
                                    visible: modelData.count > 0
                                    height: 15
                                    width: badge.implicitWidth + 10
                                    radius: 8
                                    color: Theme.c.accentSofter

                                    Text {
                                        id: badge
                                        anchors.centerIn: parent
                                        text: modelData.count
                                        color: Theme.c.accent
                                        font.family: Theme.monoFamily
                                        font.pixelSize: 8
                                    }
                                }
                            }

                            MouseArea {
                                id: cellMouse
                                anchors.fill: parent
                                enabled: modelData.inMonth
                                hoverEnabled: true
                                cursorShape: modelData.inMonth ? Qt.PointingHandCursor : Qt.ArrowCursor
                                onClicked: App.selectDay(modelData.day)
                                onDoubleClicked: {
                                    App.selectDay(modelData.day)
                                    App.newNoteOnDay(modelData.day)
                                }
                            }
                        }
                    }
                }
            }
        }

        Rectangle {
            visible: App.selectedDay > 0
            Layout.fillWidth: true
            height: 108
            radius: Theme.radius
            color: Theme.c.elevated
            border.width: 1
            border.color: Theme.c.border

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 10
                spacing: 4

                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        text: lens.selectedLabel()
                        color: Theme.c.text
                        font.family: Theme.serifFamily
                        font.pixelSize: 16
                    }
                    Text {
                        text: DayNotes.count + " · " + Strings.text.notes
                        color: Theme.c.faint
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny - 1
                    }
                    Item { Layout.fillWidth: true }
                    TNButton {
                        text: Strings.text.new_note
                        icon: "plus"
                        kind: "ghost"
                        compact: true
                        onClicked: App.newNoteOnDay(App.selectedDay)
                    }
                }

                Item {
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    ListView {
                        id: agenda
                        anchors.fill: parent
                        orientation: ListView.Horizontal
                        model: DayNotes
                        spacing: 7
                        clip: true

                        delegate: Rectangle {
                            required property var model
                            width: 230
                            height: agenda.height
                            radius: 4
                            color: agendaMouse.containsMouse ? Theme.c.cardHover : Theme.c.card
                            border.width: 1
                            border.color: Theme.c.border

                            Column {
                                anchors.fill: parent
                                anchors.margins: 9
                                spacing: 2
                                Text {
                                    width: parent.width
                                    text: model.title
                                    color: Theme.c.text
                                    font.family: Theme.serifFamily
                                    font.pixelSize: 15
                                    elide: Text.ElideRight
                                }
                                Text {
                                    width: parent.width
                                    text: model.preview
                                    color: Theme.c.muted
                                    font.family: Theme.fontFamily
                                    font.pixelSize: 9
                                    maximumLineCount: 2
                                    elide: Text.ElideRight
                                    wrapMode: Text.Wrap
                                }
                            }

                            MouseArea {
                                id: agendaMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: App.openNote(model.noteId)
                            }
                        }
                    }

                    Text {
                        visible: DayNotes.count === 0
                        anchors.centerIn: parent
                        text: Strings.text.calendar_no_notes
                        color: Theme.c.faint
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontTiny
                    }
                }
            }
        }
    }
}

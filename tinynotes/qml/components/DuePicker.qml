import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Popup {
    id: picker
    Shortcut { sequence: "Escape"; enabled: picker.visible; onActivated: picker.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 14
    width: 310

    property int viewYear: new Date().getFullYear()
    property int viewMonth: new Date().getMonth() + 1
    property int selectedDay: 0

    function openFor(timestamp) {
        var date = timestamp > 0 ? new Date(timestamp * 1000) : new Date()
        viewYear = date.getFullYear()
        viewMonth = date.getMonth() + 1
        selectedDay = timestamp > 0 ? date.getDate() : 0
        open()
    }

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        spacing: 10

        MiniMonth {
            Layout.fillWidth: true
            year: picker.viewYear
            month: picker.viewMonth
            selectedDay: picker.selectedDay
            onNavigate: function(delta) {
                var month = picker.viewMonth + delta
                var year = picker.viewYear
                if (month < 1) { month = 12; year -= 1 }
                if (month > 12) { month = 1; year += 1 }
                picker.viewMonth = month
                picker.viewYear = year
                picker.selectedDay = 0
            }
            onDayClicked: function(day) {
                var date = new Date(picker.viewYear, picker.viewMonth - 1, day)
                App.setDue(Math.floor(date.getTime() / 1000))
                picker.close()
            }
        }

        Divider { Layout.fillWidth: true }

        RowLayout {
            spacing: 6

            TNButton {
                text: Strings.text.today
                kind: "ghost"
                compact: true
                onClicked: {
                    App.setDueInDays(0)
                    picker.close()
                }
            }
            TNButton {
                text: Strings.text.tomorrow
                kind: "ghost"
                compact: true
                onClicked: {
                    App.setDueInDays(1)
                    picker.close()
                }
            }

            Item { Layout.fillWidth: true }

            TNButton {
                text: Strings.text.clear_date
                kind: "ghost"
                compact: true
                onClicked: {
                    App.setDue(0)
                    picker.close()
                }
            }
        }
    }
}

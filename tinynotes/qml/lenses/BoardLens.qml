import QtQuick
import QtQuick.Layouts
import "../components"

Item {
    id: lens
    objectName: "boardLens"

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 24
        anchors.rightMargin: 24
        anchors.topMargin: 96
        anchors.bottomMargin: 92
        spacing: 14

        BoardTray {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumWidth: 220
            status: "idea"
            title: Strings.text.status_idea
            accent: Theme.c.faint
            model: IdeaNotes
            onCreateRequested: App.newNote("idea")
        }
        BoardTray {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumWidth: 220
            status: "doing"
            title: Strings.text.status_doing
            accent: Theme.c.warning
            model: DoingNotes
            onCreateRequested: App.newNote("doing")
        }
        BoardTray {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumWidth: 220
            status: "done"
            title: Strings.text.status_done
            accent: Theme.c.success
            model: DoneNotes
            onCreateRequested: App.newNote("done")
        }
    }
}

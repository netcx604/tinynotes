import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "lenses"
import "overlays"
import "bus" as Bus

ApplicationWindow {
    id: root
    objectName: "mainWindow"

    visible: true
    width: 1500
    height: 940
    minimumWidth: 1040
    minimumHeight: 680
    color: Theme.c.bg
    title: App.hasNote ? App.currentMeta.title + " — TinyNotes" : "TinyNotes"
    font.family: Theme.fontFamily
    font.pixelSize: Theme.fontSize

    FontLoader {
        id: serifFont
        source: "../assets/fonts/InstrumentSerif-Regular.ttf"
    }

    property bool focusOpen: false
    property int lensIndex: App.view === "board"
                            ? 1
                            : (App.view === "calendar" ? 2 : (App.view === "graph" ? 3 : 0))

    function openFocus(withTitle) {
        focusOpen = true
        focusSheet.open(withTitle)
    }

    function closeFocus() {
        focusSheet.close()
    }

    function toggleZen() {
        if (App.zen) {
            App.setZen(false)
            return
        }
        if (!focusOpen) {
            if (App.currentNoteId === 0)
                App.newNote("idea")
            else
                openFocus(false)
        }
        App.setZen(true)
    }

    function focusCanvas() { atlasLens.focusCanvas() }

    function openFind() {
        if (!focusOpen) {
            if (App.currentNoteId === 0)
                return
            openFocus(false)
        }
        Qt.callLater(function() { focusSheet.showFind() })
    }

    function saveCapture() { quickCapture.save() }
    function openPalette() { commandPalette.open() }
    function openSettings() { settingsSheet.open() }
    function openCapture() { quickCapture.open() }
    function openAbout() { aboutSheet.open() }
    function openShortcuts() { shortcutsSheet.open() }
    function openMarkdownHelp() { markdownHelp.open() }
    function openDuePicker() {
        if (!focusOpen) {
            if (App.currentNoteId === 0)
                return
            openFocus(false)
        }
        Qt.callLater(function() { focusSheet.showDuePicker() })
    }

    Shortcut {
        sequence: "Escape"
        enabled: root.focusOpen
                 && !focusSheet.findVisible && !focusSheet.dueVisible
                 && !commandPalette.visible && !quickCapture.visible
                 && !settingsSheet.visible && !aboutSheet.visible
                 && !shortcutsSheet.visible && !historySheet.visible
                 && !markdownHelp.visible && !confirmDialog.visible
                 && !promptDialog.visible
        onActivated: focusSheet.close()
    }
    Shortcut { sequence: "Ctrl+N"; onActivated: App.newNote("idea") }
    Shortcut { sequence: "Ctrl+Shift+N"; onActivated: quickCapture.open() }
    Shortcut { sequence: "Ctrl+K"; onActivated: commandPalette.open() }
    Shortcut { sequence: "Ctrl+F"; onActivated: root.focusOpen ? focusSheet.showFind() : commandBar.focusSearch() }
    Shortcut { sequence: "Ctrl+S"; onActivated: App.saveNow() }
    Shortcut { sequence: "F11"; onActivated: root.toggleZen() }
    Shortcut { sequence: "Ctrl+Shift+F"; onActivated: root.openFind() }
    Shortcut { sequence: "Ctrl+1"; onActivated: App.setView("notes") }
    Shortcut { sequence: "Ctrl+2"; onActivated: App.setView("board") }
    Shortcut { sequence: "Ctrl+3"; onActivated: App.setView("calendar") }
    Shortcut { sequence: "Ctrl+4"; onActivated: App.setView("graph") }
    Shortcut { sequence: "Ctrl+,"; onActivated: settingsSheet.open() }
    Shortcut { sequence: "Ctrl+Q"; onActivated: root.close() }
    Shortcut { sequence: "F1"; onActivated: shortcutsSheet.open() }
    Shortcut { sequence: "Ctrl+Shift+M"; onActivated: markdownHelp.open() }
    Shortcut { sequence: "Ctrl+Shift+G"; onActivated: App.createMarkdownGuide() }
    Shortcut { sequence: "Ctrl+Shift+H"; onActivated: App.showHistory() }
    Shortcut { sequence: "Ctrl+Shift+E"; onActivated: App.exportCurrent() }
    Shortcut { sequence: "Ctrl+Shift+D"; onActivated: App.duplicateCurrent() }

    Component.onCompleted: {
        Bus.DialogBus.confirmations = App.prefs.confirmations
    }

    onClosing: function(close) {
        App.saveWindowGeometry(root.width, root.height)
        App.saveNow()
    }

    Canvas {
        id: backdrop
        anchors.fill: parent
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            ctx.fillStyle = Theme.c.bg
            ctx.fillRect(0, 0, width, height)
            ctx.fillStyle = Qt.rgba(Theme.c.border.r, Theme.c.border.g, Theme.c.border.b, Theme.dark ? 0.75 : 0.85)
            for (var x = 26; x < width; x += 36) {
                for (var y = 26; y < height; y += 36) {
                    ctx.beginPath()
                    ctx.arc(x, y, 1.1, 0, Math.PI * 2)
                    ctx.fill()
                }
            }
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        Connections {
            target: Theme
            function onChanged() { backdrop.requestPaint() }
        }
    }

    StackLayout {
        anchors.fill: parent
        visible: !root.focusOpen
        currentIndex: App.mode !== "active" ? 0 : root.lensIndex

        AtlasLens { id: atlasLens }
        BoardLens {}
        CalendarLens {}
        WebLens {}
    }

    CommandBar {
        id: commandBar
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.topMargin: 16
        width: Math.min(1180, parent.width - 40)
        visible: !App.zen && !root.focusOpen
        onPaletteRequested: function(query) {
            commandPalette.open()
            if (query !== "")
                commandPalette.openWithQuery(query)
        }
        onQuitRequested: root.close()
    }

    LensBar {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 20
        visible: App.mode === "active" && !App.zen && !root.focusOpen
    }

    Rectangle {
        visible: App.mode !== "active" && !App.zen && !root.focusOpen
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: 90
        height: 42
        width: modeRow.implicitWidth + 28
        radius: 21
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.border

        RowLayout {
            id: modeRow
            anchors.centerIn: parent
            spacing: 10

            Icon {
                name: App.mode === "trash" ? "trash-2" : "archive"
                size: 15
                color: Theme.c.muted
            }
            Text {
                text: (App.mode === "trash" ? Strings.text.view_trash : Strings.text.view_archive)
                      + "  ·  " + App.visibleCount
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: 16
            }
            TNButton {
                visible: App.mode === "trash" && (App.counts.trash || 0) > 0
                text: Strings.text.empty_trash
                kind: "danger"
                compact: true
                onClicked: Bus.DialogBus.confirm(
                    Strings.text.confirm_empty_title,
                    Strings.text.confirm_empty_text,
                    Strings.text.empty_trash,
                    true,
                    function() { App.emptyTrash() })
            }
            TNButton {
                text: Strings.text.back_to_active
                kind: "ghost"
                compact: true
                onClicked: App.setMode("active")
            }
        }
    }

    Rectangle {
        visible: App.mode === "active" && !App.zen && !root.focusOpen
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.rightMargin: 26
        anchors.bottomMargin: 22
        width: 54
        height: 54
        radius: 27
        color: fabMouse.containsMouse ? Qt.lighter(Theme.c.accent, 1.08) : Theme.c.accent

        Rectangle {
            anchors.fill: parent
            anchors.topMargin: 5
            anchors.leftMargin: 2
            radius: 27
            color: Qt.rgba(0, 0, 0, Theme.dark ? 0.4 : 0.16)
            z: -1
        }

        Icon {
            anchors.centerIn: parent
            name: "plus"
            size: 23
            color: Theme.c.onAccent
        }

        MouseArea {
            id: fabMouse
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: App.newNote("idea")
        }

        ToolTip.visible: fabMouse.containsMouse
        ToolTip.text: Strings.text.new_note
        ToolTip.delay: 400
    }

    TNButton {
        visible: App.zen
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: 18
        text: Strings.text.exit_zen
        icon: "minimize-2"
        kind: "secondary"
        compact: true
        onClicked: App.setZen(false)
    }

    FocusSheet {
        id: focusSheet
        visible: root.focusOpen
        onClosed: {
            root.focusOpen = false
            if (App.view === "notes" && App.mode === "active")
                atlasLens.focusCanvas()
        }
    }

    CommandPalette { id: commandPalette; objectName: "commandPalette" }
    QuickCapture { id: quickCapture; objectName: "quickCapture" }
    Toast { id: toast; objectName: "toast" }
    ConfirmDialog { id: confirmDialog; objectName: "confirmDialog" }
    PromptDialog { id: promptDialog; objectName: "promptDialog" }
    SettingsSheet {
        id: settingsSheet
        objectName: "settingsSheet"
        onAboutRequested: {
            settingsSheet.close()
            aboutSheet.open()
        }
    }
    AboutSheet { id: aboutSheet; objectName: "aboutSheet" }
    ShortcutsSheet { id: shortcutsSheet; objectName: "shortcutsSheet" }
    HistorySheet { id: historySheet; objectName: "historySheet" }
    MarkdownHelpSheet { id: markdownHelp; objectName: "markdownHelp" }

    Connections {
        target: App
        function onFocusTitleRequested() { root.openFocus(true) }
        function onFocusEditorRequested() { root.openFocus(false) }
        function onOpenQuickCapture() { quickCapture.open() }
        function onOpenSettingsDialog() { settingsSheet.open() }
        function onOpenAboutDialog() { aboutSheet.open() }
        function onOpenShortcutsDialog() { shortcutsSheet.open() }
        function onOpenHistoryDialog() { historySheet.open() }
        function onOpenMarkdownHelpDialog() { markdownHelp.open() }
        function onToast(message, actionLabel, action, actionId) {
            toast.show(message, actionLabel, action, actionId)
        }
        function onPrefsChanged() {
            Bus.DialogBus.confirmations = App.prefs.confirmations
        }
        function onCurrentChanged() {
            if (!App.hasNote && root.focusOpen)
                root.focusOpen = false
        }
    }

    Connections {
        target: Bus.DialogBus
        function onConfirmRequested(title, text, okLabel, danger, callback) {
            confirmDialog.ask(title, text, okLabel, danger, callback)
        }
        function onPromptRequested(title, placeholder, initial, callback) {
            promptDialog.ask(title, placeholder, initial, callback)
        }
    }
}

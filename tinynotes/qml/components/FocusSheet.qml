import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
import "../bus" as Bus

Item {
    id: focus
    objectName: "focusSheet"
    anchors.fill: parent
    visible: false
    z: 60

    signal closed()

    property bool loading: false
    property int words: 0
    property int chars: 0
    property var findMatches: []
    property bool marginEnabled: true
    readonly property bool marginVisible: marginEnabled && width > 1080 && !App.zen
    readonly property bool findVisible: findBar.visible
    readonly property bool dueVisible: duePicker.visible

    function open(focusTitle) {
        visible = true
        if (App.hasNote)
            loadNote(App.currentNote)
        if (focusTitle)
            Qt.callLater(focusTitleField)
        else
            Qt.callLater(focusBody)
    }

    function close() {
        App.saveNow()
        visible = false
        App.setZen(false)
        closed()
    }

    function focusTitleField() {
        titleField.forceActiveFocus()
        titleField.selectAll()
    }

    function focusBody() {
        bodyArea.forceActiveFocus()
    }

    function countWords(text) {
        var trimmed = text.trim()
        return trimmed.length === 0 ? 0 : trimmed.split(/\s+/).length
    }

    function loadNote(note) {
        loading = true
        titleField.text = note.title
        bodyArea.text = note.body
        words = countWords(note.body)
        chars = note.body.length
        loading = false
        findBar.visible = false
        findField.text = ""
    }

    function clearEditor() {
        loading = true
        titleField.text = ""
        bodyArea.text = ""
        words = 0
        chars = 0
        loading = false
    }

    function nextStatus() {
        var status = App.currentMeta.status || "idea"
        return status === "idea" ? "doing" : (status === "doing" ? "done" : "idea")
    }

    function showDuePicker() {
        duePicker.openFor(App.currentMeta.dueAt || 0)
    }

    function showFind() {
        findBar.visible = true
        findField.forceActiveFocus()
        findField.selectAll()
        if (findField.text.length > 0)
            findNext(false)
    }

    function hideFind() {
        findBar.visible = false
        findField.text = ""
        findStatus.text = ""
        bodyArea.forceActiveFocus()
    }

    function _selectionRange() {
        var start = bodyArea.selectionStart
        var end = bodyArea.selectionEnd
        return start <= end ? [start, end] : [end, start]
    }

    function _word(german, english) {
        return Strings.language === "de" ? german : english
    }

    function _replaceRange(start, end, replacement, selectFrom, selectTo) {
        if (end > start)
            bodyArea.remove(start, end)
        bodyArea.insert(start, replacement)
        if (selectFrom !== undefined && selectTo !== undefined)
            bodyArea.select(selectFrom, selectTo)
        else
            bodyArea.cursorPosition = Math.min(bodyArea.text.length, start + replacement.length)
        bodyArea.forceActiveFocus()
    }

    function _wrap(prefix, suffix, placeholder) {
        var range = _selectionRange()
        var selected = bodyArea.text.substring(range[0], range[1])
        var text = selected.length > 0 ? selected : placeholder
        _replaceRange(range[0], range[1], prefix + text + suffix)
        if (selected.length === 0)
            bodyArea.select(range[0] + prefix.length, range[0] + prefix.length + text.length)
    }

    function _lineBlock() {
        var range = _selectionRange()
        var text = bodyArea.text
        var start = text.lastIndexOf("\n", Math.max(0, range[0] - 1)) + 1
        var end = text.indexOf("\n", range[1])
        if (end < 0)
            end = text.length
        return [start, end]
    }

    function _cleanListLine(line) {
        var indent = line.match(/^\s*/)[0]
        var body = line.substring(indent.length)
        body = body.replace(/^(?:[-*+]\s+|☐\s*|☑\s*|\d+[.)]\s+|#{1,6}\s+|>\s*)/, "")
        return [indent, body]
    }

    function _prefixBlock(prefix, numbered) {
        var block = _lineBlock()
        var lines = bodyArea.text.substring(block[0], block[1]).split("\n")
        var changed = []
        var counter = 1
        for (var i = 0; i < lines.length; i++) {
            if (lines.length > 1 && lines[i].trim() === "") {
                changed.push("")
                continue
            }
            var parts = _cleanListLine(lines[i])
            changed.push(parts[0] + (numbered ? (counter++) + ". " : prefix) + parts[1])
        }
        var replacement = changed.join("\n")
        _replaceRange(block[0], block[1], replacement)
        if (lines.length === 1)
            bodyArea.cursorPosition = block[0] + replacement.length
        else
            bodyArea.select(block[0], block[0] + replacement.length)
    }

    function _insertLink() {
        var range = _selectionRange()
        var selected = bodyArea.text.substring(range[0], range[1])
        var label = selected.length > 0 ? selected : _word("Linktext", "link text")
        var url = "https://"
        var insertion = "[" + label + "](" + url + ")"
        _replaceRange(range[0], range[1], insertion)
        var urlStart = range[0] + label.length + 3
        bodyArea.select(urlStart, urlStart + url.length)
    }

    function _insertWiki() {
        var range = _selectionRange()
        var selected = bodyArea.text.substring(range[0], range[1])
        var title = selected.length > 0 ? selected : _word("Notiztitel", "note title")
        _replaceRange(range[0], range[1], "[[" + title + "]]")
        if (selected.length === 0)
            bodyArea.select(range[0] + 2, range[0] + 2 + title.length)
    }

    function _insertCodeBlock() {
        var range = _selectionRange()
        var selected = bodyArea.text.substring(range[0], range[1])
        if (selected.length > 0) {
            _replaceRange(range[0], range[1], "```\n" + selected + "\n```")
            return
        }
        _replaceRange(range[0], range[1], "```\n\n```")
        bodyArea.cursorPosition = range[0] + 4
    }

    function _insertTable() {
        var text = bodyArea.text
        var position = bodyArea.cursorPosition
        var lead = position > 0 && text.charAt(position - 1) !== "\n" ? "\n\n" : ""
        var first = _word("Spalte 1", "Column 1")
        var second = _word("Spalte 2", "Column 2")
        var table = lead + "| " + first + " | " + second + " |\n| --- | --- |\n|  |  |\n"
        _replaceRange(position, position, table)
        bodyArea.cursorPosition = position + lead.length + 2
        bodyArea.select(bodyArea.cursorPosition, bodyArea.cursorPosition + first.length)
    }

    function insertMarkdown(kind) {
        if (!App.editable)
            return
        bodyArea.forceActiveFocus()
        if (kind === "bold")
            _wrap("**", "**", _word("fett", "bold"))
        else if (kind === "italic")
            _wrap("*", "*", _word("kursiv", "italic"))
        else if (kind === "strike")
            _wrap("~~", "~~", _word("durchgestrichen", "strikethrough"))
        else if (kind === "code")
            _wrap("`", "`", _word("Code", "code"))
        else if (kind === "link")
            _insertLink()
        else if (kind === "wiki")
            _insertWiki()
        else if (kind === "checklist")
            _prefixBlock("☐ ", false)
        else if (kind === "bullet")
            _prefixBlock("- ", false)
        else if (kind === "numbered")
            _prefixBlock("", true)
        else if (kind === "quote")
            _prefixBlock("> ", false)
        else if (kind === "heading1")
            _prefixBlock("# ", false)
        else if (kind === "heading2")
            _prefixBlock("## ", false)
        else if (kind === "heading3")
            _prefixBlock("### ", false)
        else if (kind === "codeblock")
            _insertCodeBlock()
        else if (kind === "table")
            _insertTable()
        else if (kind === "divider") {
            var position = bodyArea.cursorPosition
            var lead = position > 0 ? "\n" : ""
            _replaceRange(position, position, lead + "---\n")
        }
    }

    function openEditorMenu(point) {
        var position = bodyArea.positionAt(point.x, point.y)
        var start = Math.min(bodyArea.selectionStart, bodyArea.selectionEnd)
        var end = Math.max(bodyArea.selectionStart, bodyArea.selectionEnd)
        if (position >= 0 && (position < start || position > end))
            bodyArea.cursorPosition = position
        bodyArea.forceActiveFocus()
        var target = Overlay.overlay
        var mapped = bodyArea.mapToItem(target ? target : focus, point.x, point.y)
        var areaWidth = target ? target.width : focus.width
        var areaHeight = target ? target.height : focus.height
        editorMenu.x = Math.max(8, Math.min(areaWidth - 250, mapped.x))
        editorMenu.y = Math.max(8, Math.min(areaHeight - 430, mapped.y))
        editorMenu.open()
    }

    function refreshFind() {
        findMatches = []
        var query = findField.text
        if (query.length === 0) {
            findStatus.text = ""
            return
        }
        var haystack = bodyArea.text.toLowerCase()
        var needle = query.toLowerCase()
        var cursor = 0
        while (true) {
            var found = haystack.indexOf(needle, cursor)
            if (found < 0)
                break
            findMatches.push(found)
            cursor = found + Math.max(1, needle.length)
        }
        findStatus.text = findMatches.length + " " + Strings.text.matches
    }

    function findNext(backwards) {
        if (!findBar.visible) {
            showFind()
            return
        }
        if (findField.text.length === 0)
            return
        refreshFind()
        if (findMatches.length === 0)
            return
        var length = findField.text.length
        var position = bodyArea.cursorPosition
        var target = -1
        if (backwards) {
            for (var i = findMatches.length - 1; i >= 0; i--) {
                if (findMatches[i] < position) {
                    target = findMatches[i]
                    break
                }
            }
            if (target < 0)
                target = findMatches[findMatches.length - 1]
        } else {
            for (var j = 0; j < findMatches.length; j++) {
                if (findMatches[j] >= position) {
                    target = findMatches[j]
                    break
                }
            }
            if (target < 0)
                target = findMatches[0]
        }
        bodyArea.select(target, target + length)
        if (bodyScroll.contentItem) {
            var top = bodyScroll.contentItem.contentY
            var bottom = top + bodyScroll.height
            var rect = bodyArea.cursorRectangle
            if (rect.y < top)
                bodyScroll.contentItem.contentY = Math.max(0, rect.y - 24)
            else if (rect.y + rect.height > bottom)
                bodyScroll.contentItem.contentY = rect.y + rect.height - bodyScroll.height + 24
        }
    }

    Component.onCompleted: {
        if (App.hasNote)
            loadNote(App.currentNote)
        App.attachHighlighter(bodyArea.textDocument)
    }

    Connections {
        target: App
        function onCurrentChanged() {
            if (!focus.visible)
                return
            if (!App.hasNote) {
                focus.visible = false
                focus.closed()
                return
            }
            focus.loadNote(App.currentNote)
        }
        function onTitleCorrected(title) {
            if (focus.visible && !titleField.activeFocus && titleField.text !== title) {
                focus.loading = true
                titleField.text = title
                focus.loading = false
            }
        }
    }

    Rectangle {
        anchors.fill: parent
        color: App.zen ? "transparent" : Theme.c.overlay

        MouseArea {
            anchors.fill: parent
            onClicked: focus.close()
        }
    }

    Rectangle {
        anchors.fill: paper
        anchors.topMargin: App.zen ? 0 : 8
        anchors.leftMargin: App.zen ? 0 : 4
        anchors.rightMargin: App.zen ? 0 : -2
        radius: App.zen ? 0 : Theme.radiusLarge
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.45 : 0.18)
        visible: !App.zen
    }

    Rectangle {
        id: paper
        anchors.centerIn: parent
        width: App.zen ? parent.width : Math.min(1180, parent.width - 64)
        height: App.zen ? parent.height : Math.min(790, parent.height - 64)
        radius: App.zen ? 0 : Theme.radiusLarge
        color: Theme.c.card
        border.width: App.zen ? 0 : 1
        border.color: Theme.c.border
        clip: true

        MouseArea { anchors.fill: parent }

        RowLayout {
            anchors.fill: parent
            spacing: 0

            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    anchors.leftMargin: App.zen ? Math.max(72, (paper.width - 920) / 2) : 38
                    anchors.rightMargin: App.zen ? Math.max(72, (paper.width - 920) / 2) : 38
                    anchors.topMargin: App.zen ? 34 : 22
                    anchors.bottomMargin: 16
                    spacing: 0

                    RowLayout {
                        Layout.fillWidth: true
                        height: 36
                        spacing: 6

                        Rectangle {
                            width: 94
                            height: 26
                            radius: 13
                            color: statusMouse.containsMouse ? Theme.c.accentSoft : Theme.c.accentSofter

                            Row {
                                anchors.centerIn: parent
                                spacing: 6
                                Rectangle {
                                    width: 7
                                    height: 7
                                    radius: 4
                                    color: App.currentMeta.status === "done"
                                           ? Theme.c.success
                                           : (App.currentMeta.status === "doing" ? Theme.c.warning : Theme.c.faint)
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                                Text {
                                    text: App.currentMeta.status === "done"
                                          ? Strings.text.status_done
                                          : (App.currentMeta.status === "doing" ? Strings.text.status_doing : Strings.text.status_idea)
                                    color: Theme.c.text
                                    font.family: Theme.fontFamily
                                    font.pixelSize: Theme.fontTiny
                                    font.weight: Font.DemiBold
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                            }

                            MouseArea {
                                id: statusMouse
                                anchors.fill: parent
                                enabled: App.editable
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: App.setStatus(focus.nextStatus())
                            }
                        }

                        Text {
                            text: App.saveState === "saving"
                                  ? Strings.text.saving
                                  : (App.saveState === "error" ? Strings.text.error : Strings.text.saved)
                            color: App.saveState === "error" ? Theme.c.danger : Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                        }

                        Item { Layout.fillWidth: true }

                        IconButton {
                            icon: "search"
                            tip: Strings.text.shortcut_find
                            size: 32
                            onClicked: focus.showFind()
                        }
                        IconButton {
                            icon: "eye"
                            tip: Strings.text.preview
                            active: App.showPreview
                            size: 32
                            onClicked: App.togglePreview()
                        }
                        IconButton {
                            icon: "history"
                            tip: Strings.text.history
                            size: 32
                            onClicked: App.showHistory()
                        }
                        IconButton {
                            icon: "pin"
                            tip: App.currentMeta.pinned ? Strings.text.unpin : Strings.text.pin
                            active: App.currentMeta.pinned === true
                            size: 32
                            onClicked: App.togglePin()
                        }
                        IconButton {
                            visible: focus.width > 1080 && !App.zen
                            icon: "panel-right"
                            tip: Strings.text.inspector
                            active: focus.marginEnabled
                            size: 32
                            onClicked: focus.marginEnabled = !focus.marginEnabled
                        }
                        IconButton {
                            id: moreButton
                            icon: "ellipsis"
                            size: 32
                            onClicked: {
                                moreMenu.x = moreButton.x - 170
                                moreMenu.y = moreButton.y + 36
                                moreMenu.open()
                            }
                        }
                        TNButton {
                            visible: App.zen
                            text: Strings.text.exit_zen
                            icon: "minimize-2"
                            kind: "ghost"
                            compact: true
                            onClicked: App.setZen(false)
                        }
                        IconButton {
                            icon: "x"
                            tip: Strings.text.close
                            size: 32
                            onClicked: focus.close()
                        }
                    }

                    Rectangle {
                        visible: App.mode === "trash" || App.mode === "archive"
                        Layout.fillWidth: true
                        Layout.topMargin: 6
                        height: 38
                        radius: Theme.radiusSmall
                        color: Theme.c.accentSofter
                        border.width: 1
                        border.color: Theme.c.border

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 8
                            spacing: 8

                            Icon {
                                name: App.mode === "trash" ? "trash-2" : "archive"
                                size: 15
                                color: Theme.c.muted
                            }
                            Text {
                                text: App.mode === "trash" ? Strings.text.view_trash : Strings.text.view_archive
                                color: Theme.c.muted
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny
                            }
                            Item { Layout.fillWidth: true }
                            TNButton {
                                visible: App.mode === "trash"
                                text: Strings.text.restore
                                icon: "undo-2"
                                compact: true
                                kind: "secondary"
                                onClicked: App.restoreNote(App.currentNoteId)
                            }
                            TNButton {
                                visible: App.mode === "trash"
                                text: Strings.text.delete_forever
                                compact: true
                                kind: "danger"
                                onClicked: Bus.DialogBus.confirm(
                                    Strings.text.confirm_delete_title,
                                    Strings.text.confirm_delete_text,
                                    Strings.text.delete_forever,
                                    true,
                                    function() { App.deleteForever(App.currentNoteId) })
                            }
                            TNButton {
                                visible: App.mode === "archive"
                                text: Strings.text.unarchive
                                icon: "archive"
                                compact: true
                                kind: "secondary"
                                onClicked: App.unarchiveNote(App.currentNoteId)
                            }
                        }
                    }

                    TextField {
                        id: titleField
                        Layout.fillWidth: true
                        Layout.topMargin: App.zen ? 28 : 14
                        height: App.zen ? 58 : 54
                        clip: true
                        readOnly: !App.editable
                        selectByMouse: true
                        color: Theme.c.text
                        palette.text: Theme.c.text
                        palette.highlight: Theme.c.selection
                        palette.highlightedText: Theme.c.text
                        palette.placeholderText: Theme.c.faint
                        font.family: Theme.serifFamily
                        font.pixelSize: App.zen ? Theme.fontHero + 4 : Theme.fontHero - 4
                        placeholderText: Strings.text.title_placeholder
                        background: null
                        padding: 0
                        onTextChanged: {
                            if (!focus.loading && App.editable)
                                App.saveDraft(text, bodyArea.text)
                        }
                        onAccepted: bodyArea.forceActiveFocus()
                        Keys.onEscapePressed: bodyArea.forceActiveFocus()
                    }

                    Flow {
                        Layout.fillWidth: true
                        Layout.bottomMargin: 4
                        spacing: 6
                        visible: !App.zen && ((App.currentMeta.tags || []).length > 0 || App.currentMeta.dueAt > 0)

                        Rectangle {
                            visible: App.currentMeta.dueAt > 0 && App.mode !== "trash"
                            height: 24
                            width: dueLabel.implicitWidth + 34
                            radius: 12
                            color: dueMouse.containsMouse ? Theme.c.accentSoft : Theme.c.accentSofter

                            Row {
                                anchors.centerIn: parent
                                spacing: 5
                                Icon {
                                    name: "clock"
                                    size: 11
                                    color: Theme.c.warning
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                                Text {
                                    id: dueLabel
                                    text: App.currentMeta.dueLabel || ""
                                    color: Theme.c.warning
                                    font.family: Theme.monoFamily
                                    font.pixelSize: Theme.fontTiny - 1
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                            }
                            MouseArea {
                                id: dueMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: duePicker.openFor(App.currentMeta.dueAt)
                            }
                        }

                        Repeater {
                            model: App.currentMeta.tags || []
                            TagChip {
                                name: modelData
                                removable: App.mode !== "trash"
                                onRemoved: App.removeTag(modelData)
                                onClicked: App.setFilterTag(modelData)
                            }
                        }

                        Rectangle {
                            visible: App.mode !== "trash"
                            height: 24
                            width: 74
                            radius: 12
                            color: addTagMouse.containsMouse ? Theme.c.hover : "transparent"

                            Row {
                                anchors.centerIn: parent
                                spacing: 4
                                Icon {
                                    name: "plus"
                                    size: 11
                                    color: Theme.c.muted
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                                Text {
                                    text: Strings.text.tags
                                    color: Theme.c.muted
                                    font.family: Theme.fontFamily
                                    font.pixelSize: Theme.fontTiny
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                            }
                            MouseArea {
                                id: addTagMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: Bus.DialogBus.prompt(
                                    Strings.text.add_tag,
                                    Strings.text.tag_name,
                                    "",
                                    function(value) { if (value) App.addTag(value) })
                            }
                        }
                    }

                    Divider { Layout.fillWidth: true }

                    Rectangle {
                        id: findBar
                        visible: false
                        Layout.fillWidth: true
                        Layout.topMargin: 4
                        Layout.bottomMargin: 4
                        height: 36
                        radius: Theme.radiusSmall
                        color: Theme.c.surface
                        border.width: 1
                        border.color: findField.activeFocus ? Theme.c.accent : Theme.c.border

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 4
                            spacing: 6

                            Icon { name: "search"; size: 14; color: Theme.c.muted }

                            TextField {
                                id: findField
                                Layout.fillWidth: true
                                objectName: "findField"
                                placeholderText: Strings.text.find_placeholder
                                color: Theme.c.text
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny
                                palette.text: Theme.c.text
                                palette.placeholderText: Theme.c.muted
                                palette.highlight: Theme.c.selection
                                palette.highlightedText: Theme.c.text
                                background: null
                                padding: 0
                                onTextChanged: focus.refreshFind()
                                onAccepted: focus.findNext(false)
                                Keys.onEscapePressed: focus.hideFind()
                            }

                            Text {
                                id: findStatus
                                color: Theme.c.faint
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny - 1
                            }
                            IconButton { icon: "arrow-up"; size: 26; iconSize: 13; onClicked: focus.findNext(true) }
                            IconButton { icon: "arrow-down"; size: 26; iconSize: 13; onClicked: focus.findNext(false) }
                            IconButton { icon: "x"; size: 26; iconSize: 13; onClicked: focus.hideFind() }
                        }
                    }

                    Item {
                        Layout.fillWidth: true
                        Layout.fillHeight: true

                        ScrollView {
                            id: bodyScroll
                            anchors.fill: parent
                            visible: !App.showPreview
                            clip: true
                            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                            TextArea {
                                id: bodyArea
                                objectName: "bodyArea"
                                width: bodyScroll.availableWidth
                                readOnly: !App.editable
                                selectByMouse: true
                                persistentSelection: true
                                wrapMode: TextEdit.Wrap
                                textFormat: TextEdit.PlainText
                                color: Theme.c.text
                                palette.text: Theme.c.text
                                palette.highlight: Theme.c.selection
                                palette.highlightedText: Theme.c.text
                                palette.placeholderText: Theme.c.faint
                                placeholderText: Strings.text.body_placeholder
                                font.family: Theme.fontFamily
                                font.pixelSize: App.zen ? Theme.fontSize + 3 : Theme.fontSize + 1
                                leftPadding: 0
                                rightPadding: 0
                                topPadding: 10
                                bottomPadding: 18
                                background: Rectangle { color: "transparent" }
                                onTextChanged: {
                                    if (focus.loading)
                                        return
                                    focus.words = focus.countWords(text)
                                    focus.chars = text.length
                                    if (App.editable)
                                        App.saveDraft(titleField.text, text)
                                    if (findBar.visible)
                                        focus.refreshFind()
                                }

                                Keys.onPressed: function(event) {
                                    if (!App.editable)
                                        return
                                    if (event.key !== Qt.Key_Return && event.key !== Qt.Key_Enter)
                                        return
                                    if (event.modifiers & (Qt.ControlModifier | Qt.ShiftModifier))
                                        return
                                    var position = bodyArea.cursorPosition
                                    var content = bodyArea.text
                                    var start = content.lastIndexOf("\n", Math.max(0, position - 1)) + 1
                                    var end = content.indexOf("\n", position)
                                    if (end < 0)
                                        end = content.length
                                    if (position !== end)
                                        return
                                    var line = content.substring(start, end)
                                    var match = line.match(/^(\s*)([☐☑])\s(.*)$/)
                                    var marker = "☐"
                                    if (!match) {
                                        match = line.match(/^(\s*)([-*+])\s(.*)$/)
                                        if (match)
                                            marker = match[2]
                                    }
                                    if (!match)
                                        return
                                    var indent = match[1]
                                    var rest = match[3]
                                    if (rest.trim() === "") {
                                        bodyArea.text = content.substring(0, start) + content.substring(end)
                                        bodyArea.cursorPosition = Math.min(bodyArea.text.length, start + (content.length > end ? 1 : 0))
                                    } else {
                                        var insertion = "\n" + indent + marker + " "
                                        bodyArea.insert(position, insertion)
                                        bodyArea.cursorPosition = position + insertion.length
                                    }
                                    event.accepted = true
                                }

                                TapHandler {
                                    acceptedButtons: Qt.LeftButton
                                    onTapped: function(point, button) {
                                        if (!App.editable)
                                            return
                                        var position = bodyArea.positionAt(point.position.x, point.position.y)
                                        var content = bodyArea.text
                                        if (position < 0 || position >= content.length)
                                            return
                                        var start = content.lastIndexOf("\n", Math.max(0, position - 1)) + 1
                                        var end = content.indexOf("\n", position)
                                        if (end < 0)
                                            end = content.length
                                        var line = content.substring(start, end)
                                        var match = line.match(/^(\s*)([☐☑])\s/)
                                        if (!match)
                                            return
                                        var box = start + match[1].length
                                        if (position < box || position > box + 1)
                                            return
                                        var toggled = match[2] === "☐" ? "☑" : "☐"
                                        bodyArea.text = content.substring(0, box) + toggled + content.substring(box + 1)
                                        bodyArea.cursorPosition = Math.min(bodyArea.text.length, box + 2)
                                    }
                                }

                                TapHandler {
                                    acceptedButtons: Qt.RightButton
                                    onTapped: function(point, button) {
                                        focus.openEditorMenu(point.position)
                                    }
                                }
                            }
                        }

                        Loader {
                            id: previewLoader
                            anchors.fill: parent
                            active: App.showPreview
                            visible: active

                            sourceComponent: Component {
                                ScrollView {
                                    clip: true
                                    ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

                                    Text {
                                        width: previewLoader.width
                                        textFormat: Text.RichText
                                        text: App.renderMarkdown(bodyArea.text)
                                        color: Theme.c.text
                                        linkColor: Theme.c.accent
                                        font.family: Theme.fontFamily
                                        font.pixelSize: Theme.fontSize + 1
                                        wrapMode: Text.Wrap
                                        topPadding: 10
                                        bottomPadding: 18
                                        onLinkActivated: function(link) {
                                            if (link.indexOf("note:") === 0)
                                                App.openWikiLink(decodeURIComponent(link.substring(5)))
                                            else
                                                Qt.openUrlExternally(link)
                                        }
                                    }
                                }
                            }
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        Layout.topMargin: 4
                        height: 24
                        spacing: 10

                        Text {
                            text: focus.words + " " + Strings.text.words + "  ·  " + focus.chars + " " + Strings.text.characters
                            color: Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                        }
                        Text {
                            visible: !App.zen && focus.words > 0
                            text: "·  " + Math.max(1, Math.ceil(focus.words / 220)) + " " + Strings.text.reading_time
                            color: Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                        }
                        Item { Layout.fillWidth: true }
                        Text {
                            visible: !App.zen
                            text: Strings.text.markdown_hint
                            color: Theme.c.faint
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                        }
                    }
                }
            }

            MarginNotes {
                Layout.preferredWidth: 300
                Layout.fillHeight: true
                visible: focus.marginVisible
            }
        }
    }

    DuePicker { id: duePicker; objectName: "focusDuePicker" }

    TNMenu {
        id: moreMenu

        MenuItem {
            text: Strings.text.duplicate
            icon.name: "copy"
            onTriggered: App.duplicateCurrent()
        }
        MenuItem {
            text: Strings.text.export
            icon.name: "download"
            onTriggered: App.exportCurrent()
        }
        MenuItem {
            text: Strings.text.history
            icon.name: "history"
            onTriggered: App.showHistory()
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.archive
            icon.name: "archive"
            enabled: App.mode === "active"
            onTriggered: App.archiveCurrent()
        }
        MenuItem {
            text: Strings.text.delete
            icon.name: "trash-2"
            enabled: App.mode === "active" && App.editable
            onTriggered: App.trashCurrent()
        }
    }

    TNMenu {
        id: editorMenu
        objectName: "editorMenu"

        MenuItem {
            text: Strings.text.cut
            enabled: App.editable && bodyArea.selectedText.length > 0
            onTriggered: bodyArea.cut()
        }
        MenuItem {
            text: Strings.text.copy
            icon.name: "copy"
            enabled: bodyArea.selectedText.length > 0
            onTriggered: bodyArea.copy()
        }
        MenuItem {
            text: Strings.text.paste
            enabled: App.editable
            onTriggered: bodyArea.paste()
        }
        MenuItem {
            text: Strings.text.select_all
            onTriggered: bodyArea.selectAll()
        }
        MenuSeparator {}
        TNMenu {
            title: Strings.text.insert_markdown
            objectName: "editorMarkdownMenu"

            MenuItem {
                text: Strings.text.md_link
                icon.name: "link-2"
                onTriggered: focus.insertMarkdown("link")
            }
            MenuItem {
                text: Strings.text.md_wiki
                icon.name: "file-text"
                onTriggered: focus.insertMarkdown("wiki")
            }
            MenuItem {
                text: Strings.text.md_checklist
                icon.name: "check"
                onTriggered: focus.insertMarkdown("checklist")
            }
            MenuItem {
                text: Strings.text.md_bullet
                icon.name: "list-filter"
                onTriggered: focus.insertMarkdown("bullet")
            }
            MenuItem {
                text: Strings.text.md_numbered
                icon.name: "list-filter"
                onTriggered: focus.insertMarkdown("numbered")
            }
            MenuItem {
                text: Strings.text.md_quote
                icon.name: "corner-down-left"
                onTriggered: focus.insertMarkdown("quote")
            }
            MenuSeparator {}
            MenuItem {
                text: Strings.text.md_heading1
                icon.name: "type"
                onTriggered: focus.insertMarkdown("heading1")
            }
            MenuItem {
                text: Strings.text.md_heading2
                icon.name: "type"
                onTriggered: focus.insertMarkdown("heading2")
            }
            MenuItem {
                text: Strings.text.md_heading3
                icon.name: "type"
                onTriggered: focus.insertMarkdown("heading3")
            }
            MenuSeparator {}
            MenuItem {
                text: Strings.text.md_inline_code
                icon.name: "scan-text"
                onTriggered: focus.insertMarkdown("code")
            }
            MenuItem {
                text: Strings.text.md_code_block
                icon.name: "scan-text"
                onTriggered: focus.insertMarkdown("codeblock")
            }
            MenuItem {
                text: Strings.text.md_table
                icon.name: "columns-3"
                onTriggered: focus.insertMarkdown("table")
            }
            MenuItem {
                text: Strings.text.md_divider
                icon.name: "hash"
                onTriggered: focus.insertMarkdown("divider")
            }
        }
        MenuSeparator {}
        MenuItem {
            text: Strings.text.open_as_note
            icon.name: "notebook-pen"
            enabled: App.editable
            onTriggered: App.createMarkdownGuide()
        }
    }

    Shortcut { sequence: "Ctrl+B"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("bold") }
    Shortcut { sequence: "Ctrl+I"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("italic") }
    Shortcut { sequence: "Ctrl+Shift+X"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("strike") }
    Shortcut { sequence: "Ctrl+Shift+C"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("code") }
    Shortcut { sequence: "Ctrl+Shift+K"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("codeblock") }
    Shortcut { sequence: "Ctrl+Shift+L"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("wiki") }
    Shortcut { sequence: "Ctrl+Shift+U"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("link") }
    Shortcut { sequence: "Ctrl+Shift+7"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("numbered") }
    Shortcut { sequence: "Ctrl+Shift+8"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("bullet") }
    Shortcut { sequence: "Ctrl+Shift+9"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("checklist") }
    Shortcut { sequence: "Ctrl+Alt+1"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("heading1") }
    Shortcut { sequence: "Ctrl+Alt+2"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("heading2") }
    Shortcut { sequence: "Ctrl+Alt+3"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("heading3") }
    Shortcut { sequence: "Ctrl+Shift+T"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("table") }
    Shortcut { sequence: "Ctrl+Shift+Q"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("quote") }
    Shortcut { sequence: "Ctrl+Shift+R"; enabled: focus.visible && bodyArea.activeFocus && App.editable; onActivated: focus.insertMarkdown("divider") }
}

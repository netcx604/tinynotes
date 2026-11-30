import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: lens
    objectName: "atlasLens"
    clip: true

    property real zoom: 1.0
    property real panX: 0
    property real panY: 0

    Component.onCompleted: panArea.forceActiveFocus()

    function focusCanvas() {
        panArea.forceActiveFocus()
    }

    function resetView() {
        zoom = 1.0
        panX = 0
        panY = 0
    }

    function zoomBy(factor) {
        var old = zoom
        var next = Math.max(0.45, Math.min(2.2, zoom * factor))
        var centerX = width / 2
        var centerY = height / 2
        panX = centerX - (centerX - panX) * (next / old)
        panY = centerY - (centerY - panY) * (next / old)
        zoom = next
    }

    // paper dot grid
    Canvas {
        id: dots
        anchors.fill: parent
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            var bg = Theme.c.bg
            ctx.fillStyle = bg
            ctx.fillRect(0, 0, width, height)
            ctx.fillStyle = Qt.rgba(Theme.c.border.r, Theme.c.border.g, Theme.c.border.b, Theme.dark ? 0.55 : 0.75)
            for (var x = 24; x < width; x += 34) {
                for (var y = 24; y < height; y += 34) {
                    ctx.beginPath()
                    ctx.arc(x, y, 1.05, 0, Math.PI * 2)
                    ctx.fill()
                }
            }
        }
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        Connections {
            target: Theme
            function onChanged() { dots.requestPaint() }
        }
    }

    MouseArea {
        id: panArea
        anchors.fill: parent
        acceptedButtons: Qt.LeftButton
        focus: true
        activeFocusOnTab: true
        drag.target: world
        drag.axis: Drag.XAndYAxis
        cursorShape: drag.active ? Qt.ClosedHandCursor : Qt.OpenHandCursor

        function navigate(dx, dy) {
            var positions = App.canvasPositions
            var current = positions[String(App.currentNoteId)]
            var ids = Object.keys(positions)
            if (ids.length === 0)
                return
            if (!current) {
                App.selectNote(Number(ids[0]))
                return
            }
            var best = null
            var bestScore = 1e9
            for (var i = 0; i < ids.length; i++) {
                if (Number(ids[i]) === App.currentNoteId)
                    continue
                var point = positions[ids[i]]
                var vx = point.x - current.x
                var vy = point.y - current.y
                if (dx > 0 && vx <= 0.002)
                    continue
                if (dx < 0 && vx >= -0.002)
                    continue
                if (dy > 0 && vy <= 0.002)
                    continue
                if (dy < 0 && vy >= -0.002)
                    continue
                var score = dx !== 0 ? Math.abs(vx) + Math.abs(vy) * 0.45
                                     : Math.abs(vy) + Math.abs(vx) * 0.45
                if (score < bestScore) {
                    bestScore = score
                    best = Number(ids[i])
                }
            }
            if (best !== null)
                App.selectNote(best)
        }

        onPressed: forceActiveFocus()
        onDoubleClicked: App.newNoteAt(
            (mouse.x - lens.panX) / (lens.zoom * width),
            (mouse.y - lens.panY) / (lens.zoom * height)
        )
        Keys.onPressed: function(event) {
            if (event.key === Qt.Key_Left) {
                navigate(-1, 0)
                event.accepted = true
            } else if (event.key === Qt.Key_Right) {
                navigate(1, 0)
                event.accepted = true
            } else if (event.key === Qt.Key_Up) {
                navigate(0, -1)
                event.accepted = true
            } else if (event.key === Qt.Key_Down) {
                navigate(0, 1)
                event.accepted = true
            } else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                if (App.currentNoteId !== 0)
                    App.openNote(App.currentNoteId)
                event.accepted = true
            }
        }
    }

    Item {
        id: world
        width: lens.width
        height: lens.height
        x: lens.panX
        y: lens.panY
        scale: lens.zoom
        transformOrigin: Item.TopLeft

        Canvas {
            id: threads
            anchors.fill: parent
            z: 1

            function refresh() { requestPaint() }

            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                var positions = App.canvasPositions
                var edges = Graph.edges
                if (!edges)
                    return
                ctx.strokeStyle = Theme.c.graphEdge
                ctx.lineWidth = 1.1
                for (var i = 0; i < edges.length; i++) {
                    var a = positions[String(edges[i].source)]
                    var b = positions[String(edges[i].target)]
                    if (!a || !b)
                        continue
                    var ax = a.x * width
                    var ay = a.y * height
                    var bx = b.x * width
                    var by = b.y * height
                    var cx = (ax + bx) / 2 + (by - ay) * 0.08
                    var cy = (ay + by) / 2 - (bx - ax) * 0.08
                    ctx.beginPath()
                    ctx.moveTo(ax, ay)
                    ctx.quadraticCurveTo(cx, cy, bx, by)
                    ctx.stroke()
                }
            }

            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
            Connections {
                target: App
                function onCanvasChanged() { threads.refresh() }
                function onCountsChanged() { threads.refresh() }
                function onViewChanged() { threads.refresh() }
            }
            Connections {
                target: Graph
                function onChanged() { threads.refresh() }
            }
            Connections {
                target: Theme
                function onChanged() { threads.refresh() }
            }
        }

        Repeater {
            model: Notes

            AtlasCard {
                required property var model
                noteId: model.noteId
                title: model.title
                previewText: model.preview
                pinned: model.pinned
                status: model.status
                tagNames: model.tagNames
                hasDue: model.hasDue
                dueLabel: model.dueLabel
                updatedLabel: model.updatedLabel
                selected: App.currentNoteId === model.noteId
                baseRotation: ((model.noteId * 13) % 7 - 3) * 0.55
                x: model.canvasX * lens.width - width / 2
                y: model.canvasY * lens.height - height / 2
                z: selected ? 12 : 2
                onSelectRequested: {
                    panArea.forceActiveFocus()
                    App.selectNote(model.noteId)
                }
                onOpenRequested: App.openNote(model.noteId)
                onMoved: function(nx, ny) { App.setCanvasPosition(model.noteId, nx, ny) }
            }
        }
    }

    WheelHandler {
        onWheel: function(event) {
            var old = lens.zoom
            var next = Math.max(0.45, Math.min(2.2, lens.zoom * (event.angleDelta.y > 0 ? 1.12 : 0.89)))
            var px = event.x
            var py = event.y
            lens.panX = px - (px - lens.panX) * (next / old)
            lens.panY = py - (py - lens.panY) * (next / old)
            lens.zoom = next
            event.accepted = true
        }
    }

    Row {
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.leftMargin: 24
        anchors.bottomMargin: 92
        spacing: 10

        AtlasMiniMap {
            positions: App.canvasPositions
            panX: lens.panX
            panY: lens.panY
            zoom: lens.zoom
            worldWidth: lens.width
            worldHeight: lens.height
            onJumpTo: function(nx, ny) {
                lens.panX = lens.width / 2 - nx * lens.width * lens.zoom
                lens.panY = lens.height / 2 - ny * lens.height * lens.zoom
            }
        }

        Column {
            spacing: 4
            anchors.verticalCenter: parent.verticalCenter

            Text {
                text: Math.round(lens.zoom * 100) + " %"
                color: Theme.c.faint
                font.family: Theme.monoFamily
                font.pixelSize: 9
                horizontalAlignment: Text.AlignHCenter
                width: 30
            }

            IconButton {
                icon: "zoom-in"
                size: 30
                iconSize: 14
                onClicked: lens.zoomBy(1.12)
            }
            IconButton {
                icon: "zoom-out"
                size: 30
                iconSize: 14
                onClicked: lens.zoomBy(0.89)
            }
            IconButton {
                icon: "refresh-cw"
                size: 30
                iconSize: 13
                onClicked: lens.resetView()
            }
            IconButton {
                icon: "layout-grid"
                size: 30
                iconSize: 13
                tip: Strings.text.arrange
                onClicked: App.arrangeNotes()
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 90
        text: Strings.text.canvas_hint
        color: Theme.c.faint
        font.family: Theme.fontFamily
        font.pixelSize: Theme.fontTiny - 1
    }

    EmptyState {
        visible: App.visibleCount === 0
        anchors.centerIn: parent
        icon: "map"
        title: App.search !== "" ? Strings.text.empty_search
                                 : (App.mode === "archive" ? Strings.text.empty_archive_title
                                    : (App.mode === "trash" ? Strings.text.empty_trash_title
                                       : Strings.text.canvas_empty_title))
        body: App.search !== "" ? Strings.text.empty_search_body
                                 : (App.mode === "archive" ? Strings.text.empty_archive_body
                                    : (App.mode === "trash" ? Strings.text.empty_trash_body
                                       : Strings.text.canvas_empty_body))
        actionText: App.mode === "active" && App.search === "" ? Strings.text.new_note : ""
        onAction: App.newNote("idea")
    }
}

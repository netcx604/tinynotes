import QtQuick
import QtQuick.Layouts

Item {
    id: mini
    objectName: "minimap"
    width: 172
    height: 112

    property var positions: ({})
    property real panX: 0
    property real panY: 0
    property real zoom: 1
    property real worldWidth: 1
    property real worldHeight: 1

    signal jumpTo(real nx, real ny)

    Rectangle {
        anchors.fill: map
        anchors.topMargin: 4
        anchors.leftMargin: 2
        radius: 7
        color: Qt.rgba(0, 0, 0, Theme.dark ? 0.42 : 0.14)
    }

    Rectangle {
        id: map
        anchors.fill: parent
        radius: 7
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.border
        clip: true

        Canvas {
            id: canvas
            anchors.fill: parent

            function repaint() { requestPaint() }

            onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                ctx.fillStyle = Theme.c.card
                ctx.fillRect(0, 0, width, height)
                var source = App.canvasPositions
                var ids = Object.keys(source)
                for (var i = 0; i < ids.length; i++) {
                    var point = source[ids[i]]
                    ctx.beginPath()
                    ctx.arc(point.x * width, point.y * height, 2.5, 0, Math.PI * 2)
                    ctx.fillStyle = Theme.c.accent
                    ctx.fill()
                }
            }

            Component.onCompleted: requestPaint()
            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()

            Connections {
                target: mini
                function onPositionsChanged() { canvas.repaint() }
            }
            Connections {
                target: Theme
                function onChanged() { canvas.repaint() }
            }
            Connections {
                target: App
                function onCanvasChanged() { canvas.repaint() }
                function onCountsChanged() { canvas.repaint() }
            }
        }

        Rectangle {
            id: viewport
            color: Qt.rgba(Theme.c.accent.r, Theme.c.accent.g, Theme.c.accent.b, 0.10)
            border.width: 1
            border.color: Theme.c.accent
            radius: 2

            x: Math.max(0, Math.min(map.width - map.width / mini.zoom, (-mini.panX / mini.zoom) / mini.worldWidth * map.width))
            y: Math.max(0, Math.min(map.height - map.height / mini.zoom, (-mini.panY / mini.zoom) / mini.worldHeight * map.height))
            width: Math.max(14, Math.min(map.width, map.width / mini.zoom))
            height: Math.max(12, Math.min(map.height, map.height / mini.zoom))
        }

        MouseArea {
            anchors.fill: parent
            cursorShape: Qt.PointingHandCursor
            onClicked: function(mouse) {
                mini.jumpTo(
                    Math.max(0.02, Math.min(0.98, mouse.x / width)),
                    Math.max(0.02, Math.min(0.98, mouse.y / height))
                )
            }
        }
    }
}

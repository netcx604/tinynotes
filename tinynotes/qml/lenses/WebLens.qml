import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: lens
    objectName: "webLens"

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 26
        anchors.rightMargin: 26
        anchors.topMargin: 96
        anchors.bottomMargin: 92
        spacing: 4

        RowLayout {
            Layout.fillWidth: true
            height: 38

            Text {
                text: Strings.text.lens_web
                color: Theme.c.text
                font.family: Theme.serifFamily
                font.pixelSize: Theme.fontHero - 4
            }
            Text {
                text: App.visibleCount + " " + Strings.text.notes + "  ·  " + Graph.edges.length + " Links"
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny
            }
            Item { Layout.fillWidth: true }
            Text {
                text: Strings.text.graph_hint
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny - 1
            }
        }

        Item {
            id: field
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true

            Canvas {
                id: threads
                anchors.fill: parent

                onPaint: {
                    var ctx = getContext("2d")
                    ctx.reset()
                    var positions = {}
                    var nodes = Graph.nodes
                    for (var i = 0; i < nodes.length; i++)
                        positions[nodes[i].id] = {x: nodes[i].x * width, y: nodes[i].y * height}
                    var edges = Graph.edges
                    ctx.strokeStyle = Theme.c.graphEdge
                    ctx.lineWidth = 1.2
                    var visible = App.canvasPositions
                    for (var e = 0; e < edges.length; e++) {
                        var a = positions[edges[e].source]
                        var b = positions[edges[e].target]
                        if (!a || !b)
                            continue
                        if (!visible[String(edges[e].source)] || !visible[String(edges[e].target)])
                            continue
                        var cx = (a.x + b.x) / 2 + (b.y - a.y) * 0.10
                        var cy = (a.y + b.y) / 2 - (b.x - a.x) * 0.10
                        ctx.beginPath()
                        ctx.moveTo(a.x, a.y)
                        ctx.quadraticCurveTo(cx, cy, b.x, b.y)
                        ctx.stroke()
                    }
                }

                onWidthChanged: requestPaint()
                onHeightChanged: requestPaint()
                Connections {
                    target: Graph
                    function onChanged() { threads.requestPaint() }
                }
                Connections {
                    target: Theme
                    function onChanged() { threads.requestPaint() }
                }
            }

            Repeater {
                model: Graph.nodes

                Rectangle {
                    id: nodeCard
                    required property var modelData
                    HoverHandler { id: nodeHover }
                    width: 166
                    height: 56
                    x: modelData.x * field.width - width / 2
                    y: modelData.y * field.height - height / 2
                    radius: 4
                    color: App.currentNoteId === modelData.id
                           ? Theme.c.accentSoft
                           : (nodeHover.hovered ? Theme.c.cardHover : Theme.c.card)
                    border.width: App.currentNoteId === modelData.id || nodeHover.hovered ? 2 : 1
                    border.color: App.currentNoteId === modelData.id || nodeHover.hovered
                                  ? Theme.c.accent
                                  : Theme.c.border
                    visible: App.canvasPositions[String(modelData.id)] !== undefined

                    Column {
                        anchors.fill: parent
                        anchors.margins: 9
                        spacing: 2

                        Text {
                            width: parent.width
                            text: modelData.title
                            color: Theme.c.text
                            font.family: Theme.serifFamily
                            font.pixelSize: 15
                            elide: Text.ElideRight
                        }
                        Text {
                            text: modelData.degree + " " + (modelData.degree === 1 ? "Link" : "Links")
                            color: Theme.c.faint
                            font.family: Theme.monoFamily
                            font.pixelSize: 8
                        }
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        hoverEnabled: true
                        onClicked: App.openNote(modelData.id)
                    }

                    ToolTip.visible: nodeHover.hovered
                    ToolTip.text: Strings.text.open
                    ToolTip.delay: 500
                }
            }

            EmptyState {
                visible: App.visibleCount === 0
                anchors.centerIn: parent
                icon: "network"
                title: Strings.text.empty_graph_title
                body: Strings.text.empty_graph_body
            }
        }
    }
}

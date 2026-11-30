import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Item {
    id: capture
    anchors.fill: parent
    visible: false
    z: 92

    function open() {
        visible = true
        titleField.text = ""
        bodyField.text = ""
        tagsField.text = ""
        titleField.forceActiveFocus()
    }

    function close() {
        visible = false
    }

    function save() {
        if (titleField.text.trim() === "" && bodyField.text.trim() === "")
            return
        App.quickCapture(titleField.text, bodyField.text, tagsField.text)
        close()
    }

    Rectangle {
        anchors.fill: parent
        color: Theme.c.overlay

        MouseArea {
            anchors.fill: parent
            onClicked: capture.close()
        }
    }

    Rectangle {
        width: Math.min(620, parent.width - 80)
        height: 420
        anchors.centerIn: parent
        radius: Theme.radiusLarge
        color: Theme.c.elevated
        border.width: 1
        border.color: Theme.c.borderStrong

        MouseArea { anchors.fill: parent }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 20
            spacing: 10

            RowLayout {
                Layout.fillWidth: true

                Row {
                    spacing: 8
                    Icon {
                        name: "sparkles"
                        size: 17
                        color: Theme.c.accent
                        anchors.verticalCenter: parent.verticalCenter
                    }
                    Text {
                        text: Strings.text.quick_capture_title
                        color: Theme.c.text
                        font.family: Theme.fontFamily
                        font.pixelSize: Theme.fontSmall
                        font.weight: Font.DemiBold
                        anchors.verticalCenter: parent.verticalCenter
                    }
                }

                Item { Layout.fillWidth: true }

                IconButton {
                    icon: "x"
                    size: 28
                    iconSize: 14
                    onClicked: capture.close()
                }
            }

            TextField {
                id: titleField
                objectName: "captureTitle"
                Layout.fillWidth: true
                height: 42
                color: Theme.c.text
                        font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTitle - 2
                font.weight: Font.Bold
                placeholderText: Strings.text.capture_title_placeholder
                palette.text: Theme.c.text
                palette.placeholderText: Theme.c.text
                palette.highlight: Theme.c.selection
                palette.highlightedText: Theme.c.text
                background: null
                padding: 0
                clip: true
                Keys.onEscapePressed: capture.close()
                Keys.onReturnPressed: bodyField.forceActiveFocus()
                Keys.onPressed: function(event) {
                    if (event.key === Qt.Key_Return && (event.modifiers & Qt.ControlModifier)) {
                        capture.save()
                        event.accepted = true
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: Theme.radiusSmall
                color: Theme.c.bg
                border.width: 1
                border.color: bodyField.activeFocus ? Theme.c.accent : Theme.c.border

                TextArea {
                    id: bodyField
                    anchors.fill: parent
                    anchors.margins: 4
                    color: Theme.c.text
                                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontSize
                    wrapMode: TextEdit.Wrap
                    placeholderText: Strings.text.capture_body_placeholder
                    palette.text: Theme.c.text
                    palette.placeholderText: Theme.c.text
                    palette.highlight: Theme.c.selection
                    palette.highlightedText: Theme.c.text
                    background: Rectangle { color: "transparent" }
                    Keys.onEscapePressed: capture.close()
                    Keys.onPressed: function(event) {
                        if (event.key === Qt.Key_Return && (event.modifiers & Qt.ControlModifier)) {
                            capture.save()
                            event.accepted = true
                        }
                    }
                }
            }

            InlineInput {
                id: tagsField
                Layout.fillWidth: true
                placeholder: Strings.text.tags + "  ·  #arbeit, #idee"
                onAccepted: capture.save()
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Text {
                    text: Strings.text.quick_capture_hint
                    color: Theme.c.faint
                    font.family: Theme.fontFamily
                    font.pixelSize: Theme.fontTiny - 1
                }

                Item { Layout.fillWidth: true }

                TNButton {
                    text: Strings.text.cancel
                    kind: "ghost"
                    compact: true
                    onClicked: capture.close()
                }

                TNButton {
                    text: Strings.text.save
                    icon: "check"
                    kind: "primary"
                    compact: true
                    onClicked: capture.save()
                }
            }
        }
    }
}

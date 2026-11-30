import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Popup {
    id: sheet
    Shortcut { sequence: "Escape"; enabled: sheet.visible; onActivated: sheet.close() }
    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    padding: 22
    width: 650
    height: Math.min(720, (parent ? parent.height : 720) - 60)
    closePolicy: Popup.CloseOnEscape

    property var rows: [
        {header: Strings.text.shortcuts_global},
        {keys: "Ctrl + N", label: Strings.text.shortcut_new},
        {keys: "Ctrl + Shift + N", label: Strings.text.shortcut_capture},
        {keys: "Ctrl + K", label: Strings.text.shortcut_palette},
        {keys: "Ctrl + S", label: Strings.text.shortcut_save},
        {keys: "F11", label: Strings.text.shortcut_zen},
        {keys: "Ctrl + 1 … 4", label: Strings.text.shortcut_views},
        {keys: "F1", label: Strings.text.keyboard_shortcuts},
        {keys: "Ctrl + Shift + M", label: Strings.text.shortcut_md_help},
        {keys: "Ctrl + Shift + G", label: Strings.text.shortcut_md_guide},
        {keys: "Ctrl + Shift + H", label: Strings.text.shortcut_history},
        {keys: "Ctrl + Shift + E", label: Strings.text.shortcut_export},
        {keys: "Ctrl + Shift + D", label: Strings.text.shortcut_duplicate},
        {keys: "Ctrl + ,", label: Strings.text.settings},
        {keys: "Ctrl + Q", label: Strings.text.quit},
        {header: Strings.text.shortcuts_editor},
        {keys: "Ctrl + F", label: Strings.text.shortcut_search},
        {keys: "Ctrl + Shift + F", label: Strings.text.shortcut_find},
        {keys: "Ctrl + Z / Ctrl + Y", label: Strings.text.shortcut_undo},
        {keys: "Enter", label: Strings.text.shortcut_continue},
        {keys: "☐ / ☑", label: Strings.text.shortcut_toggle_check},
        {keys: Strings.language === "de" ? "Rechtsklick" : "Right-click",
         label: Strings.text.insert_markdown},
        {header: Strings.text.shortcuts_markdown},
        {keys: "Ctrl + B", label: Strings.text.shortcut_bold},
        {keys: "Ctrl + I", label: Strings.text.shortcut_italic},
        {keys: "Ctrl + Shift + X", label: Strings.text.shortcut_strike},
        {keys: "Ctrl + Shift + C", label: Strings.text.shortcut_inline_code},
        {keys: "Ctrl + Shift + K", label: Strings.text.shortcut_code_block},
        {keys: "Ctrl + Shift + L", label: Strings.text.shortcut_wiki},
        {keys: "Ctrl + Shift + U", label: Strings.text.shortcut_link},
        {keys: "Ctrl + Shift + 7", label: Strings.text.shortcut_numbered},
        {keys: "Ctrl + Shift + 8", label: Strings.text.shortcut_bullet},
        {keys: "Ctrl + Shift + 9", label: Strings.text.shortcut_checklist},
        {keys: "Ctrl + Alt + 1 / 2 / 3", label: Strings.text.shortcut_heading},
        {keys: "Ctrl + Shift + T", label: Strings.text.shortcut_table},
        {keys: "Ctrl + Shift + Q", label: Strings.text.shortcut_quote},
        {keys: "Ctrl + Shift + R", label: Strings.text.shortcut_divider},
        {keys: "Esc", label: Strings.text.shortcut_close}
    ]

    background: Rectangle {
        color: Theme.c.elevated
        radius: Theme.radiusLarge
        border.width: 1
        border.color: Theme.c.borderStrong
    }

    contentItem: ColumnLayout {
        width: sheet.availableWidth
        height: sheet.availableHeight
        spacing: 10

        Text {
            Layout.fillWidth: true
            text: Strings.text.shortcuts_title
            color: Theme.c.text
            font.family: Theme.serifFamily
            font.pixelSize: Theme.fontTitle - 1
        }

        Divider { Layout.fillWidth: true }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            ScrollBar.horizontal.policy: ScrollBar.AlwaysOff

            ColumnLayout {
                width: sheet.width - 44
                spacing: 2

                Repeater {
                    model: sheet.rows

                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 2

                        Text {
                            visible: modelData.header !== undefined
                            Layout.fillWidth: true
                            Layout.topMargin: index > 0 ? 10 : 0
                            text: modelData.header || ""
                            color: Theme.c.accent
                            font.family: Theme.fontFamily
                            font.pixelSize: Theme.fontTiny
                            font.weight: Font.DemiBold
                            font.letterSpacing: 0.5
                        }

                        RowLayout {
                            visible: modelData.header === undefined
                            Layout.fillWidth: true
                            height: 28

                            Text {
                                text: modelData.keys || ""
                                color: Theme.c.accent
                                font.family: Theme.monoFamily
                                font.pixelSize: Theme.fontTiny
                                Layout.preferredWidth: 205
                            }

                            Text {
                                Layout.fillWidth: true
                                text: modelData.label || ""
                                color: Theme.c.text
                                font.family: Theme.fontFamily
                                font.pixelSize: Theme.fontTiny
                                wrapMode: Text.WordWrap
                            }
                        }
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.topMargin: 4

            Text {
                text: Strings.text.md_intro
                color: Theme.c.faint
                font.family: Theme.fontFamily
                font.pixelSize: Theme.fontTiny - 1
                Layout.fillWidth: true
                elide: Text.ElideRight
            }

            TNButton {
                text: Strings.text.close
                kind: "secondary"
                compact: true
                onClicked: sheet.close()
            }
        }
    }
}

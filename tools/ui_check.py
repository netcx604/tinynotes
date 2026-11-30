"""Headless UI smoke test for the spatial TinyNotes interface."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

from PySide6.QtCore import QMetaObject, QObject, QPoint, QPointF, Qt, QUrl, qInstallMessageHandler
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtTest import QTest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinynotes import __version__
from tinynotes.controller import AppController
from tinynotes.database import Database
from tinynotes.graph import GraphService
from tinynotes.icon_provider import IconProvider
from tinynotes.settings import Settings
from tinynotes.strings import Strings
from tinynotes.theme import Theme

WARNINGS: list[str] = []


def handler(mode, context, message):
    text = str(message)
    if any(marker in text for marker in (
        "TypeError", "ReferenceError", "is not defined", "Unable to assign",
        "Cannot read", "Cannot assign", "non-existent", "Failed to load",
    )):
        WARNINGS.append(text)


def main() -> int:
    qInstallMessageHandler(handler)
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv[:1])

    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        db = Database(data / "tinynotes.db")
        note = db.create_note("Erste Notiz", "Inhalt mit [[Zweite]]", tags=["test"])
        second = db.create_note("Zweite", "Antwort", due_at=1_800_000_000)
        settings = Settings(theme="dark", language="de", last_note_id=note.id)
        strings = Strings("de")
        theme = Theme(settings, True)
        graph = GraphService()
        controller = AppController(db, settings, data / "settings.json", strings, theme, graph)

        engine = QQmlApplicationEngine()
        qml = Path(__file__).resolve().parent.parent / "tinynotes" / "qml"
        engine.addImageProvider("icons", IconProvider(qml / "icons"))
        context = engine.rootContext()
        for name, obj in {
            "App": controller, "Strings": strings, "Theme": theme, "Graph": graph,
            "Notes": controller.notes_proxy, "IdeaNotes": controller.idea_proxy,
            "DoingNotes": controller.doing_proxy, "DoneNotes": controller.done_proxy,
            "CalendarNotes": controller.calendar_proxy, "Tags": controller.tags,
            "Links": controller.links, "Backlinks": controller.backlinks,
            "History": controller.history, "PaletteModel": controller.palette,
            "DayNotes": controller.day_notes, "AppDataPath": str(data),
            "AppVersion": __version__,
        }.items():
            context.setContextProperty(name, obj)

        engine.load(QUrl.fromLocalFile(str(qml / "Main.qml")))
        if not engine.rootObjects():
            print("FAIL: QML did not load")
            return 1
        window = engine.rootObjects()[0]
        window.requestActivate()
        QTest.qWait(700)

        def child(name: str) -> QObject:
            found = window.findChild(QObject, name)
            assert found is not None, f"missing object {name}"
            return found

        failures: list[str] = []

        def check(condition: bool, label: str) -> None:
            print(("PASS: " if condition else "FAIL: ") + label)
            if not condition:
                failures.append(label)

        palette = child("commandPalette")
        capture = child("quickCapture")
        settings_sheet = child("settingsSheet")
        focus = child("focusSheet")
        lens_bar = child("lensBar")
        due = child("focusDuePicker")

        check(not focus.property("visible"), "app starts on the canvas")
        check(lens_bar.property("visible"), "lens bar is visible on the canvas")

        QMetaObject.invokeMethod(window, "focusCanvas")
        QTest.qWait(150)
        initial = controller.currentNoteId
        moved = False
        for key in (Qt.Key.Key_Right, Qt.Key.Key_Down, Qt.Key.Key_Left, Qt.Key.Key_Up):
            QTest.keyClick(window, key)
            QTest.qWait(180)
            if controller.currentNoteId != initial:
                moved = True
                break
        check(moved, "arrow keys navigate between cards")

        position = controller.canvasPositions[str(second.id)]
        card_x = int(position["x"] * window.width())
        card_y = int(position["y"] * window.height())
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                         QPoint(card_x, card_y))
        QTest.qWait(350)
        check(controller.currentNoteId == second.id, "clicking a card selects it")
        QTest.mouseDClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                          QPoint(card_x, card_y))
        QTest.qWait(500)
        check(focus.property("visible"), "double-clicking a card opens the focus sheet")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(400)

        QTest.keyClick(window, Qt.Key.Key_K, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(350)
        check(palette.property("visible"), "Ctrl+K opens the command palette")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(400)
        check(not palette.property("visible"), "Escape closes the palette")

        QTest.keyClick(window, Qt.Key.Key_N, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(350)
        check(capture.property("visible"), "Ctrl+Shift+N opens quick capture")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(400)
        check(not capture.property("visible"), "Escape closes quick capture")

        QTest.keyClick(window, Qt.Key.Key_Comma, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(400)
        check(settings_sheet.property("visible"), "Ctrl+, opens settings")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(450)
        check(not settings_sheet.property("visible"), "Escape closes settings")

        QTest.keyClick(window, Qt.Key.Key_2, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(300)
        check(controller.view == "board", "Ctrl+2 switches to the board lens")
        QTest.keyClick(window, Qt.Key.Key_1, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(300)
        check(controller.view == "notes", "Ctrl+1 switches to the atlas lens")

        QTest.keyClick(window, Qt.Key.Key_N, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(500)
        check(focus.property("visible"), "Ctrl+N opens the focus sheet")
        check(db.count() >= 3, "Ctrl+N creates a note")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(450)
        check(not focus.property("visible"), "Escape closes the focus sheet")

        controller.openNote(note.id)
        QTest.qWait(450)
        check(focus.property("visible"), "opening a card opens the focus sheet")

        QTest.keyClick(window, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(350)
        find_field = child("findField")
        check(find_field.property("visible"), "Ctrl+Shift+F opens find in text")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)
        check(not find_field.property("visible"), "Escape closes find in text")
        check(focus.property("visible"), "focus sheet stays open after closing find")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(400)

        QTest.keyClick(window, Qt.Key.Key_F11)
        QTest.qWait(500)
        check(controller.zen, "F11 enters zen mode and opens the focus sheet")
        check(focus.property("visible"), "focus sheet is visible in zen")
        QTest.keyClick(window, Qt.Key.Key_F11)
        QTest.qWait(400)
        check(not controller.zen, "F11 leaves zen mode")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)

        # Palette search result opens the matching card in the focus sheet.
        controller.updatePalette("Antwort")
        QTest.qWait(250)
        controller.runPalette(0)
        QTest.qWait(450)
        check(controller.currentNote["title"] == "Zweite", "palette result opens the note")
        check(focus.property("visible"), "palette result opens the focus sheet")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)

        # Quick capture saves through the QML action.
        before = db.count()
        QTest.keyClick(window, Qt.Key.Key_N, Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(350)
        child("captureTitle").setProperty("text", "Schnelle Idee")
        QMetaObject.invokeMethod(window, "saveCapture")
        QTest.qWait(450)
        check(not capture.property("visible"), "quick capture closes after save")
        check(db.count() == before + 1, "quick capture stores the note")

        # Due picker lives inside the focus sheet.
        QMetaObject.invokeMethod(window, "openDuePicker")
        QTest.qWait(600)
        check(due.property("visible"), "due picker opens")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(400)
        check(not due.property("visible"), "Escape closes the due picker")

        QMetaObject.invokeMethod(window, "openMarkdownHelp")
        QTest.qWait(350)
        markdown = child("markdownHelp")
        check(markdown.property("visible"), "Markdown help opens")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)
        check(not markdown.property("visible"), "Escape closes Markdown help")

        # Editor behaviour in the focus sheet.
        controller.openNote(note.id)
        QTest.qWait(450)
        body = child("bodyArea")
        body.setProperty("text", "☐ Test")
        body.setProperty("cursorPosition", 6)
        body.forceActiveFocus()
        QTest.qWait(250)
        QTest.keyClick(window, Qt.Key.Key_Return)
        QTest.qWait(350)
        check(body.property("text") == "☐ Test\n☐ ", "Enter continues a checklist")
        rect = body.positionToRectangle(0)
        scene = body.mapToScene(QPointF(rect.x() + 3, rect.y() + rect.height() / 2))
        QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                         QPoint(int(scene.x()), int(scene.y())))
        QTest.qWait(350)
        check(str(body.property("text")).startswith("☑"), "click toggles a checklist item")

        # Markdown formatting shortcuts and the editor context menu.
        body.setProperty("text", "Hallo")
        body.setProperty("cursorPosition", 5)
        body.forceActiveFocus()
        QTest.qWait(200)
        QTest.keyClick(window, Qt.Key.Key_B, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(300)
        check(body.property("text") == "Hallo**fett**", "Ctrl+B inserts bold Markdown")
        QTest.keyClick(window, Qt.Key.Key_9,
                      Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(300)
        check(str(body.property("text")).startswith("☐ "), "Ctrl+Shift+9 inserts a checklist")

        body.setProperty("text", "Titel")
        body.setProperty("cursorPosition", 5)
        body.forceActiveFocus()
        QTest.qWait(200)
        QTest.keyClick(window, Qt.Key.Key_2,
                      Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier)
        QTest.qWait(300)
        check(body.property("text") == "## Titel", "Ctrl+Alt+2 inserts a heading")

        body.setProperty("text", "Text")
        body.setProperty("cursorPosition", 4)
        body.forceActiveFocus()
        QTest.qWait(200)
        QTest.keyClick(window, Qt.Key.Key_L,
                      Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(300)
        check("[[Notiztitel]]" in str(body.property("text")),
              "Ctrl+Shift+L inserts a wiki link")

        rect = body.positionToRectangle(0)
        body_point = body.mapToScene(QPointF(rect.x() + 3, rect.y() + rect.height() / 2))
        QTest.mouseClick(window, Qt.MouseButton.RightButton, Qt.KeyboardModifier.NoModifier,
                         QPoint(int(body_point.x()), int(body_point.y())))
        QTest.qWait(350)
        editor_menu = child("editorMenu")
        check(editor_menu.property("visible"), "right-click opens the editor menu")
        markdown_submenu = child("editorMarkdownMenu")
        check(markdown_submenu.property("title") == "Markdown einfügen",
              "editor menu has a Markdown submenu")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(300)
        check(not editor_menu.property("visible"), "Escape closes the editor menu")

        QTest.keyClick(window, Qt.Key.Key_F1)
        QTest.qWait(350)
        shortcuts = child("shortcutsSheet")
        check(shortcuts.property("visible"), "F1 opens the keyboard shortcuts")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)

        QTest.keyClick(window, Qt.Key.Key_G,
                      Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        QTest.qWait(500)
        check(controller.currentNote["title"] == "Markdown-Handbuch",
              "Ctrl+Shift+G opens the Markdown guide as a note")
        QTest.keyClick(window, Qt.Key.Key_Escape)
        QTest.qWait(350)

        controller.saveNow()
        window.setVisible(False)
        window.deleteLater()
        engine.deleteLater()
        app.processEvents()

        if WARNINGS:
            print("\nQML warnings:")
            for warning in WARNINGS[:20]:
                print(" -", warning)
            failures.extend(WARNINGS)

        print(f"\n{len(failures)} failures")
        return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

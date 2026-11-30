"""Load the real app and capture screenshots of selected states.

Usage: .venv/bin/python tools/shoot.py palette [--light]
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtCore import QMetaObject, QTimer, QUrl
from PySide6.QtGui import QFont, QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinynotes.controller import AppController
from tinynotes.database import Database
from tinynotes.graph import GraphService
from tinynotes.icon_provider import IconProvider
from tinynotes.settings import Settings
from tinynotes.strings import Strings
from tinynotes.theme import Theme

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("TINYNOTES_DATA", ROOT / ".demo"))
OUT = ROOT / "screenshots"


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "notes"
    OUT.mkdir(exist_ok=True)

    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv[:1])
    settings = Settings.load(DATA / "settings.json")
    settings.theme = "dark"
    settings.zen = False
    settings.language = "de"
    if mode in ("board", "calendar", "graph", "zen"):
        settings.inspector_open = False
    else:
        settings.inspector_open = True
    strings = Strings(settings.language)
    theme = Theme(settings, True)
    graph = GraphService()
    db = Database(DATA / "tinynotes.db")
    controller = AppController(db, settings, DATA / "settings.json", strings, theme, graph)

    font = QFont(theme.fontFamily)
    font.setPixelSize(14)
    app.setFont(font)

    engine = QQmlApplicationEngine()
    qml = ROOT / "tinynotes" / "qml"
    engine.addImageProvider("icons", IconProvider(qml / "icons"))
    context = engine.rootContext()
    for name, obj in {
        "App": controller,
        "Strings": strings,
        "Theme": theme,
        "Graph": graph,
        "Notes": controller.notes_proxy,
        "IdeaNotes": controller.idea_proxy,
        "DoingNotes": controller.doing_proxy,
        "DoneNotes": controller.done_proxy,
        "CalendarNotes": controller.calendar_proxy,
        "Tags": controller.tags,
        "Links": controller.links,
        "Backlinks": controller.backlinks,
        "History": controller.history,
        "PaletteModel": controller.palette,
        "DayNotes": controller.day_notes,
        "AppDataPath": str(DATA),
        "AppVersion": "4.0.0",
    }.items():
        context.setContextProperty(name, obj)

    engine.load(QUrl.fromLocalFile(str(qml / "Main.qml")))
    if not engine.rootObjects():
        raise SystemExit("QML failed to load")
    window = engine.rootObjects()[0]

    def call(name: str) -> None:
        QMetaObject.invokeMethod(window, name)

    def grab(name: str) -> None:
        image = window.grabWindow()
        image.save(str(OUT / f"{name}.png"))
        print(f"saved screenshots/{name}.png {image.width()}x{image.height()}", flush=True)

    steps: list[tuple[int, object]] = []
    if mode in ("notes", "palette", "settings", "light", "capture", "preview", "english"):
        steps = [
            (300, lambda: controller.setView("notes")),
        ]
        if mode == "notes":
            steps.append((800, lambda: grab("notes")))
        elif mode == "palette":
            steps += [(650, lambda: call("openPalette")), (1100, lambda: grab("palette"))]
        elif mode == "settings":
            steps += [(650, lambda: call("openSettings")), (1100, lambda: grab("settings"))]
        elif mode == "light":
            steps += [(650, lambda: controller.setPreference("theme", "light")), (1100, lambda: grab("light"))]
        elif mode == "capture":
            steps += [(650, lambda: call("openCapture")), (1000, lambda: grab("capture"))]
        elif mode == "preview":
            steps += [
                (500, lambda: controller.openNote(1)),
                (800, lambda: controller.togglePreview()),
                (1300, lambda: grab("preview")),
            ]
        elif mode == "english":
            steps += [(650, lambda: controller.setPreference("language", "en")), (1100, lambda: grab("english"))]
    elif mode == "palette_old":
        steps = [(400, lambda: call("openPalette")), (900, lambda: grab("palette"))]
    elif mode == "settings":
        steps = [(400, lambda: call("openSettings")), (900, lambda: grab("settings"))]
    elif mode == "capture":
        steps = [(400, lambda: call("openCapture")), (700, lambda: grab("capture"))]
    elif mode == "light":
        steps = [
            (300, lambda: controller.setPreference("theme", "light")),
            (700, lambda: grab("light")),
        ]
    elif mode == "zen":
        steps = [
            (300, lambda: controller.setView("notes")),
            (650, lambda: call("toggleZen")),
            (1300, lambda: grab("zen")),
        ]
    elif mode == "focus":
        steps = [
            (300, lambda: controller.setView("notes")),
            (500, lambda: controller.openNote(1)),
            (1000, lambda: grab("focus")),
        ]
    elif mode == "preview":
        steps = [
            (300, lambda: controller.setView("notes")),
            (450, lambda: controller.setPreference("theme", "dark")),
            (600, lambda: controller.togglePreview()),
            (1100, lambda: grab("preview")),
        ]
    elif mode == "history":
        steps = [
            (300, lambda: controller.openNote(4)),
            (500, lambda: controller.showHistory()),
            (900, lambda: grab("history")),
        ]
    elif mode == "shortcuts":
        steps = [(400, lambda: call("openShortcuts")), (800, lambda: grab("shortcuts"))]
    elif mode == "about":
        steps = [(400, lambda: call("openAbout")), (800, lambda: grab("about"))]
    elif mode == "board":
        steps = [(300, lambda: controller.setView("board")), (700, lambda: grab("board"))]
    elif mode == "calendar":
        steps = [(300, lambda: controller.setView("calendar")), (900, lambda: grab("calendar"))]
    elif mode == "graph":
        steps = [(300, lambda: controller.setView("graph")), (900, lambda: grab("graph"))]
    elif mode == "archive":
        steps = [
            (300, lambda: controller.archiveNote(2)),
            (450, lambda: controller.setMode("archive")),
            (900, lambda: grab("archive")),
        ]
    elif mode == "trash":
        steps = [
            (300, lambda: controller.trashNote(3)),
            (450, lambda: controller.setMode("trash")),
            (900, lambda: grab("trash")),
        ]
    elif mode == "new":
        steps = [
            (300, lambda: controller.newNote("idea")),
            (700, lambda: grab("new")),
        ]
    elif mode == "english":
        steps = [
            (300, lambda: controller.setPreference("language", "en")),
            (700, lambda: grab("english")),
        ]
    else:
        raise SystemExit(f"unknown mode {mode}")

    elapsed = 0
    for delay, fn in steps:
        elapsed += delay
        QTimer.singleShot(elapsed, fn)

    def finish() -> None:
        controller.saveNow()
        controller._save_settings()
        window.setVisible(False)
        window.deleteLater()
        engine.deleteLater()
        app.processEvents()
        QTimer.singleShot(50, app.quit)

    QTimer.singleShot(elapsed + 500, finish)
    app.exec()


if __name__ == "__main__":
    main()

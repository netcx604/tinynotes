"""Qt application entry point."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QFont, QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from . import __version__, paths
from .controller import AppController
from .database import Database
from .graph import GraphService
from .icon_provider import IconProvider
from .migration import import_legacy
from .settings import Settings
from .strings import Strings
from .theme import Theme


def _system_dark(app: QGuiApplication) -> bool:
    try:
        scheme = app.styleHints().colorScheme()
        return scheme != Qt.ColorScheme.Light
    except Exception:  # pragma: no cover - older Qt
        return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tinynotes", description="Local-first notes")
    parser.add_argument("--data-dir", type=Path, help="override the data directory")
    parser.add_argument("--version", action="version", version=f"TinyNotes {__version__}")
    args = parser.parse_args(argv)

    if args.data_dir:
        os.environ["TINYNOTES_DATA"] = str(args.data_dir)
        args.data_dir.mkdir(parents=True, exist_ok=True)

    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(argv if argv is not None else sys.argv)
    app.setApplicationName("TinyNotes")
    app.setApplicationDisplayName("TinyNotes")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("TinyNotes")
    app.setDesktopFileName("tinynotes")

    data = paths.data_dir()
    settings = Settings.load(data / "settings.json")
    strings = Strings(settings.language)
    theme = Theme(settings, _system_dark(app))
    graph = GraphService()

    icon_path = paths.resources_dir() / "assets" / "icon.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))

    try:
        database = Database(data / "tinynotes.db")
    except Exception as error:  # noqa: BLE001
        print(f"TinyNotes: could not open the database: {error}", file=sys.stderr)
        return 1

    imported = import_legacy(database, data)

    controller = AppController(
        database, settings, data / "settings.json", strings, theme, graph
    )

    font = QFont(theme.fontFamily)
    font.setPixelSize(14)
    app.setFont(font)
    app.setPalette(theme.qt_palette())
    theme.changed.connect(lambda: app.setPalette(theme.qt_palette()))

    engine = QQmlApplicationEngine()
    qml_dir = paths.resources_dir() / "qml"
    engine.addImageProvider("icons", IconProvider(qml_dir / "icons"))

    context = engine.rootContext()
    context.setContextProperty("App", controller)
    context.setContextProperty("Strings", strings)
    context.setContextProperty("Theme", theme)
    context.setContextProperty("Graph", graph)
    context.setContextProperty("Notes", controller.notes_proxy)
    context.setContextProperty("IdeaNotes", controller.idea_proxy)
    context.setContextProperty("DoingNotes", controller.doing_proxy)
    context.setContextProperty("DoneNotes", controller.done_proxy)
    context.setContextProperty("CalendarNotes", controller.calendar_proxy)
    context.setContextProperty("Tags", controller.tags)
    context.setContextProperty("Links", controller.links)
    context.setContextProperty("Backlinks", controller.backlinks)
    context.setContextProperty("History", controller.history)
    context.setContextProperty("PaletteModel", controller.palette)
    context.setContextProperty("DayNotes", controller.day_notes)
    context.setContextProperty("AppDataPath", str(data))
    context.setContextProperty("AppVersion", __version__)

    engine.load(QUrl.fromLocalFile(str(qml_dir / "Main.qml")))
    if not engine.rootObjects():
        return 1

    window = engine.rootObjects()[0]
    match = re.match(r"^(\d+)x(\d+)$", settings.window_geometry or "")
    if match:
        window.setProperty("width", int(match.group(1)))
        window.setProperty("height", int(match.group(2)))

    if imported.notes:
        from PySide6.QtCore import QTimer
        QTimer.singleShot(900, lambda: controller.toast.emit(
            strings.format("imported", count=imported.notes), "", "", 0
        ))

    app.aboutToQuit.connect(controller.shutdown)
    exit_code = app.exec()
    window.setVisible(False)
    engine.deleteLater()
    app.processEvents()
    controller.shutdown()
    return exit_code


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

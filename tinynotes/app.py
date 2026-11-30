"""Qt application entry point."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

from PySide6.QtCore import QTimer, QUrl, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from PySide6.QtWidgets import QApplication, QInputDialog, QLineEdit, QMessageBox

from . import __version__, paths
from .controller import AppController
from .database import Database
from .graph import GraphService
from .icon_provider import IconProvider
from .migration import ImportResult, import_legacy
from .settings import Settings
from .strings import Strings
from .theme import Theme
from .vault import (
    VaultError,
    VaultSession,
    WrongPassword,
    remove_plaintext_database,
    validate_password,
)

VAULT_TEXT = {
    "de": {
        "title": "TinyNotes Tresor",
        "unlock": "Passwort für den verschlüsselten USB-Tresor:",
        "wrong": "Das Passwort ist falsch. Bitte erneut versuchen.",
        "attempts": "Zu viele Fehlversuche. TinyNotes wird beendet.",
        "create": "Lege ein Passwort für den verschlüsselten USB-Tresor fest (mindestens 8 Zeichen):",
        "confirm": "Passwort wiederholen:",
        "mismatch": "Die Passwörter stimmen nicht überein.",
        "error": "Der Tresor konnte nicht geöffnet werden:\n{error}",
        "migrated": "Die vorhandene Datenbank wurde in den verschlüsselten Tresor übernommen.",
        "save_error": "Der verschlüsselte Tresor konnte nicht geschrieben werden:\n{error}",
    },
    "en": {
        "title": "TinyNotes vault",
        "unlock": "Password for the encrypted USB vault:",
        "wrong": "That password is not correct. Try again.",
        "attempts": "Too many failed attempts. TinyNotes will close.",
        "create": "Choose a password for the encrypted USB vault (at least 8 characters):",
        "confirm": "Repeat the password:",
        "mismatch": "The passwords do not match.",
        "error": "The vault could not be opened:\n{error}",
        "migrated": "The existing database was moved into the encrypted vault.",
        "save_error": "The encrypted vault could not be written:\n{error}",
    },
}


def _system_dark(app: QApplication) -> bool:
    try:
        scheme = app.styleHints().colorScheme()
        return scheme != Qt.ColorScheme.Light
    except Exception:  # pragma: no cover - older Qt
        return True


def _ask_password(title: str, label: str) -> str | None:
    text, accepted = QInputDialog.getText(
        None, title, label, QLineEdit.EchoMode.Password
    )
    return text if accepted else None


def _log(message: str) -> None:
    """Write to stderr when the platform provides one (windowed builds may not)."""
    if sys.stderr is None:
        return
    try:
        print(message, file=sys.stderr)
    except OSError:
        pass


def _open_vault(data: Path, language: str) -> VaultSession | None:
    """Unlock the portable vault, creating one on first launch."""
    labels = VAULT_TEXT.get(language, VAULT_TEXT["de"])
    vault_path = data / "vault.tnv"

    if vault_path.exists():
        for attempt in range(3):
            label = labels["unlock"]
            if attempt:
                label = f"{label} ({attempt + 1}/3)"
            password = _ask_password(labels["title"], label)
            if password is None:
                return None
            try:
                return VaultSession.unlock(vault_path, password)
            except WrongPassword:
                QMessageBox.warning(None, labels["title"], labels["wrong"])
            except Exception as error:  # noqa: BLE001 - shown to the user
                QMessageBox.critical(
                    None, labels["title"], labels["error"].format(error=error)
                )
                return None
        QMessageBox.critical(None, labels["title"], labels["attempts"])
        return None

    while True:
        password = _ask_password(labels["title"], labels["create"])
        if password is None:
            return None
        try:
            validate_password(password)
        except VaultError as error:
            QMessageBox.warning(None, labels["title"], str(error))
            continue
        confirmation = _ask_password(labels["title"], labels["confirm"])
        if confirmation is None:
            return None
        if confirmation != password:
            QMessageBox.warning(None, labels["title"], labels["mismatch"])
            continue
        break

    seed = data / "tinynotes.db"
    try:
        session = VaultSession.create(
            vault_path, password, seed_db=seed if seed.is_file() else None
        )
    except Exception as error:  # noqa: BLE001 - shown to the user
        QMessageBox.critical(None, labels["title"], labels["error"].format(error=error))
        return None

    if seed.is_file():
        remove_plaintext_database(data)
        QMessageBox.information(None, labels["title"], labels["migrated"])
    return session


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="tinynotes", description="Local-first notes")
    parser.add_argument("--data-dir", type=Path, help="override the data directory")
    parser.add_argument(
        "--version", action="store_true", help="show the version and exit"
    )
    args = parser.parse_args(argv)

    if args.version:
        if sys.stdout is not None:
            print(f"TinyNotes {__version__}")
        return 0

    if args.data_dir:
        os.environ["TINYNOTES_DATA"] = str(args.data_dir)
        args.data_dir.mkdir(parents=True, exist_ok=True)

    QQuickStyle.setStyle("Basic")
    app = QApplication(argv if argv is not None else sys.argv)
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

    vault_session: VaultSession | None = None
    imported = ImportResult()
    try:
        if paths.vault_required():
            vault_session = _open_vault(data, settings.language)
            if vault_session is None:
                return 0
            database = vault_session.db
            assert database is not None
            imported = import_legacy(database, data, include_home=False)
            if imported.notes:
                vault_session.persist()
        else:
            database = Database(data / "tinynotes.db")
            imported = import_legacy(database, data)
    except Exception as error:  # noqa: BLE001
        _log(f"TinyNotes: could not open the database: {error}")
        if vault_session is not None:
            vault_session.discard()
        QMessageBox.critical(None, "TinyNotes", f"Could not open the database:\n{error}")
        return 1

    controller = AppController(
        database,
        settings,
        data / "settings.json",
        strings,
        theme,
        graph,
        encrypted=vault_session is not None,
    )

    vault_timer: QTimer | None = None
    last_vault_error = ""

    def persist_vault() -> None:
        nonlocal last_vault_error
        if vault_session is None:
            return
        try:
            vault_session.persist()
            last_vault_error = ""
        except Exception as error:  # noqa: BLE001 - surfaced to the user
            message = VAULT_TEXT.get(settings.language, VAULT_TEXT["de"])[
                "save_error"
            ].format(error=error)
            if message != last_vault_error:
                controller.toast.emit(message, "", "", 0)
                last_vault_error = message

    if vault_session is not None:
        vault_timer = QTimer(app)
        vault_timer.setInterval(700)
        vault_timer.timeout.connect(persist_vault)
        vault_timer.start()

    def cleanup() -> None:
        if vault_timer is not None:
            vault_timer.stop()
        if vault_session is not None:
            controller.shutdown(close_db=False)
            try:
                vault_session.close()
            except Exception as error:  # noqa: BLE001 - last chance warning
                _log(f"TinyNotes: could not write the vault: {error}")
                QMessageBox.critical(
                    None,
                    VAULT_TEXT.get(settings.language, VAULT_TEXT["de"])["title"],
                    VAULT_TEXT.get(settings.language, VAULT_TEXT["de"])[
                        "save_error"
                    ].format(error=error),
                )
        else:
            controller.shutdown()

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
        cleanup()
        return 1

    window = engine.rootObjects()[0]
    match = re.match(r"^(\d+)x(\d+)$", settings.window_geometry or "")
    if match:
        window.setProperty("width", int(match.group(1)))
        window.setProperty("height", int(match.group(2)))

    if imported.notes:
        QTimer.singleShot(
            900,
            lambda: controller.toast.emit(
                strings.format("imported", count=imported.notes), "", "", 0
            ),
        )

    app.aboutToQuit.connect(cleanup)
    exit_code = app.exec()
    window.setVisible(False)
    engine.deleteLater()
    app.processEvents()
    cleanup()
    return exit_code


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

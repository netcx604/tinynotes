from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tinynotes.database import Database
from tinynotes.migration import IMPORT_MARKER, import_legacy


class MigrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.db = Database(self.root / "new.db")

    def tearDown(self) -> None:
        self.db.close()
        self._tmp.cleanup()

    def test_folder_import(self) -> None:
        legacy = self.root / "legacy"
        (legacy / "notes").mkdir(parents=True)
        (legacy / "trash").mkdir()
        (legacy / "notes" / "A.txt").write_text("[PINNED]\nText A", encoding="utf-8")
        (legacy / "notes" / "B.txt").write_text("Text B", encoding="utf-8")
        (legacy / "notes" / "Leer.txt").write_text("   ", encoding="utf-8")
        (legacy / "trash" / "C.txt").write_text("Text C", encoding="utf-8")
        (legacy / "notes.json").write_text(
            json.dumps([{"title": "D", "text": "Text D"}, {"title": "Leer2", "text": ""}]),
            encoding="utf-8",
        )
        (legacy / "groups.json").write_text(
            json.dumps(
                {
                    "groups": ["Arbeit"],
                    "note_groups": {"notes:A": "Arbeit", "trash:C": "Alt"},
                }
            ),
            encoding="utf-8",
        )

        with mock.patch("tinynotes.migration.paths.legacy_godot_dirs", return_value=[]):
            with mock.patch("tinynotes.migration.paths.previous_python_dirs", return_value=[]):
                with mock.patch("tinynotes.migration._home_portable_roots", return_value=[]):
                    result = import_legacy(self.db, legacy)

        self.assertEqual(result.notes, 4)
        self.assertEqual(self.db.count(), 3)
        self.assertEqual(self.db.count(trash=True), 1)
        a = self.db.get_by_title("A")
        self.assertIsNotNone(a)
        self.assertTrue(a.pinned)
        self.assertEqual(a.tags, ("Arbeit",))
        self.assertEqual(a.body, "Text A")
        c = [note for note in self.db.list_notes(trash=True) if note.title == "C"][0]
        self.assertEqual(c.tags, ("Alt",))
        self.assertIsNotNone(self.db.meta_get(IMPORT_MARKER))

        with mock.patch("tinynotes.migration.paths.legacy_godot_dirs", return_value=[]):
            with mock.patch("tinynotes.migration.paths.previous_python_dirs", return_value=[]):
                with mock.patch("tinynotes.migration._home_portable_roots", return_value=[]):
                    again = import_legacy(self.db, legacy)
        self.assertEqual(again.notes, 0)

    def test_existing_notes_skip_import(self) -> None:
        self.db.create_note("Schon da", "Inhalt")
        legacy = self.root / "legacy"
        (legacy / "notes").mkdir(parents=True)
        (legacy / "notes" / "A.txt").write_text("Text A", encoding="utf-8")
        with mock.patch("tinynotes.migration.paths.legacy_godot_dirs", return_value=[]):
            with mock.patch("tinynotes.migration.paths.previous_python_dirs", return_value=[]):
                with mock.patch("tinynotes.migration._home_portable_roots", return_value=[]):
                    result = import_legacy(self.db, legacy)
        self.assertEqual(result.notes, 0)
        self.assertEqual(self.db.count(), 1)

    def test_tkinter_database_import(self) -> None:
        tkdir = self.root / "tksource"
        tkdir.mkdir()
        connection = sqlite3.connect(tkdir / "tinynotes.db")
        connection.executescript(
            """
            CREATE TABLE groups (id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE notes (
                id INTEGER PRIMARY KEY, title TEXT, body TEXT, pinned INTEGER,
                group_id INTEGER, created_at INTEGER, updated_at INTEGER,
                opened_at INTEGER, deleted_at INTEGER
            );
            INSERT INTO groups(id, name) VALUES (1, 'Arbeit');
            INSERT INTO notes(id, title, body, pinned, group_id, created_at, updated_at, opened_at, deleted_at)
            VALUES (1, 'Aus Tk', 'Inhalt', 1, 1, 1, 1, 0, NULL);
            INSERT INTO notes(id, title, body, pinned, group_id, created_at, updated_at, opened_at, deleted_at)
            VALUES (2, 'Leer', '', 0, NULL, 1, 1, 0, NULL);
            """
        )
        connection.commit()
        connection.close()

        with mock.patch("tinynotes.migration.paths.legacy_godot_dirs", return_value=[]):
            with mock.patch("tinynotes.migration.paths.previous_python_dirs", return_value=[tkdir]):
                with mock.patch("tinynotes.migration._home_portable_roots", return_value=[]):
                    result = import_legacy(self.db, self.root / "empty")

        self.assertEqual(result.notes, 1)
        note = self.db.get_by_title("Aus Tk")
        self.assertIsNotNone(note)
        self.assertTrue(note.pinned)
        self.assertEqual(note.tags, ("Arbeit",))


if __name__ == "__main__":
    unittest.main()

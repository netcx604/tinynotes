from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from tinynotes.database import Database


V1_SCHEMA = """
CREATE TABLE groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    position INTEGER NOT NULL DEFAULT 0,
    collapsed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE notes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    pinned INTEGER NOT NULL DEFAULT 0,
    group_id INTEGER,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    opened_at INTEGER NOT NULL DEFAULT 0,
    deleted_at INTEGER
);
CREATE UNIQUE INDEX notes_active_title ON notes(title COLLATE NOCASE) WHERE deleted_at IS NULL;
INSERT INTO groups(id, name) VALUES (1, 'Arbeit');
INSERT INTO notes(id, title, body, pinned, group_id, created_at, updated_at, opened_at, deleted_at)
VALUES (1, 'Alte Notiz', 'Inhalt mit [[Ziel]] und Múnchen', 1, 1, 1, 1, 0, NULL);
INSERT INTO notes(id, title, body, pinned, group_id, created_at, updated_at, opened_at, deleted_at)
VALUES (2, 'Ziel', 'Antwort', 0, NULL, 1, 1, 0, NULL);
PRAGMA user_version = 1;
"""


class UpgradeTest(unittest.TestCase):
    def test_v1_database_is_upgraded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "old.db"
            connection = sqlite3.connect(path)
            connection.executescript(V1_SCHEMA)
            connection.commit()
            connection.close()

            db = Database(path)
            try:
                self.assertEqual(db._conn.execute("PRAGMA user_version").fetchone()[0], 3)
                note = db.get_by_title("Alte Notiz")
                self.assertIsNotNone(note)
                self.assertTrue(note.pinned)
                self.assertEqual(note.status, "idea")
                self.assertIsNone(note.due_at)
                self.assertEqual(note.tags, ("Arbeit",))
                self.assertIsNone(note.canvas_x)

                # FTS index was rebuilt for rows that existed before the upgrade.
                self.assertEqual([n.id for n in db.list_notes("Múnchen")], [note.id])
                self.assertEqual([n.id for n in db.list_notes("Arbeit")], [note.id])

                # Wiki links were backfilled as well.
                links = {link["title"]: link for link in db.outgoing_links(note.id)}
                self.assertIn("Ziel", links)
                self.assertTrue(links["Ziel"]["exists"])
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()

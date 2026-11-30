"""SQLite persistence for TinyNotes 4.

The database is the single source of truth.  Notes have stable ids (titles are
just labels), tags are many-to-many, wiki links are resolved into a link table,
and every edit keeps a small version history.

Schema
------
notes, tags, note_tags, links, history, notes_fts (FTS5), meta.
``user_version`` 1 was the intermediate Python/Tkinter build; automatic
upgrade converts its groups into tags.
"""

from __future__ import annotations

import os
import re
import sqlite3
import tempfile
import time
from pathlib import Path
from typing import Callable, Iterable

from .markdown import wiki_titles
from .models import STATUSES, HistoryEntry, Note, Tag

SCHEMA_VERSION = 3
MAX_TITLE_LENGTH = 80
MAX_TAG_LENGTH = 30
HISTORY_LIMIT = 40
DEFAULT_TITLE = "Notiz"

_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_WORD = re.compile(r"[^\W_]+", re.UNICODE)

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id          INTEGER PRIMARY KEY,
    title       TEXT NOT NULL,
    body        TEXT NOT NULL DEFAULT '',
    pinned      INTEGER NOT NULL DEFAULT 0,
    status      TEXT NOT NULL DEFAULT 'idea',
    due_at      INTEGER,
    created_at  INTEGER NOT NULL,
    updated_at  INTEGER NOT NULL,
    opened_at   INTEGER NOT NULL DEFAULT 0,
    deleted_at  INTEGER,
    archived_at INTEGER,
    canvas_x    REAL,
    canvas_y    REAL
);

CREATE UNIQUE INDEX IF NOT EXISTS notes_active_title
    ON notes(title COLLATE NOCASE) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS notes_deleted ON notes(deleted_at);
CREATE INDEX IF NOT EXISTS notes_updated ON notes(updated_at);
CREATE INDEX IF NOT EXISTS notes_due ON notes(due_at);

CREATE TABLE IF NOT EXISTS tags (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE
);

CREATE TABLE IF NOT EXISTS note_tags (
    note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    tag_id  INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (note_id, tag_id)
);
CREATE INDEX IF NOT EXISTS note_tags_tag ON note_tags(tag_id);

CREATE TABLE IF NOT EXISTS links (
    id           INTEGER PRIMARY KEY,
    source_id    INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    target_title TEXT NOT NULL,
    target_id    INTEGER REFERENCES notes(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS links_source ON links(source_id);
CREATE INDEX IF NOT EXISTS links_target ON links(target_id);

CREATE TABLE IF NOT EXISTS history (
    id       INTEGER PRIMARY KEY,
    note_id  INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    title    TEXT NOT NULL,
    body     TEXT NOT NULL,
    saved_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS history_note ON history(note_id, saved_at);

CREATE VIRTUAL TABLE IF NOT EXISTS notes_fts USING fts5(
    title,
    body,
    content='notes',
    content_rowid='id',
    tokenize='unicode61 remove_diacritics 2'
);

CREATE TRIGGER IF NOT EXISTS notes_fts_insert AFTER INSERT ON notes BEGIN
    INSERT INTO notes_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
END;
CREATE TRIGGER IF NOT EXISTS notes_fts_delete AFTER DELETE ON notes BEGIN
    INSERT INTO notes_fts(notes_fts, rowid, title, body)
        VALUES ('delete', old.id, old.title, old.body);
END;
CREATE TRIGGER IF NOT EXISTS notes_fts_update AFTER UPDATE ON notes BEGIN
    INSERT INTO notes_fts(notes_fts, rowid, title, body)
        VALUES ('delete', old.id, old.title, old.body);
    INSERT INTO notes_fts(rowid, title, body) VALUES (new.id, new.title, new.body);
END;

CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

NOTE_COLUMNS = """
    n.id, n.title, n.body, n.pinned, n.status, n.due_at,
    n.created_at, n.updated_at, n.opened_at, n.deleted_at, n.archived_at,
    n.canvas_x, n.canvas_y
"""

_WRITE_PREFIXES = {
    "ALTER", "CREATE", "DELETE", "DROP", "INSERT", "REINDEX", "REPLACE", "UPDATE", "VACUUM",
}


class Database:
    def __init__(self, path: Path | str, *, clock: Callable[[], int] | None = None) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._clock = clock or (lambda: int(time.time()))
        self._change_callback: Callable[[], None] | None = None
        self._conn = sqlite3.connect(str(self.path), timeout=10)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._prepare_schema()
        self._conn.set_trace_callback(self._trace)

    def set_change_callback(self, callback: Callable[[], None] | None) -> None:
        """Called after any statement that can modify the database."""
        self._change_callback = callback

    def _trace(self, statement: str) -> None:
        if self._change_callback is None:
            return
        head = statement.lstrip().split(None, 1)
        if head and head[0].upper() in _WRITE_PREFIXES:
            self._change_callback()

    def snapshot(self) -> bytes:
        """A consistent copy of the database (including WAL) as SQLite bytes."""
        self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        handle, temporary = tempfile.mkstemp(prefix="tinynotes-snapshot-", suffix=".db")
        os.close(handle)
        try:
            target = sqlite3.connect(temporary)
            try:
                self._conn.backup(target)
            finally:
                target.close()
            return Path(temporary).read_bytes()
        finally:
            try:
                os.unlink(temporary)
            except OSError:
                pass

    # ------------------------------------------------------------- schema

    def _prepare_schema(self) -> None:
        version = int(self._conn.execute("PRAGMA user_version").fetchone()[0])
        if version in (1, 2):
            # Columns must exist before the schema creates indexes on them.
            with self._conn:
                if version == 1:
                    self._add_v1_columns()
                self._add_canvas_columns()
        with self._conn:
            self._conn.executescript(SCHEMA)
            if version == 1:
                self._upgrade_v1()
            if version < SCHEMA_VERSION:
                if version == 1 and self._conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]:
                    self._conn.execute("INSERT INTO notes_fts(notes_fts) VALUES ('rebuild')")
                self._conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def _add_v1_columns(self) -> None:
        columns = {row["name"] for row in self._conn.execute("PRAGMA table_info(notes)")}
        additions = {
            "status": "ALTER TABLE notes ADD COLUMN status TEXT NOT NULL DEFAULT 'idea'",
            "due_at": "ALTER TABLE notes ADD COLUMN due_at INTEGER",
            "archived_at": "ALTER TABLE notes ADD COLUMN archived_at INTEGER",
        }
        for column, statement in additions.items():
            if column not in columns:
                self._conn.execute(statement)

    def _add_canvas_columns(self) -> None:
        columns = {row["name"] for row in self._conn.execute("PRAGMA table_info(notes)")}
        for column in ("canvas_x", "canvas_y"):
            if column not in columns:
                self._conn.execute(f"ALTER TABLE notes ADD COLUMN {column} REAL")

    def _upgrade_v1(self) -> None:
        """Convert a database from the intermediate Tkinter build."""
        tables = {
            row[0]
            for row in self._conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        if "groups" not in tables:
            return
        for group in self._conn.execute("SELECT id, name FROM groups").fetchall():
            tag_id = self._tag_id(self._conn, str(group["name"]), create=True)
            if tag_id is None:
                continue
            self._conn.execute(
                "INSERT OR IGNORE INTO note_tags(note_id, tag_id) "
                "SELECT id, ? FROM notes WHERE group_id = ?",
                (tag_id, int(group["id"])),
            )

        for row in self._conn.execute("SELECT id, title, body FROM notes").fetchall():
            self._sync_links(int(row["id"]), str(row["title"]), str(row["body"]))

    def close(self) -> None:
        self._conn.close()

    # --------------------------------------------------------------- notes

    def count(self, *, trash: bool = False, archived: bool = False) -> int:
        if trash:
            condition = "deleted_at IS NOT NULL"
        elif archived:
            condition = "deleted_at IS NULL AND archived_at IS NOT NULL"
        else:
            condition = "deleted_at IS NULL AND archived_at IS NULL"
        row = self._conn.execute(f"SELECT COUNT(*) FROM notes WHERE {condition}").fetchone()
        return int(row[0])

    def count_by_status(self) -> dict[str, int]:
        rows = self._conn.execute(
            "SELECT status, COUNT(*) FROM notes "
            "WHERE deleted_at IS NULL AND archived_at IS NULL GROUP BY status"
        )
        result = {status: 0 for status in STATUSES}
        for status, count in rows:
            result[str(status)] = int(count)
        return result

    def list_notes(
        self,
        search: str = "",
        *,
        trash: bool = False,
        archived: bool = False,
        tag: str | None = None,
        status: str | None = None,
        sort: str = "updated",
        due_from: int | None = None,
        due_to: int | None = None,
        limit: int | None = None,
    ) -> list[Note]:
        if trash:
            where = ["n.deleted_at IS NOT NULL"]
        elif archived:
            where = ["n.deleted_at IS NULL", "n.archived_at IS NOT NULL"]
        else:
            where = ["n.deleted_at IS NULL", "n.archived_at IS NULL"]
        params: list[object] = []

        if status in STATUSES:
            where.append("n.status = ?")
            params.append(status)
        if tag:
            where.append(
                "EXISTS (SELECT 1 FROM note_tags nt JOIN tags t ON t.id = nt.tag_id "
                "WHERE nt.note_id = n.id AND t.name = ? COLLATE NOCASE)"
            )
            params.append(tag)
        if due_from is not None:
            where.append("n.due_at >= ?")
            params.append(int(due_from))
        if due_to is not None:
            where.append("n.due_at <= ?")
            params.append(int(due_to))

        query = search.strip()
        if query:
            ids = self._search_ids(query)
            if ids is None:
                like = f"%{query}%"
                where.append(
                    "(n.title LIKE ? OR n.body LIKE ? OR EXISTS ("
                    "SELECT 1 FROM note_tags nt JOIN tags t ON t.id = nt.tag_id "
                    "WHERE nt.note_id = n.id AND t.name LIKE ?))"
                )
                params.extend([like, like, like])
            elif not ids:
                return []
            else:
                where.append("n.id IN (%s)" % ",".join("?" * len(ids)))
                params.extend(sorted(ids))

        if trash:
            order = "n.deleted_at DESC, n.title COLLATE NOCASE"
        elif sort == "title":
            order = "n.pinned DESC, n.title COLLATE NOCASE"
        elif sort == "opened":
            order = "n.pinned DESC, n.opened_at DESC, n.title COLLATE NOCASE"
        else:
            order = "n.pinned DESC, n.updated_at DESC, n.title COLLATE NOCASE"

        sql = f"""
            SELECT {NOTE_COLUMNS}
            FROM notes n
            WHERE {' AND '.join(where)}
            ORDER BY {order}
        """
        if limit is not None:
            sql += " LIMIT ?"
            params.append(int(limit))

        rows = self._conn.execute(sql, params).fetchall()
        return self._rows_to_notes(rows)

    def get_note(self, note_id: int) -> Note | None:
        row = self._conn.execute(
            f"SELECT {NOTE_COLUMNS} FROM notes n WHERE n.id = ?", (note_id,)
        ).fetchone()
        if row is None:
            return None
        return self._rows_to_notes([row])[0]

    def get_by_title(self, title: str, *, include_trash: bool = False) -> Note | None:
        condition = "" if include_trash else " AND deleted_at IS NULL"
        row = self._conn.execute(
            f"SELECT {NOTE_COLUMNS} FROM notes n WHERE n.title = ? COLLATE NOCASE{condition} "
            "ORDER BY deleted_at IS NOT NULL, id LIMIT 1",
            (self._clean_title(title),),
        ).fetchone()
        return self._rows_to_notes([row])[0] if row else None

    def create_note(
        self,
        title: str = DEFAULT_TITLE,
        body: str = "",
        *,
        status: str = "idea",
        tags: Iterable[str] = (),
        due_at: int | None = None,
        pinned: bool = False,
        canvas_x: float | None = None,
        canvas_y: float | None = None,
    ) -> Note:
        now = self._clock()
        clean = self._clean_title(title) or DEFAULT_TITLE
        status = status if status in STATUSES else "idea"
        with self._conn:
            unique = self._unique_title(clean)
            cursor = self._conn.execute(
                """
                INSERT INTO notes
                    (title, body, pinned, status, due_at, created_at, updated_at, opened_at,
                     canvas_x, canvas_y)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
                """,
                (unique, body, int(pinned), status, due_at, now, now, canvas_x, canvas_y),
            )
            note_id = int(cursor.lastrowid)
            self._set_tags(note_id, tags)
            self._sync_links(note_id, unique, body)
        note = self.get_note(note_id)
        assert note is not None
        return note

    def update_note(self, note_id: int, title: str, body: str) -> Note:
        note = self.get_note(note_id)
        if note is None:
            raise KeyError(f"note {note_id} does not exist")
        clean = self._clean_title(title) or self._clean_title(note.title) or DEFAULT_TITLE
        now = self._clock()
        with self._conn:
            unique = self._unique_title(clean, exclude_id=note_id)
            if body != note.body or unique != note.title:
                self._snapshot(note, now)
            self._conn.execute(
                "UPDATE notes SET title = ?, body = ?, updated_at = ? WHERE id = ?",
                (unique, body, now, note_id),
            )
            self._sync_links(note_id, unique, body)
            self._resolve_links_to(note_id, unique)
        updated = self.get_note(note_id)
        assert updated is not None
        return updated

    def set_pinned(self, note_id: int, pinned: bool) -> None:
        with self._conn:
            self._conn.execute("UPDATE notes SET pinned = ? WHERE id = ?", (int(pinned), note_id))

    def set_status(self, note_id: int, status: str) -> None:
        if status not in STATUSES:
            raise ValueError(f"unknown status: {status}")
        with self._conn:
            self._conn.execute(
                "UPDATE notes SET status = ?, updated_at = ? WHERE id = ?",
                (status, self._clock(), note_id),
            )

    def set_due(self, note_id: int, due_at: int | None) -> None:
        with self._conn:
            self._conn.execute("UPDATE notes SET due_at = ? WHERE id = ?", (due_at, note_id))

    def set_canvas_position(self, note_id: int, x: float, y: float) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE notes SET canvas_x = ?, canvas_y = ? WHERE id = ?",
                (max(0.02, min(0.98, float(x))), max(0.02, min(0.98, float(y))), note_id),
            )

    def set_archived(self, note_id: int, archived: bool) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE notes SET archived_at = ? WHERE id = ?",
                (self._clock() if archived else None, note_id),
            )

    def touch_opened(self, note_id: int) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE notes SET opened_at = ? WHERE id = ?", (self._clock(), note_id)
            )

    def duplicate_note(self, note_id: int) -> Note:
        note = self.get_note(note_id)
        if note is None:
            raise KeyError(f"note {note_id} does not exist")
        return self.create_note(
            f"{note.title} (Kopie)",
            note.body,
            status=note.status,
            tags=note.tags,
            due_at=note.due_at,
            canvas_x=min(0.96, (note.canvas_x or 0.5) + 0.025),
            canvas_y=min(0.96, (note.canvas_y or 0.5) + 0.025),
        )

    def move_to_trash(self, note_id: int) -> bool:
        with self._conn:
            cursor = self._conn.execute(
                "UPDATE notes SET deleted_at = ? WHERE id = ? AND deleted_at IS NULL",
                (self._clock(), note_id),
            )
        return cursor.rowcount > 0

    def restore(self, note_id: int) -> Note:
        note = self.get_note(note_id)
        if note is None or note.deleted_at is None:
            raise KeyError(f"note {note_id} is not in the trash")
        with self._conn:
            unique = self._unique_title(
                self._clean_title(note.title) or DEFAULT_TITLE, exclude_id=note_id
            )
            self._conn.execute(
                "UPDATE notes SET deleted_at = NULL, title = ? WHERE id = ?", (unique, note_id)
            )
            self._sync_links(note_id, unique, note.body)
            self._resolve_links_to(note_id, unique)
        restored = self.get_note(note_id)
        assert restored is not None
        return restored

    def delete_forever(self, note_id: int) -> bool:
        with self._conn:
            cursor = self._conn.execute(
                "DELETE FROM notes WHERE id = ? AND deleted_at IS NOT NULL", (note_id,)
            )
        return cursor.rowcount > 0

    def empty_trash(self) -> int:
        with self._conn:
            cursor = self._conn.execute("DELETE FROM notes WHERE deleted_at IS NOT NULL")
        return cursor.rowcount

    def delete_empty_notes(self) -> int:
        with self._conn:
            cursor = self._conn.execute(
                "DELETE FROM notes WHERE deleted_at IS NULL AND archived_at IS NULL AND TRIM(body) = ''"
            )
        return cursor.rowcount

    # ---------------------------------------------------------------- tags

    def list_tags(self) -> list[Tag]:
        rows = self._conn.execute(
            """
            SELECT t.id, t.name, COUNT(n.id) AS count
            FROM tags t
            LEFT JOIN note_tags nt ON nt.tag_id = t.id
            LEFT JOIN notes n ON n.id = nt.note_id
                AND n.deleted_at IS NULL AND n.archived_at IS NULL
            GROUP BY t.id, t.name
            HAVING COUNT(n.id) > 0
            ORDER BY t.name COLLATE NOCASE
            """
        ).fetchall()
        return [Tag(int(row["id"]), str(row["name"]), int(row["count"])) for row in rows]

    def tags_for(self, note_id: int) -> list[str]:
        rows = self._conn.execute(
            "SELECT t.name FROM tags t JOIN note_tags nt ON nt.tag_id = t.id "
            "WHERE nt.note_id = ? ORDER BY t.name COLLATE NOCASE",
            (note_id,),
        ).fetchall()
        return [str(row[0]) for row in rows]

    def add_tag(self, note_id: int, name: str) -> bool:
        clean = self._clean_tag(name)
        if not clean:
            return False
        with self._conn:
            tag_id = self._tag_id(self._conn, clean, create=True)
            if tag_id is None:
                return False
            self._conn.execute(
                "INSERT OR IGNORE INTO note_tags(note_id, tag_id) VALUES (?, ?)",
                (note_id, tag_id),
            )
        return True

    def remove_tag(self, note_id: int, name: str) -> None:
        with self._conn:
            self._conn.execute(
                "DELETE FROM note_tags WHERE note_id = ? AND tag_id IN "
                "(SELECT id FROM tags WHERE name = ? COLLATE NOCASE)",
                (note_id, name),
            )
            self._conn.execute(
                "DELETE FROM tags WHERE id NOT IN (SELECT tag_id FROM note_tags)"
            )

    def rename_tag(self, tag_id: int, name: str) -> Tag:
        clean = self._clean_tag(name)
        if not clean:
            raise ValueError("tag must not be empty")
        with self._conn:
            self._conn.execute("UPDATE tags SET name = ? WHERE id = ?", (clean, tag_id))
        row = self._conn.execute(
            "SELECT id, name FROM tags WHERE id = ?", (tag_id,)
        ).fetchone()
        if row is None:
            raise KeyError(tag_id)
        return Tag(int(row["id"]), str(row["name"]))

    def delete_tag(self, tag_id: int) -> None:
        with self._conn:
            self._conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,))

    # --------------------------------------------------------------- links

    def outgoing_links(self, note_id: int) -> list[dict[str, object]]:
        rows = self._conn.execute(
            """
            SELECT l.target_title, l.target_id, n.title AS resolved_title
            FROM links l LEFT JOIN notes n ON n.id = l.target_id
            WHERE l.source_id = ? AND (n.id IS NULL OR n.deleted_at IS NULL)
            ORDER BY l.target_title COLLATE NOCASE
            """,
            (note_id,),
        ).fetchall()
        return [
            {
                "title": str(row["resolved_title"] or row["target_title"]),
                "targetId": row["target_id"],
                "exists": row["target_id"] is not None,
            }
            for row in rows
        ]

    def backlinks(self, note_id: int) -> list[dict[str, object]]:
        note = self.get_note(note_id)
        if note is None:
            return []
        rows = self._conn.execute(
            """
            SELECT DISTINCT n.id, n.title
            FROM links l JOIN notes n ON n.id = l.source_id
            WHERE (l.target_id = ? OR l.target_title = ? COLLATE NOCASE)
              AND n.deleted_at IS NULL AND n.archived_at IS NULL AND n.id != ?
            ORDER BY n.title COLLATE NOCASE
            """,
            (note_id, note.title, note_id),
        ).fetchall()
        return [{"title": str(row["title"]), "targetId": int(row["id"]), "exists": True} for row in rows]

    def graph(self) -> dict[str, list[dict[str, object]]]:
        nodes = [
            {"id": int(row["id"]), "title": str(row["title"]), "degree": 0}
            for row in self._conn.execute(
                "SELECT id, title FROM notes "
                "WHERE deleted_at IS NULL AND archived_at IS NULL ORDER BY title COLLATE NOCASE"
            )
        ]
        index = {int(node["id"]): node for node in nodes}
        edges: list[dict[str, int]] = []
        for row in self._conn.execute(
            "SELECT source_id, target_id FROM links WHERE target_id IS NOT NULL"
        ):
            source, target = int(row["source_id"]), int(row["target_id"])
            if source in index and target in index and source != target:
                edges.append({"source": source, "target": target})
                index[source]["degree"] = int(index[source]["degree"]) + 1
                index[target]["degree"] = int(index[target]["degree"]) + 1
        return {"nodes": nodes, "edges": edges}

    # ------------------------------------------------------------- history

    def history_for(self, note_id: int) -> list[HistoryEntry]:
        rows = self._conn.execute(
            "SELECT id, note_id, title, body, saved_at FROM history "
            "WHERE note_id = ? ORDER BY saved_at DESC, id DESC",
            (note_id,),
        ).fetchall()
        return [
            HistoryEntry(
                int(row["id"]), int(row["note_id"]), str(row["title"]),
                str(row["body"]), int(row["saved_at"]),
            )
            for row in rows
        ]

    def restore_history(self, entry_id: int) -> Note:
        row = self._conn.execute(
            "SELECT note_id, title, body FROM history WHERE id = ?", (entry_id,)
        ).fetchone()
        if row is None:
            raise KeyError(entry_id)
        note_id = int(row["note_id"])
        note = self.get_note(note_id)
        if note is None:
            raise KeyError(note_id)
        now = self._clock()
        with self._conn:
            self._snapshot(note, now)
            unique = self._unique_title(self._clean_title(str(row["title"])) or DEFAULT_TITLE, exclude_id=note_id)
            self._conn.execute(
                "UPDATE notes SET title = ?, body = ?, updated_at = ? WHERE id = ?",
                (unique, str(row["body"]), now, note_id),
            )
            self._sync_links(note_id, unique, str(row["body"]))
            self._resolve_links_to(note_id, unique)
        restored = self.get_note(note_id)
        assert restored is not None
        return restored

    # ----------------------------------------------------------- migration

    def import_note(
        self,
        title: str,
        body: str,
        *,
        tags: Iterable[str] = (),
        pinned: bool = False,
        status: str = "idea",
        due_at: int | None = None,
        opened_at: int = 0,
        deleted: bool = False,
        archived: bool = False,
        canvas_x: float | None = None,
        canvas_y: float | None = None,
    ) -> Note:
        now = self._clock()
        clean = self._clean_title(title) or DEFAULT_TITLE
        status = status if status in STATUSES else "idea"
        with self._conn:
            unique = self._unique_title(clean)
            cursor = self._conn.execute(
                """
                INSERT INTO notes
                    (title, body, pinned, status, due_at, created_at, updated_at,
                     opened_at, deleted_at, archived_at, canvas_x, canvas_y)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    unique, body, int(pinned), status, due_at, now, now, int(opened_at),
                    now if deleted else None, now if archived else None, canvas_x, canvas_y,
                ),
            )
            note_id = int(cursor.lastrowid)
            self._set_tags(note_id, tags)
            self._sync_links(note_id, unique, body)
        note = self.get_note(note_id)
        assert note is not None
        return note

    def meta_get(self, key: str) -> str | None:
        row = self._conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return str(row[0]) if row else None

    def meta_set(self, key: str, value: str) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT INTO meta(key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )

    # -------------------------------------------------------------- helpers

    def _rows_to_notes(self, rows: list[sqlite3.Row]) -> list[Note]:
        if not rows:
            return []
        ids = [int(row["id"]) for row in rows]
        placeholders = ",".join("?" * len(ids))
        tag_rows = self._conn.execute(
            f"SELECT nt.note_id, t.name FROM note_tags nt JOIN tags t ON t.id = nt.tag_id "
            f"WHERE nt.note_id IN ({placeholders}) ORDER BY t.name COLLATE NOCASE",
            ids,
        ).fetchall()
        tags: dict[int, list[str]] = {}
        for row in tag_rows:
            tags.setdefault(int(row["note_id"]), []).append(str(row["name"]))
        return [Note.from_row(row, tuple(tags.get(int(row["id"]), ()))) for row in rows]

    @staticmethod
    def _clean_title(title: str) -> str:
        raw = str(title).replace("\r", " ").replace("\n", " ").replace("\t", " ")
        raw = _CONTROL.sub("", raw)
        text = " ".join(raw.split())
        return text[:MAX_TITLE_LENGTH].strip()

    @staticmethod
    def _clean_tag(name: str) -> str:
        raw = str(name).strip().lstrip("#").replace("\n", " ").replace("\t", " ")
        raw = _CONTROL.sub("", raw)
        text = " ".join(raw.split())
        return text[:MAX_TAG_LENGTH]

    def _unique_title(self, base: str, *, exclude_id: int | None = None) -> str:
        title = base
        counter = 2
        while self._title_taken(title, exclude_id):
            suffix = f" ({counter})"
            title = base[: MAX_TITLE_LENGTH - len(suffix)].rstrip() + suffix
            counter += 1
        return title

    def _title_taken(self, title: str, exclude_id: int | None) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM notes WHERE title = ? COLLATE NOCASE AND deleted_at IS NULL "
            "AND id IS NOT ? LIMIT 1",
            (title, exclude_id),
        ).fetchone()
        return row is not None

    @staticmethod
    def _tag_id(conn: sqlite3.Connection, name: str, *, create: bool) -> int | None:
        row = conn.execute("SELECT id FROM tags WHERE name = ? COLLATE NOCASE", (name,)).fetchone()
        if row:
            return int(row[0])
        if not create:
            return None
        cursor = conn.execute("INSERT INTO tags(name) VALUES (?)", (name,))
        return int(cursor.lastrowid)

    def _set_tags(self, note_id: int, tags: Iterable[str]) -> None:
        for name in tags:
            clean = self._clean_tag(name)
            if not clean:
                continue
            tag_id = self._tag_id(self._conn, clean, create=True)
            if tag_id is not None:
                self._conn.execute(
                    "INSERT OR IGNORE INTO note_tags(note_id, tag_id) VALUES (?, ?)",
                    (note_id, tag_id),
                )

    def _snapshot(self, note: Note, now: int) -> None:
        self._conn.execute(
            "INSERT INTO history(note_id, title, body, saved_at) VALUES (?, ?, ?, ?)",
            (note.id, note.title, note.body, now),
        )
        self._conn.execute(
            "DELETE FROM history WHERE note_id = ? AND id NOT IN "
            "(SELECT id FROM history WHERE note_id = ? ORDER BY saved_at DESC, id DESC LIMIT ?)",
            (note.id, note.id, HISTORY_LIMIT),
        )

    def _sync_links(self, note_id: int, title: str, body: str) -> None:
        self._conn.execute("DELETE FROM links WHERE source_id = ?", (note_id,))
        for target_title in wiki_titles(body):
            row = self._conn.execute(
                "SELECT id FROM notes WHERE title = ? COLLATE NOCASE AND deleted_at IS NULL LIMIT 1",
                (target_title,),
            ).fetchone()
            target_id = int(row[0]) if row else None
            self._conn.execute(
                "INSERT INTO links(source_id, target_title, target_id) VALUES (?, ?, ?)",
                (note_id, target_title, target_id),
            )
        self._resolve_links_to(note_id, title)

    def _resolve_links_to(self, note_id: int, title: str) -> None:
        self._conn.execute(
            "UPDATE links SET target_id = ? WHERE target_title = ? COLLATE NOCASE",
            (note_id, title),
        )

    def _search_ids(self, query: str) -> list[int] | None:
        tokens = _WORD.findall(query)
        if not tokens:
            return None
        match = " AND ".join(f'"{token}"*' for token in tokens)
        try:
            rows = self._conn.execute(
                "SELECT rowid FROM notes_fts WHERE notes_fts MATCH ?", (match,)
            ).fetchall()
        except sqlite3.OperationalError:
            return None
        ids = {int(row[0]) for row in rows}
        like = f"%{query}%"
        for row in self._conn.execute(
            "SELECT DISTINCT nt.note_id FROM note_tags nt JOIN tags t ON t.id = nt.tag_id "
            "WHERE t.name LIKE ?",
            (like,),
        ):
            ids.add(int(row[0]))
        return sorted(ids)

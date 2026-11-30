"""Plain data objects shared by the database, the Qt backend and the tests."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field

STATUSES = ("idea", "doing", "done")


@dataclass(slots=True)
class Note:
    id: int
    title: str
    body: str
    pinned: bool
    status: str
    due_at: int | None
    created_at: int
    updated_at: int
    opened_at: int
    deleted_at: int | None
    archived_at: int | None
    canvas_x: float | None = None
    canvas_y: float | None = None
    tags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def in_trash(self) -> bool:
        return self.deleted_at is not None

    @property
    def archived(self) -> bool:
        return self.archived_at is not None and self.deleted_at is None

    @classmethod
    def from_row(cls, row: sqlite3.Row, tags: tuple[str, ...] = ()) -> "Note":
        return cls(
            id=int(row["id"]),
            title=str(row["title"]),
            body=str(row["body"]),
            pinned=bool(row["pinned"]),
            status=str(row["status"]),
            due_at=row["due_at"],
            created_at=int(row["created_at"]),
            updated_at=int(row["updated_at"]),
            opened_at=int(row["opened_at"]),
            deleted_at=row["deleted_at"],
            archived_at=row["archived_at"],
            canvas_x=float(row["canvas_x"]) if row["canvas_x"] is not None else None,
            canvas_y=float(row["canvas_y"]) if row["canvas_y"] is not None else None,
            tags=tags,
        )


@dataclass(slots=True)
class Tag:
    id: int
    name: str
    count: int = 0


@dataclass(slots=True)
class HistoryEntry:
    id: int
    note_id: int
    title: str
    body: str
    saved_at: int


@dataclass(slots=True)
class NoteLink:
    target_title: str
    target_id: int | None
    direction: str = "out"
    title: str = ""
    note_id: int | None = None

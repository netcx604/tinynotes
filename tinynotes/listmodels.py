"""List models and filtering proxies for QML."""

from __future__ import annotations

import time
from typing import Iterable

from PySide6.QtCore import Property, QAbstractListModel, QByteArray, QModelIndex, QSortFilterProxyModel, Qt, Signal

from . import markdown
from .models import Note


class NoteRoles:
    Id = Qt.ItemDataRole.UserRole + 1
    Title = Id + 1
    Preview = Id + 2
    Pinned = Id + 3
    Status = Id + 4
    DueAt = Id + 5
    DueLabel = Id + 6
    HasDue = Id + 7
    UpdatedAt = Id + 8
    UpdatedLabel = Id + 9
    Tags = Id + 10
    Trashed = Id + 11
    Archived = Id + 12
    Words = Id + 13
    CreatedAt = Id + 14
    Body = Id + 15
    CanvasX = Id + 16
    CanvasY = Id + 17


def _label(timestamp: int | None) -> str:
    if not timestamp:
        return ""
    return time.strftime("%d.%m.%Y", time.localtime(int(timestamp)))


class NoteListModel(QAbstractListModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._notes: list[Note] = []

    def roleNames(self) -> dict[int, QByteArray]:  # noqa: N802
        names = {
            NoteRoles.Id: "noteId",
            NoteRoles.Title: "title",
            NoteRoles.Preview: "preview",
            NoteRoles.Pinned: "pinned",
            NoteRoles.Status: "status",
            NoteRoles.DueAt: "dueAt",
            NoteRoles.DueLabel: "dueLabel",
            NoteRoles.HasDue: "hasDue",
            NoteRoles.UpdatedAt: "updatedAt",
            NoteRoles.UpdatedLabel: "updatedLabel",
            NoteRoles.Tags: "tagNames",
            NoteRoles.Trashed: "trashed",
            NoteRoles.Archived: "archived",
            NoteRoles.Words: "wordCount",
            NoteRoles.CreatedAt: "createdAt",
            NoteRoles.Body: "body",
            NoteRoles.CanvasX: "canvasX",
            NoteRoles.CanvasY: "canvasY",
        }
        return {role: QByteArray(name.encode("utf-8")) for role, name in names.items()}

    def rowCount(self, parent=QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self._notes)

    def data(self, index: QModelIndex, role: int = 0):
        if not index.isValid() or not (0 <= index.row() < len(self._notes)):
            return None
        note = self._notes[index.row()]
        if role == NoteRoles.Id:
            return note.id
        if role == NoteRoles.Title:
            return note.title
        if role == NoteRoles.Preview:
            return markdown.preview(note.body)
        if role == NoteRoles.Pinned:
            return note.pinned
        if role == NoteRoles.Status:
            return note.status
        if role == NoteRoles.DueAt:
            return int(note.due_at or 0)
        if role == NoteRoles.DueLabel:
            return _label(note.due_at)
        if role == NoteRoles.HasDue:
            return note.due_at is not None
        if role == NoteRoles.UpdatedAt:
            return note.updated_at
        if role == NoteRoles.UpdatedLabel:
            return _label(note.updated_at)
        if role == NoteRoles.Tags:
            return list(note.tags)
        if role == NoteRoles.Trashed:
            return note.in_trash
        if role == NoteRoles.Archived:
            return note.archived
        if role == NoteRoles.Words:
            return markdown.count_words(note.body)
        if role == NoteRoles.CreatedAt:
            return note.created_at
        if role == NoteRoles.Body:
            return note.body
        if role == NoteRoles.CanvasX:
            return float(note.canvas_x if note.canvas_x is not None else 0.5)
        if role == NoteRoles.CanvasY:
            return float(note.canvas_y if note.canvas_y is not None else 0.5)
        return None

    def set_notes(self, notes: Iterable[Note]) -> None:
        self.beginResetModel()
        self._notes = list(notes)
        self.endResetModel()

    def update_note(self, note: Note) -> None:
        for row, current in enumerate(self._notes):
            if current.id == note.id:
                self._notes[row] = note
                index = self.index(row, 0)
                self.dataChanged.emit(index, index)
                return

    def note_at(self, row: int) -> Note | None:
        if 0 <= row < len(self._notes):
            return self._notes[row]
        return None

    def row_for_id(self, note_id: int) -> int:
        for row, note in enumerate(self._notes):
            if note.id == note_id:
                return row
        return -1

    def positions(self) -> dict[str, dict[str, float]]:
        return {
            str(note.id): {
                "x": float(note.canvas_x if note.canvas_x is not None else 0.5),
                "y": float(note.canvas_y if note.canvas_y is not None else 0.5),
            }
            for note in self._notes
        }


class NoteFilterProxy(QSortFilterProxyModel):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._status: str = ""
        self._due_from: int = 0
        self._due_to: int = 0

    def set_status(self, status: str) -> None:
        if status == self._status:
            return
        try:
            self.beginFilterChange()
            self._status = status
            self.endFilterChange(QSortFilterProxyModel.Direction.Rows)
        except AttributeError:  # pragma: no cover - Qt < 6.9
            self._status = status
            self.invalidateFilter()

    def set_due_range(self, start: int, end: int) -> None:
        try:
            self.beginFilterChange()
            self._due_from, self._due_to = int(start), int(end)
            self.endFilterChange(QSortFilterProxyModel.Direction.Rows)
        except AttributeError:  # pragma: no cover - Qt < 6.9
            self._due_from, self._due_to = int(start), int(end)
            self.invalidateFilter()

    def filterAcceptsRow(self, row: int, parent: QModelIndex) -> bool:  # noqa: N802
        model = self.sourceModel()
        index = model.index(row, 0, parent)
        if not index.isValid():
            return False
        if self._status and model.data(index, NoteRoles.Status) != self._status:
            return False
        if self._due_from:
            due = int(model.data(index, NoteRoles.DueAt) or 0)
            if not (self._due_from <= due <= self._due_to):
                return False
        return True


class DictModel(QAbstractListModel):
    """Small generic model for tags, links, history and the command palette."""

    countChanged = Signal()

    def __init__(self, names: list[str], parent=None) -> None:
        super().__init__(parent)
        self._names = names
        self._roles = {Qt.ItemDataRole.UserRole + 1 + i: name for i, name in enumerate(names)}
        self._rows: list[dict] = []

    def roleNames(self) -> dict[int, QByteArray]:  # noqa: N802
        return {role: QByteArray(name.encode("utf-8")) for role, name in self._roles.items()}

    def rowCount(self, parent=QModelIndex()) -> int:  # noqa: N802
        return 0 if parent.isValid() else len(self._rows)

    def data(self, index: QModelIndex, role: int = 0):
        if not index.isValid() or not (0 <= index.row() < len(self._rows)):
            return None
        name = self._roles.get(role)
        if name is None:
            return None
        return self._rows[index.row()].get(name)

    def set_rows(self, rows: Iterable[dict]) -> None:
        self.beginResetModel()
        self._rows = list(rows)
        self.endResetModel()
        self.countChanged.emit()

    @Property(int, notify=countChanged)
    def count(self) -> int:
        return len(self._rows)

    def rows(self) -> list[dict]:
        return list(self._rows)

    def row(self, index: int) -> dict | None:
        if 0 <= index < len(self._rows):
            return self._rows[index]
        return None

"""The bridge between SQLite and QML.

QML never touches the database.  It calls slots on ``App`` and renders the
models that this controller keeps in sync.
"""

from __future__ import annotations

import calendar as calendar_module
import datetime as dt
import math
import re
import time
from pathlib import Path
from typing import Iterable

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot
from PySide6.QtWidgets import QFileDialog

from . import markdown
from .markdown_guide import guide as markdown_guide
from .database import Database
from .models import Note
from .graph import GraphService
from .highlighter import NoteHighlighter
from .listmodels import DictModel, NoteFilterProxy, NoteListModel
from .settings import ACCENTS, THEMES, Settings
from .strings import LANGUAGES, Strings
from .theme import Theme

SAVE_DELAY = 650
SEARCH_DELAY = 160
PALETTE_NOTE_LIMIT = 9


class AppController(QObject):
    currentChanged = Signal()
    metaChanged = Signal()
    stateChanged = Signal()
    prefsChanged = Signal()
    countsChanged = Signal()
    viewChanged = Signal()
    modeChanged = Signal()
    calendarChanged = Signal()
    paletteChanged = Signal()
    canvasChanged = Signal()

    toast = Signal(str, str, str, int)
    titleCorrected = Signal(str)
    focusTitleRequested = Signal()
    focusEditorRequested = Signal()

    openQuickCapture = Signal()
    openSettingsDialog = Signal()
    openAboutDialog = Signal()
    openShortcutsDialog = Signal()
    openHistoryDialog = Signal()
    openMarkdownHelpDialog = Signal()
    requestTrashCurrent = Signal()

    def __init__(
        self,
        db: Database,
        settings: Settings,
        settings_path: Path,
        strings: Strings,
        theme: Theme,
        graph: GraphService,
        encrypted: bool = False,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self.db = db
        self.settings = settings
        self.settings_path = settings_path
        self.strings = strings
        self.theme = theme
        self.graph = graph
        self._encrypted = bool(encrypted)

        self.library = NoteListModel(self)
        self.notes_proxy = NoteFilterProxy(self)
        self.notes_proxy.setSourceModel(self.library)
        self.idea_proxy = NoteFilterProxy(self)
        self.idea_proxy.setSourceModel(self.library)
        self.idea_proxy.set_status("idea")
        self.doing_proxy = NoteFilterProxy(self)
        self.doing_proxy.setSourceModel(self.library)
        self.doing_proxy.set_status("doing")
        self.done_proxy = NoteFilterProxy(self)
        self.done_proxy.setSourceModel(self.library)
        self.done_proxy.set_status("done")
        self.calendar_proxy = NoteFilterProxy(self)
        self.calendar_proxy.setSourceModel(self.library)

        self.tags = DictModel(["tagId", "name", "count"], self)
        self.links = DictModel(["title", "targetId", "exists"], self)
        self.backlinks = DictModel(["title", "targetId", "exists"], self)
        self.history = DictModel(["id", "title", "label", "preview"], self)
        self.palette = DictModel(
            ["kind", "section", "title", "subtitle", "icon", "action", "noteId", "shortcut"], self
        )
        self.day_notes = DictModel(
            ["noteId", "title", "preview", "dueLabel", "status", "pinned"], self
        )

        self._current: Note | None = None
        self._current_id = 0
        self._mode = "active"
        self._view = settings.view
        self._filter_tag = ""
        self._search = ""
        self._dirty = False
        self._save_state = "saved"
        self._pending_title = ""
        self._pending_body = ""
        self._closed = False
        self._calendar_year, self._calendar_month = dt.date.today().year, dt.date.today().month
        self._selected_day = 0
        self._last_counts: dict[str, int] = {}
        self._visible_count = 0
        self._due_days: dict[str, int] = {}
        self._highlighter = None

        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.setInterval(SAVE_DELAY)
        self._save_timer.timeout.connect(self._flush_save)

        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(SEARCH_DELAY)
        self._search_timer.timeout.connect(self._refresh_library)

        self._load_startup()

    # ---------------------------------------------------------------- startup

    CARD_W_NORM = 0.215
    CARD_H_NORM = 0.235

    @staticmethod
    def _spiral_position(index: int) -> tuple[float, float]:
        angle = -1.15 + index * 2.399963229728653
        radius = 0.10 + 0.035 * math.sqrt(index + 1)
        return (
            max(0.13, min(0.87, 0.5 + radius * math.cos(angle))),
            max(0.19, min(0.81, 0.5 + radius * math.sin(angle) * 0.78)),
        )

    def _free_position(self, existing: list[tuple[float, float]]) -> tuple[float, float]:
        for index in range(240):
            x, y = self._spiral_position(index)
            if all(
                abs(x - ex) >= self.CARD_W_NORM or abs(y - ey) >= self.CARD_H_NORM
                for ex, ey in existing
            ):
                return x, y
        return self._spiral_position(len(existing))

    def _existing_positions(self) -> list[tuple[float, float]]:
        notes = (
            self.db.list_notes()
            + self.db.list_notes(archived=True)
            + self.db.list_notes(trash=True)
        )
        return [
            (float(note.canvas_x), float(note.canvas_y))
            for note in notes
            if note.canvas_x is not None and note.canvas_y is not None
        ]

    def _next_canvas_position(self) -> tuple[float, float]:
        return self._free_position(self._existing_positions())

    def _ensure_canvas_layout(self) -> None:
        notes = (
            self.db.list_notes()
            + self.db.list_notes(archived=True)
            + self.db.list_notes(trash=True)
        )
        existing = [
            (float(note.canvas_x), float(note.canvas_y))
            for note in notes
            if note.canvas_x is not None and note.canvas_y is not None
        ]
        for note in notes:
            if note.canvas_x is None or note.canvas_y is None:
                x, y = self._free_position(existing)
                existing.append((x, y))
                self.db.set_canvas_position(note.id, x, y)

    def _load_startup(self) -> None:
        self._ensure_canvas_layout()
        notes = self.db.list_notes()
        if notes:
            note = notes[0]
        else:
            x, y = self._next_canvas_position()
            note = self.db.create_note(self._default_title(), canvas_x=x, canvas_y=y)
        last = self.db.get_note(self.settings.last_note_id) if self.settings.last_note_id else None
        if last is not None:
            note = last
        self._mode = "trash" if note.in_trash else ("archive" if note.archived else "active")
        if self._mode != "active":
            self._view = "notes"
        self._set_current(note)
        self.db.touch_opened(note.id)
        self.settings.last_note_id = note.id
        self._reload_all()

    def _default_title(self) -> str:
        base = "Notiz" if self.strings.language == "de" else "Note"
        existing = {note.title.casefold() for note in self.db.list_notes()}
        number = 1
        while f"{base} {number}".casefold() in existing:
            number += 1
        return f"{base} {number}"

    # ------------------------------------------------------------- properties

    def _current_map(self) -> dict:
        note = self._current
        if note is None:
            return {}
        return {
            "id": note.id,
            "title": note.title,
            "body": note.body,
            "pinned": note.pinned,
            "status": note.status,
            "dueAt": int(note.due_at or 0),
            "dueLabel": self._date_label(note.due_at),
            "createdAt": note.created_at,
            "updatedAt": note.updated_at,
            "createdLabel": self._date_label(note.created_at),
            "updatedLabel": self._date_label(note.updated_at),
            "trashed": note.in_trash,
            "archived": note.archived,
            "tags": list(note.tags),
            "wordCount": markdown.count_words(note.body),
        }

    def _meta_map(self) -> dict:
        data = self._current_map()
        data.pop("body", None)
        return data

    @Property("QVariantMap", notify=currentChanged)
    def currentNote(self) -> dict:  # noqa: N802
        return self._current_map()

    @Property("QVariantMap", notify=metaChanged)
    def currentMeta(self) -> dict:  # noqa: N802
        return self._meta_map()

    @Property(int, notify=currentChanged)
    def currentNoteId(self) -> int:  # noqa: N802
        return self._current_id

    @Property(bool, notify=currentChanged)
    def hasNote(self) -> bool:  # noqa: N802
        return self._current is not None

    @Property(bool, constant=True)
    def encrypted(self) -> bool:
        return self._encrypted

    @Property(bool, notify=stateChanged)
    def editable(self) -> bool:
        return self._current is not None and not self._current.in_trash

    @Property(bool, notify=stateChanged)
    def dirty(self) -> bool:
        return self._dirty

    @Property(str, notify=stateChanged)
    def saveState(self) -> str:  # noqa: N802
        return self._save_state

    @Property(str, notify=viewChanged)
    def view(self) -> str:
        return self._view

    @Property(str, notify=modeChanged)
    def mode(self) -> str:
        return self._mode

    @Property("QVariantMap", notify=canvasChanged)
    def canvasPositions(self) -> dict:  # noqa: N802
        return self.library.positions()

    @Property(str, notify=prefsChanged)
    def search(self) -> str:
        return self._search

    @Property(str, notify=prefsChanged)
    def filterTag(self) -> str:  # noqa: N802
        return self._filter_tag

    @Property("QVariantMap", notify=countsChanged)
    def counts(self) -> dict:
        return self._last_counts

    @Property(int, notify=countsChanged)
    def visibleCount(self) -> int:  # noqa: N802
        return self._visible_count

    @Property("QVariantMap", notify=prefsChanged)
    def prefs(self) -> dict:
        return {
            "language": self.settings.language,
            "theme": self.settings.theme,
            "accent": self.settings.accent,
            "fontSize": self.settings.font_size,
            "sort": self.settings.sort,
            "confirmations": self.settings.confirmations,
            "inspector": self.settings.inspector_open,
            "preview": self.settings.show_preview,
            "zen": self.settings.zen,
            "languages": LANGUAGES,
            "accents": list(ACCENTS),
            "themes": list(THEMES),
        }

    @Property(str, notify=prefsChanged)
    def aboutText(self) -> str:  # noqa: N802
        return self.strings.format("about_body", path=str(self.db.path))

    @Property(str, constant=True)
    def version(self) -> str:
        from . import __version__

        return __version__

    @Property(bool, notify=prefsChanged)
    def zen(self) -> bool:
        return self.settings.zen

    @Property(bool, notify=prefsChanged)
    def inspectorOpen(self) -> bool:  # noqa: N802
        return self.settings.inspector_open

    @Property(bool, notify=prefsChanged)
    def showPreview(self) -> bool:  # noqa: N802
        return self.settings.show_preview

    @Property(int, notify=calendarChanged)
    def calendarYear(self) -> int:  # noqa: N802
        return self._calendar_year

    @Property(int, notify=calendarChanged)
    def calendarMonth(self) -> int:  # noqa: N802
        return self._calendar_month

    @Property(str, notify=calendarChanged)
    def calendarLabel(self) -> str:  # noqa: N802
        months = self.strings.text["months"]
        return f"{months[self._calendar_month - 1]} {self._calendar_year}"

    @Property(int, notify=calendarChanged)
    def selectedDay(self) -> int:  # noqa: N802
        return self._selected_day

    @Property("QVariantMap", notify=calendarChanged)
    def dueDays(self) -> dict:  # noqa: N802
        return self._due_days

    # ---------------------------------------------------------------- reload

    def _reload_all(self) -> None:
        self._refresh_library()
        self._refresh_counts()
        self._refresh_tags()
        self._refresh_graph()
        self._refresh_calendar()
        self._refresh_palette("")

    def _refresh_library(self) -> None:
        notes = self.db.list_notes(
            self._search,
            trash=self._mode == "trash",
            archived=self._mode == "archive",
            tag=self._filter_tag or None,
            sort=self.settings.sort,
        )
        self.library.set_notes(notes)
        self._visible_count = self.library.rowCount()
        self.countsChanged.emit()
        self._refresh_calendar()

    def _refresh_counts(self) -> None:
        by_status = self.db.count_by_status()
        counts = {
            "active": self.db.count(),
            "archived": self.db.count(archived=True),
            "trash": self.db.count(trash=True),
            "idea": by_status.get("idea", 0),
            "doing": by_status.get("doing", 0),
            "done": by_status.get("done", 0),
        }
        self._last_counts = counts
        self.countsChanged.emit()

    def _refresh_tags(self) -> None:
        self.tags.set_rows(
            [
                {"tagId": tag.id, "name": tag.name, "count": tag.count}
                for tag in self.db.list_tags()
            ]
        )

    def _refresh_graph(self) -> None:
        self.graph.update(self.db.graph(), focus_id=self._current_id)

    def _refresh_calendar(self) -> None:
        start, end = self._month_range()
        self.calendar_proxy.set_due_range(start, end)
        counts: dict[str, int] = {}
        for note in self.db.list_notes(self._search, due_from=start, due_to=end):
            if note.due_at:
                day = str(time.localtime(note.due_at).tm_mday)
                counts[day] = counts.get(day, 0) + 1
        self._due_days = counts
        self._refresh_day_notes()
        self.calendarChanged.emit()

    def _refresh_current_meta(self) -> None:
        self.metaChanged.emit()

    def _update_current_aux(self) -> None:
        if self._current is None:
            self.links.set_rows([])
            self.backlinks.set_rows([])
            self.history.set_rows([])
            return
        self.links.set_rows(self.db.outgoing_links(self._current.id))
        self.backlinks.set_rows(self.db.backlinks(self._current.id))
        self._refresh_history_model()

    def _refresh_history_model(self) -> None:
        if self._current is None:
            self.history.set_rows([])
            return
        rows = []
        for entry in self.db.history_for(self._current.id):
            rows.append(
                {
                    "id": entry.id,
                    "title": entry.title,
                    "label": time.strftime("%d.%m.%Y · %H:%M", time.localtime(entry.saved_at)),
                    "preview": markdown.preview(entry.body, 110),
                }
            )
        self.history.set_rows(rows)

    # ----------------------------------------------------------------- notes

    def _set_current(self, note) -> None:
        self._current = note
        self._current_id = note.id if note else 0
        self._pending_title = note.title if note else ""
        self._pending_body = note.body if note else ""
        self._dirty = False
        self._save_state = "saved"
        self.currentChanged.emit()
        self.metaChanged.emit()
        self.stateChanged.emit()
        self._update_current_aux()

    def _flush_before_switch(self) -> None:
        if self._dirty:
            self.saveNow()

    def _clear_filters(self) -> None:
        if self._search or self._filter_tag:
            self._search = ""
            self._filter_tag = ""
            self.prefsChanged.emit()

    @Slot(int)
    def openNote(self, note_id: int) -> None:  # noqa: N802
        self._flush_before_switch()
        note = self.db.get_note(note_id)
        if note is None:
            return
        new_mode = "trash" if note.in_trash else ("archive" if note.archived else "active")
        mode_changed = new_mode != self._mode
        if mode_changed:
            self._mode = new_mode
            self.modeChanged.emit()
            self._refresh_library()
        self._set_current(note)
        self._refresh_graph()
        self.db.touch_opened(note.id)
        self.settings.last_note_id = note.id
        self._save_settings()
        self.focusEditorRequested.emit()

    @Slot(float, float)
    def newNoteAt(self, x: float, y: float) -> None:  # noqa: N802
        self._flush_before_switch()
        self._clear_filters()
        if self._mode != "active":
            self._mode = "active"
            self.modeChanged.emit()
        note = self.db.create_note(
            self._default_title(),
            "",
            canvas_x=max(0.03, min(0.97, float(x))),
            canvas_y=max(0.05, min(0.95, float(y))),
        )
        self._reload_all()
        self.openNote(note.id)

    @Slot()
    def arrangeNotes(self) -> None:  # noqa: N802
        notes = (
            self.db.list_notes()
            + self.db.list_notes(archived=True)
            + self.db.list_notes(trash=True)
        )
        existing: list[tuple[float, float]] = []
        for note in notes:
            x, y = self._free_position(existing)
            existing.append((x, y))
            self.db.set_canvas_position(note.id, x, y)
        self._reload_all()
        self.canvasChanged.emit()

    @Slot(int)
    def selectNote(self, note_id: int) -> None:  # noqa: N802
        note = self.db.get_note(note_id)
        if note is None:
            return
        self._set_current(note)
        self._refresh_graph()
        self.db.touch_opened(note_id)
        self.settings.last_note_id = note_id
        self._save_settings()

    @Slot(str)
    def openWikiLink(self, title: str) -> None:  # noqa: N802
        note = self.db.get_by_title(title)
        if note is None:
            note = self.db.create_note(title, "")
            self._reload_all()
        self.openNote(note.id)

    @Slot(int)
    def openLink(self, target_id: int) -> None:  # noqa: N802
        if target_id:
            self.openNote(int(target_id))

    @Slot(str)
    def newNote(self, status: str = "idea") -> None:  # noqa: N802
        self._flush_before_switch()
        self._clear_filters()
        if self._mode != "active":
            self._mode = "active"
            self.modeChanged.emit()
        x, y = self._next_canvas_position()
        note = self.db.create_note(
            self._default_title(),
            "",
            status=status if status in ("idea", "doing", "done") else "idea",
            canvas_x=x,
            canvas_y=y,
        )
        self._set_current(note)
        self.db.touch_opened(note.id)
        self.settings.last_note_id = note.id
        self._save_settings()
        self._reload_all()
        self.focusTitleRequested.emit()

    @Slot()
    def newNoteHere(self) -> None:  # noqa: N802
        self.newNote("idea")

    @Slot()
    def createMarkdownGuide(self) -> None:  # noqa: N802
        """Open the editable Markdown reference note (create it once)."""
        title, body = markdown_guide(self.strings.language)
        self._flush_before_switch()
        self._clear_filters()
        if self._mode != "active":
            self._mode = "active"
            self.modeChanged.emit()
        guide_id = self.db.meta_get("markdown_guide_id")
        if guide_id:
            try:
                existing = self.db.get_note(int(guide_id))
            except ValueError:
                existing = None
            if existing is not None and not existing.in_trash:
                if existing.archived:
                    self.db.set_archived(existing.id, False)
                self.openNote(existing.id)
                return
        existing = self.db.get_by_title(title)
        if existing is not None:
            if existing.archived:
                self.db.set_archived(existing.id, False)
            self.db.meta_set("markdown_guide_id", str(existing.id))
            self.openNote(existing.id)
            return
        x, y = self._next_canvas_position()
        tags = ("markdown", "hilfe") if self.strings.language == "de" else ("markdown", "help")
        note = self.db.create_note(
            title,
            body,
            tags=tags,
            canvas_x=x,
            canvas_y=y,
        )
        self.db.meta_set("markdown_guide_id", str(note.id))
        self._reload_all()
        self.openNote(note.id)

    @Slot(str, str, str)
    def quickCapture(self, title: str, body: str, tags: str) -> None:  # noqa: N802
        self._clear_filters()
        clean_tags = [part.strip() for part in re.split(r"[,#]", tags) if part.strip()]
        x, y = self._next_canvas_position()
        note = self.db.create_note(
            title.strip() or self._default_title(), body, tags=clean_tags, canvas_x=x, canvas_y=y
        )
        self.openNote(note.id)
        self._reload_all()

    @Slot(str, str)
    def saveDraft(self, title: str, body: str) -> None:  # noqa: N802
        if self._current is None or not self.editable:
            return
        if title == self._pending_title and body == self._pending_body and not self._dirty:
            return
        self._pending_title = title
        self._pending_body = body
        if title == self._current.title and body == self._current.body:
            self._dirty = False
            self._save_state = "saved"
            self.stateChanged.emit()
            return
        self._dirty = True
        self._save_state = "saving"
        self.stateChanged.emit()
        self._save_timer.start()

    @Slot()
    def saveNow(self) -> None:  # noqa: N802
        self._save_timer.stop()
        self._flush_save()

    def _flush_save(self) -> None:
        if self._current is None or not self._dirty:
            return
        if not self.editable:
            return
        old_title = self._current.title
        try:
            updated = self.db.update_note(
                self._current.id, self._pending_title, self._pending_body
            )
        except Exception as error:  # noqa: BLE001 - surfaced to the user
            self._save_state = "error"
            self.stateChanged.emit()
            self.toast.emit(str(error), "", "", 0)
            return
        self._current = updated
        self._pending_title = updated.title
        self._pending_body = updated.body
        self._dirty = False
        self._save_state = "saved"
        self.stateChanged.emit()
        self.library.update_note(updated)
        if updated.title != old_title:
            self.titleCorrected.emit(updated.title)
        self._refresh_graph()
        self._update_current_aux()
        self.metaChanged.emit()

    @Slot()
    def togglePin(self) -> None:  # noqa: N802
        if self._current is None:
            return
        self.db.set_pinned(self._current.id, not self._current.pinned)
        self._reload_current()
        self._refresh_library()

    @Slot(int)
    def togglePinFor(self, note_id: int) -> None:  # noqa: N802
        note = self.db.get_note(note_id)
        if note is None or note.in_trash:
            return
        self.db.set_pinned(note_id, not note.pinned)
        if self._current and self._current.id == note_id:
            self._reload_current()
        self._refresh_library()

    @Slot(str)
    def setStatus(self, status: str) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash or status not in ("idea", "doing", "done"):
            return
        self.db.set_status(self._current.id, status)
        self._reload_current()
        self._refresh_library()
        self._refresh_counts()

    @Slot(int, str)
    def setStatusFor(self, note_id: int, status: str) -> None:  # noqa: N802
        note = self.db.get_note(note_id)
        if note is None or note.in_trash or status not in ("idea", "doing", "done"):
            return
        self.db.set_status(note_id, status)
        if self._current and self._current.id == note_id:
            self._reload_current()
        self._refresh_library()
        self._refresh_counts()

    @Slot(int)
    def setDue(self, timestamp: int) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash:
            return
        self.db.set_due(self._current.id, int(timestamp) or None)
        self._reload_current()
        self._refresh_calendar()
        self._refresh_library()

    @Slot(int)
    def setDueInDays(self, days: int) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash:
            return
        target = dt.date.today() + dt.timedelta(days=int(days))
        stamp = int(dt.datetime(target.year, target.month, target.day).timestamp())
        self.db.set_due(self._current.id, stamp)
        self._reload_current()
        self._refresh_calendar()
        self._refresh_library()

    @Slot(str)
    def addTag(self, name: str) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash or not name.strip():
            return
        self.db.add_tag(self._current.id, name)
        self._reload_current()
        self._refresh_tags()
        self._refresh_library()
        self._refresh_counts()

    @Slot(str)
    def removeTag(self, name: str) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash:
            return
        self.db.remove_tag(self._current.id, name)
        self._reload_current()
        self._refresh_tags()
        self._refresh_library()
        self._refresh_counts()

    @Slot(str)
    def addLink(self, title: str) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash or not title.strip():
            return
        body = self._current.body.rstrip()
        if body:
            body += "\n\n"
        body += f"[[{title.strip()}]]"
        self._pending_body = body
        self._dirty = True
        self._save_state = "saving"
        self.stateChanged.emit()
        self._flush_save()
        self._refresh_current_aux()

    @Slot(str)
    def removeLink(self, title: str) -> None:  # noqa: N802
        if self._current is None or self._current.in_trash:
            return
        body = re.sub(
            r"\[\[" + re.escape(title) + r"\]\]", "", self._current.body, flags=re.IGNORECASE
        )
        self._pending_body = body
        self._dirty = True
        self._save_state = "saving"
        self.stateChanged.emit()
        self._flush_save()
        self._refresh_current_aux()

    @Slot()
    def archiveCurrent(self) -> None:  # noqa: N802
        if self._current is None:
            return
        note_id = self._current.id
        self._flush_before_switch()
        self.db.set_archived(note_id, True)
        self._clear_current()
        self._reload_all()
        self.toast.emit(
            self.strings.format("toast_archived"), self.strings.format("undo"), "unarchive", note_id
        )

    @Slot(int)
    def archiveNote(self, note_id: int) -> None:  # noqa: N802
        if self._current and self._current.id == note_id:
            self._flush_before_switch()
        self.db.set_archived(note_id, True)
        if self._current and self._current.id == note_id:
            self._clear_current()
        self._reload_all()
        self.toast.emit(
            self.strings.format("toast_archived"), self.strings.format("undo"), "unarchive", note_id
        )

    @Slot(int)
    def unarchiveNote(self, note_id: int) -> None:  # noqa: N802
        self.db.set_archived(note_id, False)
        self._reload_all()
        self.openNote(note_id)

    @Slot(int)
    def trashNote(self, note_id: int) -> None:  # noqa: N802
        if self._current and self._current.id == note_id:
            self._flush_before_switch()
        self.db.move_to_trash(note_id)
        if self._current and self._current.id == note_id:
            self._clear_current()
        self._reload_all()
        self.toast.emit(
            self.strings.format("toast_trashed"), self.strings.format("undo"), "restore", note_id
        )

    @Slot()
    def trashCurrent(self) -> None:  # noqa: N802
        if self._current:
            self.trashNote(self._current.id)

    @Slot(int)
    def restoreNote(self, note_id: int) -> None:  # noqa: N802
        try:
            note = self.db.restore(note_id)
        except KeyError:
            return
        self._reload_all()
        self.openNote(note.id)
        self.toast.emit(self.strings.format("toast_restored"), "", "", 0)

    @Slot(int)
    def deleteForever(self, note_id: int) -> None:  # noqa: N802
        if self._current and self._current.id == note_id:
            self._clear_current()
        self.db.delete_forever(note_id)
        self._reload_all()

    @Slot()
    def emptyTrash(self) -> None:  # noqa: N802
        self.db.empty_trash()
        self._clear_current()
        self._reload_all()

    @Slot(int)
    def duplicateNote(self, note_id: int) -> None:  # noqa: N802
        copy = self.db.duplicate_note(note_id)
        self._reload_all()
        self.openNote(copy.id)

    @Slot()
    def duplicateCurrent(self) -> None:  # noqa: N802
        if self._current is not None:
            self.duplicateNote(self._current.id)

    @Slot()
    def exportCurrent(self) -> None:  # noqa: N802
        if self._current is None:
            return
        note = self._current
        default = Path.home() / f"{self._safe_filename(note.title)}.md"
        path, _ = QFileDialog.getSaveFileName(
            None, self.strings.format("export_dialog"), str(default), "Markdown (*.md)"
        )
        if not path:
            return
        due = time.strftime("%Y-%m-%d", time.localtime(note.due_at)) if note.due_at else ""
        frontmatter = (
            "---\n"
            f"title: {note.title}\n"
            f"status: {note.status}\n"
            f"tags: {', '.join(note.tags)}\n"
            f"due: {due}\n"
            f"created: {time.strftime('%Y-%m-%d %H:%M', time.localtime(note.created_at))}\n"
            "---\n\n"
        )
        try:
            Path(path).write_text(frontmatter + note.body + "\n", encoding="utf-8")
        except OSError as error:
            self.toast.emit(self.strings.format("export_failed", error=str(error)), "", "", 0)
            return
        self.toast.emit(self.strings.format("toast_exported", path=path), "", "", 0)

    @Slot()
    def showHistory(self) -> None:  # noqa: N802
        self._refresh_history_model()
        self.openHistoryDialog.emit()

    @Slot(int)
    def restoreHistory(self, entry_id: int) -> None:  # noqa: N802
        try:
            note = self.db.restore_history(entry_id)
        except KeyError:
            return
        self._set_current(note)
        self.library.update_note(note)
        self._refresh_history_model()
        self._refresh_graph()
        self.metaChanged.emit()

    def _reload_current(self) -> None:
        if self._current is None:
            return
        note = self.db.get_note(self._current.id)
        if note is None:
            self._clear_current()
            return
        self._current = note
        self.metaChanged.emit()
        self._update_current_aux()

    def _clear_current(self) -> None:
        self._current = None
        self._current_id = 0
        self._dirty = False
        self._save_state = "saved"
        self.settings.last_note_id = 0
        self.currentChanged.emit()
        self.metaChanged.emit()
        self.stateChanged.emit()
        self._update_current_aux()

    # ------------------------------------------------------------ navigation

    @Slot(int, float, float)
    def setCanvasPosition(self, note_id: int, x: float, y: float) -> None:  # noqa: N802
        self.db.set_canvas_position(note_id, x, y)
        note = self.db.get_note(note_id)
        if note is not None:
            self.library.update_note(note)
        self.canvasChanged.emit()

    @Slot(str)
    def setSearch(self, text: str) -> None:  # noqa: N802
        self._search = text
        self.prefsChanged.emit()
        self._search_timer.start()

    @Slot(str)
    def setFilterTag(self, name: str) -> None:  # noqa: N802
        self._filter_tag = "" if name == self._filter_tag else name
        self.prefsChanged.emit()
        self._refresh_library()

    @Slot(str)
    def clearFilter(self) -> None:  # noqa: N802
        self._filter_tag = ""
        self._search = ""
        self.prefsChanged.emit()
        self._refresh_library()

    @Slot(str)
    def setView(self, view: str) -> None:  # noqa: N802
        if view not in ("notes", "board", "calendar", "graph"):
            return
        mode_changed = self._mode != "active"
        if mode_changed:
            self._mode = "active"
            self.modeChanged.emit()
            self._clear_current()
            self._refresh_library()
        if view == self._view:
            return
        self._view = view
        self.settings.view = view
        self._save_settings()
        self.viewChanged.emit()

    @Slot()
    def showActive(self) -> None:  # noqa: N802
        self.setMode("active")

    @Slot()
    def showArchive(self) -> None:  # noqa: N802
        self.setMode("archive")

    @Slot()
    def showTrash(self) -> None:  # noqa: N802
        self.setMode("trash")

    @Slot(str)
    def setMode(self, mode: str) -> None:  # noqa: N802
        if mode not in ("active", "archive", "trash"):
            return
        if mode == self._mode:
            return
        self._flush_before_switch()
        self._mode = mode
        self._clear_current()
        if self._view != "notes":
            self._view = "notes"
            self.settings.view = "notes"
            self.viewChanged.emit()
        self.modeChanged.emit()
        self._reload_all()

    @Slot(bool)
    def setZen(self, enabled: bool) -> None:  # noqa: N802
        self.settings.zen = bool(enabled)
        self._save_settings()
        self.prefsChanged.emit()

    @Slot()
    def toggleZen(self) -> None:  # noqa: N802
        self.setZen(not self.settings.zen)

    @Slot(bool)
    def setInspector(self, opened: bool) -> None:  # noqa: N802
        self.settings.inspector_open = bool(opened)
        self._save_settings()
        self.prefsChanged.emit()

    @Slot()
    def toggleInspector(self) -> None:  # noqa: N802
        self.setInspector(not self.settings.inspector_open)

    @Slot()
    def togglePreview(self) -> None:  # noqa: N802
        self.settings.show_preview = not self.settings.show_preview
        self._save_settings()
        self.prefsChanged.emit()

    # ------------------------------------------------------------- calendar

    def _month_range(self) -> tuple[int, int]:
        days = calendar_module.monthrange(self._calendar_year, self._calendar_month)[1]
        start = int(dt.datetime(self._calendar_year, self._calendar_month, 1).timestamp())
        end = int(dt.datetime(self._calendar_year, self._calendar_month, days, 23, 59, 59).timestamp())
        return start, end

    def _day_range(self, day: int) -> tuple[int, int]:
        start = int(dt.datetime(self._calendar_year, self._calendar_month, day).timestamp())
        end = start + 86399
        return start, end

    @Slot(int)
    def shiftMonth(self, delta: int) -> None:  # noqa: N802
        month = self._calendar_month + int(delta)
        year = self._calendar_year
        while month < 1:
            month += 12
            year -= 1
        while month > 12:
            month -= 12
            year += 1
        self._calendar_year, self._calendar_month = year, month
        self._selected_day = 0
        self.day_notes.set_rows([])
        self._refresh_calendar()

    def _refresh_day_notes(self) -> None:
        if self._selected_day < 1 or self._selected_day > 31:
            self.day_notes.set_rows([])
            return
        start, end = self._day_range(self._selected_day)
        notes = self.db.list_notes(self._search, due_from=start, due_to=end)
        self.day_notes.set_rows(
            [
                {
                    "noteId": note.id,
                    "title": note.title,
                    "preview": markdown.preview(note.body, 90),
                    "dueLabel": self._date_label(note.due_at),
                    "status": note.status,
                    "pinned": note.pinned,
                }
                for note in notes
            ]
        )

    @Slot(int)
    def selectDay(self, day: int) -> None:  # noqa: N802
        if day < 1 or day > 31:
            self._selected_day = 0
        else:
            self._selected_day = day
        self._refresh_calendar()

    @Slot()
    def selectToday(self) -> None:  # noqa: N802
        today = dt.date.today()
        self._calendar_year, self._calendar_month = today.year, today.month
        self.selectDay(today.day)

    @Slot(int)
    def newNoteOnDay(self, day: int) -> None:  # noqa: N802
        self._flush_before_switch()
        due = int(dt.datetime(self._calendar_year, self._calendar_month, max(1, min(31, day))).timestamp())
        x, y = self._next_canvas_position()
        note = self.db.create_note(self._default_title(), "", due_at=due, canvas_x=x, canvas_y=y)
        self._reload_all()
        self.openNote(note.id)
        self.focusTitleRequested.emit()

    @Slot(str, result=str)
    def renderMarkdown(self, body: str) -> str:  # noqa: N802
        return markdown.render_html(body)

    @Slot(QObject)
    def attachHighlighter(self, quick_document) -> None:  # noqa: N802
        document = quick_document.textDocument()
        self._highlighter = NoteHighlighter(document, self.theme)

    # --------------------------------------------------------------- palette

    def _palette_commands(self) -> list[dict]:
        return [
            {"kind": "command", "title": self.strings.format("cmd_new"), "subtitle": "", "icon": "file-plus-2", "action": "new", "noteId": 0, "shortcut": "Ctrl+N"},
            {"kind": "command", "title": self.strings.format("cmd_capture"), "subtitle": "", "icon": "sparkles", "action": "capture", "noteId": 0, "shortcut": "Ctrl+Shift+N"},
            {"kind": "command", "title": self.strings.format("cmd_view_notes"), "subtitle": "", "icon": "file-text", "action": "view:notes", "noteId": 0, "shortcut": "Ctrl+1"},
            {"kind": "command", "title": self.strings.format("cmd_view_board"), "subtitle": "", "icon": "columns-3", "action": "view:board", "noteId": 0, "shortcut": "Ctrl+2"},
            {"kind": "command", "title": self.strings.format("cmd_view_calendar"), "subtitle": "", "icon": "calendar-days", "action": "view:calendar", "noteId": 0, "shortcut": "Ctrl+3"},
            {"kind": "command", "title": self.strings.format("cmd_view_graph"), "subtitle": "", "icon": "network", "action": "view:graph", "noteId": 0, "shortcut": "Ctrl+4"},
            {"kind": "command", "title": self.strings.format("cmd_theme"), "subtitle": "", "icon": "sun", "action": "theme", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_zen"), "subtitle": "", "icon": "maximize-2", "action": "zen", "noteId": 0, "shortcut": "F11"},
            {"kind": "command", "title": self.strings.format("cmd_archive"), "subtitle": "", "icon": "archive", "action": "archive", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_trash"), "subtitle": "", "icon": "trash-2", "action": "trash", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_export"), "subtitle": "", "icon": "download", "action": "export", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_history"), "subtitle": "", "icon": "history", "action": "history", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_settings"), "subtitle": "", "icon": "settings", "action": "settings", "noteId": 0, "shortcut": "Ctrl+,"},
            {"kind": "command", "title": self.strings.format("cmd_markdown"), "subtitle": "", "icon": "scan-text", "action": "markdown", "noteId": 0, "shortcut": "Ctrl+Shift+M"},
            {"kind": "command", "title": self.strings.format("cmd_md_guide"), "subtitle": "", "icon": "notebook-pen", "action": "md_guide", "noteId": 0, "shortcut": "Ctrl+Shift+G"},
            {"kind": "command", "title": self.strings.format("cmd_shortcuts"), "subtitle": "", "icon": "keyboard", "action": "shortcuts", "noteId": 0, "shortcut": ""},
            {"kind": "command", "title": self.strings.format("cmd_about"), "subtitle": "", "icon": "info", "action": "about", "noteId": 0, "shortcut": ""},
        ]

    @Slot(str)
    def updatePalette(self, query: str) -> None:  # noqa: N802
        self._refresh_palette(query)

    def _refresh_palette(self, query: str) -> None:
        needle = query.strip().casefold()
        note_section = self.strings.format("palette_notes")
        command_section = self.strings.format("palette_commands")
        commands = [
            command
            for command in self._palette_commands()
            if not needle or needle in command["title"].casefold() or needle in command["subtitle"].casefold()
        ]
        notes = self.db.list_notes(query, limit=PALETTE_NOTE_LIMIT) if query.strip() else self.db.list_notes(limit=PALETTE_NOTE_LIMIT)
        note_rows: list[dict] = []
        for note in notes:
            note_rows.append(
                {
                    "kind": "note",
                    "section": note_section,
                    "title": note.title,
                    "subtitle": markdown.preview(note.body, 70),
                    "icon": "file-text",
                    "action": "open",
                    "noteId": note.id,
                    "shortcut": "",
                }
            )
        for command in commands:
            command["section"] = command_section
        rows: list[dict] = (note_rows + commands) if needle else (commands + note_rows)
        self.palette.set_rows(rows)
        self.paletteChanged.emit()

    @Slot(int)
    def runPalette(self, index: int) -> None:  # noqa: N802
        row = self.palette.row(index)
        if not row:
            return
        if row.get("kind") == "note":
            self.openNote(int(row.get("noteId") or 0))
            return
        action = str(row.get("action", ""))
        if action == "new":
            self.newNote()
        elif action == "capture":
            self.openQuickCapture.emit()
        elif action.startswith("view:"):
            self.setView(action.split(":", 1)[1])
        elif action.startswith("mode:"):
            self.setMode(action.split(":", 1)[1])
        elif action == "theme":
            order = list(THEMES)
            current = order.index(self.settings.theme) if self.settings.theme in order else 0
            self.setPreference("theme", order[(current + 1) % len(order)])
        elif action == "zen":
            self.toggleZen()
        elif action == "archive":
            self.archiveCurrent()
        elif action == "trash":
            self.requestTrashCurrent.emit()
        elif action == "export":
            self.exportCurrent()
        elif action == "history":
            self.showHistory()
        elif action == "settings":
            self.openSettingsDialog.emit()
        elif action == "markdown":
            self.openMarkdownHelpDialog.emit()
        elif action == "md_guide":
            self.createMarkdownGuide()
        elif action == "shortcuts":
            self.openShortcutsDialog.emit()
        elif action == "about":
            self.openAboutDialog.emit()

    # -------------------------------------------------------------- settings

    @Slot(str, "QVariant")
    def setPreference(self, key: str, value) -> None:  # noqa: N802
        if key == "language" and value in LANGUAGES:
            self.settings.language = str(value)
            self.strings.set_language(str(value))
        elif key == "theme" and value in THEMES:
            self.settings.theme = str(value)
            self.theme.refresh(self.settings)
        elif key == "accent" and value in ACCENTS:
            self.settings.accent = str(value)
            self.theme.refresh(self.settings)
        elif key == "fontSize":
            try:
                self.settings.font_size = int(value)
            except (TypeError, ValueError):
                return
            self.theme.refresh(self.settings)
        elif key == "sort" and value in ("updated", "title", "opened"):
            self.settings.sort = str(value)
            self._refresh_library()
        elif key == "confirmations":
            self.settings.confirmations = bool(value)
        else:
            return
        self._save_settings()
        self.prefsChanged.emit()
        self._refresh_palette("")

    @Slot()
    def cycleTheme(self) -> None:  # noqa: N802
        order = list(THEMES)
        current = order.index(self.settings.theme) if self.settings.theme in order else 0
        self.setPreference("theme", order[(current + 1) % len(order)])

    @Slot(int, int)
    def saveWindowGeometry(self, width: int, height: int) -> None:  # noqa: N802
        self.settings.window_geometry = f"{int(width)}x{int(height)}"
        self._save_settings()

    def _save_settings(self) -> None:
        try:
            self.settings.save(self.settings_path)
        except OSError:
            pass

    # --------------------------------------------------------------- helpers

    @Slot(int, str)
    def runToastAction(self, action_id: int, action: str) -> None:  # noqa: N802
        if action == "restore":
            self.restoreNote(int(action_id))
        elif action == "unarchive":
            self.unarchiveNote(int(action_id))

    def _date_label(self, timestamp: int | None) -> str:
        if not timestamp:
            return ""
        return time.strftime("%d.%m.%Y", time.localtime(int(timestamp)))

    @staticmethod
    def _safe_filename(title: str) -> str:
        cleaned = re.sub(r"[^\w\-. ]+", "", title, flags=re.UNICODE).strip()
        return cleaned[:60] or "Notiz"

    @Slot()
    def shutdown(self, *, close_db: bool = True) -> None:
        if self._closed:
            return
        self.saveNow()
        self._save_settings()
        self._closed = True
        if close_db:
            self.db.close()

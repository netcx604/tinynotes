"""One-time import of the earlier TinyNotes versions.

Two formats are understood:

* the Godot/portable build: ``notes/<Title>.txt`` with a ``[PINNED]`` header,
  ``trash/`` and ``groups.json`` (plus the even older ``notes.json``);
* the intermediate Python/Tkinter build: an SQLite database with notes and
  groups/tags.

Import only happens into a completely empty database and is recorded in the
``meta`` table so it never runs twice.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import paths
from .database import Database

LOG = logging.getLogger(__name__)
PINNED_HEADER = "[PINNED]\n"
IMPORT_MARKER = "legacy_imported"


@dataclass(slots=True)
class ImportResult:
    notes: int = 0
    sources: tuple[str, ...] = ()


def _home_portable_roots() -> list[Path]:
    home = Path.home()
    return [
        home / "TinyNotes" / "data",
        home / "TinyNotesLinux+" / "data",
        home / "TinyNotesRELEASE" / "data",
        home / "Dokumente" / "TinyNotesRELEASE" / "data",
    ]


def _portable_roots(data_dir: Path) -> list[Path]:
    candidates = [data_dir, *_home_portable_roots()]
    seen: set[Path] = set()
    roots: list[Path] = []
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            resolved = candidate
        if resolved in seen:
            continue
        seen.add(resolved)
        if (candidate / "notes").is_dir() or (candidate / "notes.json").is_file():
            roots.append(candidate)
    return roots


def import_legacy(db: Database, data_dir: Path, *, include_home: bool = True) -> ImportResult:
    if db.meta_get(IMPORT_MARKER) is not None:
        return ImportResult()
    if db.count() or db.count(trash=True):
        db.meta_set(IMPORT_MARKER, "skipped-existing-notes")
        return ImportResult()

    if include_home:
        roots = _portable_roots(data_dir)
        godot_dirs = paths.legacy_godot_dirs()
        tk_dirs = [
            directory
            for directory in paths.previous_python_dirs()
            if (directory / "tinynotes.db").is_file()
        ]
    else:
        # A USB stick should not silently pull notes from the host computer.
        roots = [data_dir] if (
            (data_dir / "notes").is_dir() or (data_dir / "notes.json").is_file()
        ) else []
        godot_dirs = []
        tk_dirs = []

    if not roots and not godot_dirs and not tk_dirs:
        return ImportResult()

    seen: set[tuple[str, str]] = set()
    total = 0
    sources: list[str] = []

    for directory in tk_dirs:
        count = _import_tk_database(db, directory, seen)
        if count:
            sources.append(str(directory))
        total += count

    for root in list(roots) + list(godot_dirs):
        count = _import_folder(db, root, seen)
        if count:
            sources.append(str(root))
        total += count

    db.meta_set(IMPORT_MARKER, datetime.now(timezone.utc).isoformat(timespec="seconds"))
    db.meta_set("legacy_sources", ",".join(sources))
    if total:
        LOG.info("Imported %d notes from %s", total, ", ".join(sources))
    return ImportResult(total, tuple(sources))


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return None


def _read_groups(path: Path) -> tuple[dict[str, str], dict[str, int]]:
    data = _read_json(path) if path.is_file() else None
    if not isinstance(data, dict):
        return {}, {}
    assignments = {
        str(key): str(value)
        for key, value in (data.get("note_groups") or {}).items()
        if str(value).strip()
    }
    opened: dict[str, int] = {}
    for key, value in (data.get("last_opened") or {}).items():
        try:
            opened[str(key)] = int(value)
        except (TypeError, ValueError):
            continue
    return assignments, opened


def _import_folder(db: Database, root: Path, seen: set[tuple[str, str]]) -> int:
    assignments, opened = _read_groups(root / "groups.json")
    count = 0
    count += _import_text_folder(db, root / "notes", False, assignments, opened, seen)
    count += _import_text_folder(db, root / "trash", True, assignments, opened, seen)
    count += _import_notes_json(db, root / "notes.json", seen)
    return count


def _import_text_folder(
    db: Database,
    folder: Path,
    deleted: bool,
    assignments: dict[str, str],
    opened: dict[str, int],
    seen: set[tuple[str, str]],
) -> int:
    if not folder.is_dir():
        return 0
    count = 0
    prefix = "trash:" if deleted else "notes:"
    for file in sorted(folder.glob("*.txt")):
        try:
            content = file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        pinned = content.startswith(PINNED_HEADER)
        body = content[len(PINNED_HEADER):] if pinned else content
        if body.strip() == "":
            continue
        title = file.stem
        key = (title.casefold(), body)
        if key in seen:
            continue
        seen.add(key)
        group = assignments.get(prefix + title, assignments.get(title, ""))
        db.import_note(
            title,
            body,
            pinned=pinned,
            tags=[group] if group else [],
            opened_at=opened.get(prefix + title, opened.get(title, 0)),
            deleted=deleted,
        )
        count += 1
    return count


def _import_notes_json(db: Database, path: Path, seen: set[tuple[str, str]]) -> int:
    data = _read_json(path) if path.is_file() else None
    if not isinstance(data, list):
        return 0
    count = 0
    for item in data:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()
        body = str(item.get("text", ""))
        if body.strip() == "":
            continue
        key = ((title or "Notiz").casefold(), body)
        if key in seen:
            continue
        seen.add(key)
        db.import_note(title or "Notiz", body)
        count += 1
    return count


def _import_tk_database(db: Database, directory: Path, seen: set[tuple[str, str]]) -> int:
    path = directory / "tinynotes.db"
    assignments, _opened = _read_groups(directory / "groups.json")
    uri = f"file:{path}?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True)
        connection.row_factory = sqlite3.Row
    except sqlite3.Error:
        return 0

    try:
        tables = {
            str(row[0])
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        if "notes" not in tables:
            return 0
        columns = {str(row["name"]) for row in connection.execute("PRAGMA table_info(notes)")}

        groups: dict[int, str] = {}
        if "groups" in tables:
            for row in connection.execute("SELECT id, name FROM groups"):
                groups[int(row["id"])] = str(row["name"])

        tags_by_note: dict[int, list[str]] = {}
        if "note_tags" in tables and "tags" in tables:
            for row in connection.execute(
                "SELECT nt.note_id, t.name FROM note_tags nt JOIN tags t ON t.id = nt.tag_id"
            ):
                tags_by_note.setdefault(int(row["note_id"]), []).append(str(row["name"]))

        count = 0
        for row in connection.execute("SELECT * FROM notes"):
            title = str(row["title"])
            body = str(row["body"])
            if body.strip() == "":
                continue
            key = (title.casefold(), body)
            if key in seen:
                continue
            seen.add(key)
            tags = tags_by_note.get(int(row["id"]), [])
            group_name = groups.get(int(row["group_id"])) if "group_id" in columns and row["group_id"] else None
            if group_name and group_name not in tags:
                tags.append(group_name)
            if not tags:
                fallback = assignments.get(f"notes:{title}") or assignments.get(title)
                if fallback:
                    tags.append(fallback)
            db.import_note(
                title,
                body,
                tags=tags,
                pinned=bool(row["pinned"]) if "pinned" in columns else False,
                status=str(row["status"]) if "status" in columns and row["status"] else "idea",
                due_at=int(row["due_at"]) if "due_at" in columns and row["due_at"] else None,
                opened_at=int(row["opened_at"]) if "opened_at" in columns and row["opened_at"] else 0,
                deleted=bool(row["deleted_at"]) if "deleted_at" in columns else False,
                archived=bool(row["archived_at"]) if "archived_at" in columns else False,
            )
            count += 1
        return count
    except sqlite3.Error as error:
        LOG.warning("Could not import %s: %s", path, error)
        return 0
    finally:
        connection.close()

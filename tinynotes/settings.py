"""User preferences stored as JSON next to the database."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, fields
from pathlib import Path

THEMES = ("system", "dark", "light")
ACCENTS = ("vermilion", "moss", "ocean", "plum", "gold")
VIEWS = ("notes", "board", "calendar", "graph")
SORTS = ("updated", "title", "opened")
FONT_SIZES = (12, 13, 14, 15, 16, 17, 18, 20, 22)


@dataclass
class Settings:
    language: str = "de"
    theme: str = "system"
    accent: str = "vermilion"
    font_size: int = 15
    view: str = "notes"
    inspector_open: bool = False
    show_preview: bool = False
    sort: str = "updated"
    confirmations: bool = True
    last_note_id: int = 0
    window_geometry: str = ""
    list_width: int = 340
    zen: bool = False

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(asdict(self), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        os.replace(temporary, path)

    @classmethod
    def load(cls, path: Path) -> "Settings":
        settings = cls()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return settings
        if not isinstance(raw, dict):
            return settings
        for field in fields(cls):
            if field.name not in raw:
                continue
            value = raw[field.name]
            default = getattr(settings, field.name)
            if isinstance(default, bool):
                setattr(settings, field.name, bool(value))
            elif isinstance(default, int):
                try:
                    setattr(settings, field.name, int(value))
                except (TypeError, ValueError):
                    pass
            elif isinstance(default, str):
                setattr(settings, field.name, str(value))

        if settings.language not in ("de", "en"):
            settings.language = "de"
        if settings.theme not in THEMES:
            settings.theme = "system"
        if settings.accent not in ACCENTS:
            settings.accent = "vermilion"
        if settings.view not in VIEWS:
            settings.view = "notes"
        if settings.sort not in SORTS:
            settings.sort = "updated"
        if settings.font_size not in FONT_SIZES:
            settings.font_size = 15
        settings.list_width = max(280, min(520, settings.list_width))
        settings.zen = False
        return settings

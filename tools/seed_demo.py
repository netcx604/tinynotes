"""Create a realistic demo database for screenshots and manual QA."""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinynotes.database import Database
from tinynotes.settings import Settings


def main() -> None:
    data = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / ".demo")
    data.mkdir(parents=True, exist_ok=True)
    db_path = data / "tinynotes.db"
    if db_path.exists():
        db_path.unlink()
    for suffix in ("-wal", "-shm"):
        candidate = Path(str(db_path) + suffix)
        if candidate.exists():
            candidate.unlink()

    db = Database(db_path)
    today = dt.date.today()

    def stamp(offset: int) -> int:
        day = today + dt.timedelta(days=offset)
        return int(dt.datetime(day.year, day.month, day.day).timestamp())

    welcome = db.create_note(
        "Willkommen bei TinyNotes",
        "# Dein neues Notizbuch\n\nAlles lokal, alles schnell. Schreibe einfach los.\n\n"
        "- **Markdown** wird live hervorgehoben\n"
        "- `[[Wiki-Links]]` verbinden Notizen\n"
        "- ☐ Checklisten lassen sich anklicken\n\n"
        "> Tipp: Strg+K öffnet die Befehlspalette.\n\n"
        "Verknüpft mit [[Projektplan]] und [[Ideen]].",
        tags=["start"], due_at=stamp(1), pinned=True,
    )
    plan = db.create_note(
        "Projektplan",
        "# Q1\n\n- [x] Konzept\n- [ ] Prototyp\n- [ ] Test\n\n"
        "Siehe auch [[Wissen]] und [[Willkommen bei TinyNotes]].",
        tags=["arbeit", "planung"], status="doing", due_at=stamp(3),
    )
    wissen = db.create_note(
        "Wissen",
        "## Sammlung\n\nNotizen über [[Projektplan]] und [[Ideen]].\n\n"
        "- Qt 6.12\n- QML\n- SQLite FTS5",
        tags=["technik"], status="idea",
    )
    ideen = db.create_note(
        "Ideen",
        "Was könnte TinyNotes noch?\n\n- [[Wissen]] verknüpfen\n- Board-Ansicht\n"
        "- Kalender\n- Graph\n\n☐ Export\n☐ Sync",
        tags=["ideen"], status="idea", due_at=stamp(0),
    )
    db.create_note(
        "Setup abgeschlossen",
        "Qt 6 + QML + SQLite stehen. Das Grundgerüst läuft.",
        tags=["technik"], status="done",
    )
    db.create_note(
        "Einkaufsliste",
        "Milch\nBrot\nKaffee\n\n☐ Butter\n☑ Äpfel",
        tags=["privat"],
    )
    db.update_note(ideen.id, "Ideen", "Was könnte TinyNotes noch?\n\n- Board\n- Kalender\n- Graph\n")
    db.update_note(wissen.id, "Wissen", "## Sammlung\n\nQt 6.12, QML, SQLite.\n\nSiehe [[Projektplan]].")
    db.update_note(plan.id, "Projektplan", "# Q1\n\n- [x] Konzept\n- [ ] Prototyp\n- [ ] Test\n\nSiehe [[Wissen]].")

    settings = Settings(
        language="de", theme="dark", accent="indigo", font_size=15,
        view="notes", inspector_open=True, show_preview=False,
        sort="updated", confirmations=True, last_note_id=welcome.id,
        window_geometry="1500x940",
    )
    settings.save(data / "settings.json")
    db.close()
    print(f"demo data written to {data}")


if __name__ == "__main__":
    main()

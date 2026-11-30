from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from PySide6.QtCore import QCoreApplication

from tinynotes.controller import AppController
from tinynotes.database import Database
from tinynotes.graph import GraphService
from tinynotes.settings import Settings
from tinynotes.strings import Strings
from tinynotes.theme import Theme


class ControllerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.application = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.directory = Path(self._tmp.name)
        self.settings = Settings(theme="dark", language="de", confirmations=False)
        self.db = Database(self.directory / "tinynotes.db")
        self.graph = GraphService()
        self.controller = AppController(
            self.db,
            self.settings,
            self.directory / "settings.json",
            Strings("de"),
            Theme(self.settings),
            self.graph,
        )

    def tearDown(self) -> None:
        self.controller.shutdown()
        self._tmp.cleanup()

    def test_startup_creates_a_note(self) -> None:
        self.assertEqual(self.db.count(), 1)
        self.assertTrue(self.controller.hasNote)
        self.assertTrue(self.controller.editable)
        self.assertEqual(self.controller.view, "notes")

    def test_autosave(self) -> None:
        note_id = self.controller.currentNoteId
        self.controller.saveDraft("Titel", "Neuer Text")
        self.assertTrue(self.controller.dirty)
        self.controller._flush_save()
        note = self.db.get_note(note_id)
        self.assertEqual(note.title, "Titel")
        self.assertEqual(note.body, "Neuer Text")
        self.assertFalse(self.controller.dirty)
        self.assertEqual(self.controller.saveState, "saved")

    def test_new_note_and_tags(self) -> None:
        first = self.controller.currentNoteId
        self.controller.newNote("doing")
        second = self.controller.currentNoteId
        self.assertNotEqual(first, second)
        self.assertEqual(self.controller.currentMeta["status"], "doing")
        self.controller.addTag("arbeit")
        self.assertEqual(self.db.get_note(second).tags, ("arbeit",))
        self.controller.removeTag("arbeit")
        self.assertEqual(self.db.get_note(second).tags, ())

    def test_quick_capture(self) -> None:
        self.controller.quickCapture("Idee", "Text", "a, b")
        self.assertEqual(self.controller.currentMeta["title"], "Idee")
        self.assertEqual(self.db.get_note(self.controller.currentNoteId).tags, ("a", "b"))

    def test_markdown_guide_note_is_created_once(self) -> None:
        self.controller.createMarkdownGuide()
        title = self.controller.currentMeta["title"]
        self.assertEqual(title, "Markdown-Handbuch")
        self.assertIn("Rechtsklick", self.controller.currentNote["body"])
        count = self.db.count()
        self.controller.createMarkdownGuide()
        self.assertEqual(self.db.count(), count)
        self.assertEqual(self.controller.currentNoteId, self.db.get_by_title(title).id)

    def test_search_and_modes(self) -> None:
        self.controller.quickCapture("Suchbar", "Einzigartiger Inhalt", "")
        self.controller.setSearch("einzigartiger")
        self.controller._refresh_library()
        self.assertEqual(self.controller.library.rowCount(), 1)
        self.controller.setSearch("")
        self.controller._refresh_library()
        self.assertEqual(self.controller.library.rowCount(), 2)

        self.controller.setMode("trash")
        self.assertEqual(self.controller.mode, "trash")
        self.assertEqual(self.controller.library.rowCount(), 0)
        self.controller.setMode("active")

    def test_pin_status_archive(self) -> None:
        note_id = self.controller.currentNoteId
        self.controller.togglePinFor(note_id)
        self.assertTrue(self.db.get_note(note_id).pinned)
        self.controller.setStatus("done")
        self.assertEqual(self.db.get_note(note_id).status, "done")
        self.controller.archiveNote(note_id)
        self.assertIsNotNone(self.db.get_note(note_id).archived_at)
        self.assertFalse(self.controller.hasNote)

        self.controller.setMode("archive")
        self.assertEqual(self.controller.library.rowCount(), 1)
        self.controller.unarchiveNote(note_id)
        self.assertIsNone(self.db.get_note(note_id).archived_at)

    def test_trash_and_undo(self) -> None:
        note_id = self.controller.currentNoteId
        self.controller.trashNote(note_id)
        self.assertIsNotNone(self.db.get_note(note_id).deleted_at)
        self.assertFalse(self.controller.hasNote)
        self.controller.runToastAction(note_id, "restore")
        self.assertIsNone(self.db.get_note(note_id).deleted_at)
        self.assertEqual(self.controller.currentNoteId, note_id)

    def test_history_restore(self) -> None:
        note_id = self.controller.currentNoteId
        self.controller.saveDraft("Titel", "eins")
        self.controller._flush_save()
        self.controller.saveDraft("Titel", "zwei")
        self.controller._flush_save()
        history = self.db.history_for(note_id)
        self.assertGreaterEqual(len(history), 1)
        self.controller.restoreHistory(history[0].id)
        self.assertNotEqual(self.controller.currentNote["body"], "zwei")

    def test_palette_has_commands_and_notes(self) -> None:
        self.controller.updatePalette("")
        rows = self.controller.palette.rows()
        self.assertTrue(any(row["kind"] == "command" for row in rows))
        self.assertTrue(any(row["kind"] == "note" for row in rows))
        self.controller.updatePalette("zzzznichts")
        self.assertEqual(self.controller.palette.rows(), [])

    def test_new_note_at_and_arrange(self) -> None:
        before = self.db.count()
        self.controller.newNoteAt(0.2, 0.8)
        self.assertEqual(self.db.count(), before + 1)
        note = self.db.get_note(self.controller.currentNoteId)
        self.assertAlmostEqual(note.canvas_x, 0.2, places=2)
        self.assertAlmostEqual(note.canvas_y, 0.8, places=2)

        self.controller.newNoteAt(0.4, 0.6)
        self.controller.arrangeNotes()
        positions = [
            (note.canvas_x, note.canvas_y)
            for note in self.db.list_notes()
            if note.canvas_x is not None and note.canvas_y is not None
        ]
        self.assertEqual(len(positions), self.db.count())
        self.assertEqual(len({(round(x, 2), round(y, 2)) for x, y in positions}), len(positions))

    def test_preferences(self) -> None:
        self.controller.setPreference("theme", "light")
        self.assertEqual(self.settings.theme, "light")
        self.assertFalse(self.controller.theme.dark)
        self.controller.setPreference("language", "en")
        self.assertEqual(self.controller.strings.language, "en")
        self.controller.setPreference("accent", "vermilion")
        self.assertEqual(self.settings.accent, "vermilion")


if __name__ == "__main__":
    unittest.main()

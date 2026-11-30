from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tinynotes.database import Database


class DatabaseTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.now = 1_700_000_000
        self.db = Database(Path(self._tmp.name) / "test.db", clock=self.clock)

    def tearDown(self) -> None:
        self.db.close()
        self._tmp.cleanup()

    def clock(self) -> int:
        self.now += 10
        return self.now

    # ---------------------------------------------------------------- basics

    def test_create_and_update(self) -> None:
        note = self.db.create_note("  Mein\tTitel  ")
        self.assertEqual(note.title, "Mein Titel")
        self.assertEqual(note.status, "idea")
        self.assertFalse(note.pinned)

        updated = self.db.update_note(note.id, note.title, "Zeile 1\nZeile 2")
        self.assertEqual(updated.body, "Zeile 1\nZeile 2")
        self.assertGreaterEqual(updated.updated_at, note.updated_at)
        self.assertEqual(self.db.get_note(note.id).body, "Zeile 1\nZeile 2")

    def test_control_characters_are_removed(self) -> None:
        note = self.db.create_note("A\x00B\x1fC")
        self.assertEqual(note.title, "ABC")

    def test_titles_are_unique_case_insensitively(self) -> None:
        first = self.db.create_note("Projekt")
        second = self.db.create_note("projekt")
        self.assertEqual(first.title, "Projekt")
        self.assertEqual(second.title, "projekt (2)")

        renamed = self.db.update_note(second.id, "PROJEKT", "")
        self.assertEqual(renamed.title, "PROJEKT (2)")

    def test_long_title_is_truncated(self) -> None:
        note = self.db.create_note("x" * 200)
        self.assertLessEqual(len(note.title), 80)

    # ------------------------------------------------------------------ tags

    def test_tags(self) -> None:
        note = self.db.create_note("Notiz", tags=["arbeit", "Ideen"])
        self.assertEqual(self.db.tags_for(note.id), ["arbeit", "Ideen"])
        self.assertTrue(self.db.add_tag(note.id, "#neu"))
        self.db.add_tag(note.id, "arbeit")
        self.assertEqual(self.db.tags_for(note.id), ["arbeit", "Ideen", "neu"])

        counts = {tag.name: tag.count for tag in self.db.list_tags()}
        self.assertEqual(counts["arbeit"], 1)

        self.db.remove_tag(note.id, "arbeit")
        self.assertEqual(self.db.tags_for(note.id), ["Ideen", "neu"])
        self.assertEqual({tag.name for tag in self.db.list_tags()}, {"Ideen", "neu"})

        found = self.db.list_notes("ideen")
        self.assertEqual([item.id for item in found], [note.id])
        self.assertEqual([item.id for item in self.db.list_notes(tag="neu")], [note.id])

    def test_tag_rename_and_delete(self) -> None:
        note = self.db.create_note("Notiz", tags=["alt"])
        tag = self.db.list_tags()[0]
        renamed = self.db.rename_tag(tag.id, "neu")
        self.assertEqual(renamed.name, "neu")
        self.assertEqual(self.db.tags_for(note.id), ["neu"])
        self.db.delete_tag(tag.id)
        self.assertEqual(self.db.tags_for(note.id), [])

    # ----------------------------------------------------------------- search

    def test_search_title_body_and_prefix(self) -> None:
        first = self.db.create_note("Grüße", "Ein Gruß aus München")
        second = self.db.create_note("Einkauf", "Milch und Brot")
        self.assertEqual([n.id for n in self.db.list_notes("Münch")], [first.id])
        self.assertEqual([n.id for n in self.db.list_notes("grü")], [first.id])
        self.assertEqual([n.id for n in self.db.list_notes("brot")], [second.id])
        self.assertEqual(self.db.list_notes("gibtesnicht"), [])

    def test_search_without_word_characters_falls_back_to_like(self) -> None:
        note = self.db.create_note("Symbol", "100 % sicher")
        self.assertEqual([n.id for n in self.db.list_notes("%")], [note.id])

    # ----------------------------------------------------------------- trash

    def test_trash_restore_and_delete(self) -> None:
        note = self.db.create_note("Alt", "Inhalt")
        self.assertTrue(self.db.move_to_trash(note.id))
        self.assertEqual(self.db.count(), 0)
        self.assertEqual(self.db.count(trash=True), 1)
        self.assertTrue(self.db.get_note(note.id).in_trash)

        replacement = self.db.create_note("Alt")
        restored = self.db.restore(note.id)
        self.assertEqual(restored.title, "Alt (2)")
        self.assertFalse(restored.in_trash)
        self.assertEqual(self.db.count(), 2)

        self.db.move_to_trash(restored.id)
        self.assertTrue(self.db.delete_forever(restored.id))
        self.assertIsNone(self.db.get_note(restored.id))

        self.db.move_to_trash(replacement.id)
        self.assertEqual(self.db.empty_trash(), 1)
        self.assertEqual(self.db.count(trash=True), 0)

    def test_delete_empty_notes(self) -> None:
        empty = self.db.create_note("Leer", "   ")
        self.db.create_note("Voll", "Text")
        self.assertEqual(self.db.delete_empty_notes(), 1)
        self.assertIsNone(self.db.get_note(empty.id))

    def test_trash_excluded_from_counts_and_lists(self) -> None:
        note = self.db.create_note("A")
        self.db.move_to_trash(note.id)
        self.assertEqual(self.db.count_by_status()["idea"], 0)
        self.assertEqual(self.db.list_notes(), [])

    # --------------------------------------------------------------- archive

    def test_archive(self) -> None:
        note = self.db.create_note("Archiviert")
        self.db.set_archived(note.id, True)
        self.assertEqual(self.db.count(), 0)
        self.assertEqual(self.db.count(archived=True), 1)
        self.assertEqual(self.db.list_notes(), [])
        self.assertEqual([n.id for n in self.db.list_notes(archived=True)], [note.id])
        self.assertEqual([tag.name for tag in self.db.list_tags()], [])

    # ----------------------------------------------------------- status/due

    def test_canvas_position(self) -> None:
        note = self.db.create_note("Karte")
        self.assertIsNone(note.canvas_x)
        self.db.set_canvas_position(note.id, 0.25, 0.75)
        moved = self.db.get_note(note.id)
        self.assertAlmostEqual(moved.canvas_x, 0.25)
        self.assertAlmostEqual(moved.canvas_y, 0.75)
        self.db.set_canvas_position(note.id, -2, 5)
        clamped = self.db.get_note(note.id)
        self.assertGreaterEqual(clamped.canvas_x, 0.02)
        self.assertLessEqual(clamped.canvas_y, 0.98)

    def test_status_and_due(self) -> None:
        note = self.db.create_note("Plan", status="doing", due_at=1_700_000_500)
        self.assertEqual(note.status, "doing")
        self.assertEqual(note.due_at, 1_700_000_500)
        self.db.set_status(note.id, "done")
        self.assertEqual(self.db.get_note(note.id).status, "done")
        self.assertEqual(self.db.count_by_status()["done"], 1)
        self.db.set_due(note.id, None)
        self.assertIsNone(self.db.get_note(note.id).due_at)
        with self.assertRaises(ValueError):
            self.db.set_status(note.id, "unknown")

    # ----------------------------------------------------------------- links

    def test_wiki_links_and_backlinks(self) -> None:
        source = self.db.create_note("Quelle", "Siehe [[Ziel]] und `[[Code]]` und [[Fehlt]]")
        links = {link["title"]: link for link in self.db.outgoing_links(source.id)}
        self.assertIn("Ziel", links)
        self.assertIn("Fehlt", links)
        self.assertNotIn("Code", links)
        self.assertFalse(links["Ziel"]["exists"])

        target = self.db.create_note("Ziel", "Antwort")
        links = {link["title"]: link for link in self.db.outgoing_links(source.id)}
        self.assertTrue(links["Ziel"]["exists"])
        self.assertEqual(links["Ziel"]["targetId"], target.id)
        backlinks = self.db.backlinks(target.id)
        self.assertEqual([item["title"] for item in backlinks], ["Quelle"])

    def test_graph(self) -> None:
        first = self.db.create_note("A", "[[B]]")
        second = self.db.create_note("B", "[[C]]")
        third = self.db.create_note("C", "")
        graph = self.db.graph()
        self.assertEqual(len(graph["nodes"]), 3)
        self.assertEqual(len(graph["edges"]), 2)
        degrees = {node["title"]: node["degree"] for node in graph["nodes"]}
        self.assertEqual(degrees["B"], 2)
        self.assertGreaterEqual(degrees["C"], 1)

    # --------------------------------------------------------------- history

    def test_history_and_restore(self) -> None:
        note = self.db.create_note("Version", "eins")
        self.db.update_note(note.id, "Version", "zwei")
        self.db.update_note(note.id, "Version", "drei")
        history = self.db.history_for(note.id)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0].body, "zwei")
        restored = self.db.restore_history(history[0].id)
        self.assertEqual(restored.body, "zwei")
        self.assertEqual(len(self.db.history_for(note.id)), 3)

    def test_history_limit(self) -> None:
        note = self.db.create_note("Lang", "0")
        for index in range(1, 60):
            self.db.update_note(note.id, "Lang", str(index))
        self.assertLessEqual(len(self.db.history_for(note.id)), 40)

    # ------------------------------------------------------------- duplicate

    def test_duplicate_note(self) -> None:
        note = self.db.create_note("Original", "Text", tags=["tag"], status="doing")
        copy = self.db.duplicate_note(note.id)
        self.assertEqual(copy.title, "Original (Kopie)")
        self.assertEqual(copy.body, "Text")
        self.assertEqual(copy.tags, ("tag",))
        self.assertEqual(copy.status, "doing")

    # -------------------------------------------------------------- ordering

    def test_sorting_by_opened(self) -> None:
        first = self.db.create_note("A")
        second = self.db.create_note("B")
        self.db.touch_opened(first.id)
        self.db.touch_opened(second.id)
        ordered = self.db.list_notes(sort="opened")
        self.assertEqual(ordered[0].id, second.id)

    def test_pinned_first(self) -> None:
        self.db.create_note("A")
        pinned = self.db.create_note("Z")
        self.db.set_pinned(pinned.id, True)
        self.assertEqual(self.db.list_notes()[0].id, pinned.id)


if __name__ == "__main__":
    unittest.main()

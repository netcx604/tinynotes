from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tinynotes.settings import Settings


class SettingsTest(unittest.TestCase):
    def test_defaults_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            settings = Settings.load(Path(directory) / "settings.json")
            self.assertEqual(settings.language, "de")
            self.assertEqual(settings.theme, "system")
            self.assertEqual(settings.font_size, 15)

    def test_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            original = Settings(
                language="en", theme="light", accent="vermilion", font_size=18,
                view="board", inspector_open=True, show_preview=True,
                sort="title", confirmations=False, last_note_id=42,
                window_geometry="1200x800", list_width=380,
            )
            original.save(path)
            loaded = Settings.load(path)
            self.assertEqual(loaded.language, "en")
            self.assertEqual(loaded.theme, "light")
            self.assertEqual(loaded.accent, "vermilion")
            self.assertEqual(loaded.font_size, 18)
            self.assertEqual(loaded.view, "board")
            self.assertTrue(loaded.inspector_open)
            self.assertTrue(loaded.show_preview)
            self.assertEqual(loaded.sort, "title")
            self.assertFalse(loaded.confirmations)
            self.assertEqual(loaded.last_note_id, 42)
            self.assertEqual(loaded.window_geometry, "1200x800")

    def test_corrupt_file_falls_back(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text("{ this is not json", encoding="utf-8")
            settings = Settings.load(path)
            self.assertEqual(settings.theme, "system")

    def test_invalid_values_are_clamped(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            path.write_text(
                '{"language": "xx", "theme": "neon", "accent": "pink", '
                '"font_size": 99, "view": "nope", "sort": "??", "list_width": 9999}',
                encoding="utf-8",
            )
            settings = Settings.load(path)
            self.assertEqual(settings.language, "de")
            self.assertEqual(settings.theme, "system")
            self.assertEqual(settings.accent, "vermilion")
            self.assertLessEqual(settings.font_size, 48)
            self.assertEqual(settings.view, "notes")
            self.assertEqual(settings.sort, "updated")
            self.assertLessEqual(settings.list_width, 520)

    def test_zen_is_not_restored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            Settings(zen=True).save(path)
            self.assertFalse(Settings.load(path).zen)


if __name__ == "__main__":
    unittest.main()

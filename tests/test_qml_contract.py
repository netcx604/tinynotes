from __future__ import annotations

import re
import unittest
from pathlib import Path

from tinynotes.settings import Settings
from tinynotes.strings import TEXT
from tinynotes.theme import Theme

ROOT = Path(__file__).resolve().parent.parent
QML = ROOT / "tinynotes" / "qml"

DYNAMIC_TEXT_KEYS = {"months", "weekdays", "languages"}


class QmlContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.qml_sources = "\n".join(
            path.read_text(encoding="utf-8") for path in QML.rglob("*.qml")
        )

    def test_every_string_key_exists(self) -> None:
        used = set(re.findall(r"Strings\.text\.([A-Za-z_][A-Za-z0-9_]*)", self.qml_sources))
        missing = sorted(used - set(TEXT) - DYNAMIC_TEXT_KEYS)
        self.assertEqual(missing, [], f"Missing translations: {missing}")

    def test_all_translations_are_complete(self) -> None:
        empty = [key for key, values in TEXT.items() if len(values) != 2 or not all(values)]
        self.assertEqual(empty, [], f"Incomplete translations: {empty}")

    def test_every_theme_colour_exists(self) -> None:
        used = set(re.findall(r"Theme\.c\.([A-Za-z_][A-Za-z0-9_]*)", self.qml_sources))
        theme = Theme(Settings(theme="dark"))
        missing = sorted(used - set(theme.c))
        self.assertEqual(missing, [], f"Missing theme colours: {missing}")

    def test_font_and_size_properties_exist(self) -> None:
        used = set(re.findall(r"Theme\.([A-Za-z_][A-Za-z0-9_]*)", self.qml_sources))
        available = {
            "c", "dark", "fontFamily", "monoFamily", "fontSize", "fontTiny",
            "fontSmall", "fontLarge", "fontTitle", "fontHero", "radius",
            "radiusSmall", "radiusLarge", "icon", "accents", "serifFamily",
        }
        missing = sorted(used - available - {"c"})
        self.assertEqual(missing, [], f"Unknown Theme members: {missing}")

    def test_icon_names_exist(self) -> None:
        used = set(re.findall(r'name:\s*"([a-z0-9-]+)"', self.qml_sources))
        # Only check names that look like our icon set, not arbitrary strings.
        available = {path.stem for path in (QML / "icons").glob("*.svg")}
        missing = sorted(name for name in used if name not in available and "-" in name)
        self.assertEqual(missing, [], f"Missing icons: {missing}")

    def test_no_debug_leftovers(self) -> None:
        self.assertNotIn('text: "dbg ', self.qml_sources)
        self.assertNotIn("console.log(", self.qml_sources)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import unittest

from tinynotes.markdown import render_html
from tinynotes.markdown_guide import guide


class MarkdownGuideTest(unittest.TestCase):
    def test_german_guide_is_detailed(self) -> None:
        title, body = guide("de")
        self.assertEqual(title, "Markdown-Handbuch")
        for marker in (
            "Rechtsklick", "Checklisten", "Wiki-Link", "Tabelle",
            "Strg+Umschalt+9", "Strg+Umschalt+L", "Markdown einfügen",
        ):
            self.assertIn(marker, body)
        self.assertIn("<table>", render_html(body))

    def test_english_guide_is_detailed(self) -> None:
        title, body = guide("en")
        self.assertEqual(title, "Markdown guide")
        for marker in (
            "Right-click", "checklists", "wiki link", "table",
            "Ctrl+Shift+9", "Ctrl+Shift+L", "Insert Markdown",
        ):
            self.assertIn(marker, body)
        self.assertIn("<table>", render_html(body))


if __name__ == "__main__":
    unittest.main()

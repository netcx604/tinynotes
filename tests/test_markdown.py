from __future__ import annotations

import unittest

from tinynotes import markdown


class MarkdownTest(unittest.TestCase):
    def test_heading_and_markers(self) -> None:
        spans = markdown.spans("## Titel")
        self.assertIn(("heading", 0, 8), spans)
        self.assertIn(("marker", 0, 3), spans)

    def test_inline_styles(self) -> None:
        kinds = {kind for kind, _start, _end in markdown.spans("**fett** und *kursiv* und `code`")}
        self.assertIn("bold", kinds)
        self.assertIn("italic", kinds)
        self.assertIn("code", kinds)
        self.assertIn("marker", kinds)

    def test_links_and_wiki(self) -> None:
        spans = markdown.spans("[Text](https://example.com) und [[Ziel]]")
        self.assertIn("link", {kind for kind, _s, _e in spans})
        self.assertIn("wiki", {kind for kind, _s, _e in spans})

    def test_checklist(self) -> None:
        spans = markdown.spans("☐ Aufgabe")
        self.assertIn(("check", 0, 2), spans)
        self.assertEqual(markdown.toggle_checkbox("☐ Aufgabe"), "☑ Aufgabe")
        self.assertEqual(markdown.toggle_checkbox("☑ Aufgabe"), "☐ Aufgabe")
        self.assertIsNone(markdown.toggle_checkbox("normal"))

    def test_list_continuation(self) -> None:
        self.assertEqual(markdown.continuation("- Punkt"), ("\n- ", False))
        self.assertEqual(markdown.continuation("- "), ("", True))
        self.assertEqual(markdown.continuation("☐ Aufgabe"), ("\n☐ ", False))
        self.assertIsNone(markdown.continuation("Text"))

    def test_wiki_titles_ignore_code(self) -> None:
        body = "`[[Code]]` und [[Echt]] und ```\n[[Block]]\n```"
        self.assertEqual(markdown.wiki_titles(body), ["Echt"])

    def test_wiki_titles_deduplicate(self) -> None:
        self.assertEqual(markdown.wiki_titles("[[A]] [[a]] [[B]]"), ["A", "B"])

    def test_preview_strips_markup(self) -> None:
        text = markdown.preview("# Titel\n\n**fett** und [[Link]] und `code`")
        self.assertNotIn("#", text)
        self.assertNotIn("**", text)
        self.assertNotIn("[[", text)
        self.assertIn("Link", text)

    def test_render_html(self) -> None:
        rendered = markdown.render_html("**fett** und [[Ziel]] und `[[Code]]`")
        self.assertIn("<strong>fett</strong>", rendered)
        self.assertIn('href="note:Ziel"', rendered)
        self.assertIn("<code>[[Code]]</code>", rendered)
        self.assertNotIn("note:Code", rendered)

    def test_render_html_extras(self) -> None:
        rendered = markdown.render_html(
            "~~weg~~\n\nBegriff\n: Definition\n\nText[^1]\n\n[^1]: Fußnote"
        )
        self.assertIn("<del>weg</del>", rendered)
        self.assertIn("<dl>", rendered)
        self.assertIn("footnote", rendered)

    def test_word_count(self) -> None:
        self.assertEqual(markdown.count_words("  eins  zwei\n drei "), 3)
        self.assertEqual(markdown.count_words(""), 0)


if __name__ == "__main__":
    unittest.main()

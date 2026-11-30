"""Markdown helpers: styling spans, wiki links and HTML previews.

No Qt imports here; the QSyntaxHighlighter and the QML preview both use these
pure functions, and the unit tests do too.
"""

from __future__ import annotations

import html as html_module
import re
import xml.etree.ElementTree as etree

import markdown as markdown_lib
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
QUOTE = re.compile(r"^>\s?")
LIST = re.compile(r"^(\s*)([-*+])\s")
CHECKBOX = re.compile(r"^(\s*)([☐☑])\s?(.*)$")
CHECK_LINE = re.compile(r"^(\s*)([☐☑])\s+(.*)$")

CODE = re.compile(r"`([^`\n]+)`")
WIKI = re.compile(r"\[\[([^\]\n]+)\]\]")
BOLD = re.compile(r"\*\*(.+?)\*\*")
STRIKE = re.compile(r"~~(.+?)~~")
LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)")
ITALIC = re.compile(r"(?<!\*)\*(?!\*)([^*\n]+?)\*(?!\*)")


def wiki_titles(body: str) -> list[str]:
    """Unique ``[[Target]]`` names in order of appearance.

    Links inside inline or fenced code are examples, not real links.
    """
    without_code = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    without_code = re.sub(r"`[^`\n]*`", "", without_code)
    seen: set[str] = set()
    result: list[str] = []
    for match in WIKI.finditer(without_code):
        title = " ".join(match.group(1).split()).strip()
        key = title.casefold()
        if title and key not in seen:
            seen.add(key)
            result.append(title[:80])
    return result


def spans(line: str) -> list[tuple[str, int, int]]:
    """Styled ranges as (kind, start, end).

    Kinds: heading, quote, list, check, marker, bold, italic, code, strike,
    link, wiki.
    """
    if not line:
        return []

    heading = HEADING.match(line)
    if heading:
        return [
            ("heading", 0, len(line)),
            ("marker", 0, min(len(line), len(heading.group(1)) + 1)),
        ]

    if QUOTE.match(line):
        return [("quote", 0, len(line)), ("marker", 0, min(2, len(line)))]

    result: list[tuple[str, int, int]] = []
    occupied: list[tuple[int, int]] = []

    def free(start: int, end: int) -> bool:
        return all(end <= a or start >= b for a, b in occupied)

    def add(kind: str, start: int, end: int) -> None:
        if end > start:
            result.append((kind, start, end))

    list_match = LIST.match(line)
    if list_match:
        start = len(list_match.group(1))
        add("marker", start, start + 2)
        occupied.append((start, start + 2))

    check_match = CHECKBOX.match(line)
    if check_match:
        start = len(check_match.group(1))
        add("check", start, start + 2)
        occupied.append((start, start + 2))

    for match in CODE.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 1)
        add("code", match.start(1), match.end(1))
        add("marker", match.end() - 1, match.end())

    for match in WIKI.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 2)
        add("wiki", match.start(1), match.end(1))
        add("marker", match.end() - 2, match.end())

    for match in BOLD.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 2)
        add("bold", match.start(1), match.end(1))
        add("marker", match.end() - 2, match.end())

    for match in STRIKE.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 2)
        add("strike", match.start(1), match.end(1))
        add("marker", match.end() - 2, match.end())

    for match in LINK.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 1)
        add("link", match.start(1), match.end(1))
        add("marker", match.end(1) + 1, match.end())

    for match in ITALIC.finditer(line):
        if not free(match.start(), match.end()):
            continue
        occupied.append((match.start(), match.end()))
        add("marker", match.start(), match.start() + 1)
        add("italic", match.start(1), match.end(1))
        add("marker", match.end() - 1, match.end())

    return result


def toggle_checkbox(line: str) -> str | None:
    match = CHECKBOX.match(line)
    if not match:
        return None
    box = "☑" if match.group(2) == "☐" else "☐"
    return f"{match.group(1)}{box}{line[len(match.group(1)) + 1:]}"


def continuation(line: str) -> tuple[str, bool] | None:
    check = CHECKBOX.match(line)
    if check:
        indent, body = check.group(1), check.group(3)
        if body.strip() == "":
            return ("", True)
        return (f"\n{indent}☐ ", False)
    item = LIST.match(line)
    if item:
        body = line[item.end():]
        if body.strip() == "":
            return ("", True)
        return (f"\n{item.group(1)}{item.group(2)} ", False)
    return None


def count_words(text: str) -> int:
    return len([word for word in re.split(r"\s+", text.strip()) if word])


def preview(text: str, limit: int = 150) -> str:
    """One-line, markdown-free teaser for note cards."""
    cleaned: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("```"):
            continue
        line = re.sub(r"^#{1,6}\s*", "", line)
        line = re.sub(r"^>\s?", "", line)
        line = re.sub(r"^[-*+]\s+", "", line)
        line = line.replace("**", "").replace("~~", "").replace("`", "")
        line = WIKI.sub(lambda m: m.group(1), line)
        line = LINK.sub(lambda m: m.group(1), line)
        cleaned.append(line)
        if len(" ".join(cleaned)) > limit:
            break
    result = " ".join(cleaned)
    if len(result) > limit:
        result = result[: limit - 1].rstrip() + "…"
    return result


class _StrikeProcessor(InlineProcessor):
    def handleMatch(self, match, data):  # noqa: ANN001, ANN201 - markdown API
        element = etree.Element("del")
        element.text = match.group(1)
        return element, match.start(0), match.end(0)


class _ExtraMarkdown(Extension):
    """Small extensions that Python-Markdown does not enable by default."""

    def extendMarkdown(self, md):  # noqa: N802 - markdown API
        md.inlinePatterns.register(_StrikeProcessor(r"~~(.+?)~~"), "strike", 175)


def render_html(body: str) -> str:
    """Markdown → HTML for the QML preview. Wiki links become note: links."""
    def wiki(match: re.Match[str]) -> str:
        title = match.group(1).strip()
        return f"[{title}](note:{html_module.escape(title, quote=True)})"

    parts = re.split(r"(```.*?```|`[^`\n]*`)", body, flags=re.DOTALL)
    for index, part in enumerate(parts):
        if part.startswith("`") and part.endswith("`"):
            continue
        parts[index] = WIKI.sub(wiki, part)
    text = "".join(parts)
    rendered = markdown_lib.markdown(
        text,
        extensions=[
            "fenced_code",
            "tables",
            "sane_lists",
            "nl2br",
            "footnotes",
            "def_list",
            "abbr",
            _ExtraMarkdown(),
        ],
        output_format="html5",
    )
    return rendered

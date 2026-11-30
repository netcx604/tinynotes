"""Live markdown highlighting for the QML editor."""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat, QTextDocument

from . import markdown
from .theme import Theme


class NoteHighlighter(QSyntaxHighlighter):
    def __init__(self, document: QTextDocument, theme: Theme) -> None:
        super().__init__(document)
        self.theme = theme
        self._formats: dict[str, QTextCharFormat] = {}
        self._build()
        theme.changed.connect(self._on_theme_changed)

    def _on_theme_changed(self) -> None:
        self._build()
        self.rehighlight()

    def _format(self, colour: str | None = None, *, bold: bool = False, italic: bool = False,
                mono: bool = False, underline: bool = False, strike: bool = False,
                background: str | None = None, serif: bool = False) -> QTextCharFormat:
        fmt = QTextCharFormat()
        if colour:
            fmt.setForeground(QColor(colour))
        if bold:
            fmt.setFontWeight(QFont.Weight.Bold)
        if italic:
            fmt.setFontItalic(True)
        if underline:
            fmt.setFontUnderline(True)
        if strike:
            fmt.setFontStrikeOut(True)
        if mono:
            fmt.setFontFamilies([self.theme.monoFamily])
        elif serif:
            fmt.setFontFamilies([self.theme.serifFamily])
        if background:
            fmt.setBackground(QColor(background))
        return fmt

    def _build(self) -> None:
        c = self.theme.c
        self._formats = {
            "heading": self._format(c["accent"], bold=True, serif=True),
            "quote": self._format(c["muted"], italic=True),
            "list": self._format(c["accent"], bold=True),
            "check": self._format(c["accent"], bold=True),
            "bold": self._format(c["text"], bold=True),
            "italic": self._format(c["text"], italic=True),
            "code": self._format(c["text"], mono=True, background=c["codeBg"]),
            "strike": self._format(c["muted"], strike=True),
            "link": self._format(c["accent"], underline=True),
            "wiki": self._format(c["accent"], bold=True),
            "marker": self._format(c["faint"]),
        }

    def highlightBlock(self, text: str) -> None:
        for kind, start, end in markdown.spans(text):
            fmt = self._formats.get(kind)
            if fmt is not None:
                self.setFormat(start, end - start, fmt)

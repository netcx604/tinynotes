"""All user-facing text in one place.

QML reads ``Strings.text.new_note`` etc.  Replacing the whole map at once and
emitting one signal is the simplest reliable way to retranslate a QML UI.
"""

from __future__ import annotations

from PySide6.QtCore import Property, QObject, Signal

LANGUAGES = {"de": "Deutsch", "en": "English"}

TEXT: dict[str, tuple[str, str]] = {
    # chrome
    "search_placeholder": ("Suchen oder Befehl eingeben …", "Search or type a command …"),
    "command": ("Befehl", "Command"),
    "new_note": ("Neue Notiz", "New note"),
    "quick_capture": ("Schnell erfassen", "Quick capture"),
    "view_notes": ("Notizen", "Notes"),
    "lens_atlas": ("Atlas", "Atlas"),
    "lens_board": ("Board", "Board"),
    "lens_calendar": ("Kalender", "Calendar"),
    "lens_web": ("Netz", "Web"),
    "view_board": ("Board", "Board"),
    "view_calendar": ("Kalender", "Calendar"),
    "view_graph": ("Wissen", "Knowledge"),
    "view_archive": ("Archiv", "Archive"),
    "view_trash": ("Papierkorb", "Trash"),
    "settings": ("Einstellungen", "Settings"),
    "quit": ("Beenden", "Quit"),
    "about": ("Über TinyNotes", "About TinyNotes"),
    "shortcuts": ("Tastenkürzel", "Keyboard shortcuts"),
    "zen": ("Zen-Modus", "Zen mode"),
    "exit_zen": ("Zen beenden", "Exit zen"),
    "inspector": ("Details", "Details"),
    "margin_notes": ("Randnotizen", "Margin notes"),
    "theme": ("Design", "Theme"),
    "theme_system": ("System", "System"),
    "theme_dark": ("Dunkel", "Dark"),
    "theme_light": ("Hell", "Light"),
    "accent": ("Akzentfarbe", "Accent colour"),
    "language": ("Sprache", "Language"),
    "font_size": ("Schriftgröße", "Font size"),
    "appearance": ("Darstellung", "Appearance"),
    "behavior": ("Verhalten", "Behaviour"),
    "data": ("Daten", "Data"),
    "data_path": ("Speicherort", "Storage location"),
    "confirmations": ("Bestätigungen anzeigen", "Show confirmations"),
    "sort": ("Sortierung", "Sorting"),
    "sort_updated": ("Zuletzt geändert", "Recently changed"),
    "sort_title": ("Titel", "Title"),
    "sort_opened": ("Zuletzt geöffnet", "Recently opened"),
    # notes / actions
    "pin": ("Anheften", "Pin"),
    "unpin": ("Loslösen", "Unpin"),
    "archive": ("Archivieren", "Archive"),
    "unarchive": ("Aus Archiv holen", "Unarchive"),
    "duplicate": ("Duplizieren", "Duplicate"),
    "export": ("Als Markdown exportieren", "Export as Markdown"),
    "delete": ("In den Papierkorb", "Move to trash"),
    "delete_forever": ("Endgültig löschen", "Delete permanently"),
    "restore": ("Wiederherstellen", "Restore"),
    "empty_trash": ("Papierkorb leeren", "Empty trash"),
    "undo": ("Rückgängig", "Undo"),
    "open": ("Öffnen", "Open"),
    "close": ("Schließen", "Close"),
    "cancel": ("Abbrechen", "Cancel"),
    "save": ("Speichern", "Save"),
    "add": ("Hinzufügen", "Add"),
    "remove": ("Entfernen", "Remove"),
    "copy": ("Kopieren", "Copy"),
    "cut": ("Ausschneiden", "Cut"),
    "paste": ("Einfügen", "Paste"),
    "select_all": ("Alles auswählen", "Select all"),
    "insert_markdown": ("Markdown einfügen", "Insert Markdown"),
    "md_link": ("Link …", "Link …"),
    "md_wiki": ("Wiki-Link …", "Wiki link …"),
    "md_checklist": ("Checkliste", "Checklist"),
    "md_bullet": ("Aufzählung", "Bullet list"),
    "md_numbered": ("Nummerierte Liste", "Numbered list"),
    "md_quote": ("Zitat", "Quote"),
    "md_heading1": ("Überschrift 1", "Heading 1"),
    "md_heading2": ("Überschrift 2", "Heading 2"),
    "md_heading3": ("Überschrift 3", "Heading 3"),
    "md_inline_code": ("Inline-Code", "Inline code"),
    "md_code_block": ("Codeblock", "Code block"),
    "md_table": ("Tabelle", "Table"),
    "md_divider": ("Trennlinie", "Divider"),
    "open_as_note": ("Als Notiz öffnen", "Open as note"),
    "status": ("Status", "Status"),
    "status_idea": ("Idee", "Idea"),
    "status_doing": ("In Arbeit", "In progress"),
    "status_done": ("Fertig", "Done"),
    "due": ("Fällig", "Due"),
    "no_due": ("Kein Datum", "No date"),
    "today": ("Heute", "Today"),
    "tomorrow": ("Morgen", "Tomorrow"),
    "clear_date": ("Datum entfernen", "Clear date"),
    "tags": ("Tags", "Tags"),
    "add_tag": ("Tag hinzufügen", "Add tag"),
    "tag_name": ("Tag-Name", "Tag name"),
    "no_tags": ("Keine Tags", "No tags"),
    "links": ("Links", "Links"),
    "backlinks": ("Backlinks", "Backlinks"),
    "no_links": ("Keine Links. Schreibe [[Notiztitel]] in den Text.", "No links. Write [[Note title]] in the text."),
    "no_backlinks": ("Noch keine Backlinks.", "No backlinks yet."),
    "add_link": ("Link hinzufügen", "Add link"),
    "link_target": ("Titel der Zielnotiz", "Target note title"),
    "history": ("Verlauf", "History"),
    "no_history": ("Noch kein Verlauf.", "No history yet."),
    "restore_version": ("Diese Version wiederherstellen", "Restore this version"),
    "created": ("Erstellt", "Created"),
    "updated": ("Geändert", "Updated"),
    "note": ("Notiz", "Note"),
    "notes": ("Notizen", "Notes"),
    "words": ("Wörter", "words"),
    "characters": ("Zeichen", "characters"),
    "reading_time": ("Min. Lesezeit", "min read"),
    "preview": ("Vorschau", "Preview"),
    "edit": ("Bearbeiten", "Edit"),
    "title_placeholder": ("Titel", "Title"),
    "body_placeholder": ("Schreib los …", "Start writing …"),
    "markdown_hint": ("Markdown · [[Links]] · ☐ Checklisten", "Markdown · [[links]] · ☐ checklists"),
    "saved": ("Gespeichert", "Saved"),
    "saving": ("Speichert …", "Saving …"),
    "encrypted": ("Verschlüsselt gespeichert", "Stored encrypted"),
    "vault_save_error": ("Der verschlüsselte Tresor konnte nicht geschrieben werden: {error}", "Could not write the encrypted vault: {error}"),
    # lists and filters
    "all_notes": ("Alle Notizen", "All notes"),
    "pinned": ("Angeheftet", "Pinned"),
    "filters": ("Filter", "Filters"),
    "clear_filter": ("Filter löschen", "Clear filter"),
    "no_selection_title": ("Keine Notiz ausgewählt", "No note selected"),
    "no_selection_body": ("Wähle links eine Notiz aus oder erstelle eine neue.", "Pick a note on the left or create a new one."),
    "empty_notes_title": ("Noch keine Notizen", "No notes yet"),
    "empty_notes_body": ("Drücke Strg+N oder klicke auf +, um die erste Notiz zu erstellen.", "Press Ctrl+N or click + to create your first note."),
    "empty_search": ("Nichts gefunden", "Nothing found"),
    "empty_search_body": ("Versuche einen anderen Suchbegriff.", "Try a different search term."),
    "empty_trash_title": ("Papierkorb ist leer", "Trash is empty"),
    "empty_trash_body": ("Gelöschte Notizen landen hier und können wiederhergestellt werden.", "Deleted notes land here and can be restored."),
    "empty_archive_title": ("Archiv ist leer", "Archive is empty"),
    "empty_archive_body": ("Archivierte Notizen sind ausgeblendet, aber nicht gelöscht.", "Archived notes are hidden, not deleted."),
    "empty_board": ("Keine Notizen in dieser Spalte", "No notes in this column"),
    "empty_graph_title": ("Noch keine Verknüpfungen", "No connections yet"),
    "empty_graph_body": ("Schreibe [[Notiztitel]] in eine Notiz, um sie zu verbinden.", "Write [[Note title]] inside a note to connect it."),
    "graph_hint": ("Klicke einen Knoten an, um die Notiz zu öffnen.", "Click a node to open the note."),
    "calendar_no_notes": ("Keine Notizen an diesem Tag", "No notes on this day"),
    "quick_capture_hint": ("Strg+Enter speichert · Esc schließt", "Ctrl+Enter saves · Esc closes"),
    "quick_capture_title": ("Schnell erfassen", "Quick capture"),
    "capture_title_placeholder": ("Worum geht es?", "What is it about?"),
    "capture_body_placeholder": ("Gedanke, Aufgabe, Link …", "Thought, task, link …"),
    # confirmations
    "confirm_trash_title": ("Notiz löschen?", "Delete note?"),
    "confirm_trash_text": ("„{title}“ wird in den Papierkorb verschoben.", "“{title}” will be moved to the trash."),
    "confirm_delete_title": ("Endgültig löschen?", "Delete permanently?"),
    "confirm_delete_text": ("Diese Notiz wird für immer gelöscht.", "This note will be deleted forever."),
    "confirm_empty_title": ("Papierkorb leeren?", "Empty the trash?"),
    "confirm_empty_text": ("Alle Notizen im Papierkorb werden endgültig gelöscht.", "Every note in the trash will be deleted permanently."),
    "confirm_restore_title": ("Version wiederherstellen?", "Restore this version?"),
    "confirm_restore_text": ("Der aktuelle Text wird vorher im Verlauf gesichert.", "The current text is saved to history first."),
    "confirm_archive_title": ("Notiz archivieren?", "Archive note?"),
    "confirm_archive_text": ("Die Notiz wird aus den aktiven Ansichten ausgeblendet.", "The note will be hidden from the active views."),
    # toasts
    "toast_trashed": ("Notiz in den Papierkorb verschoben", "Note moved to trash"),
    "toast_archived": ("Notiz archiviert", "Note archived"),
    "toast_restored": ("Notiz wiederhergestellt", "Note restored"),
    "toast_exported": ("Exportiert nach {path}", "Exported to {path}"),
    "imported": ("{count} Notizen aus der alten Version importiert.", "{count} notes imported from the previous version."),
    "toast_link_missing": ("Notiz „{title}“ existiert noch nicht", "Note “{title}” does not exist yet"),
    # palette
    "palette_placeholder": ("Notizen durchsuchen oder Befehl ausführen …", "Search notes or run a command …"),
    "palette_notes": ("Notizen", "Notes"),
    "palette_commands": ("Befehle", "Commands"),
    "palette_empty": ("Keine Treffer", "No results"),
    "palette_hint": ("↑↓ wählen · Enter öffnen · Esc schließen", "↑↓ select · Enter open · Esc close"),
    # command palette actions
    "cmd_new": ("Neue Notiz erstellen", "Create new note"),
    "cmd_capture": ("Schnell erfassen", "Quick capture"),
    "cmd_theme": ("Design wechseln", "Toggle theme"),
    "cmd_zen": ("Zen-Modus", "Zen mode"),
    "cmd_inspector": ("Details ein-/ausblenden", "Toggle details"),
    "cmd_archive": ("Notiz archivieren", "Archive note"),
    "cmd_trash": ("Notiz löschen", "Trash note"),
    "cmd_export": ("Notiz exportieren", "Export note"),
    "cmd_settings": ("Einstellungen öffnen", "Open settings"),
    "cmd_about": ("Über TinyNotes", "About TinyNotes"),
    "cmd_shortcuts": ("Tastenkürzel anzeigen", "Show keyboard shortcuts"),
    "cmd_history": ("Verlauf anzeigen", "Show history"),
    "cmd_view_notes": ("Zum Atlas", "Go to atlas"),
    "cmd_archive_view": ("Archiv anzeigen", "Show archive"),
    "cmd_trash_view": ("Papierkorb anzeigen", "Show trash"),
    "cmd_active_view": ("Aktive Notizen anzeigen", "Show active notes"),
    "back_to_active": ("Zurück zu aktiven Notizen", "Back to active notes"),
    "canvas_empty_title": ("Deine Fläche ist frei", "Your canvas is clear"),
    "canvas_empty_body": ("Lege die erste Notiz an – sie erscheint als Karte auf der Fläche.", "Create the first note – it appears as a card on the canvas."),
    "canvas_hint": ("Doppelklick öffnet · Doppelklick aufs Papier legt an · Pfeile wechseln · Mausrad zoomt", "Double-click opens · double-click paper creates · arrows navigate · wheel zooms"),
    "arrange": ("Karten aufräumen", "Tidy the cards"),
    "card_hint": ("Doppelklick öffnet die Notiz", "Double-click opens the note"),
    "cmd_view_board": ("Zum Board", "Go to board"),
    "cmd_view_calendar": ("Zum Kalender", "Go to calendar"),
    "cmd_view_graph": ("Zum Wissensgraphen", "Go to knowledge graph"),
    # settings / about
    "settings_title": ("Einstellungen", "Settings"),
    "about_title": ("TinyNotes", "TinyNotes"),
    "about_body": ("Lokale Notizen mit Tags, Wiki-Links, Board, Kalender und Wissensgraph. Keine Cloud, kein Konto.\n\nDatenbank:\n{path}", "Local notes with tags, wiki links, board, calendar and a knowledge graph. No cloud, no account.\n\nDatabase:\n{path}"),
    "about_built": ("Gebaut mit Qt 6, QML und SQLite.", "Built with Qt 6, QML and SQLite."),
    "shortcuts_title": ("Tastenkürzel", "Keyboard shortcuts"),
    "keyboard_shortcuts": ("Tastenkürzel", "Keyboard shortcuts"),
    "shortcut_new": ("Neue Notiz", "New note"),
    "shortcut_capture": ("Schnell erfassen", "Quick capture"),
    "shortcut_palette": ("Befehlspalette", "Command palette"),
    "shortcut_search": ("Suche fokussieren", "Focus search"),
    "shortcut_save": ("Speichern", "Save"),
    "shortcut_zen": ("Zen-Modus", "Zen mode"),
    "shortcut_views": ("Notizen / Board / Kalender / Wissen", "Notes / board / calendar / knowledge"),
    "shortcut_inspector": ("Details ein-/ausblenden", "Toggle details"),
    "shortcut_find": ("Im Text suchen", "Find in text"),
    "shortcut_undo": ("Rückgängig / Wiederholen", "Undo / redo"),
    "shortcut_close": ("Dialog schließen", "Close dialog"),
    "shortcut_md_help": ("Markdown-Hilfe öffnen", "Open Markdown help"),
    "shortcut_md_guide": ("Markdown-Handbuch als Notiz", "Markdown guide as a note"),
    "shortcut_history": ("Verlauf anzeigen", "Show history"),
    "shortcut_export": ("Notiz exportieren", "Export note"),
    "shortcut_duplicate": ("Notiz duplizieren", "Duplicate note"),
    "shortcut_bold": ("fett", "bold"),
    "shortcut_italic": ("kursiv", "italic"),
    "shortcut_strike": ("durchgestrichen", "strikethrough"),
    "shortcut_inline_code": ("Inline-Code", "inline code"),
    "shortcut_code_block": ("Codeblock", "code block"),
    "shortcut_wiki": ("Wiki-Link einfügen", "Insert wiki link"),
    "shortcut_link": ("Web-Link einfügen", "Insert web link"),
    "shortcut_checklist": ("Checkliste einfügen", "Insert checklist"),
    "shortcut_bullet": ("Aufzählung einfügen", "Insert bullet list"),
    "shortcut_numbered": ("Nummerierte Liste einfügen", "Insert numbered list"),
    "shortcut_heading": ("Überschrift 1 / 2 / 3", "Heading 1 / 2 / 3"),
    "shortcut_table": ("Tabelle einfügen", "Insert table"),
    "shortcut_quote": ("Zitat einfügen", "Insert quote"),
    "shortcut_divider": ("Trennlinie einfügen", "Insert divider"),
    "shortcut_continue": ("Liste / Checkliste fortsetzen", "Continue list / checklist"),
    "shortcut_toggle_check": ("Checkbox anklicken", "Click a checkbox to toggle it"),
    "shortcuts_global": ("Allgemein", "General"),
    "shortcuts_editor": ("Im Editor", "In the editor"),
    "shortcuts_markdown": ("Markdown einfügen", "Insert Markdown"),
    "export_success": ("Notiz exportiert", "Note exported"),
    "export_failed": ("Export fehlgeschlagen: {error}", "Export failed: {error}"),
    "export_dialog": ("Notiz exportieren", "Export note"),
    "markdown_file": ("Markdown-Datei", "Markdown file"),
    "error": ("Fehler", "Error"),
    "ok": ("OK", "OK"),
    "yes": ("Ja", "Yes"),
    "no": ("Nein", "No"),
    "find_placeholder": ("Im Text suchen …", "Find in text …"),
    "matches": ("Treffer", "matches"),
    "markdown_help": ("Markdown-Hilfe", "Markdown help"),
    "cmd_markdown": ("Markdown-Hilfe öffnen", "Open Markdown help"),
    "cmd_md_guide": ("Markdown-Handbuch als Notiz öffnen", "Open Markdown guide as a note"),
    "version": ("Version {version}", "Version {version}"),
    "md_intro": (
        "Markdown ist optional und wird beim Tippen hervorgehoben. Überschriften, Listen, Checklisten, Tabellen, Code, Zitate, Trennlinien, Web-Links und [[Wiki-Links]] funktionieren direkt. Rechtsklick im Editor öffnet ein Menü mit Ausschneiden, Kopieren, Einfügen und einem Untermenü zum Einfügen von Markdown. Die vollständige Referenz lässt sich als eigene Notiz öffnen.",
        "Markdown is optional and highlighted while typing. Headings, lists, checklists, tables, code, quotes, dividers, web links and [[wiki links]] work directly. Right-click in the editor for Cut, Copy, Paste and an Insert Markdown submenu. The full reference can be opened as a note.",
    ),
    "md_examples": (
        """# Überschriften
# H1   ## H2   ### H3

## Hervorhebung
**fett**   *kursiv*   ~~durchgestrichen~~   `Inline-Code`

## Listen und Checklisten
- Aufzählung
  - Unterpunkt
1. Erster Schritt
2. Zweiter Schritt
☐ offene Aufgabe
☑ erledigte Aufgabe

Enter setzt Listen und Checklisten fort; ein Klick auf ☐ schaltet die Aufgabe um.

## Links
[Linktext](https://example.com)
[[Wiki-Link zu einer Notiz]]

## Tabelle
| Bereich | Zweck |
| --- | --- |
| Atlas | Karten auf der Fläche |
| Board | Statusspalten |

## Definition und Fußnote
Begriff
: Kurze Definition

Text[^1]

[^1]: Diese Fußnote erscheint am Ende.

## Code
Inline: `let answer = 42`

```python
def greet(name):
    return f"Hallo, {name}!"
```

## Zitat und Trennlinie
> Ein Zitat kann mehrere Zeilen umfassen.

---

## Rechtsklick-Menü
Ausschneiden · Kopieren · Einfügen · Alles auswählen
Markdown einfügen → Link, Wiki-Link, Checkliste, Listen, Zitat,
Überschrift, Code, Tabelle, Trennlinie

## Tastenkürzel im Editor
Strg+B fett · Strg+I kursiv · Strg+Umschalt+X durchgestrichen
Strg+Umschalt+C Inline-Code · Strg+Umschalt+K Codeblock
Strg+Umschalt+L Wiki-Link · Strg+Umschalt+U Web-Link
Strg+Umschalt+7/8/9 nummeriert / Aufzählung / Checkliste
Strg+Alt+1/2/3 Überschrift · Strg+Umschalt+T Tabelle
Strg+Umschalt+Q Zitat · Strg+Umschalt+R Trennlinie

## Globale Hilfe
F1 Tastenkürzel · Strg+Umschalt+M Markdown-Hilfe
Strg+Umschalt+G Markdown-Handbuch als Notiz""",
        """# Headings
# H1   ## H2   ### H3

## Emphasis
**bold**   *italic*   ~~strikethrough~~   `inline code`

## Lists and checklists
- Bullet
  - Nested bullet
1. First step
2. Second step
☐ open task
☑ completed task

Enter continues lists and checklists; click ☐ to toggle a task.

## Links
[Link text](https://example.com)
[[Wiki link to a note]]

## Table
| Area | Purpose |
| --- | --- |
| Atlas | Cards on the canvas |
| Board | Status columns |

## Definition and footnote
Term
: Short definition

Text[^1]

[^1]: This footnote appears at the end.

## Code
Inline: `let answer = 42`

```python
def greet(name):
    return f"Hello, {name}!"
```

## Quote and divider
> A quote can span several lines.

---

## Right-click menu
Cut · Copy · Paste · Select all
Insert Markdown → link, wiki link, checklist, lists, quote,
heading, code, table, divider

## Editor shortcuts
Ctrl+B bold · Ctrl+I italic · Ctrl+Shift+X strikethrough
Ctrl+Shift+C inline code · Ctrl+Shift+K code block
Ctrl+Shift+L wiki link · Ctrl+Shift+U web link
Ctrl+Shift+7/8/9 numbered / bullet / checklist
Ctrl+Alt+1/2/3 heading · Ctrl+Shift+T table
Ctrl+Shift+Q quote · Ctrl+Shift+R divider

## Global help
F1 shortcuts · Ctrl+Shift+M Markdown help
Ctrl+Shift+G Markdown guide as a note""",
    ),
}

MONTHS = {
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}
WEEKDAYS = {
    "de": ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
    "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
}


class Strings(QObject):
    changed = Signal()

    def __init__(self, language: str = "de") -> None:
        super().__init__()
        self._language = language if language in LANGUAGES else "de"
        self._text = self._build()

    def _build(self) -> dict[str, object]:
        index = 0 if self._language == "de" else 1
        data: dict[str, object] = {key: values[index] for key, values in TEXT.items()}
        data["months"] = MONTHS[self._language]
        data["weekdays"] = WEEKDAYS[self._language]
        data["languages"] = LANGUAGES
        return data

    @Property(str, notify=changed)
    def language(self) -> str:
        return self._language

    def set_language(self, language: str) -> None:
        if language not in LANGUAGES or language == self._language:
            return
        self._language = language
        self._text = self._build()
        self.changed.emit()

    def format(self, key: str, **values: object) -> str:
        entry = TEXT.get(key)
        text = entry[0] if entry and self._language == "de" else (entry[1] if entry else key)
        try:
            return text.format(**values)
        except (KeyError, IndexError):
            return text

    @Property("QVariantMap", notify=changed)
    def text(self) -> dict[str, object]:
        return self._text

    @Property(str, notify=changed)
    def languageName(self) -> str:  # noqa: N802 - QML property
        return LANGUAGES[self._language]

"""Built-in, editable Markdown reference note.

The guide is intentionally a normal note: users can edit it, link to it and
keep it on their canvas.  It is created once per vault.
"""

from __future__ import annotations

TITLES = {
    "de": "Markdown-Handbuch",
    "en": "Markdown guide",
}

BODIES = {
    "de": """# Markdown-Handbuch

Diese Notiz ist eine ausführliche Referenz für den Editor. Du kannst sie
bearbeiten, ergänzen oder als eigene Notiz behalten. Markdown ist optional:
normaler Text funktioniert immer.

> Tipp: Rechtsklick in den Editor öffnet ein Menü mit **Ausschneiden**,
> **Kopieren**, **Einfügen** und dem Untermenü **Markdown einfügen**. Dort
> findest du Links, Checklisten, Tabellen, Code und Überschriften.

## Überschriften

Mit ein bis sechs Rauten entstehen Überschriften:

# Überschrift 1
## Überschrift 2
### Überschrift 3

## Hervorhebung

**fett**, *kursiv*, ~~durchgestrichen~~ und `Inline-Code` lassen sich direkt
tippen. Die Formatierung wird schon während des Schreibens hervorgehoben.

## Listen und Checklisten

- Ein Aufzählungspunkt
- Noch ein Punkt
  - Eingerückt für eine Unterliste

1. Erster Schritt
2. Zweiter Schritt
3. Dritter Schritt

☐ Offene Aufgabe
☑ Erledigte Aufgabe

Drücke am Zeilenende **Enter**, um eine Liste oder Checkliste fortzusetzen.
Ein Klick auf das Kästchen schaltet die Aufgabe um. Eine leere Listenzeile
beendet die Liste.

## Links

Externer Link: [OpenAI](https://openai.com)

Wiki-Link zu einer anderen Notiz: [[Willkommen]]

Ein Wiki-Link legt die Zielnotiz beim ersten Öffnen an, wenn sie noch nicht
existiert. Links werden beim Tippen erkannt und vor dem Öffnen bestätigt.

## Tabellen

| Bereich | Zweck | Beispiel |
| --- | --- | --- |
| Atlas | Karten auf der Fläche | Doppelklick öffnet |
| Board | Statusspalten | Idee, Arbeit, Fertig |
| Kalender | Fälligkeiten | Datum antippen |

Tabellen brauchen eine Kopfzeile und eine Trennzeile mit `---`.

## Definitionen und Fußnoten

Ein Begriff
: Eine kurze Definition des Begriffs.

Fußnoten ergänzen Details am Ende:[^1]

[^1]: Diese Fußnote wird unten in der Vorschau angezeigt.

## Code

Inline: `let answer = 42`

```python
def greet(name: str) -> str:
    return f"Hallo, {name}!"
```

Codeblöcke beginnen und enden mit drei Backticks. Die Sprache nach den
Backticks ist optional.

## Zitate und Trennlinien

> Ein Zitat kann mehrere Zeilen umfassen.
> Es wird eingerückt dargestellt.

---

Eine Trennlinie besteht aus drei Bindestrichen.

## Rechtsklick-Menü

Im Editor öffnet ein Rechtsklick dieses Menü:

- **Ausschneiden**, **Kopieren**, **Einfügen**, **Alles auswählen**
- **Markdown einfügen**
  - Link `[Text](https://…)`
  - Wiki-Link `[[Notiztitel]]`
  - Checkliste `☐ `
  - Aufzählung `- `
  - Nummerierte Liste `1. `
  - Zitat `> `
  - Überschrift 1/2/3
  - Inline-Code und Codeblock
  - Tabelle
  - Trennlinie

## Tastenkürzel im Editor

| Kürzel | Wirkung |
| --- | --- |
| Strg+B | fett |
| Strg+I | kursiv |
| Strg+Umschalt+X | durchgestrichen |
| Strg+Umschalt+C | Inline-Code |
| Strg+Umschalt+K | Codeblock |
| Strg+Umschalt+L | Wiki-Link |
| Strg+Umschalt+U | Web-Link |
| Strg+Umschalt+7 | nummerierte Liste |
| Strg+Umschalt+8 | Aufzählung |
| Strg+Umschalt+9 | Checkliste |
| Strg+Alt+1/2/3 | Überschrift 1/2/3 |
| Strg+Umschalt+T | Tabelle |
| Strg+Umschalt+Q | Zitat |
| Strg+Umschalt+R | Trennlinie |

## Globale Hilfe

- **F1** öffnet die Tastenkürzel.
- **Strg+Umschalt+M** öffnet diese Markdown-Hilfe.
- **Strg+Umschalt+G** öffnet dieses Handbuch als Notiz.

## Gut zu wissen

- Notizen werden automatisch gespeichert.
- Der Verlauf speichert frühere Fassungen; über **Verlauf** stellst du sie wieder her.
- Tags und Wiki-Links verbinden Notizen, ohne dass du sie in Ordner einsortieren musst.
- Alles bleibt lokal und wird nicht in eine Cloud hochgeladen.
""",
    "en": """# Markdown guide

This note is a detailed reference for the editor. You can edit it, extend it
or keep it as a normal note. Markdown is optional: plain text always works.

> Tip: Right-click in the editor to open **Cut**, **Copy**, **Paste** and the
> **Insert Markdown** submenu. It contains links, checklists, tables, code and
> headings.

## Headings

One to six hashes create headings:

# Heading 1
## Heading 2
### Heading 3

## Emphasis

**bold**, *italic*, ~~strikethrough~~ and `inline code` can be typed directly.
Formatting is highlighted while you write.

## Lists and checklists

- A bullet point
- Another point
  - Indented for a sub-list

1. First step
2. Second step
3. Third step

☐ Open task
☑ Completed task

Press **Enter** at the end of a line to continue a list or checklist. Click a
box to toggle the task. An empty list line ends the list.

## Links

External link: [OpenAI](https://openai.com)

Wiki link to another note: [[Welcome]]

A wiki link creates the target note on first open if it does not exist yet.
Links are recognised while typing and confirmed before they open.

## Tables

| Area | Purpose | Example |
| --- | --- | --- |
| Atlas | Cards on the canvas | Double-click opens |
| Board | Status columns | Idea, doing, done |
| Calendar | Due dates | Click a date |

Tables need a header row and a separator row using `---`.

## Definitions and footnotes

A term
: A short definition of the term.

Footnotes add details at the end:[^1]

[^1]: This footnote is shown below the preview.

## Code

Inline: `let answer = 42`

```python
def greet(name: str) -> str:
    return f"Hello, {name}!"
```

Code blocks start and end with three backticks. The language after the
backticks is optional.

## Quotes and dividers

> A quote can span several lines.
> It is rendered with an indent.

---

A divider consists of three hyphens.

## Right-click menu

Right-clicking in the editor opens this menu:

- **Cut**, **Copy**, **Paste**, **Select all**
- **Insert Markdown**
  - Link `[text](https://…)`
  - Wiki link `[[note title]]`
  - Checklist `☐ `
  - Bullet list `- `
  - Numbered list `1. `
  - Quote `> `
  - Heading 1/2/3
  - Inline code and code block
  - Table
  - Divider

## Editor shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+B | bold |
| Ctrl+I | italic |
| Ctrl+Shift+X | strikethrough |
| Ctrl+Shift+C | inline code |
| Ctrl+Shift+K | code block |
| Ctrl+Shift+L | wiki link |
| Ctrl+Shift+U | web link |
| Ctrl+Shift+7 | numbered list |
| Ctrl+Shift+8 | bullet list |
| Ctrl+Shift+9 | checklist |
| Ctrl+Alt+1/2/3 | heading 1/2/3 |
| Ctrl+Shift+T | table |
| Ctrl+Shift+Q | quote |
| Ctrl+Shift+R | divider |

## Global help

- **F1** opens the keyboard shortcuts.
- **Ctrl+Shift+M** opens this Markdown help.
- **Ctrl+Shift+G** opens this guide as a note.

## Good to know

- Notes are saved automatically.
- History keeps earlier versions; use **History** to restore one.
- Tags and wiki links connect notes without folders.
- Everything stays local and is never uploaded to a cloud.
""",
}


def guide(language: str) -> tuple[str, str]:
    """Return ``(title, body)`` for the requested UI language."""
    key = "en" if language == "en" else "de"
    return TITLES[key], BODIES[key]

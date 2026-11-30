# TinyNotes 4 — the Atlas

**English** · [Deutsch](README.de.md)

[![CI](https://github.com/netcx604/tinynotes/actions/workflows/ci.yml/badge.svg)](https://github.com/netcx604/tinynotes/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Qt](https://img.shields.io/badge/Qt-6.12-41CD52)
![License](https://img.shields.io/badge/license-MIT-green)

Notes are not a list. They live as **cards on a spatial canvas**. Four **lenses**
arrange the same cards differently; a **focus sheet** opens the text. No sidebar,
no note list, no permanent editor, no inspector column – this is the completely
new interface.

## Impressions

| Atlas | Focus |
|---|---|
| ![Atlas](screenshots/notes.png) | ![Focus](screenshots/focus.png) |
| **Board** | **Calendar** |
| ![Board](screenshots/board.png) | ![Calendar](screenshots/calendar.png) |
| **Web** | **Light paper** |
| ![Web](screenshots/graph.png) | ![Light](screenshots/light.png) |

More captures: `screenshots/palette.png`, `settings.png`, `capture.png`,
`zen.png`, `trash.png`, `archive.png`, `history.png`, `preview.png`,
`english.png`.

## The idea

- **Atlas:** Every note is a paper card on an infinite canvas. Drag to arrange,
  scroll to zoom, use the minimap to navigate. Wiki links appear as fine threads
  between cards. Double-click empty paper to create a note exactly there;
  **Tidy up** re-arranges all cards without overlaps.
- **Lenses:** A floating bar at the bottom switches between **Atlas**, **Board**,
  **Calendar** and **Web**. These are not separate apps, but different
  arrangements of the same cards.
- **Focus sheet:** Double-click a card to open a large sheet with the editor.
  **Margin notes** on the right hold tags, due date, links, backlinks, history
  and actions. Closing returns you to the canvas.
- **Spatial keyboard:** Arrow keys move to the next card in that direction;
  `Enter` opens it. The canvas stays usable without a mouse.
- **No fixed panels:** Command bar, lens bar and cards float above the paper.
  Zen mode hides everything else.
- **Polish:** Cards lift on hover, a zoom percentage, minimap, tidy-up, hover
  hints and a calm focus dim.
- **Search filters the canvas:** Typing in the command bar leaves only matching
  cards; `Ctrl+K` opens the command palette.

## Design language

- Warm paper instead of tech dark blue: cream, ink, a single **vermilion**
  accent; a dark variant in warm soot.
- **Instrument Serif** for headings and cards, Fira Sans for UI, monospace for
  metadata.
- Fine dot grid, hard offset shadows, 4–8 px radii, slight card rotations –
  pinned notes, not form fields.
- Floating pills for the command and lens bars, a minimap at the bottom left,
  a round `+` button at the bottom right.
- Two complete themes (light/dark/system) and five accents:
  vermilion, moss, ocean, plum, gold.

## Features

### Canvas and cards
- infinite workspace with dragging, zooming and a minimap
- automatic, overlap-free starting positions; your own positions are preserved
- cards with title, preview, tags, due date, status and pin
- wiki-link threads; click selects a card, double-click opens it
- right-click: open, pin, status, archive, duplicate, trash

### Lenses
- **Board:** Idea / In progress / Done, cards by drag & drop or status menu
- **Calendar:** month grid with due dates, day agenda and “New note”
- **Web:** knowledge graph with paper nodes, threads and direct opening
- **Atlas:** free spatial arrangement

### Focus and editing
- Markdown with live highlighting, preview, tables, footnotes, definitions,
  strikethrough and checklists
- right-click menu with cut/copy/paste and an **Insert Markdown** submenu for
  links, wiki links, checklists, lists, tables, code and headings
- click ☐/☑ to toggle an item; Enter continues lists
- find in text (`Ctrl+Shift+F`) with match counter
- autosave, word/character count, reading time
- tags, due date, status, pin, history (40 versions), export
- trash and archive with undo; destructive actions ask first
- Zen mode (`F11`): just the sheet

### Shell
- command palette (`Ctrl+K`) for notes and actions
- quick capture (`Ctrl+Shift+N`)
- search, archive, trash and menu in the floating command bar
- German and English, light/dark/system, five accents, font size 12–22 px
- editable Markdown guide note with full syntax and shortcut reference
- local SQLite database with FTS5, no cloud, no telemetry
- portable Windows 11 / Linux builds with an encrypted USB vault

## Running

```bash
cd ~/tinynotes

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh
```

Or, if installed:

```bash
tinynotes
```

## Installing

```bash
./install.sh
```

Creates a launcher, an icon and the `tinynotes` command in `~/.local/bin`.

## Windows 11

Download `TinyNotes-4.3.0-Windows-x64-Setup.exe` from the
[latest release](https://github.com/netcx604/tinynotes/releases) and run it.
The installer creates a Start menu entry, an optional desktop shortcut and
installs TinyNotes under `Program Files`.

The Windows build is unsigned, so SmartScreen may show a warning: choose
**More info → Run anyway**.

On first launch, TinyNotes asks for a vault password. An installed copy keeps
its encrypted vault in `%LOCALAPPDATA%\TinyNotes\vault.tnv`; uninstalling
does not delete it.

## Portable USB builds (Windows 11 / Linux)

Portable builds are attached to the [latest release](https://github.com/netcx604/tinynotes/releases):

- `TinyNotes-4.3.0-Windows-x64.zip`
- `TinyNotes-4.3.0-Linux-x86_64.tar.gz`
- `TinyNotes-4.3.0-Windows-x64-Setup.exe` (installer, not portable)

Extract the archive directly onto a USB stick and start the app:

| System | Start |
|---|---|
| Windows 11 | `TinyNotes\TinyNotes.exe` |
| Linux | `TinyNotes/TinyNotes` |

On the first launch, TinyNotes asks for a vault password (at least 8
characters). From then on the stick contains only `data/vault.tnv`, an
AES-256-GCM encrypted snapshot. The SQLite database is decrypted into the
operating system's temporary directory while TinyNotes is running and removed
on exit. The stick itself never receives the plaintext database.

- The password is not stored anywhere. **There is no recovery if you lose it.**
- Back up `data/vault.tnv`; it is the complete note database.
- Run one TinyNotes instance per stick at a time.
- To bring existing notes, close TinyNotes, copy `tinynotes.db` (and
  `tinynotes.db-wal` / `-shm` if present) into the portable `data/` folder
  **before** the first launch. The first start imports it into `vault.tnv` and
  removes the plaintext database.
- The Windows executable is unsigned, so SmartScreen may show a warning:
  choose **More info → Run anyway**.
- Linux builds target x86_64. Mark the binary executable if your archive tool
  lost the permission bit: `chmod +x TinyNotes`.

## Data

| File | Contents |
|---|---|
| `data/vault.tnv` | encrypted vault (AES-256-GCM) |
| `data/tinynotes.db` | unencrypted database for source builds |
| `data/settings.json` | theme, accent, language, window, last note |
| `%LOCALAPPDATA%\TinyNotes\` | data folder of the Windows installer build |
| `~/.local/share/tinynotes/` | fallback for source builds |

On first start, packaged builds import old TinyNotes data from their own data
folder (`notes/*.txt`, `groups.json`, `notes.json`). Source builds additionally
look at the Godot/portable folders and the SQLite database of the intermediate
Tkinter version in the home directory. A marker is written afterwards. Backup:
close TinyNotes and copy `data/`.

### Encryption

Packaged builds (the Windows installer and the portable Windows/Linux builds)
always require a vault. Source builds keep using `data/tinynotes.db` unless you
opt in with `TINYNOTES_VAULT=1`.

The vault uses:

- scrypt (N=2¹⁵, r=8, p=1) to derive a 256-bit key from the password
- AES-256-GCM with a random salt and nonce for every snapshot
- atomic replace plus `fsync`, so an interrupted save keeps the previous vault
- no plaintext notes in `vault.tnv`, in its filename, or next to it

`settings.json` only contains UI preferences, not note text.

## Keyboard shortcuts

| Key | Action |
|---|---|
| `Ctrl+K` | command palette |
| `Ctrl+N` | new note in the focus sheet |
| `Ctrl+Shift+N` | quick capture |
| `Ctrl+F` | focus search (in focus: find in text) |
| `Ctrl+Shift+F` | find in text |
| `Ctrl+1 … 4` | Atlas / Board / Calendar / Web |
| `Ctrl+S` | save now |
| `F11` | zen mode |
| `F1` | keyboard shortcuts |
| `Ctrl+Shift+M` | Markdown help |
| `Ctrl+Shift+G` | open the Markdown guide note |
| `Ctrl+Shift+H` | history |
| `Ctrl+Shift+E` | export note |
| `Ctrl+Shift+D` | duplicate note |
| `Ctrl+B` / `Ctrl+I` | bold / italic |
| `Ctrl+Shift+X` | strikethrough |
| `Ctrl+Shift+C` / `Ctrl+Shift+K` | inline code / code block |
| `Ctrl+Shift+L` / `Ctrl+Shift+U` | wiki link / web link |
| `Ctrl+Shift+7/8/9` | numbered list / bullet list / checklist |
| `Ctrl+Alt+1/2/3` | heading 1 / 2 / 3 |
| `Ctrl+Shift+T/Q/R` | table / quote / divider |
| `Arrow keys` | select the next card in that direction |
| `Enter` | open the selected card; in a list continue it |
| `Esc` | close overlay, menu or focus sheet |
| `Ctrl+,` | settings |
| `Ctrl+Q` | quit |

## Architecture

```
tinynotes/
├── database.py        SQLite, FTS5, tags, links, history, canvas positions
├── markdown.py        Markdown spans, wiki links, HTML preview
├── markdown_guide.py  built-in editable Markdown reference note
├── controller.py      AppController: slots/properties/models for QML
├── listmodels.py      note, filter and dictionary models
├── graph.py           radial layout for the web
├── highlighter.py     QSyntaxHighlighter with serif headings
├── theme.py           paper palettes, Qt palette, icon URLs
├── strings.py         German/English
├── migration.py       import of older versions
├── vault.py           AES-GCM vault for portable builds
├── icon_provider.py   tinted Lucide SVGs
├── app.py             QApplication + QQmlApplicationEngine
├── assets/            icon + Instrument Serif
└── qml/
    ├── Main.qml       canvas, lenses, focus, overlays
    ├── lenses/        AtlasLens, BoardLens, CalendarLens, WebLens
    ├── components/    cards, command bar, lens bar, focus, margin, …
    ├── overlays/      palette, capture, settings, history, dialogs
    └── icons/         Lucide SVGs
```

- QML knows no SQL; the database knows no UI.
- The controller is the only bridge and owns models, selection and autosave.
- Card positions are stored normalised in the database, so they survive window
  size changes and restarts.

## Tests and quality

```bash
./check.sh     # or: make check
```

1. **70 unit tests**: database (including canvas positions), Markdown
   (including tables, footnotes and strikethrough), settings, migration,
   v1→v3 upgrade, controller, Markdown guide, vault encryption, QML contract.
2. **qmllint** over the complete QML interface.
3. **Headless UI smoke test** (`tools/ui_check.py`, 42 checks): palette,
   capture, settings, lens switching, focus sheet, zen, search, due picker,
   Markdown help, checklists, formatting shortcuts, right-click menu,
   keyboard shortcuts, the Markdown guide and QML runtime errors.

Extra tools:

```bash
.venv/bin/python tools/seed_demo.py     # demo data in .demo/
.venv/bin/python tools/shoot.py focus   # screenshot to screenshots/
```

## Intentional decisions

- **Spatial canvas instead of list and sidebar:** remembering positions and
  neighbourhoods is stronger than alphabetical order.
- **Lenses instead of separate modes:** Board, Calendar and Web are arrangements
  of the same cards, not separate areas.
- **Focus sheet instead of a permanent editor:** the editor appears only when
  needed; the canvas remains the default.
- **Tags instead of groups:** notes can live in several contexts.
- **No split screen, no line numbers, no seven themes:** instead a clear canvas,
  two complete themes and five accents.

## Limits and roadmap

- Desktop (Wayland/X11, Windows 11 installer and portable build). An Android
  app is not built yet; the SQLite core is prepared for it.
- No cloud sync, no accounts, no telemetry.
- No images/attachments and no tag management UI.
- No password-change screen or automatic lock yet; create a new vault if you
  need to rotate the password and import your notes there.
- Board cards can be moved by drag & drop and via the status menu.
- Tested with Qt 6.12 / PySide6 6.12 on CachyOS (KDE/Wayland); portable builds
  are produced by GitHub Actions for Linux x86_64 and Windows 11 x64.

## GitHub

Repository: **https://github.com/netcx604/tinynotes**

- `.github/workflows/ci.yml` – tests, `qmllint`, UI smoke test and wheel build
- `.github/workflows/release.yml` – portable Linux/Windows builds and release
  assets
- issue templates for bugs and features
- pull request template
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`
- MIT license

Clone:

```bash
git clone https://github.com/netcx604/tinynotes.git
```

CI runs on every push and pull request.

## License

MIT. Lucide icons: ISC. Instrument Serif: SIL Open Font License.

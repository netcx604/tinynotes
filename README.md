# TinyNotes 4 — der Atlas

[![CI](https://github.com/netcx604/tinynotes/actions/workflows/ci.yml/badge.svg)](https://github.com/netcx604/tinynotes/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Qt](https://img.shields.io/badge/Qt-6.12-41CD52)
![License](https://img.shields.io/badge/license-MIT-green)

Notizen sind keine Liste. Sie liegen als **Karten auf einer räumlichen Fläche**.
Vier **Linsen** ordnen dieselben Karten anders; ein **Fokus-Blatt** öffnet den
Text. Keine Seitenleiste, keine Notizliste, kein fester Editor, keine Inspector-
Spalte – das ist die komplett neue Oberfläche.

## Eindruck

| Atlas | Fokus |
|---|---|
| ![Atlas](screenshots/notes.png) | ![Fokus](screenshots/focus.png) |
| **Board** | **Kalender** |
| ![Board](screenshots/board.png) | ![Kalender](screenshots/calendar.png) |
| **Netz** | **Helles Papier** |
| ![Netz](screenshots/graph.png) | ![Hell](screenshots/light.png) |

Weitere Aufnahmen: `screenshots/palette.png`, `settings.png`, `capture.png`,
`zen.png`, `trash.png`, `archive.png`, `history.png`, `preview.png`,
`english.png`.

## Die Idee

- **Atlas:** Alle Notizen liegen als Papierkarten auf einer unendlichen Fläche.
  Ziehen ordnet sie, Mausrad zoomt, die Minikarte navigiert. Wiki-Links werden
  als feine Fäden zwischen den Karten sichtbar. Doppelklick aufs leere Papier
  legt eine Notiz genau dort an; **Aufräumen** ordnet alle Karten neu, ohne
  Überlappungen.
- **Linsen:** Unten schaltet eine schwebende Leiste zwischen **Atlas**, **Board**,
  **Kalender** und **Netz** um. Es sind keine getrennten Apps, sondern andere
  Anordnungen derselben Karten.
- **Fokus-Blatt:** Doppelklick auf eine Karte öffnet ein großes Papierblatt mit
  Editor. Rechts liegen **Randnotizen** – Tags, Fälligkeit, Links, Backlinks,
  Verlauf und Aktionen. Schließen bringt dich zurück auf die Fläche.
- **Räumliche Tastatur:** Pfeiltasten wechseln zur nächsten Karte in Richtung;
  `Enter` öffnet sie. So bleibt die Fläche ohne Maus bedienbar.
- **Keine festen Panels:** Kommandoleiste, Linsenleiste und Karten schweben über
  dem Papier. Im Zen-Modus verschwindet auch das.
- **Feinschliff:** Karten heben sich beim Überfahren, Zoom-Prozentanzeige,
  Minikarte, Aufräumfunktion, Hover-Hinweise und eine ruhige Fokusblende.
- **Suche filtert die Fläche:** Tippen in die Kommandoleiste lässt nur passende
  Karten stehen; `Strg+K` öffnet die Befehlspalette.

## Designsprache

- Warmes Papier statt Tech-Dunkelblau: Creme, Tinte, ein **Zinnoberrot** als
  einziger Akzent; dunkle Variante in warmem Ruß.
- **Instrument Serif** für Titel und Karten, Fira Sans für UI, Monospace für
  Metadaten.
- Feines Punktraster, harte Offset-Schatten, 4–8 px Radien, leichte
  Kartenrotationen – wie angeheftete Zettel, nicht wie Formularfelder.
- Schwebende Pillen für Kommando- und Linsenleiste, eine Minikarte unten links,
  ein runder `+`-Knopf unten rechts.
- Zwei vollständige Themes (Hell/Dunkel/System) und fünf Akzente:
  Zinnober, Moos, Ozean, Pflaume, Gold.

## Funktionen

### Fläche und Karten
- unendliche Arbeitsfläche mit Ziehen, Zoomen und Minikarte
- automatische, überlappungsfreie Startpositionen; eigene Positionen bleiben
- Karten mit Titel, Vorschau, Tags, Fälligkeit, Status und Pin
- Wiki-Link-Fäden; Klick auf eine Karte wählt sie aus, Doppelklick öffnet sie
- Rechtsklick: öffnen, anheften, Status, archivieren, duplizieren, löschen

### Linsen
- **Board:** Idee / In Arbeit / Fertig, Karten per Drag & Drop oder Statusmenü
- **Kalender:** Monatsraster mit Fälligkeiten, Tagesagenda und „Neue Notiz“
- **Netz:** Wissensgraph mit Papierknoten, Fäden und Direktöffnung
- **Atlas:** freie räumliche Anordnung

### Fokus und Bearbeiten
- Markdown mit Live-Hervorhebung, Vorschau und Checklisten
- Klick auf ☐/☑ schaltet den Punkt um; Enter führt Listen fort
- Suche im Text (`Strg+Shift+F`) mit Trefferzähler
- Autosave, Wort-/Zeichenzähler, Lesezeit
- Tags, Fälligkeit, Status, Anheften, Verlauf (40 Versionen), Export
- Papierkorb und Archiv mit Undo; endgültige Aktionen mit Rückfrage
- Zen-Modus (`F11`): nur das Blatt

### Shell
- Befehlspalette (`Strg+K`) für Notizen und Aktionen
- Schnellerfassung (`Strg+Shift+N`)
- Suche, Archiv, Papierkorb und Menü in der schwebenden Kommandoleiste
- Deutsch und Englisch, Hell/Dunkel/System, fünf Akzente, Schriftgröße 12–22 px
- lokale SQLite-Datenbank mit FTS5, keine Cloud, keine Telemetrie

## Starten

```bash
cd ~/tinynotes

python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh
```

Oder, wenn installiert:

```bash
tinynotes
```

## Installieren

```bash
./install.sh
```

Legt Starter, Icon und den Befehl `tinynotes` in `~/.local/bin` an.

## Daten

| Datei | Inhalt |
|---|---|
| `data/tinynotes.db` | Notizen, Tags, Links, Verlauf, Kartenpositionen (SQLite/WAL) |
| `data/settings.json` | Theme, Akzent, Sprache, Fenster, letzte Notiz |
| `~/.local/share/tinynotes/` | Fallback, wenn das Programmverzeichnis nicht schreibbar ist |

Beim ersten Start werden alte TinyNotes-Daten einmalig importiert:
Godot-/Portable-Ordner (`notes/*.txt`, `groups.json`, `notes.json`) und die
SQLite-Datenbank der Tkinter-Zwischenversion. Danach wird ein Marker gesetzt.
Backup: TinyNotes schließen und `data/` kopieren.

## Tastenkürzel

| Taste | Aktion |
|---|---|
| `Strg+K` | Befehlspalette |
| `Strg+N` | neue Notiz im Fokus-Blatt |
| `Strg+Shift+N` | Schnellerfassung |
| `Strg+F` | Suche fokussieren (im Fokus: Textsuche) |
| `Strg+Shift+F` | im Text suchen |
| `Strg+1 … 4` | Atlas / Board / Kalender / Netz |
| `Strg+S` | sofort speichern |
| `F11` | Zen-Modus |
| `Pfeiltasten` | nächste Karte in Richtung auswählen |
| `Enter` | ausgewählte Karte öffnen |
| `Esc` | Overlay oder Fokus-Blatt schließen |
| `Strg+,` | Einstellungen |
| `Strg+Q` | beenden |

## Architektur

```
tinynotes/
├── database.py        SQLite, FTS5, Tags, Links, Verlauf, Canvas-Positionen
├── markdown.py        Markdown-Spans, Wiki-Links, HTML-Vorschau
├── controller.py      AppController: Slots/Properties/Modelle für QML
├── listmodels.py      Notiz-, Filter- und Dict-Modelle
├── graph.py           radiales Layout für das Netz
├── highlighter.py     QSyntaxHighlighter mit Serif-Überschriften
├── theme.py           Papierpaletten, Qt-Palette, Icon-URLs
├── strings.py         Deutsch/Englisch
├── migration.py       Import der alten Versionen
├── icon_provider.py   eingefärbte Lucide-SVGs
├── app.py             QGuiApplication + QQmlApplicationEngine
├── assets/            Icon + Instrument Serif
└── qml/
    ├── Main.qml       Fläche, Linsen, Fokus, Overlays
    ├── lenses/        AtlasLens, BoardLens, CalendarLens, WebLens
    ├── components/    Karten, Kommandoleiste, Linsenleiste, Fokus, Margin, …
    ├── overlays/      Palette, Capture, Einstellungen, Verlauf, Dialoge
    └── icons/         Lucide-SVGs
```

- QML kennt kein SQL; die Datenbank kennt keine UI.
- Der Controller ist die einzige Brücke und hält Modelle, Auswahl und Autosave.
- Kartenpositionen sind normalisiert in der Datenbank gespeichert, damit sie
  Fenstergröße und Neustarts überleben.

## Tests und Qualität

```bash
./check.sh     # oder: make check
```

1. **57 Unit-Tests**: Datenbank (inkl. Canvas-Positionen), Markdown,
   Einstellungen, Migration, v1→v3-Upgrade, Controller, QML-Vertrag.
2. **qmllint** über die komplette QML-Oberfläche.
3. **Headless UI-Smoke-Test** (`tools/ui_check.py`, 33 Prüfungen): Palette,
   Capture, Einstellungen, Linsenwechsel, Fokus-Blatt, Zen, Suche, Due-Picker,
   Markdown-Hilfe, Checklisten und QML-Laufzeitfehler.

Zusatzwerkzeuge:

```bash
.venv/bin/python tools/seed_demo.py     # Demo-Daten in .demo/
.venv/bin/python tools/shoot.py focus   # Screenshot nach screenshots/
```

## Bewusste Entscheidungen

- **Räumliche Fläche statt Liste und Seitenleiste:** Erinnerung an Positionen
  und Nachbarschaften ist stärker als alphabetische Ordnung.
- **Linsen statt Modi mit eigener Oberfläche:** Board, Kalender und Netz sind
  Anordnungen derselben Karten, keine getrennten Bereiche.
- **Fokus-Blatt statt Dauer-Editor:** Der Editor erscheint nur, wenn du ihn
  brauchst; die Fläche bleibt der Standard.
- **Tags statt Gruppen:** Notizen können in mehreren Kontexten liegen.
- **Kein Split-Screen, keine Zeilennummern, keine sieben Themes:** stattdessen
  eine klare Fläche, zwei vollständige Themes und fünf Akzente.

## Grenzen und Roadmap

- Desktop (Wayland/X11). Eine Android-App ist noch nicht gebaut; der SQLite-Kern
  ist dafür vorbereitet.
- Kein Cloud-Sync, keine Konten, keine Telemetrie.
- Noch keine Bilder/Anhänge, keine Tag-Verwaltung, keine Verschlüsselung.
- Board-Karten lassen sich per Drag & Drop und über das Statusmenü verschieben.
- Getestet mit Qt 6.12 / PySide6 6.12 auf CachyOS (KDE/Wayland).

## GitHub

Repository: **https://github.com/netcx604/tinynotes**

Das Repository ist vorbereitet:

- `.github/workflows/ci.yml` – Tests, `qmllint`, UI-Smoke-Test und Wheel-Build
- Issue-Templates für Bugs und Features
- Pull-Request-Template
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`
- MIT-Lizenz

Der Remote ist bereits gesetzt. Nach dem Anlegen des Repos auf GitHub:

```bash
git push -u origin main
```

Klonen:

```bash
git clone https://github.com/netcx604/tinynotes.git
```

## Lizenz

MIT. Lucide-Icons: ISC. Instrument Serif: SIL Open Font License.

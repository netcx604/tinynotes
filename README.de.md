# TinyNotes 4 — der Atlas

**Deutsch** · [English](README.md)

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
- Markdown mit Live-Hervorhebung, Vorschau, Tabellen, Fußnoten, Definitionen,
  Durchstreichen und Checklisten
- Rechtsklick-Menü mit Ausschneiden/Kopieren/Einfügen und einem Untermenü
  **Markdown einfügen** für Links, Wiki-Links, Checklisten, Listen, Tabellen,
  Code und Überschriften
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
- editierbare Markdown-Handbuch-Notiz mit Syntax- und Tastenkürzel-Referenz
- lokale SQLite-Datenbank mit FTS5, keine Cloud, keine Telemetrie
- portable Windows-11-/Linux-Builds mit verschlüsseltem USB-Tresor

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

## Windows 11

`TinyNotes-4.3.0-Windows-x64-Setup.exe` vom
[aktuellen Release](https://github.com/netcx604/tinynotes/releases) laden und
ausführen. Der Installer legt einen Startmenü-Eintrag, optional eine
Desktop-Verknüpfung und installiert TinyNotes unter `Program Files`.

Die Windows-Datei ist nicht signiert; SmartScreen kann warnen:
**Weitere Informationen → Trotzdem ausführen**.

Beim ersten Start fragt TinyNotes nach einem Tresor-Passwort. Die installierte
Version legt den verschlüsselten Tresor unter
`%LOCALAPPDATA%\TinyNotes\vault.tnv` ab; Deinstallieren löscht ihn nicht.

## Portable USB-Builds (Windows 11 / Linux)

Die portablen Builds hängen am [aktuellen Release](https://github.com/netcx604/tinynotes/releases):

- `TinyNotes-4.3.0-Windows-x64.zip`
- `TinyNotes-4.3.0-Linux-x86_64.tar.gz`
- `TinyNotes-4.3.0-Windows-x64-Setup.exe` (Installer, nicht portabel)

Archiv direkt auf einen USB-Stick entpacken und starten:

| System | Start |
|---|---|
| Windows 11 | `TinyNotes\TinyNotes.exe` |
| Linux | `TinyNotes/TinyNotes` |

Beim ersten Start fragt TinyNotes nach einem Tresor-Passwort (mindestens 8
Zeichen). Danach liegt auf dem Stick nur noch `data/vault.tnv`, ein mit
AES-256-GCM verschlüsselter Schnappschuss. Die SQLite-Datenbank wird während
der Laufzeit in das temporäre Verzeichnis des Betriebssystems entschlüsselt
und beim Beenden gelöscht. Auf dem Stick selbst landet keine Klartext-Datenbank.

- Das Passwort wird nirgends gespeichert. **Ohne Passwort gibt es keine
  Wiederherstellung.**
- `data/vault.tnv` sichern; darin steckt die komplette Notizdatenbank.
- Pro Stick immer nur eine TinyNotes-Instanz laufen lassen.
- Vorhandene Notizen übernehmen: TinyNotes schließen, `tinynotes.db` (und
  `tinynotes.db-wal` / `-shm`, falls vorhanden) **vor** dem ersten Start in den
  portablen `data/`-Ordner kopieren. Der erste Start importiert sie in
  `vault.tnv` und entfernt die Klartext-Datenbank.
- Die Windows-Datei ist nicht signiert; SmartScreen kann warnen:
  **Weitere Informationen → Trotzdem ausführen**.
- Die Linux-Builds sind für x86_64. Falls das Archiv das Ausführungsrecht
  verloren hat: `chmod +x TinyNotes`.

## Daten

| Datei | Inhalt |
|---|---|
| `data/vault.tnv` | verschlüsselter Tresor (AES-256-GCM) |
| `data/tinynotes.db` | unverschlüsselte Datenbank für Quell-Builds |
| `data/settings.json` | Theme, Akzent, Sprache, Fenster, letzte Notiz |
| `%LOCALAPPDATA%\TinyNotes\` | Datenordner der Windows-Installer-Version |
| `~/.local/share/tinynotes/` | Fallback für Quell-Builds |

Beim ersten Start importieren fertige Builds alte TinyNotes-Daten aus ihrem
eigenen Datenordner (`notes/*.txt`, `groups.json`, `notes.json`). Quell-Builds
schauen zusätzlich in die Godot-/Portable-Ordner und die SQLite-Datenbank der
Tkinter-Zwischenversion im Home-Verzeichnis. Danach wird ein Marker gesetzt.
Backup: TinyNotes schließen und `data/` kopieren.

### Verschlüsselung

Fertige Builds (Windows-Installer und portable Windows-/Linux-Builds)
verlangen immer einen Tresor. Quell-Builds nutzen weiter
`data/tinynotes.db`, außer du aktivierst den Tresor mit `TINYNOTES_VAULT=1`.

Der Tresor verwendet:

- scrypt (N=2¹⁵, r=8, p=1) für den 256-Bit-Schlüssel aus dem Passwort
- AES-256-GCM mit zufälligem Salt und Nonce für jeden Schnappschuss
- atomisches Ersetzen plus `fsync`; ein abgebrochenes Speichern behält den
  vorherigen Tresor
- keine Klartext-Notizen in `vault.tnv`, im Dateinamen oder daneben

`settings.json` enthält nur Oberflächen-Einstellungen, keinen Notiztext.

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
| `F1` | Tastenkürzel |
| `Strg+Shift+M` | Markdown-Hilfe |
| `Strg+Shift+G` | Markdown-Handbuch als Notiz |
| `Strg+Shift+H` | Verlauf |
| `Strg+Shift+E` | Notiz exportieren |
| `Strg+Shift+D` | Notiz duplizieren |
| `Strg+B` / `Strg+I` | fett / kursiv |
| `Strg+Shift+X` | durchgestrichen |
| `Strg+Shift+C` / `Strg+Shift+K` | Inline-Code / Codeblock |
| `Strg+Shift+L` / `Strg+Shift+U` | Wiki-Link / Web-Link |
| `Strg+Shift+7/8/9` | nummerierte Liste / Aufzählung / Checkliste |
| `Strg+Alt+1/2/3` | Überschrift 1 / 2 / 3 |
| `Strg+Shift+T/Q/R` | Tabelle / Zitat / Trennlinie |
| `Pfeiltasten` | nächste Karte in Richtung auswählen |
| `Enter` | Karte öffnen; in Listen fortsetzen |
| `Esc` | Overlay, Menü oder Fokus-Blatt schließen |
| `Strg+,` | Einstellungen |
| `Strg+Q` | beenden |

## Architektur

```
tinynotes/
├── database.py        SQLite, FTS5, Tags, Links, Verlauf, Canvas-Positionen
├── markdown.py        Markdown-Spans, Wiki-Links, HTML-Vorschau
├── markdown_guide.py  eingebaute, editierbare Markdown-Referenznotiz
├── controller.py      AppController: Slots/Properties/Modelle für QML
├── listmodels.py      Notiz-, Filter- und Dict-Modelle
├── graph.py           radiales Layout für das Netz
├── highlighter.py     QSyntaxHighlighter mit Serif-Überschriften
├── theme.py           Papierpaletten, Qt-Palette, Icon-URLs
├── strings.py         Deutsch/Englisch
├── migration.py       Import der alten Versionen
├── vault.py           AES-GCM-Tresor für portable Builds
├── icon_provider.py   eingefärbte Lucide-SVGs
├── app.py             QApplication + QQmlApplicationEngine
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

1. **70 Unit-Tests**: Datenbank (inkl. Canvas-Positionen), Markdown
   (inkl. Tabellen, Fußnoten und Durchstreichen), Einstellungen, Migration,
   v1→v3-Upgrade, Controller, Markdown-Handbuch, Tresor-Verschlüsselung,
   QML-Vertrag.
2. **qmllint** über die komplette QML-Oberfläche.
3. **Headless UI-Smoke-Test** (`tools/ui_check.py`, 42 Prüfungen): Palette,
   Capture, Einstellungen, Linsenwechsel, Fokus-Blatt, Zen, Suche, Due-Picker,
   Markdown-Hilfe, Checklisten, Formatierungs-Shortcuts, Rechtsklick-Menü,
   Tastenkürzel, Markdown-Handbuch und QML-Laufzeitfehler.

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

- Desktop (Wayland/X11, Windows-11-Installer und portabler Build). Eine
  Android-App ist noch nicht gebaut; der SQLite-Kern ist dafür vorbereitet.
- Kein Cloud-Sync, keine Konten, keine Telemetrie.
- Noch keine Bilder/Anhänge und keine Tag-Verwaltung.
- Noch keinen Dialog zum Ändern des Passworts und keine automatische Sperre;
  für einen neuen Schlüssel einen neuen Tresor anlegen und Notizen dorthin
  übernehmen.
- Board-Karten lassen sich per Drag & Drop und über das Statusmenü verschieben.
- Getestet mit Qt 6.12 / PySide6 6.12 auf CachyOS (KDE/Wayland); portable
  Builds entstehen per GitHub Actions für Linux x86_64 und Windows 11 x64.

## GitHub

Repository: **https://github.com/netcx604/tinynotes**

Das Repository ist vorbereitet:

- `.github/workflows/ci.yml` – Tests, `qmllint`, UI-Smoke-Test und Wheel-Build
- `.github/workflows/release.yml` – portable Linux-/Windows-Builds und
  Release-Dateien
- Issue-Templates für Bugs und Features
- Pull-Request-Template
- `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`
- MIT-Lizenz

Klonen:

```bash
git clone https://github.com/netcx604/tinynotes.git
```

Die CI läuft bei jedem Push und Pull Request.

## Lizenz

MIT. Lucide-Icons: ISC. Instrument Serif: SIL Open Font License.

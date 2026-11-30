# Mitmachen

TinyNotes ist ein lokales Desktop-Projekt. Kleine, klare Änderungen sind willkommen.

## Entwicklungsumgebung

```bash
git clone https://github.com/netcx604/tinynotes.git
cd tinynotes
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh
```

## Vor einem Pull Request

```bash
./check.sh
```

Das prüft:

- 57 Unit-Tests
- `qmllint` über die QML-Oberfläche
- den headless UI-Smoke-Test (`tools/ui_check.py`)

## Stil

- Python: Standardbibliothek, Typannotationen, kleine Funktionen, keine externen
  UI-Abhängigkeiten außer PySide6/Markdown.
- QML: Komponenten klein halten; Farben, Radien und Schriften nur aus `Theme`;
  Texte nur aus `Strings`.
- Datenbank: SQL nur in `database.py`; QML kennt kein SQL.
- Neue sichtbare Texte in `strings.py` **deutsch und englisch** ergänzen.
- Neue Icons als Lucide-SVG in `tinynotes/qml/icons/`.

## Tests

Unit-Tests liegen unter `tests/`, UI-Prüfungen in `tools/ui_check.py`.
Für neue Interaktionen bitte einen Test ergänzen, der ohne echten Bildschirm
läuft (`QT_QPA_PLATFORM=offscreen`).

## Commits

Kurze, imperative Commit-Nachrichten, z. B. `Fix card drag on empty canvas`.
Keine generierten Dateien, `.venv`, `data/` oder `.demo/` committen.

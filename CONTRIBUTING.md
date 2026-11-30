# Contributing

TinyNotes is a local desktop project. Small, clear changes are welcome.

## Development setup

```bash
git clone https://github.com/netcx604/tinynotes.git
cd tinynotes
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
./run.sh
```

## Before a pull request

```bash
./check.sh
```

This runs:

- 70 unit tests
- `qmllint` over the QML interface
- the headless UI smoke test (`tools/ui_check.py`)

## Style

- Python: standard library, type annotations, small functions, no UI dependency
  beyond PySide6/Markdown.
- QML: keep components small; take colours, radii and fonts only from `Theme`;
  take text only from `Strings`.
- Database: SQL only in `database.py`; QML never sees SQL.
- Add every new visible string to `strings.py` in **German and English**.
- Add new icons as Lucide SVGs in `tinynotes/qml/icons/`.

## Tests

Unit tests live in `tests/`, UI checks in `tools/ui_check.py`. For new
interactions, add a test that runs without a real display
(`QT_QPA_PLATFORM=offscreen`).

## Portable builds

```bash
.venv/bin/pip install cryptography pyinstaller
.venv/bin/pyinstaller packaging/tinynotes.spec --distpath dist --workpath build/pyinstaller
```

The resulting `dist/TinyNotes/` folder is the portable bundle. Tagged releases
are built for Linux and Windows by `.github/workflows/release.yml`. Portable
builds always use the encrypted vault and never store a plaintext database
next to the executable. The Windows job also compiles the installer from
`packaging/windows.iss`; that build keeps its vault in
`%LOCALAPPDATA%\TinyNotes`.

## Commits

Short, imperative commit messages, e.g. `Fix card drag on empty canvas`.
Do not commit generated files, `.venv`, `data/` or `.demo/`.

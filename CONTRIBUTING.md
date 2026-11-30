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

- 57 unit tests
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

## Commits

Short, imperative commit messages, e.g. `Fix card drag on empty canvas`.
Do not commit generated files, `.venv`, `data/` or `.demo/`.

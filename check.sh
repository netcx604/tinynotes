#!/usr/bin/env bash
# Run the full local quality gate.
set -euo pipefail
cd "$(dirname "$0")"

echo "[1/3] unit tests"
.venv/bin/python -m unittest discover -s tests

echo "[2/3] qmllint"
if .venv/bin/pyside6-qmllint tinynotes/qml/Main.qml 2>&1 | grep -Ei "error|syntax|non-existent|not a type"; then
  echo "qmllint reported errors" >&2
  exit 1
fi

echo "[3/3] headless UI smoke test"
.venv/bin/python tools/ui_check.py

echo "All checks passed."

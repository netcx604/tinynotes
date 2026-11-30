#!/usr/bin/env bash
# Install TinyNotes for the current user (venv + desktop entry + icon).
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -e .

install -d "$HOME/.local/share/applications"
install -d "$HOME/.local/share/icons/hicolor/256x256/apps"
install -m 644 tinynotes/assets/icon.png "$HOME/.local/share/icons/hicolor/256x256/apps/tinynotes.png"

sed \
  -e "s|^Exec=.*|Exec=$PWD/.venv/bin/tinynotes|" \
  -e "s|^Icon=.*|Icon=$HOME/.local/share/icons/hicolor/256x256/apps/tinynotes.png|" \
  tinynotes.desktop > "$HOME/.local/share/applications/tinynotes.desktop"

install -d "$HOME/.local/bin"
ln -sf "$PWD/.venv/bin/tinynotes" "$HOME/.local/bin/tinynotes"

update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
command -v kbuildsycoca6 >/dev/null && kbuildsycoca6 >/dev/null 2>&1 || true

echo "TinyNotes installed. Start it from the application menu or with: tinynotes"

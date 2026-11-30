#!/usr/bin/env bash
# Start TinyNotes from the source checkout.
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python -m tinynotes "$@"

"""Where TinyNotes keeps its data.

1. ``TINYNOTES_DATA`` environment variable.
2. Portable ``data/`` next to the source checkout or executable.
3. ``$XDG_DATA_HOME/tinynotes``.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "tinynotes"


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def is_portable() -> bool:
    """True for the packaged USB builds (PyInstaller) or an explicit override."""
    if os.environ.get("TINYNOTES_PORTABLE", "").strip().lower() in {"1", "true", "yes"}:
        return True
    return bool(getattr(sys, "frozen", False))


def vault_required() -> bool:
    """Portable builds always encrypt; source/installed builds can opt in."""
    override = os.environ.get("TINYNOTES_VAULT", "").strip().lower()
    if override in {"1", "true", "yes"}:
        return True
    if override in {"0", "false", "no"}:
        return False
    return is_portable()


def _writable(directory: Path) -> bool:
    try:
        directory.mkdir(parents=True, exist_ok=True)
        probe = directory / ".tinynotes-write-test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def data_dir() -> Path:
    override = os.environ.get("TINYNOTES_DATA", "").strip()
    if override:
        path = Path(override).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        return path

    root = app_root()
    if getattr(sys, "frozen", False) or (root / "pyproject.toml").exists():
        portable = root / "data"
        if _writable(portable):
            return portable

    base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    path = base / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def resources_dir() -> Path:
    """Directory that contains ``qml/`` and ``assets/`` (package, checkout or bundle)."""
    if getattr(sys, "frozen", False):
        frozen_root = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        for candidate in (frozen_root / "tinynotes", frozen_root):
            if (candidate / "qml").is_dir():
                return candidate
    package = Path(__file__).resolve().parent
    if (package / "qml").is_dir():
        return package
    return app_root()


def legacy_godot_dirs() -> list[Path]:
    candidates = [Path.home() / ".local" / "share" / "godot" / "app_userdata" / "TinyNotes"]
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            candidates.append(Path(appdata) / "Godot" / "app_userdata" / "TinyNotes")
    return [path for path in candidates if path.is_dir()]


def previous_python_dirs() -> list[Path]:
    """The intermediate Tkinter build kept its database here."""
    candidates = [
        Path.home() / "tinynotes-light" / "data",
        Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")) / "tinynotes",
    ]
    return [path for path in candidates if path.is_dir()]

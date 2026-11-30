"""Tests for portable/installed data directory selection."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tinynotes import paths


class PathsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.app = self.root / "TinyNotes"
        self.app.mkdir()
        self.environment = {
            "TINYNOTES_DATA": "",
            "TINYNOTES_PORTABLE": "",
            "TINYNOTES_VAULT": "",
            "XDG_DATA_HOME": str(self.root / "xdg"),
            "LOCALAPPDATA": str(self.root / "localappdata"),
        }

    def _frozen(self):
        return (
            patch.object(paths.sys, "frozen", True, create=True),
            patch.object(paths.sys, "executable", str(self.app / "TinyNotes.exe")),
            patch.dict(os.environ, self.environment),
        )

    def test_frozen_portable_without_installed_flag(self) -> None:
        frozen, executable, environment = self._frozen()
        with frozen, executable, environment:
            self.assertTrue(paths.is_portable())
            self.assertTrue(paths.vault_required())
            self.assertEqual(paths.data_dir(), self.app / "data")

    def test_installed_flag_uses_local_app_data(self) -> None:
        (self.app / "installed.flag").write_text("", encoding="utf-8")
        frozen, executable, environment = self._frozen()
        with frozen, executable, environment:
            self.assertFalse(paths.is_portable())
            self.assertTrue(paths.vault_required())
            self.assertEqual(paths.data_dir(), self.root / "xdg" / "tinynotes")

    def test_environment_can_disable_vault(self) -> None:
        frozen, executable, environment = self._frozen()
        with frozen, executable, environment:
            with patch.dict(os.environ, {"TINYNOTES_VAULT": "0"}):
                self.assertFalse(paths.vault_required())


if __name__ == "__main__":
    unittest.main()

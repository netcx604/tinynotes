"""Tests for the encrypted portable vault."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tinynotes.database import Database
from tinynotes.vault import (
    MAGIC,
    VaultError,
    VaultSession,
    WrongPassword,
    decrypt_bytes,
    encrypt_bytes,
    validate_password,
)

PASSWORD = "correct horse battery staple"


class VaultCryptoTests(unittest.TestCase):
    def test_roundtrip(self) -> None:
        plaintext = b"SQLite format 3\x00" + b"some private note content"
        blob = encrypt_bytes(PASSWORD, plaintext)
        self.assertTrue(blob.startswith(MAGIC))
        self.assertNotIn(b"private note", blob)
        self.assertEqual(decrypt_bytes(PASSWORD, blob), plaintext)

    def test_wrong_password_and_tampering(self) -> None:
        blob = encrypt_bytes(PASSWORD, b"SQLite format 3\x00secret")
        with self.assertRaises(WrongPassword):
            decrypt_bytes("another password", blob)

        damaged = bytearray(blob)
        damaged[-1] ^= 0x01
        with self.assertRaises(WrongPassword):
            decrypt_bytes(PASSWORD, bytes(damaged))

    def test_password_policy(self) -> None:
        with self.assertRaises(VaultError):
            validate_password("short")
        validate_password("long enough")


class VaultSessionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def test_create_persist_and_unlock(self) -> None:
        vault = self.root / "data" / "vault.tnv"
        session = VaultSession.create(vault, PASSWORD)
        try:
            note = session.db.create_note("Private", "attack at dawn")
            self.assertTrue(session.dirty)
            self.assertTrue(session.persist())
            self.assertFalse(session.dirty)
        finally:
            session.close()

        raw = vault.read_bytes()
        self.assertTrue(raw.startswith(MAGIC))
        self.assertNotIn(b"attack at dawn", raw)
        self.assertNotIn(b"Private", raw)

        with self.assertRaises(WrongPassword):
            VaultSession.unlock(vault, "not the password")

        reopened = VaultSession.unlock(vault, PASSWORD)
        try:
            restored = reopened.db.get_note(note.id)
            self.assertIsNotNone(restored)
            self.assertEqual(restored.title, "Private")
            self.assertEqual(restored.body, "attack at dawn")
        finally:
            reopened.close()

    def test_seed_from_plain_database(self) -> None:
        seed = self.root / "tinynotes.db"
        seed_db = Database(seed)
        seed_note = seed_db.create_note("Imported", "from the plaintext database")
        seed_db.close()

        vault = self.root / "vault.tnv"
        session = VaultSession.create(vault, PASSWORD, seed_db=seed)
        try:
            self.assertEqual(session.db.count(), 1)
            self.assertEqual(session.db.get_note(seed_note.id).title, "Imported")
        finally:
            session.close()

        reopened = VaultSession.unlock(vault, PASSWORD)
        try:
            self.assertEqual(reopened.db.count(), 1)
        finally:
            reopened.close()

    def test_close_writes_last_changes(self) -> None:
        vault = self.root / "vault.tnv"
        session = VaultSession.create(vault, PASSWORD)
        note = session.db.create_note("Closing", "must survive close")
        session.close()

        reopened = VaultSession.unlock(vault, PASSWORD)
        try:
            self.assertEqual(reopened.db.get_note(note.id).body, "must survive close")
        finally:
            reopened.close()


if __name__ == "__main__":
    unittest.main()

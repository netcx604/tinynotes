"""Encrypted vault used by the portable builds.

The USB stick only ever contains an AES-256-GCM encrypted snapshot
(``data/vault.tnv``).  While TinyNotes is running the SQLite database lives in
an owner-only temporary directory outside the USB stick; every change is
written back atomically as an encrypted snapshot.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from .database import Database

MAGIC = b"TNYV1"
SALT_BYTES = 16
NONCE_BYTES = 12
KEY_BYTES = 32
SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 1
MIN_PASSWORD = 8
MAX_PASSWORD = 1024
SQLITE_HEADER = b"SQLite format 3\x00"


class VaultError(Exception):
    """A vault could not be opened, created or written."""


class WrongPassword(VaultError):
    """The password did not authenticate the encrypted vault."""


def validate_password(password: str) -> None:
    if len(password) < MIN_PASSWORD:
        raise VaultError(f"The password must have at least {MIN_PASSWORD} characters.")
    if len(password) > MAX_PASSWORD:
        raise VaultError("The password is too long.")


def _derive_key(password: str, salt: bytes) -> bytes:
    return Scrypt(
        salt=salt,
        length=KEY_BYTES,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
    ).derive(password.encode("utf-8"))


def encrypt_bytes(password: str, plaintext: bytes) -> bytes:
    """Encrypt raw SQLite bytes into a self-contained vault blob."""
    validate_password(password)
    salt = os.urandom(SALT_BYTES)
    nonce = os.urandom(NONCE_BYTES)
    ciphertext = AESGCM(_derive_key(password, salt)).encrypt(nonce, plaintext, MAGIC)
    return MAGIC + salt + nonce + ciphertext


def decrypt_bytes(password: str, blob: bytes) -> bytes:
    """Decrypt a vault blob and verify that it contains a SQLite database."""
    header = len(MAGIC) + SALT_BYTES + NONCE_BYTES
    if len(blob) <= header or not blob.startswith(MAGIC):
        raise VaultError("This file is not a TinyNotes vault.")
    salt = blob[len(MAGIC) : len(MAGIC) + SALT_BYTES]
    nonce = blob[len(MAGIC) + SALT_BYTES : header]
    try:
        plaintext = AESGCM(_derive_key(password, salt)).decrypt(
            nonce, blob[header:], MAGIC
        )
    except InvalidTag as error:
        raise WrongPassword("Wrong password or damaged vault.") from error
    if not plaintext.startswith(SQLITE_HEADER):
        raise VaultError("The vault does not contain a TinyNotes database.")
    return plaintext


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        try:
            directory = os.open(path.parent, os.O_RDONLY)
        except OSError:
            return
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(temporary)
        except OSError:
            pass


def _copy_database(source: Path, target: Path) -> None:
    """Copy an existing SQLite database (including its WAL) into ``target``."""
    source_connection = sqlite3.connect(str(source), timeout=10)
    target_connection = sqlite3.connect(str(target), timeout=10)
    try:
        source_connection.backup(target_connection)
    finally:
        source_connection.close()
        target_connection.close()


def remove_plaintext_database(directory: Path) -> None:
    """Best-effort removal of a plaintext database after vault import.

    USB flash controllers and copy-on-write filesystems cannot guarantee that
    every old block disappears, but overwriting the file before unlinking
    avoids leaving the obvious file behind.
    """
    for suffix in ("", "-wal", "-shm"):
        path = directory / f"tinynotes.db{suffix}"
        if not path.exists():
            continue
        try:
            size = path.stat().st_size
            with path.open("r+b") as handle:
                remaining = size
                while remaining > 0:
                    chunk = min(1024 * 1024, remaining)
                    handle.write(b"\x00" * chunk)
                    remaining -= chunk
                handle.flush()
                os.fsync(handle.fileno())
        except OSError:
            pass
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass


class VaultSession:
    """An unlocked vault and its temporary working database."""

    def __init__(self, vault_path: Path, work_dir: Path | None = None) -> None:
        self.vault_path = Path(vault_path)
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        self._work_dir = (
            Path(work_dir)
            if work_dir is not None
            else Path(tempfile.mkdtemp(prefix="tinynotes-vault-"))
        )
        self._work_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self._work_dir, 0o700)
        except OSError:
            pass
        self.work_db_path = self._work_dir / "tinynotes.db"
        self.db: Database | None = None
        self.password: str | None = None
        self._dirty = False
        self._closed = False
        self.last_error = ""

    # ------------------------------------------------------------- lifecycle

    @classmethod
    def create(
        cls,
        vault_path: Path,
        password: str,
        *,
        seed_db: Path | None = None,
    ) -> "VaultSession":
        """Create a new encrypted vault, optionally seeded from a plaintext DB."""
        validate_password(password)
        session = cls(vault_path)
        try:
            if seed_db is not None and Path(seed_db).is_file():
                _copy_database(Path(seed_db), session.work_db_path)
            session.db = Database(session.work_db_path)
            session.password = password
            session.db.set_change_callback(session.mark_dirty)
            session._dirty = True
            session.persist()
            return session
        except Exception:
            session.discard()
            raise

    @classmethod
    def unlock(cls, vault_path: Path, password: str) -> "VaultSession":
        """Decrypt a vault and open its temporary working database."""
        blob = Path(vault_path).read_bytes()
        plaintext = decrypt_bytes(password, blob)
        session = cls(vault_path)
        try:
            descriptor = os.open(
                session.work_db_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600
            )
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(plaintext)
                handle.flush()
                os.fsync(handle.fileno())
            session.db = Database(session.work_db_path)
            session.password = password
            session.db.set_change_callback(session.mark_dirty)
            return session
        except Exception:
            session.discard()
            raise

    def mark_dirty(self) -> None:
        if not self._closed:
            self._dirty = True

    @property
    def dirty(self) -> bool:
        return self._dirty

    def persist(self) -> bool:
        """Write the current database state to the encrypted vault atomically."""
        if self._closed or not self._dirty or self.db is None or self.password is None:
            return False
        try:
            plaintext = self.db.snapshot()
            _atomic_write(self.vault_path, encrypt_bytes(self.password, plaintext))
        except Exception as error:
            self.last_error = str(error)
            raise
        self._dirty = False
        self.last_error = ""
        return True

    def close(self) -> None:
        if self._closed:
            return
        try:
            self.persist()
        finally:
            try:
                if self.db is not None:
                    self.db.close()
            finally:
                self.db = None
                self.password = None
                self._closed = True
                shutil.rmtree(self._work_dir, ignore_errors=True)

    def discard(self) -> None:
        """Drop the temporary database without writing the vault (failed setup)."""
        if self._closed:
            return
        try:
            if self.db is not None:
                self.db.close()
        finally:
            self.db = None
            self.password = None
            self._closed = True
            shutil.rmtree(self._work_dir, ignore_errors=True)

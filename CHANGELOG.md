# Changelog

## 4.2.0 — 2026-11-30

Windows 11 installer and installed-mode data handling:

- regular Windows 11 x64 installer (Inno Setup), alongside the portable ZIP
- installed builds keep data in `%LOCALAPPDATA%\TinyNotes`
- portable builds keep data next to the executable on the USB stick
- packaged Windows and Linux builds both use the encrypted vault
- release workflow smoke-tests the portable and installed Windows modes
- 3 new path tests (66 total)

## 4.1.0 — 2026-11-30

Portable, encrypted releases:

- portable builds for Windows 11 x64 and Linux x86_64 (PyInstaller)
- encrypted USB vault: AES-256-GCM with a scrypt-derived key
- the stick contains only `data/vault.tnv`; the working SQLite database lives
  in the OS temporary directory and is removed on exit
- first launch creates the vault password; later launches unlock it
- existing plaintext `data/tinynotes.db` is imported once when a portable vault
  is created, then removed
- atomic vault writes with `fsync`; interrupted saves keep the previous vault
- lock indicator in the command bar
- GitHub Actions release workflow for portable Linux and Windows assets
- 6 new vault tests (63 total)

The interface remains the 4.0 Atlas.

## 4.0.0 — 2026-11-30

Complete interface rebuild as a spatial **Atlas**:

- notes as paper cards on a zoomable canvas with a minimap
- four lenses: Atlas, Board, Calendar, Web
- focus sheet with editor and margin notes instead of a permanent editor/inspector
- floating command bar, lens bar, quick capture, zen mode
- new design language: warm paper, Instrument Serif, vermilion
- per-note canvas positions (database schema v3)
- double-click empty canvas creates a note; tidy-up arranges all cards
- arrow keys navigate spatially between cards
- GitHub setup: CI, templates, licence, contribution guide

The database, full-text search, tags, wiki links, history, archive, trash and
migration from 3.x remain.

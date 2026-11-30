# Security

TinyNotes runs entirely locally. There are no accounts, no cloud and no
telemetry. The database lives in the application's data folder.

Packaged Windows/Linux builds (including the Windows installer) encrypt the
note database at rest with AES-256-GCM and a password-derived scrypt key. On a
portable USB stick the decrypted SQLite database exists only in the operating
system's temporary directory while the app is running. `settings.json`
contains UI preferences, not note text. There is no password recovery.

## Reporting

Please do **not** report security issues as a public issue. Contact the address
listed on the GitHub profile of **netcx604** instead. If none is listed, open an
issue without exploitable details and ask for a private contact.

## Scope

- SQL injection or path traversal during import
- unexpected network access
- data loss after a crash or update
- unsafe opening of links from Markdown
- vault authentication, password handling or plaintext leakage on the USB stick

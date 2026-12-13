# LabManager Security Implementation Guide

[Persian version](SECURITY_IMPLEMENTATION_FA.md)

This document describes security controls implemented on the default branch, main.

## Implemented controls

- **Stable session key:** LABMANAGER_SECRET_KEY is used when configured. Otherwise, a random key is created in the data directory and reused on later runs. The default path is instance/secret_key; LABMANAGER_INSTANCE_DIR changes the data directory. The data directory is ignored by Git. Never commit or share the key.
- **Environment key validation:** a configured key must contain at least 32 characters.
- **CSRF:** all POST requests require a session-bound token. Forms for records, samples, results, and assistant queries include a token.
- **Session cookie:** HttpOnly and SameSite=Lax are enabled. Set LABMANAGER_COOKIE_SECURE=true when using real HTTPS.
- **Security headers:** MIME sniffing and frame embedding are restricted, referrer and browser capabilities are limited, and a baseline CSP is applied.
- **Request body limit:** requests are limited to 1 MB.
- **Network restrictions:** the default bind address is 127.0.0.1. Non-loopback origins and Host headers outside the allowlist are rejected. These controls do not replace authentication; do not expose the app through a reverse proxy, tunnel, or network.
- **Local authentication:** users sign in with a username and password. Passwords are stored using Werkzeug password hashing. The session is cleared and regenerated at login.
- **Roles and permissions:** administrators can access all sections and manage accounts; technicians can create and view laboratory records; viewers are read-only. Write requests from viewers return 403.
- **First administrator bootstrap:** on Windows, run.bat invokes python -m scripts.create_admin --if-needed and prompts for the initial administrator account. On other platforms, run python -m scripts.create_admin from the project root. No default password exists.
- **Account management:** administrators can create accounts, change roles, and deactivate other accounts. The last active administrator and the current administrator cannot be locked out by account changes. Users can change their own passwords.
- **Login throttling:** after five failed attempts for a username, further attempts are limited until the 15-minute window expires. Expired records are cleaned during login and successful login clears the username's counter. A dummy hash check is performed for unknown or limited usernames to reduce timing differences.
- **Session lifecycle:** authenticated sessions expire after 30 minutes of inactivity. A database session version is checked; password changes and resets increment it and invalidate prior sessions.
- **Password reset:** administrators can set a temporary password for another account; the user must change it at next login. Newly created accounts are also restricted until their initial password is changed.

## Optional configuration

Automatic session-key generation is sufficient for local use. In managed environments, inject the key through a secure environment variable and never place it in Git, source code, screenshots, or error reports.

PowerShell example:

~~~powershell
$env:LABMANAGER_SECRET_KEY = "a-long-random-secret-at-least-32-characters"
$env:LABMANAGER_COOKIE_SECURE = "false"
python app.py
~~~

For actual HTTPS, set LABMANAGER_COOKIE_SECURE=true. Enabling it for local HTTP may prevent the browser from sending the session cookie.

- **Database migrations:** ordered, idempotent migrations use PRAGMA user_version through schema version 4. The app refuses to start if the database schema is newer than the application. Upgrades from older databases are tested with data preservation.
- **Audit events:** successful/failed login, logout, password changes, account creation/updates, and selected record mutations are recorded. Only administrators can view the audit page. Events do not store patient names/codes, result values, passwords, or assistant prompt text. The audit table is not tamper-proof and is not an independent audit system.

## Backup and restore

- python -m scripts.backup_database creates a consistent snapshot using SQLite Backup API, runs integrity_check and foreign_key_check, and avoids unintended overwrite in backups/.
- The default database path is instance/labmanager.sqlite3. LABMANAGER_INSTANCE_DIR is shared by the app, backup, restore, and process lock.
- python -m scripts.restore_database <backup-path> checks schema version and file integrity, creates a pre-restore copy of the current database, and then replaces it.
- Stop the application before restore. Interactive restore requires the exact word RESTORE; --yes is for deliberate non-interactive use.
- Schema migrations run on next startup when required. Backup files are ignored by Git.

## Operational logging and backup retention

- labmanager.log is written in JSON format under the configured data directory (default instance/), rotates at 1 MB, and retains up to three old files.
- Request logs contain correlation ID, HTTP method, endpoint name, status code, and processing time. They do not contain request bodies, query strings, IP addresses, usernames, or laboratory content.
- Responses include X-Request-ID. Internal errors show a generic message and a tracking identifier.
- Routine backup retention keeps the newest seven snapshots; five pre-restore copies are retained separately.
- Logs and backups are local files and must be stored with restricted filesystem access.

## Tests

Automated tests cover POST rejection without CSRF, core CRUD routes, security headers, cookie settings, invalid input, XSS, SQL injection, and local assistant restrictions. Run:

~~~bash
python -m unittest discover -s tests -v
~~~

## Remaining limitations

These controls do not make the application ready for real patient data or network deployment. Actual Windows Task Scheduler and restore operation, audit retention and access review, additional abuse controls, independent penetration testing, production secret management, and privacy assessment remain open. Login throttling is username-based; there is no independent IP rate limit in the loopback-only version. This is an educational portfolio prototype, not a diagnostic or clinical decision tool.

## Additional hardening

- Centralized validators for text, dates, positive integer IDs, finite numbers, and reference ranges.
- Date-format validation and sample-status allowlist.
- Rejection of non-finite numeric values such as NaN and Infinity.
- Limits on form memory use and multipart form sections.
- SQLite connection timeout and busy_timeout.
- Cross-Origin-Opener-Policy, Cross-Origin-Resource-Policy, and X-Permitted-Cross-Domain-Policies headers.
- Cache-Control: no-store to prevent application responses from being cached.
- Ollama redirects are rejected; request timeout and 2 MB model-response limit are enforced.
- Record-search output is minimized; full names, record creation dates, and internal IDs are not sent to the local model.
- Ollama URL is restricted to a loopback base URL without path, query, or fragment.
- Regression tests cover invalid input, XSS, SQL injection, oversized model responses, and disallowed URLs.
- Security workflow runs pip-audit, Bandit, and Gitleaks with full Git history.
- GitHub Actions are pinned to full commit SHAs; Dependabot proposes weekly dependency and Actions updates.

## Local access hardening

- Requests whose origin is not loopback are rejected with HTTP 403.
- Host header accepts only localhost, 127.0.0.1, and ::1.
- Ollama requests bypass environment proxy settings.
- Regression tests cover non-local origins, invalid Host headers, and valid local Host values.

**Important limitation:** behind a reverse proxy or tunnel, the application may see the proxy's loopback address as the request origin. Despite local authentication and RBAC, do not expose the app through a reverse proxy, tunnel, or network until the deployment architecture has been designed and independently assessed.

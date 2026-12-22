# LabManager

[Documentation index](docs/README.md) · [Persian index](docs/README_FA.md)

> **An educational laboratory-management application and software-engineering portfolio project.**  
> Built with Python, Flask, and SQLite, with Persian right-to-left and English left-to-right interfaces, plus an optional local AI assistant.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://github.com/nimakhoshnoudfar/LabManager/actions/workflows/tests.yml/badge.svg)](https://github.com/nimakhoshnoudfar/LabManager/actions/workflows/tests.yml)

**English** · [فارسی](README_FA.md) · [Open-source guide](OPEN_SOURCE.md)

## Screenshots

### English dashboard (LTR)

![LabManager dashboard in English](docs/screenshots/dashboard-en.png)

This image was captured from the running application with English selected and LTR layout verified. Persian-interface screenshots belong only in the Persian README. See the [localized screenshot guide](docs/SCREENSHOTS.md) for the automated capture and publication process.

## Overview

LabManager is a local-first demonstration of a laboratory workflow. It brings together basic record management, sample tracking, result entry, role-based access, audit events, database recovery, and an optional AI assistant that runs through Ollama on the same machine.

The project demonstrates application architecture, security-conscious development, testing, and documentation. It includes fictional starter records so you can explore the workflow without using real personal or clinical information.

## Features

- **Bilingual interface:** switch between Persian (RTL) and English (LTR) from any page.
- **Dashboard:** overview counts and recent laboratory results.
- **Record management:** register fictional patients and laboratory samples.
- **Result entry:** record test results and display status against configured reference ranges.
- **Access control:** local login and three roles — administrator, technician, and read-only viewer.
- **Security controls:** password hashing, CSRF protection, session controls, login throttling, request validation, and privacy-minimal audit events.
- **Operational logging:** structured, rotating logs designed to avoid recording request bodies, query strings, or laboratory values.
- **Database resilience:** SQLite initialization, integrity-checked backups, and guarded restore with a pre-restore safety copy.
- **Optional local AI:** a Persian-language assistant using Ollama and narrowly scoped, read-only laboratory tools.

## Quick start

### Windows

1. Install Python 3.15.
2. Download or clone this repository and extract it if you downloaded a ZIP archive.
3. Run `run.bat`.
4. On first launch, follow the terminal prompt to create the initial administrator account.
5. Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

Keep the terminal window open while using the application. Press `Ctrl+C` in that window to stop it. The first run creates a Python 3.15 virtual environment and installs the hash-locked Python packages, so an internet connection is needed during initial setup.

### Manual setup

From the repository root:

```powershell
py -3.15 -m venv .venv
.venv/Scripts/python.exe -m pip install --require-hashes -r requirements-lock.txt
.venv/Scripts/python.exe -m scripts.create_admin --if-needed
.venv/Scripts/python.exe app.py
```

On macOS or Linux:

```bash
python3.15 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-lock.txt
.venv/bin/python -m scripts.create_admin --if-needed
.venv/bin/python app.py
```

Then visit [http://127.0.0.1:5000](http://127.0.0.1:5000). The application is configured for loopback access only.

## Accounts and roles

LabManager does not ship with default credentials. Create the first administrator during the Windows launcher flow or by running the account-creation command above.

| Role | Permissions |
| --- | --- |
| **Administrator** | Full application access and account management |
| **Technician** | View and enter laboratory records |
| **Viewer** | Read-only access |

Passwords are stored as hashes. Repeated failed login attempts are throttled per username. Sessions expire after 30 minutes of inactivity; password resets revoke existing sessions. New or reset accounts must replace their temporary password before accessing the rest of the application.

## Optional local AI assistant

The assistant can connect to an Ollama service running on the same computer. Install Ollama, then download the default model:

```bash
ollama pull qwen2.5:7b
```

Ollama usually starts its local service automatically. If it is not running, start it in a separate terminal with `ollama serve`. LabManager uses these defaults:

- Ollama URL: `http://127.0.0.1:11434`
- Model: `qwen2.5:7b`

You can override them with `LABMANAGER_OLLAMA_URL` (loopback addresses only) and `LABMANAGER_OLLAMA_MODEL`. The assistant's tools are read-only and limited to selected laboratory summaries and lookups. It cannot modify records and must not be used for diagnosis or clinical decisions. The core application remains usable when Ollama is unavailable.

## Backups and restore

Create an integrity-checked database backup:

```powershell
.venv/Scripts/python.exe -m scripts.backup_database
```

Before restoring, stop LabManager. Then provide the backup file path:

```powershell
.venv/Scripts/python.exe -m scripts.restore_database backups/labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3
```

Restore validates the backup and creates a safety copy of the current database before replacing it. By default, routine backups are stored in the ignored `backups/` directory; the newest seven routine snapshots and five pre-restore safety copies are retained. Backup files contain database records and must be protected accordingly.

To install the daily Windows backup task (02:00, while the current user is logged on):

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install_backup_task.ps1
```

Remove it with `scripts/remove_backup_task.ps1`. See the [Windows operations checklist](docs/WINDOWS_OPERATIONS_FA.md) for task verification, restore rehearsal, and separate session-key backup guidance.

## Configuration and data location

- Default database: `instance/labmanager.sqlite3`.
- Set `LABMANAGER_INSTANCE_DIR` to move the application data directory. The database, backups, restore workflow, process lock, and persistent session key use this configured location.
- If `LABMANAGER_SECRET_KEY` is not set, LabManager generates a random key and stores it in the instance directory (by default, `instance/secret_key`) for reuse across restarts.
- Keep the instance directory private. Never commit or share the session key, database, or backup files.

## Run tests

Install the requirements, then run:

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

GitHub Actions runs the automated test suite for pushes and pull requests.

## Security and intended use

> **Important:** LabManager is a local educational and portfolio project, not a validated laboratory information system.

- Use fictional/demo records only. Do not enter real patient, personal, or clinical data.
- The server binds to `127.0.0.1`; do not expose it to a LAN, reverse proxy, tunnel, or the public internet.
- Authentication and security controls do not make network or production deployment safe.
- The application is not validated, certified, or intended for clinical decisions, regulated laboratory operations, or production use.
- Automated tests and security controls are not a substitute for independent security, privacy, or regulatory assessment.

## Project documentation

| Document | Description |
| --- | --- |
| [Roadmap](ROADMAP.md) · [Persian roadmap](ROADMAP_FA.md) | Planned work and project direction |
| [Security policy](SECURITY.md) | How to report a security vulnerability and contact the maintainer |
| [Defect reporting](docs/DEFECT_REPORTING.md) · [فارسی](docs/DEFECT_REPORTING_FA.md) | How to report reproducible application and documentation defects |
| [Defect reporting](docs/DEFECT_REPORTING.md) · [فارسی](docs/DEFECT_REPORTING_FA.md) | How to report reproducible application and documentation defects |\n| [Security audit](docs/SECURITY_AUDIT_FA.md) · [Security review](docs/SECURITY_REVIEW_FA.md) | Security findings and review notes |
| [Security implementation](docs/SECURITY_IMPLEMENTATION_FA.md) | Implemented security controls |
| [Contributing](CONTRIBUTING.md) | Contribution workflow and expectations |
| [Open-source guide](OPEN_SOURCE.md) · [راهنمای فارسی](OPEN_SOURCE_FA.md) | License, governance, and community guidance |
| [License policy](LICENSE_POLICY.md) | Project and dependency licensing |
| [Third-party notices](docs/THIRD_PARTY_NOTICES.md) | Third-party license notices |
| [Dependency license review](docs/DEPENDENCY_LICENSE_REVIEW.md) | Dependency license inventory and review |
| [Windows operations](docs/WINDOWS_OPERATIONS_FA.md) | Backup, restore, and Windows operations |
| [Changelog](CHANGELOG.md) · [Persian changelog](CHANGELOG_FA.md) | Dated project changes in both languages |
| [Documentation policy](docs/DOCUMENTATION_POLICY.md) · [سیاست فارسی](docs/DOCUMENTATION_POLICY_FA.md) | Mandatory bilingual documentation and review rules |

## License

The LabManager project is released under the [MIT License](LICENSE). Third-party dependencies, Ollama, and model weights are governed by their own licenses; see the [license policy](LICENSE_POLICY.md) and [third-party notices](docs/THIRD_PARTY_NOTICES.md).

---

[Read the complete Persian guide](README_FA.md).

# LabManager User Guide

[Persian version](USER_GUIDE_FA.md) · [Back to documentation index](README.md)

## 1. Purpose and safety boundary

LabManager is an educational, local-first demonstration of a laboratory workflow. It is not a validated laboratory information system. Use fictional demonstration records only. Never enter real patient information, identifiable health data, or data used for clinical decisions. Do not expose the application to a LAN, reverse proxy, tunnel, or the public internet.

This guide describes the basic functionality available in the current application.

## 2. Install and start the application

### Windows quick start

1. Install Python 3.15.
2. Download the repository ZIP from GitHub and extract it, or clone the repository.
3. Open the extracted project directory.
4. Run `run.bat`.
5. On first launch, follow the terminal prompt to create the initial administrator account.
6. Open `http://127.0.0.1:5000` in the same computer's browser.
7. Keep the terminal window open while using the application. Press `Ctrl+C` in that window to stop it.

The first run creates a virtual environment and installs the hash-locked dependencies. An internet connection is required for this initial installation.

### Manual installation

From the repository root, create a virtual environment, install the hash-locked dependencies, create the first administrator, and start the server:

**Windows PowerShell**
```powershell
py -3.15 -m venv .venv
.venv/Scripts/python.exe -m pip install --require-hashes -r requirements-lock.txt
.venv/Scripts/python.exe -m scripts.create_admin --if-needed
.venv/Scripts/python.exe app.py
```

**macOS or Linux**
```bash
python3.15 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-lock.txt
.venv/bin/python -m scripts.create_admin --if-needed
.venv/bin/python app.py
```

Then open `http://127.0.0.1:5000`. The server is configured for loopback access only.

## 3. Sign in and change language

LabManager does not include default credentials. Sign in with the administrator account created during first-time setup. The language selector switches the interface between Persian (right-to-left) and English (left-to-right); the selection is retained in the browser session.

New accounts and accounts whose passwords were reset must change their temporary password before using the other application pages. To change a password later, open the account password page, enter the current password, enter a new password twice, and save it. Passwords must contain 12–128 characters.

Sessions expire after 30 minutes of inactivity. Sign out when finished, especially on a shared computer.

## 4. Understand the dashboard

The dashboard summarizes the number of registered demonstration patients, samples, and results. It also shows recently entered results and provides shortcuts to the patient, sample, and result pages. Select a summary link or shortcut to open the corresponding list or form.

## 5. Register and search for a patient record

1. Open **Patients** from the application navigation.
2. In **Register new patient**, enter a unique patient code (for example, `P-1003`) and a display name.
3. Select **Register patient**.
4. To find an existing record, enter its code or display name in the search field and submit the search.
5. Review the patient list, including the code, display name, and creation date.

Use fictional names and codes only. The display name is a demonstration label, not a place to store real patient identity.

## 6. Register a laboratory sample

A sample must be linked to an existing patient record.

1. Open **Samples**.
2. Enter a unique sample code.
3. Select the associated patient from the patient list.
4. Enter the sample type.
5. Optionally enter the collection date.
6. Select the sample status: received, in progress, or completed.
7. Select **Register sample**.
8. Confirm that the new sample appears in the sample list.

The sample list displays the sample code, associated display name, type, collection date, and status.

## 7. Enter and review a result

1. Open **Results**.
2. Select an existing sample.
3. Enter the test name.
4. Enter the numeric result and its unit.
5. Enter the lower and upper reference limits when they are applicable and known for the demonstration.
6. Select **Register result**.
7. Review the result list. It displays the test, associated demonstration patient, sample code, value, reference interval, and calculated status.

The displayed status is a comparison with the reference limits entered in the form. It is not a medical interpretation, diagnosis, or clinical recommendation. Do not use this feature for patient care.

## 8. Manage local user accounts (administrator)

Only an administrator can manage user accounts.

1. Open **User accounts**.
2. Enter a username that uses 3–32 letters, digits, periods, underscores, or hyphens.
3. Set an initial password of 12–128 characters.
4. Choose one role:
   - **Technician:** can view and enter laboratory records.
   - **Viewer:** read-only access.
   - **Administrator:** full application access, including account management.
5. Create the account and deliver the initial password through a secure, separate channel.
6. Ask the user to change the temporary password after signing in.
7. To update another account, choose its role and active/inactive state, then save.
8. To reset another user's password, enter a temporary password and select **Reset**. The account must change it at next sign-in.

The application prevents disabling or demoting the last active administrator. Do not grant administrator privileges unless they are required.

## 9. Use the optional local assistant

The assistant is optional. It requires Ollama running on the same computer and the configured model. The default model is `qwen2.5:7b`; obtain it with:

```bash
ollama pull qwen2.5:7b
```

If Ollama is not already running, start it in a separate terminal with `ollama serve`. Open **Assistant**, enter a question about demonstration statistics or recorded workflow information, and submit it.

The assistant uses narrowly scoped, read-only tools. It cannot change records. Prompts and data are processed by the local Ollama service; the assistant is not a diagnostic tool and must not be used for clinical decisions. The core application remains usable when Ollama is unavailable.

## 10. Review the audit-event page

Users with access to the audit page can review the latest application events, including the UTC timestamp, actor, event type, record type, and record identifier. The log intentionally omits names, record codes, laboratory values, and passwords. It is an operational event view, not a tamper-proof audit system or an independent compliance record.

## 11. Back up and restore the local database

Create an integrity-checked backup:

**Windows PowerShell**
```powershell
.venv/Scripts/python.exe -m scripts.backup_database
```

**macOS or Linux**
```bash
.venv/bin/python -m scripts.backup_database
```

Before restoring, stop LabManager. Then pass the path to a backup file:

**Windows PowerShell**
```powershell
.venv/Scripts/python.exe -m scripts.restore_database backups/labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3
```

**macOS or Linux**
```bash
.venv/bin/python -m scripts.restore_database backups/labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3
```

Restore validates the backup and creates a safety copy of the current database before replacing it. Routine backups are stored in the ignored `backups/` directory. The application retains the newest seven routine backups and five pre-restore safety copies by default.

Backup files contain the application's database. Restrict access to them and never commit or publicly share them. For Windows Task Scheduler setup, removal, and a manual restore rehearsal, follow the [Windows operations guide](WINDOWS_OPERATIONS.md).

## 12. Data location and sensitive files

The default database is `instance/labmanager.sqlite3`. Set `LABMANAGER_INSTANCE_DIR` to use another data directory. The persistent session key is stored in that directory unless `LABMANAGER_SECRET_KEY` is supplied through the environment.

Keep the data directory, session key, database, and backups private. Do not add them to version control. The repository's `.gitignore` excludes the standard local data and secret-file patterns.

## 13. Troubleshooting

- **The application does not start:** confirm Python 3.15 is installed and that the terminal is in the project directory. Review the terminal output before retrying.
- **A login is temporarily blocked:** repeated failed attempts are throttled per username. Wait for the throttle window to expire and verify the username and password.
- **The assistant is unavailable:** confirm Ollama is running locally and that the configured model is installed. Other application pages do not require Ollama.
- **A sample is missing from the result form:** register its patient and sample first.
- **A restore fails:** do not delete the current database or backup. Review the error and use a known-good backup; preserve the pre-restore safety copy.

For a reproducible application defect, use the [defect reporting guide](DEFECT_REPORTING.md). For a suspected security vulnerability, do not open a public issue; follow the [security policy](../SECURITY.md).

## 14. Related project documentation

- [Installation and project overview](../README.md)
- [Windows operations and backup checklist](WINDOWS_OPERATIONS.md)
- [Security policy](../SECURITY.md)
- [Defect reporting](DEFECT_REPORTING.md)
- [Contribution guide](../CONTRIBUTING.md)
- [License and third-party notices](../LICENSE_POLICY.md)

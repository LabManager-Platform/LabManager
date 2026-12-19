# LabManager Windows Operations Guide

[نسخهٔ فارسی](WINDOWS_OPERATIONS_FA.md)

This guide is for local operation of the educational LabManager application. Use synthetic data for every test. Never perform restore rehearsals with real patient information.

## 1. Prepare the Python environment

1. Open PowerShell in the LabManager project root.
2. Run:

~~~powershell
.\run.bat
~~~

The launcher creates the .venv environment, installs the hash-locked Python 3.15 dependencies, checks the initial administrator account, and starts the app. When the browser opens, return to the same PowerShell window and press Ctrl+C to stop LabManager before continuing.

## 2. Install the daily backup task

~~~powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_backup_task.ps1
~~~

The task runs daily at 02:00, only while the same Windows user is logged on. It retains the newest seven routine SQLite backups.

## 3. Inspect and run the task

~~~powershell
Get-ScheduledTask -TaskName "LabManager-Database-Backup"
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup"
~~~

Trigger an immediate test:

~~~powershell
Start-ScheduledTask -TaskName "LabManager-Database-Backup"
Start-Sleep -Seconds 15
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup" |
    Format-List LastRunTime, LastTaskResult
Get-ChildItem .\backups\labmanager-*.sqlite3 |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 3
~~~

After the task finishes, LastTaskResult must be 0 and a fresh labmanager-*.sqlite3 file must exist in the backups directory. If the task is still running, wait a few seconds and check again.

Run the read-only host validator:

~~~powershell
.\scripts\validate_windows_host.ps1
~~~

It checks the scheduled task, backup age, SQLite integrity/schema, and prints ACLs for the instance directory, session key, application log, and backup directory. Review the ACL output manually; the script does not change permissions.

## 4. Run the synthetic backup/restore rehearsal

The following test creates temporary synthetic SQLite databases, tests backup and restore, and verifies that a pre-restore safety copy preserves the previous database. It does not modify the live instance\labmanager.sqlite3 database:

~~~powershell
.\.venv\Scripts\python.exe -m unittest tests.test_backup_restore
~~~

The test must finish with OK. Do not use the manual restore command against a database that contains real patient information. If a separate manual restore rehearsal is needed, use a dedicated instance containing fictional records only.

## 5. Review Windows filesystem ACLs

The validator prints access-control entries for:
- The configured instance directory
- instance\secret_key
- instance\labmanager.log
- The backups directory

Confirm that access is limited to the Windows account that operates LabManager and the necessary local administrators/system principals. Do not remove inherited permissions blindly; record the actual icacls output and investigate unexpected users or broad write access before changing anything.

Record the Windows version:

~~~powershell
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsBuildNumber
~~~

## 6. Remove the scheduled task

~~~powershell
powershell -ExecutionPolicy Bypass -File .\scripts\remove_backup_task.ps1
~~~

This removes only the scheduled task; it does not delete backup files.

## 7. Protect the session key

Application backup stores the SQLite database; it does not include the session-key file. The key is usually stored in instance\secret_key or in the directory configured by LABMANAGER_INSTANCE_DIR.

- Keep the data directory and key private and restrict Windows filesystem permissions.
- Keep a separate encrypted copy of the key in a secure location.
- Never put the key in Git, email, messaging applications, or public backups.
- When restoring to a new computer or directory, securely restore the same key so sessions and cookie signatures remain stable.
- The SQLite database and session key are separate assets; backing up one does not back up the other.

## Validation limitation

GitHub-hosted Windows CI does not prove that the scheduled task and ACLs are correct on the owner's computer. The local task run, fresh backup, synthetic restore test, and ACL review must all be completed on the actual Windows installation before signing off v0.2.0.

## 8. Install the automatic Python runtime updater

After the Python migration automation has been merged into `main`, install the local scheduled task once:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_python_update_task.ps1
~~~

The task checks the exact stable Python version declared by `.python-version` on `origin/main` every day at 07:15. It uses winget to install or update the matching Python minor release, creates a separate staging virtual environment, installs the main-branch hash lock, and runs the complete unit test suite. It replaces `.venv` only after installation and tests succeed; the previous environment is retained as a rollback copy. If LabManager is running, the update is deferred until the next scheduled run.

The task runs as the current Windows user while logged on. Before changing the environment, it verifies that the local runtime files match `origin/main`; if the checkout is behind or differs, it safely defers the update until the project is synchronized. It does not change the project source checkout, database, backups, or session key. Review its log at `%LOCALAPPDATA%\LabManager\python-runtime-update.log`.

Inspect or remove the task:

~~~powershell
Get-ScheduledTask -TaskName "LabManager-Python-Runtime-Update"
Get-ScheduledTaskInfo -TaskName "LabManager-Python-Runtime-Update"
Unregister-ScheduledTask -TaskName "LabManager-Python-Runtime-Update" -Confirm:$false
~~~

This local task is a one-time setup requirement; subsequent supported Python updates are checked and installed automatically after the corresponding baseline migration is merged to `main`.

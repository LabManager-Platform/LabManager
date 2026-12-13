# LabManager Windows Operations Guide

[نسخهٔ فارسی](WINDOWS_OPERATIONS_FA.md)

This guide is for local operation of the educational LabManager application. Use synthetic data for every test. Never perform these steps with real patient information.

## 1. Install the daily backup task

1. Run run.bat once to create the virtual environment and install dependencies.
2. Open PowerShell in the LabManager project root.
3. Run:

~~~powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_backup_task.ps1
~~~

The task runs daily at 02:00, only while the same Windows user is logged on.

## 2. Inspect and run the task

Inspect the task and its last result:

~~~powershell
Get-ScheduledTask -TaskName "LabManager-Database-Backup"
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup"
~~~

To trigger an immediate test:

~~~powershell
Start-ScheduledTask -TaskName "LabManager-Database-Backup"
Start-Sleep -Seconds 10
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup"
Get-ChildItem .\backups\labmanager-*.sqlite3 | Sort-Object LastWriteTime -Descending | Select-Object -First 3
~~~

After the task finishes, LastTaskResult must be zero and a new labmanager-*.sqlite3 file must exist in the backups directory. If the task is still running, check again after a few seconds.

## 3. Practice restore with synthetic data

Only practice database restore when LabManager is closed and the database contains synthetic data.

1. Create a fresh backup:

~~~powershell
.\.venv\Scripts\python.exe -m scripts.backup_database
~~~

2. Record the path of the new backup.
3. Close the application and restore using the actual backup path:

~~~powershell
.\.venv\Scripts\python.exe -m scripts.restore_database ".\backups\labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3"
~~~

4. When prompted, enter RESTORE only if you are certain that the selected file is correct.
5. Confirm the "Pre-restore safety backup" message, restart the application, and verify login and display of synthetic records.

The restore script creates a safety copy before replacing the database. This does not replace periodic restore drills or keeping a backup outside the computer.

## 4. Remove the scheduled task

~~~powershell
powershell -ExecutionPolicy Bypass -File .\scripts\remove_backup_task.ps1
~~~

This removes only the scheduled task; it does not delete backup files.

## 5. Protect the session key

Application backup stores the SQLite database; it does not include the session-key file. The key is usually stored in instance\secret_key or in the directory configured by LABMANAGER_INSTANCE_DIR.

- Keep the data directory and key private and restrict Windows filesystem permissions.
- Keep a separate encrypted copy of the key in a secure location.
- Never put the key in Git, email, messaging applications, or public backups.
- When restoring to a new computer or directory, securely restore the same key so sessions and cookie signatures remain stable.
- The SQLite database and session key are separate assets; backing up one does not back up the other.

## Validation limitation

GitHub automated tests validate code behavior in CI, but actual Task Scheduler operation, filesystem permissions, and restore must be verified on a Windows computer. Until this checklist has been completed successfully, do not describe the operation as validated on Windows.

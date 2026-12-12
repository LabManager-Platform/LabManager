$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$taskName = "LabManager-Database-Backup"

if (-not (Test-Path $python)) {
    throw "Python environment not found. Run run.bat once before installing the scheduled backup."
}

$action = New-ScheduledTaskAction -Execute $python -Argument "-m scripts.backup_database --keep 7" -WorkingDirectory $projectRoot
$trigger = New-ScheduledTaskTrigger -Daily -At "2:00AM"
$principal = New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Description "Creates a verified LabManager SQLite backup and retains the newest seven routine snapshots." -Force | Out-Null

Write-Host "Scheduled task '$taskName' installed. It runs daily at 02:00 when this Windows user is logged on."

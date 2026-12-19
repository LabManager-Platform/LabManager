[CmdletBinding()]
param(
    [string]$TaskName = "LabManager-Database-Backup",
    [int]$MaxBackupAgeHours = 30
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$backupDirectory = Join-Path $projectRoot "backups"
$instanceDirectory = if ($env:LABMANAGER_INSTANCE_DIR) {
    [Environment]::ExpandEnvironmentVariables($env:LABMANAGER_INSTANCE_DIR)
} else {
    Join-Path $projectRoot "instance"
}
$problems = [System.Collections.Generic.List[string]]::new()

Write-Host "LabManager Windows host validation (read-only)" -ForegroundColor Cyan
Write-Host "Project: $projectRoot"
Write-Host "Instance: $instanceDirectory"
Write-Host "Backup directory: $backupDirectory"

if (-not (Test-Path $python -PathType Leaf)) {
    $problems.Add("Python virtual environment not found at $python")
} else {
    Write-Host "Python environment: present" -ForegroundColor Green
}

$task = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if (-not $task) {
    $problems.Add("Scheduled task '$TaskName' is not installed")
} else {
    Write-Host "Scheduled task: $($task.State)"
    $taskInfo = Get-ScheduledTaskInfo -TaskName $TaskName
    Write-Host "Last run: $($taskInfo.LastRunTime)"
    Write-Host "LastTaskResult: $($taskInfo.LastTaskResult)"
    if ($taskInfo.LastTaskResult -ne 0) {
        $problems.Add("LastTaskResult is not zero; run the task and inspect its history")
    }
}

$latestBackup = Get-ChildItem -LiteralPath $backupDirectory -Filter "labmanager-*.sqlite3" -File -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTimeUtc -Descending |
    Select-Object -First 1

if (-not $latestBackup) {
    $problems.Add("No routine SQLite backup was found")
} else {
    $age = [DateTime]::UtcNow - $latestBackup.LastWriteTimeUtc
    Write-Host "Latest backup: $($latestBackup.FullName)"
    Write-Host "Backup age (hours): $([Math]::Round($age.TotalHours, 2))"
    if ($age.TotalHours -gt $MaxBackupAgeHours) {
        $problems.Add("Latest backup is older than $MaxBackupAgeHours hours")
    }
    if (Test-Path $python -PathType Leaf) {
        $env:LABMANAGER_INSTANCE_DIR = $instanceDirectory
        $validation = & $python -c "from scripts.db_utils import validate_database; import sys; info=validate_database(sys.argv[1]); print('Schema version:', info['schema_version']); print('SQLite integrity:', info['integrity'])" $latestBackup.FullName
        if ($LASTEXITCODE -ne 0) {
            $problems.Add("SQLite backup integrity/schema validation failed")
        } else {
            $validation | ForEach-Object { Write-Host $_ -ForegroundColor Green }
        }
    }
}

Write-Host ""
Write-Host "Filesystem ACL review (inspect the listed principals; this script does not change permissions):"
$aclTargets = @(
    $instanceDirectory,
    (Join-Path $instanceDirectory "secret_key"),
    (Join-Path $instanceDirectory "labmanager.log"),
    $backupDirectory
)
foreach ($target in $aclTargets) {
    if (Test-Path -LiteralPath $target) {
        Write-Host ""
        Write-Host "--- $target ---"
        & icacls.exe $target
    } else {
        Write-Host "Not present: $target"
    }
}

if ($problems.Count -gt 0) {
    Write-Host ""
    Write-Host "VALIDATION NEEDS ATTENTION:" -ForegroundColor Red
    $problems | ForEach-Object { Write-Host "- $_" -ForegroundColor Red }
    exit 1
}

Write-Host ""
Write-Host "Automated host checks passed. Review ACL output manually before sign-off." -ForegroundColor Green

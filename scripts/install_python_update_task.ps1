[CmdletBinding()]
param()
$ErrorActionPreference = "Stop"
$scriptPath = Join-Path $PSScriptRoot "update_python_runtime.ps1"
if (-not (Test-Path $scriptPath)) { throw "Missing updater script: $scriptPath" }
$taskName = "LabManager-Python-Runtime-Update"
$actionArgs = '-NoProfile -ExecutionPolicy Bypass -File "' + $scriptPath + '"'
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $actionArgs
$trigger = New-ScheduledTaskTrigger -Daily -At 7:15AM
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2)
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Checks the LabManager main-branch Python baseline and safely rebuilds its virtual environment after tests pass." -Force | Out-Null
Write-Output "Installed daily task '$taskName' for the current Windows user."
Write-Output "It runs at 7:15 AM while the user is logged on and does not update Python while LabManager is running."

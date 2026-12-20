[CmdletBinding()]
param(
    [switch]$ValidateOnly
)

Set-StrictMode -Version 2.0
$ErrorActionPreference = "Stop"

function Invoke-LabManagerRuntimeUpdate {
    param(
        [bool]$ValidationOnly
    )

    $exitCode = 1
    $repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
    $logRoot = Join-Path $env:LOCALAPPDATA "LabManager"
    $logPath = Join-Path $logRoot "python-runtime-update.log"
    $lockPath = Join-Path $logRoot "python-runtime-update.lock"
    $lockStream = $null
    $transcriptStarted = $false
    $locationPushed = $false
    $lockTempPath = $null
    $staging = $null
    $backup = $null
    $newVenvInstalled = $false
    $replacementCompleted = $false
    $currentVenv = Join-Path $repo ".venv"

    try {
        if (-not (Test-Path -LiteralPath $logRoot)) {
            New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
        }

        Start-Transcript -Path $logPath -Append -ErrorAction Stop | Out-Null
        $transcriptStarted = $true

        do {
            # Exclusive file lock prevents overlapping scheduled/manual executions.
            try {
                $lockStream = [System.IO.File]::Open(
                    $lockPath,
                    [System.IO.FileMode]::OpenOrCreate,
                    [System.IO.FileAccess]::ReadWrite,
                    [System.IO.FileShare]::None
                )
            }
            catch [System.IO.IOException] {
                Write-Output "Another LabManager runtime update is already running. This run is deferred."
                $exitCode = 0
                break
            }

            Push-Location -LiteralPath $repo
            $locationPushed = $true

            Write-Output "LabManager runtime update started."
            Write-Output "Repository: $repo"
            Write-Output "Validation-only mode: $ValidationOnly"

            # Fetch references only. Never pull, merge, reset, or modify the checkout.
            & git fetch origin main --quiet
            if ($LASTEXITCODE -ne 0) {
                throw "git fetch origin main failed."
            }

            $branch = (& git branch --show-current 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $branch -ne "main") {
                throw "The checkout must be on the main branch. Current branch: '$branch'."
            }

            $head = (& git rev-parse HEAD 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0) {
                throw "Could not resolve local HEAD."
            }

            $remoteHead = (& git rev-parse origin/main 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0) {
                throw "Could not resolve origin/main."
            }

            if ($head -ne $remoteHead) {
                throw "Local HEAD does not exactly match origin/main. Sync and review the checkout manually before retrying."
            }

            $statusLines = @(& git status --porcelain=v1 --untracked-files=all 2>&1)
            if ($LASTEXITCODE -ne 0) {
                throw "Could not inspect Git working-tree status."
            }
            if ($statusLines.Count -gt 0) {
                $statusText = $statusLines -join [Environment]::NewLine
                throw "The Git working tree is not clean. No runtime changes were made.`n$statusText"
            }

            $target = (& git show origin/main:.python-version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $target -notmatch '^3\.\d{1,2}\.\d+$') {
                throw "The remote .python-version is missing or invalid: '$target'."
            }

            $versionParts = $target.Split(".")
            $minor = "$($versionParts[0]).$($versionParts[1])"

            $launcherOutput = (& py "-$minor" --version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $launcherOutput -ne "Python $target") {
                throw "Required Python $target is not available through the Python launcher. Found: '$launcherOutput'. Install the exact version manually, then retry."
            }

            # Defer while the application is running from this repository.
            $runningProcesses = @(
                Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" -ErrorAction SilentlyContinue |
                    Where-Object {
                        $_.CommandLine -and
                        $_.CommandLine.IndexOf($repo, [System.StringComparison]::OrdinalIgnoreCase) -ge 0 -and
                        $_.CommandLine -match '(^|\s|[\\/])app\.py["'']?(\s|$)'
                    }
            )
            if ($runningProcesses.Count -gt 0) {
                Write-Output "LabManager appears to be running. Update deferred; the next scheduled run can retry."
                $exitCode = 0
                break
            }

            $lockText = (& git show origin/main:requirements-lock.txt 2>&1 | Out-String)
            if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($lockText)) {
                throw "Could not read requirements-lock.txt from origin/main."
            }

            $lockTempPath = Join-Path $env:TEMP ("labmanager-requirements-" + [guid]::NewGuid().ToString("N") + ".txt")
            [System.IO.File]::WriteAllText(
                $lockTempPath,
                $lockText,
                (New-Object System.Text.UTF8Encoding($false))
            )

            $sha256 = [System.Security.Cryptography.SHA256]::Create()
            try {
                $lockHash = ([System.BitConverter]::ToString(
                    $sha256.ComputeHash([System.IO.File]::ReadAllBytes($lockTempPath))
                )).Replace("-", "").ToLowerInvariant()
            }
            finally {
                $sha256.Dispose()
            }

            # A matching marker means this exact runtime and lockfile are already installed.
            $markerPath = Join-Path $currentVenv ".labmanager-runtime.json"
            $existingPython = Join-Path $currentVenv "Scripts\python.exe"
            if (-not $ValidationOnly -and
                (Test-Path -LiteralPath $currentVenv) -and
                (Test-Path -LiteralPath $markerPath) -and
                (Test-Path -LiteralPath $existingPython)) {
                try {
                    $marker = Get-Content -LiteralPath $markerPath -Raw | ConvertFrom-Json
                    if ($marker.python_version -eq $target -and $marker.lock_sha256 -eq $lockHash) {
                        $existingVersion = (& $existingPython --version 2>&1 | Out-String).Trim()
                        if ($LASTEXITCODE -eq 0 -and $existingVersion -eq "Python $target") {
                            Write-Output "The existing .venv already matches Python $target and the current dependency lock. No rebuild is required."
                            $exitCode = 0
                            break
                        }
                        Write-Output "The existing .venv executable failed version verification; the environment will be rebuilt."
                    }
                }
                catch {
                    Write-Output "The existing runtime marker or Python executable is invalid; the environment will be rebuilt and validated."
                }
            }

            $staging = Join-Path $repo (".venv-staging-" + [guid]::NewGuid().ToString("N"))
            Write-Output "Creating isolated staging environment: $staging"

            & py "-$minor" -m venv $staging
            if ($LASTEXITCODE -ne 0) {
                throw "Could not create the staging virtual environment."
            }

            $stagingPython = Join-Path $staging "Scripts\python.exe"
            if (-not (Test-Path -LiteralPath $stagingPython)) {
                throw "The staging Python executable was not created."
            }

            $stagingVersion = (& $stagingPython --version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $stagingVersion -ne "Python $target") {
                throw "Staging environment has the wrong Python version: '$stagingVersion'."
            }

            Write-Output "Installing hash-verified dependencies."
            & $stagingPython -m pip install --require-hashes -r $lockTempPath
            if ($LASTEXITCODE -ne 0) {
                throw "Hash-verified dependency installation failed."
            }

            Write-Output "Checking installed dependency consistency."
            $pipCheckOutput = @(& $stagingPython -m pip check 2>&1)
            $pipCheckOutput | ForEach-Object { Write-Output $_ }
            if ($LASTEXITCODE -ne 0) {
                throw "pip check reported dependency errors."
            }

            Write-Output "Running the unittest suite."
            $previousErrorActionPreference = $ErrorActionPreference
            try {
                $ErrorActionPreference = "Continue"
                $testOutput = @(& $stagingPython -m unittest discover -s tests -v 2>&1)
                $testExitCode = $LASTEXITCODE
            }
            finally {
                $ErrorActionPreference = $previousErrorActionPreference
            }

            $testOutput | ForEach-Object { Write-Output $_ }
            if ($testExitCode -ne 0) {
                throw "The unittest suite failed. The existing .venv was not replaced."
            }

            $markerData = [ordered]@{
                python_version = $target
                lock_sha256    = $lockHash
                created_utc    = [DateTime]::UtcNow.ToString("o")
                git_commit     = $head
            }
            $markerJson = $markerData | ConvertTo-Json -Depth 4
            [System.IO.File]::WriteAllText(
                (Join-Path $staging ".labmanager-runtime.json"),
                $markerJson,
                (New-Object System.Text.UTF8Encoding($false))
            )

            if ($ValidationOnly) {
                Write-Output "VALIDATION SUCCEEDED. The staging environment passed dependency installation, pip check, and unittest."
                Write-Output "The existing .venv was not created, replaced, or modified."
                $exitCode = 0
                break
            }

            # Keep the previous environment as a sibling on the same volume.
            if (Test-Path -LiteralPath $currentVenv) {
                $backup = Join-Path $repo (".venv-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss") + "-" + [guid]::NewGuid().ToString("N"))
                Move-Item -LiteralPath $currentVenv -Destination $backup
            }

            Move-Item -LiteralPath $staging -Destination $currentVenv
            $staging = $null
            $newVenvInstalled = $true

            # Verify the installed location after the rename.
            $installedPython = Join-Path $currentVenv "Scripts\python.exe"
            if (-not (Test-Path -LiteralPath $installedPython)) {
                throw "The new .venv is missing its Python executable after replacement."
            }

            $installedVersion = (& $installedPython --version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $installedVersion -ne "Python $target") {
                throw "Post-install verification failed. Expected Python $target; found '$installedVersion'."
            }

            $replacementCompleted = $true
            $exitCode = 0
            Write-Output "Runtime successfully installed: Python $target."
            if ($backup) {
                Write-Output "Previous environment retained at: $backup"
            }
        } while ($false)
    }
    catch {
        Write-Warning ("Runtime update failed: " + $_.Exception.Message)
        $exitCode = 1
    }
    finally {
        # If post-swap verification failed, preserve the failed environment and restore the old one.
        if ($newVenvInstalled -and -not $replacementCompleted -and (Test-Path -LiteralPath $currentVenv)) {
            try {
                $failedVenv = Join-Path $repo (".venv-failed-" + (Get-Date -Format "yyyyMMdd-HHmmss") + "-" + [guid]::NewGuid().ToString("N"))
                Move-Item -LiteralPath $currentVenv -Destination $failedVenv
                Write-Warning "The failed new environment was preserved at: $failedVenv"
            }
            catch {
                Write-Warning "Could not move the failed new environment aside: $_"
                $exitCode = 1
            }
        }

        if (-not $replacementCompleted -and $backup -and
            (Test-Path -LiteralPath $backup) -and
            -not (Test-Path -LiteralPath $currentVenv)) {
            try {
                Move-Item -LiteralPath $backup -Destination $currentVenv
                Write-Output "Rollback completed: the previous .venv was restored."
            }
            catch {
                Write-Warning "CRITICAL: automatic rollback failed. Previous environment remains at '$backup'. Error: $_"
                $exitCode = 1
            }
        }

        if ($staging -and (Test-Path -LiteralPath $staging)) {
            try {
                Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction Stop
            }
            catch {
                Write-Warning "Could not remove temporary staging environment '$staging': $_"
            }
        }

        if ($lockTempPath -and (Test-Path -LiteralPath $lockTempPath)) {
            Remove-Item -LiteralPath $lockTempPath -Force -ErrorAction SilentlyContinue
        }

        if ($locationPushed) {
            Pop-Location
        }

        if ($null -ne $lockStream) {
            $lockStream.Dispose()
        }

        if ($transcriptStarted) {
            Stop-Transcript | Out-Null
        }
    }

    return $exitCode
}

$code = Invoke-LabManagerRuntimeUpdate -ValidationOnly ([bool]$ValidateOnly)
exit $code

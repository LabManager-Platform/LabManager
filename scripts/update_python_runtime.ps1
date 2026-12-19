[CmdletBinding()]
param()
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$logRoot = Join-Path $env:LOCALAPPDATA "LabManager"
$logPath = Join-Path $logRoot "python-runtime-update.log"
New-Item -ItemType Directory -Path $logRoot -Force | Out-Null
Start-Transcript -Path $logPath -Append | Out-Null
try {
    Push-Location $repo
    try {
        & git fetch origin main --quiet
        if ($LASTEXITCODE -ne 0) { throw "Could not fetch origin/main." }
        $target = (& git show origin/main:.python-version).Trim()
        if ($LASTEXITCODE -ne 0 -or $target -notmatch '^3\.\d{1,2}\.\d+$') {
            throw "The remote .python-version is missing or invalid."
        }
        $minor = ($target.Split('.')[0..1] -join '.')
        & git diff --quiet HEAD origin/main -- .python-version run.bat requirements-lock.txt
        if ($LASTEXITCODE -ne 0) {
            Write-Output "Local runtime files differ from origin/main. Sync the project checkout before applying the Python update; retrying tomorrow."
            exit 0
        }
        $running = Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" -ErrorAction SilentlyContinue |
            Where-Object {
                $_.CommandLine -and $_.CommandLine.Contains($repo) -and
                $_.CommandLine -match '(^|\s)app\.py(\s|$)'
            }
        if ($running) {
            Write-Output "LabManager is running. Update deferred; the scheduled task will retry tomorrow."
            exit 0
        }
        $versionOutput = (& py "-$minor" --version 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -ne 0 -or $versionOutput -ne "Python $target") {
            $packageId = "Python.Python.$minor"
            Write-Output "Updating $packageId to satisfy Python $target."
            & winget upgrade --id $packageId --exact --silent --accept-package-agreements --accept-source-agreements
            if ($LASTEXITCODE -ne 0) {
                & winget install --id $packageId --exact --scope user --silent --accept-package-agreements --accept-source-agreements
                if ($LASTEXITCODE -ne 0) { throw "winget could not install or upgrade $packageId." }
            }
            $versionOutput = (& py "-$minor" --version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -ne 0 -or $versionOutput -ne "Python $target") {
                throw "Expected Python $target after installation; found '$versionOutput'."
            }
        } else {
            Write-Output "Python $target is already installed."
        }
        $lockText = (& git show origin/main:requirements-lock.txt | Out-String)
        if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($lockText)) {
            throw "Could not read the main-branch dependency lock."
        }
        $lockPath = Join-Path $env:TEMP ("labmanager-requirements-" + [guid]::NewGuid().ToString("N") + ".txt")
        [System.IO.File]::WriteAllText($lockPath, $lockText, [System.Text.UTF8Encoding]::new($false))
        $staging = Join-Path $repo (".venv-python-update-" + $target.Replace(".", "-"))
        if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
        & py "-$minor" -m venv $staging
        if ($LASTEXITCODE -ne 0) { throw "Could not create the staging virtual environment." }
        $python = Join-Path $staging "Scripts\python.exe"
        & $python -m pip install --require-hashes -r $lockPath
        if ($LASTEXITCODE -ne 0) { throw "Hash-verified dependency installation failed." }
        & $python -m unittest discover -s tests -v
        if ($LASTEXITCODE -ne 0) { throw "The test suite failed; the existing .venv was not replaced." }
        $currentVenv = Join-Path $repo ".venv"
        $backup = Join-Path $repo (".venv-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
        if (Test-Path $currentVenv) { Move-Item $currentVenv $backup }
        try {
            Move-Item $staging $currentVenv
        } catch {
            if (Test-Path $backup) { Move-Item $backup $currentVenv }
            throw
        }
        Write-Output "Python runtime and .venv successfully updated to $target."
        Write-Output "Previous environment retained at: $backup"
        Remove-Item $lockPath -Force -ErrorAction SilentlyContinue
    } finally { Pop-Location }
} catch {
    Write-Error $_
    exit 1
} finally { Stop-Transcript | Out-Null }

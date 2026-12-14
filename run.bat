@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo          LabManager - راه‌اندازی
echo ==========================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo در حال ساخت محیط اجرای Python 3.15...
    where py >nul 2>nul
    if not errorlevel 1 (
        py -3.15 -m venv .venv
        if not errorlevel 1 goto venv_ready
    )
    python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 15) and sys._is_gil_enabled() else 1)"
    if errorlevel 1 goto python_version
    python -m venv .venv
    if errorlevel 1 goto failed
)

:venv_ready
".venv\Scripts\python.exe" -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 15) and sys._is_gil_enabled() else 1)"
if errorlevel 1 goto python_version

echo در حال بررسی و نصب کتابخانه‌های قفل‌شده...
".venv\Scripts\python.exe" -m pip install --require-hashes -r requirements-lock.txt
if errorlevel 1 goto failed

echo.
echo بررسی حساب مدیر اولیه...
".venv\Scripts\python.exe" -m scripts.create_admin --if-needed
if errorlevel 1 goto failed

echo.
echo برنامه در http://127.0.0.1:5000 باز می‌شود.
echo برای بستن برنامه، در همین پنجره Ctrl+C را بزن.
start "" "http://127.0.0.1:5000"
".venv\Scripts\python.exe" app.py
goto end

:python_version
echo.
echo LabManager requires Python 3.15. Install Python 3.15 or recreate the .venv with Python 3.15.
pause
goto end

:failed
echo.
echo راه‌اندازی ناموفق بود. اتصال اینترنت و نصب بودن Python 3.15 را بررسی کن.
echo اگر خطا باقی ماند، از همین پنجره عکس بفرست.
pause

:end
endlocal

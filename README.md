# LabManager

> **Project status:** v0.2.0 security foundation; educational portfolio project under active development.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://github.com/nimakhoshnoudfar/LabManager/actions/workflows/tests.yml/badge.svg)](https://github.com/nimakhoshnoudfar/LabManager/actions/workflows/tests.yml)

**English | [فارسی](#فارسی) | [راهنمای فارسی کامل](README_FA.md)**

## English

LabManager is a small educational laboratory-management demo with a Persian right-to-left interface, built with Python, Flask, and SQLite.

### Preview

![LabManager Persian RTL dashboard](https://github.com/user-attachments/assets/5b3906cc-8c47-41a6-a1d1-cdc3419b7d65)

### Features

- Dashboard with counts and recent results
- Local authentication, role-based permissions, privacy-minimal audit log, and rotating structured operational logs
- Patient and sample registration
- Lab result entry with reference-range status
- Persian AI assistant powered by a local Ollama model, with read-only lab data tools
- SQLite storage created automatically on first run
- Fictional starter records for exploring the app

### Quick start on Windows

1. Install Python 3 and extract the ZIP.
2. Double-click <code>run.bat</code>. It creates the virtual environment if needed, installs dependencies, and prompts you to create the first administrator account when no account exists.
3. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

Keep the command window open while using the app. Press <code>Ctrl+C</code> there to stop it.

To start it from PowerShell instead:

~~~powershell
py -3 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe -m scripts.create_admin --if-needed
.venv/Scripts/python.exe app.py
~~~

On macOS or Linux, use <code>python3 -m venv .venv</code>, then <code>.venv/bin/python -m pip install -r requirements.txt</code>, <code>.venv/bin/python -m scripts.create_admin --if-needed</code>, and <code>.venv/bin/python app.py</code>.

### Local accounts and roles

The first launch creates no default credentials. The Windows launcher prompts you to create the first administrator account; on other platforms run `python -m scripts.create_admin` before starting the app. Passwords are stored as password hashes, not plaintext.

The login endpoint limits repeated failures to five attempts per username in a 15-minute window. Administrators can create accounts with one of three roles: **admin** (full access and account management), **technician** (view and enter laboratory records), and **viewer** (read-only access). Every user can change their own password. New and reset accounts must replace their temporary password before using the app. Sessions expire after 30 minutes of inactivity, and password resets revoke existing sessions. The app remains loopback-only; authentication does not make public or network deployment safe.

### Database backup and restore

Create a consistent, integrity-checked backup with:

~~~powershell
.venv/Scripts/python.exe -m scripts.backup_database
~~~

Stop LabManager before restoring. Restore validates the backup, creates a pre-restore safety copy automatically, then replaces the database:

~~~powershell
.venv/Scripts/python.exe -m scripts.restore_database backups/labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3
~~~

Backups are stored under the ignored `backups/` directory by default. The newest seven routine snapshots and five pre-restore safety copies are retained. Keep backup files in a secure location; they contain the database records. Restore only backups you trust.

To install a daily Windows backup task (02:00, while your user is logged on), run `powershell -ExecutionPolicy Bypass -File scripts/install_backup_task.ps1`. Remove it with `scripts/remove_backup_task.ps1`. On macOS/Linux, schedule `python -m scripts.backup_database --keep 7` with the operating system scheduler.

For a Windows Task Scheduler verification checklist, restore rehearsal, and separate session-key backup guidance, see [Windows operations (Persian)](docs/WINDOWS_OPERATIONS_FA.md).

### Local AI assistant

The assistant uses Ollama on the same machine; it does not send questions or lab data to an external AI service. Install Ollama, then download the default model and start the Ollama service:

~~~sh
ollama pull qwen2.5:7b
~~~

Ollama normally starts its local service automatically. If needed, start it with <code>ollama serve</code> in a separate terminal, then run LabManager. The assistant uses <code>http://127.0.0.1:11434</code> and the <code>qwen2.5:7b</code> model by default. Override these with <code>LABMANAGER_OLLAMA_URL</code> (loopback only) and <code>LABMANAGER_OLLAMA_MODEL</code>. Questions are answered by a language model that can call narrowly scoped, read-only tools for lab statistics, pending samples, out-of-range results, and lookups. The assistant cannot change records and is not for clinical decisions. The app itself remains usable when Ollama is unavailable; assistant requests show an availability error.

### Run tests

After installing the requirements, run the automated checks with:

~~~powershell
.venv/Scripts/python.exe -m unittest discover -s tests -v
~~~

GitHub Actions runs the same test suite on pushes and pull requests.

### Data and configuration

- The default SQLite path is <code>instance/labmanager.sqlite3</code>. Set <code>LABMANAGER_INSTANCE_DIR</code> to use another data directory; the app, backup, restore, and process lock share that location.
- The app listens only on <code>127.0.0.1</code> and is intended for local learning and portfolio demos.
- <code>LABMANAGER_SECRET_KEY</code> is optional. If unset, LabManager generates a random key once and stores it in <code>instance/secret_key</code> (or the configured instance directory) for reuse across restarts. Keep the instance directory private and include the key in secure backups; never commit or share it.

### Note

This is a portfolio and learning project. Use the included fictional records; the app is not intended for real patient data or clinical decisions.

**License:** LabManager is released under the [MIT License](LICENSE). You may use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, subject to the license notice and disclaimer requirements.

Security review, licensing, and contribution guidance: [Security audit](docs/SECURITY_AUDIT_FA.md) · [Security policy](SECURITY.md) · [License policy](LICENSE_POLICY.md) · [Third-party notices](docs/THIRD_PARTY_NOTICES.md) · [Contributing](CONTRIBUTING.md). · [Open-source project guide](OPEN_SOURCE.md).

### Roadmap

Planned improvements are tracked in [ROADMAP.md](ROADMAP.md); the Persian version is [ROADMAP_FA.md](ROADMAP_FA.md).

---

## فارسی

> **وضعیت پروژه:** زیرساخت امنیتی نسخهٔ 0.2.0؛ پروژهٔ آموزشی و پورتفولیو در حال توسعه.

### معرفی

LabManager نمونه‌ای آموزشی برای ثبت مراجعان، نمونه‌های آزمایشگاهی و نتایج است. برنامه با Python، Flask و SQLite ساخته شده و رابط فارسی آن راست‌به‌چپ است.

![پیشخوان فارسی LabManager](https://github.com/user-attachments/assets/5b3906cc-8c47-41a6-a1d1-cdc3419b7d65)

### امکانات

- داشبورد برای نمایش آمار و آخرین نتایج
- ثبت مراجعان و نمونه‌های آزمایشگاهی
- ثبت نتایج آزمایش و نمایش وضعیت بر اساس محدودهٔ مرجع
- ساخت خودکار پایگاه دادهٔ SQLite در اولین اجرا
- چند دادهٔ کاملاً آزمایشی برای آشنایی با برنامه

### شروع سریع در ویندوز

1. Python 3 را نصب و فایل ZIP را استخراج کنید.
2. روی <code>run.bat</code> دوبار کلیک کنید. در اجرای نخست، برنامه محیط مجازی را می‌سازد و Flask را نصب می‌کند؛ برای این مرحله اینترنت لازم است.
3. نشانی [http://127.0.0.1:5000](http://127.0.0.1:5000) را در مرورگر باز کنید.

هنگام استفاده از برنامه، پنجرهٔ فرمان را باز نگه دارید. برای بستن برنامه، <code>Ctrl+C</code> را در همان پنجره بزنید.

برای اجرای دستی از PowerShell:

~~~powershell
py -3 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe app.py
~~~

در macOS و Linux از <code>python3 -m venv .venv</code>، سپس <code>.venv/bin/python -m pip install -r requirements.txt</code> و <code>.venv/bin/python app.py</code> استفاده کنید.

### اجرای آزمون‌ها

پس از نصب وابستگی‌ها، آزمون‌های خودکار را با این دستور اجرا کنید:

~~~powershell
.venv/Scripts/python.exe -m unittest discover -s tests -v
~~~

GitHub Actions همین آزمون‌ها را پس از هر push و برای pull request اجرا می‌کند.

### داده‌ها و تنظیمات

- پایگاه دادهٔ SQLite در مسیر <code>instance/labmanager.sqlite3</code> ذخیره می‌شود.
- برنامه فقط روی <code>127.0.0.1</code> گوش می‌دهد و برای یادگیری و نمونه‌کار محلی ساخته شده است.
- متغیر محیطی <code>LABMANAGER_SECRET_KEY</code> اختیاری است. اگر تنظیم نشود، برنامه هنگام اجرا یک کلید تصادفی می‌سازد. برای ماندگاری نشست‌ها پس از راه‌اندازی مجدد، آن را در محیط سیستم تنظیم کنید؛ مقدار کلید را در GitHub قرار ندهید.

### نکته

جهت نوشتار بر اساس زبان تنظیم شده است: متن و مقادیر فنی انگلیسی چپ‌به‌راست (LTR) هستند و رابط فارسی راست‌به‌چپ (RTL) نمایش داده می‌شود. جهت فیلدهای ترکیبی در صورت مناسب بودن، خودکار تشخیص داده می‌شود.

این پروژه برای یادگیری و نمونه‌کار است. از داده‌های آزمایشی همراه برنامه استفاده کنید؛ برنامه برای اطلاعات واقعی بیماران یا کاربرد بالینی طراحی نشده است.

برای راهنمای کامل‌تر نصب و اجرا، [README_FA.md](README_FA.md) را ببینید.



> **Security boundary:** Local authentication, role checks, CSRF protection, audit events, and backup/restore controls are implemented. The app remains loopback-only; do not expose it through a reverse proxy, tunnel, LAN, or the public internet. Production deployment, Windows operational recovery, and independent security/privacy assessments remain outstanding.

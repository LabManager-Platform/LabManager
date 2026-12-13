# راهنمای عملیاتی Windows برای LabManager

[English version](WINDOWS_OPERATIONS.md)

این راهنما برای آزمون محلی نسخهٔ آموزشی LabManager است. پیش از هر آزمون، از داده‌های ساختگی استفاده کن. این مراحل را روی اطلاعات واقعی بیمار اجرا نکن.

## ۱. نصب وظیفهٔ پشتیبان‌گیری روزانه

1. یک‌بار `run.bat` را اجرا کن تا محیط مجازی و وابستگی‌ها ساخته شوند.
2. PowerShell را در پوشهٔ اصلی LabManager باز کن.
3. دستور زیر را اجرا کن:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_backup_task.ps1
```

این وظیفه هر روز ساعت ۰۲:۰۰، فقط هنگامی که همان کاربر ویندوز وارد سیستم شده باشد، اجرا می‌شود.

## ۲. بررسی و اجرای آزمایشی وظیفه

وضعیت و آخرین نتیجهٔ اجرا را بررسی کن:

```powershell
Get-ScheduledTask -TaskName "LabManager-Database-Backup"
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup"
```

برای اجرای فوری آزمون:

```powershell
Start-ScheduledTask -TaskName "LabManager-Database-Backup"
Start-Sleep -Seconds 10
Get-ScheduledTaskInfo -TaskName "LabManager-Database-Backup"
Get-ChildItem .\backups\labmanager-*.sqlite3 | Sort-Object LastWriteTime -Descending | Select-Object -First 3
```

پس از اتمام کار، مقدار `LastTaskResult` باید صفر باشد و یک فایل تازه با الگوی `labmanager-*.sqlite3` در پوشهٔ `backups` وجود داشته باشد. اگر وظیفه هنوز در حال اجراست، چند ثانیه بعد دوباره وضعیت را بررسی کن.

## ۳. تمرین بازیابی روی دادهٔ ساختگی

بازیابی پایگاه داده را فقط وقتی تمرین کن که LabManager بسته باشد و پایگاه داده شامل دادهٔ آزمایشی باشد.

1. یک نسخهٔ پشتیبان تازه بساز:

```powershell
.\.venv\Scripts\python.exe -m scripts.backup_database
```

2. مسیر فایل ایجادشده را یادداشت کن.
3. برنامه را ببند و بازیابی را با مسیر واقعی فایل اجرا کن:

```powershell
.\.venv\Scripts\python.exe -m scripts.restore_database ".\backups\labmanager-YYYYMMDDTHHMMSSffffffZ.sqlite3"
```

4. وقتی برنامه درخواست کرد، فقط در صورتی که مطمئنی فایل درست را انتخاب کرده‌ای، عبارت `RESTORE` را وارد کن.
5. پیام ایجاد `Pre-restore safety backup` را بررسی کن، برنامه را دوباره اجرا کن و ورود و نمایش رکوردهای ساختگی را کنترل کن.

اسکریپت بازیابی پیش از جایگزینی پایگاه داده، نسخهٔ ایمنی می‌سازد. بااین‌حال این قابلیت جایگزین آزمون دوره‌ای بازیابی و نگهداری نسخهٔ پشتیبان خارج از رایانه نیست.

## ۴. حذف وظیفهٔ زمان‌بندی‌شده

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\remove_backup_task.ps1
```

این دستور فقط وظیفهٔ زمان‌بندی‌شده را حذف می‌کند و فایل‌های پشتیبان را پاک نمی‌کند.

## ۵. نگهداری امن کلید نشست

پشتیبان‌گیری برنامه، فایل SQLite را ذخیره می‌کند؛ فایل کلید نشست را در بستهٔ پشتیبان SQLite قرار نمی‌دهد. کلید معمولاً در `instance\secret_key` یا پوشهٔ تعیین‌شده با `LABMANAGER_INSTANCE_DIR` نگهداری می‌شود.

- پوشهٔ داده و کلید را خصوصی نگه دار و دسترسی ویندوز به آن را محدود کن.
- از کلید یک نسخهٔ جداگانه و رمزگذاری‌شده در محل امن نگهداری کن.
- کلید را در Git، ایمیل، پیام‌رسان یا فایل پشتیبان عمومی قرار نده.
- در بازیابی روی رایانه یا پوشهٔ جدید، همان کلید را به‌صورت امن بازگردان تا نشست‌ها و امضای کوکی‌ها پایدار بمانند.
- فایل SQLite و کلید نشست دو دارایی جدا هستند؛ وجود یکی به معنی پشتیبان‌گیری از دیگری نیست.

## محدودیت اعتبارسنجی

آزمون‌های خودکار GitHub رفتار کد را در محیط CI بررسی می‌کنند، اما اجرای واقعی Task Scheduler، مجوزهای فایل و بازیابی روی Windows باید روی یک رایانهٔ Windows انجام شود. تا پیش از اجرای موفق این چک‌لیست، آن مورد را «اعتبارسنجی‌شده روی Windows» تلقی نکن.

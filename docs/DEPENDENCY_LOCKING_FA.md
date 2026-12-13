# قفل بازتولیدپذیر وابستگی‌های پایتون

در LabManager فایل `requirements.in` منبع وابستگی‌های مستقیم زمان اجرا است و فایل `requirements-lock.txt` تمام وابستگی‌های مستقیم و غیرمستقیم را همراه با هش‌های SHA-256 تولیدشده نگهداری می‌کند.

## بازتولید قفل

در یک محیط مجازی پاک با Python 3.12 و نسخه بررسی‌شده ابزار قفل‌سازی اجرا کنید:

```bash
python -m pip install pip-tools==7.7.0
pip-compile --resolver=backtracking --generate-hashes --allow-unsafe --strip-extras --output-file=requirements-lock.txt requirements.in
python -m pip install --require-hashes -r requirements-lock.txt
```

تمام تغییرات نسخه، وابستگی‌های غیرمستقیم و هش‌های SHA-256 تولیدشده باید پیش از ادغام بازبینی شوند. هش‌ها را دستی و حدسی تغییر ندهید. گردش‌کار `Refresh dependency hash lock` فایل قفل را روی شاخهٔ اختصاصی تولید و به‌روزرسانی می‌کند. هنگام Pull Request، فایل قفل را دوباره تولید و در صورت قدیمی بودن نسخهٔ commit‌شده، workflow را ناموفق می‌کند؛ بنابراین تغییرات به‌صورت پنهانی روی شاخهٔ Pull Request push نمی‌شوند. سپس نصب اجباری مبتنی بر hash و آزمون برنامه در Ubuntu و Windows اجرا می‌شود. Pull Request علاوه بر آن باید آزمون‌ها، بررسی امنیت، مجوزها، SBOM و CodeQL را با موفقیت بگذراند.

## نصب برنامه

فایل قفل اکنون در شاخهٔ `main` موجود است. نصب وابستگی‌ها به این شکل انجام می‌شود:

```bash
python -m pip install --require-hashes -r requirements-lock.txt
```

تا زمان مهاجرت تمام مصرف‌کنندگان، `requirements.txt` به‌عنوان فهرست سازگار و خوانای نسخه‌های مستقیم باقی می‌ماند و در گردش‌کارهای فعلی ممیزی و موجودی مجوزها استفاده می‌شود. این فایل جایگزین قفل دارای هش نیست.

## دامنه

قفل برای Python 3.12 تولید شده و هش توزیع‌های حل‌شده را در بر می‌گیرد. نصب اجباری و آزمون‌های برنامه در Windows و Linux در CI با موفقیت اعتبارسنجی شده‌اند. ابزارهای صرفاً توسعه‌ای مانند coverage، Bandit، pip-audit، pip-licenses و CycloneDX تا زمان بررسی و تصمیم صریح، خارج از قفل وابستگی‌های زمان اجرای برنامه باقی می‌مانند.

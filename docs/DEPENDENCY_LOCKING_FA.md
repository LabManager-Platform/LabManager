# قفل بازتولیدپذیر وابستگی‌های پایتون

در LabManager فایل `requirements.in` منبع وابستگی‌های مستقیم زمان اجرا است و فایل `requirements-lock.txt` باید تمام وابستگی‌های مستقیم و غیرمستقیم را همراه با هش‌های معتبر نگهداری کند.

## بازتولید قفل

در یک محیط مجازی پاک با Python 3.12 و نسخه بررسی‌شده ابزار قفل‌سازی اجرا کنید:

```bash
python -m pip install pip-tools==7.7.0
pip-compile --resolver=backtracking --generate-hashes --allow-unsafe --strip-extras --output-file=requirements-lock.txt requirements.in
python -m pip install --require-hashes -r requirements-lock.txt
```

تمام تغییرات نسخه، وابستگی‌های غیرمستقیم و هش‌های SHA-256 تولیدشده باید پیش از ادغام بازبینی شوند. هش‌ها را دستی و حدسی تغییر ندهید. گردش‌کار `Refresh dependency hash lock` این فرایند را روی شاخه اختصاصی اجرا و فایل تولیدشده را ثبت می‌کند. درخواست ادغام باید آزمون‌های معمول، امنیت، مجوزها و SBOM را با موفقیت بگذراند.

## نصب برنامه

پس از ادغام فایل قفل، نصب وابستگی‌ها به این شکل انجام می‌شود:

```bash
python -m pip install --require-hashes -r requirements-lock.txt
```

تا زمان مهاجرت تمام مصرف‌کنندگان، `requirements.txt` به‌عنوان فهرست سازگار و خوانای نسخه‌های مستقیم باقی می‌ماند و در گردش‌کارهای فعلی ممیزی و موجودی مجوزها استفاده می‌شود. این فایل جایگزین قفل دارای هش نیست.

## دامنه

قفل برای Python 3.12 طراحی می‌شود و هش توزیع‌های حل‌شده را در بر می‌گیرد. نصب آن باید هم در Windows و هم Linux اعتبارسنجی شود. ابزارهای صرفاً توسعه‌ای مانند coverage، Bandit، pip-audit، pip-licenses و CycloneDX تا زمان بررسی و تصمیم صریح، خارج از قفل وابستگی‌های زمان اجرای برنامه باقی می‌مانند.

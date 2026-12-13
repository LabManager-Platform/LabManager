# بازبینی مجوز وابستگی‌های Python

[English version](DEPENDENCY_LICENSE_REVIEW.md)

**تاریخ بازبینی:** ۱۳ دسامبر ۲۰۲۶

هفت وابستگی runtime در requirements.in با نسخهٔ دقیق تعریف شده‌اند. فایل requirements-lock.txt نسخه‌ها و هش‌های SHA-256 مجاز را نگهداری می‌کند و CI نصب را با گزینهٔ --require-hashes انجام می‌دهد.

| بسته | نسخهٔ بازبینی‌شده | مجوز ثبت‌شده | شواهد |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | metadata و override نسخه‌محور؛ https://pypi.org/project/Flask/3.1.3/ |
| Jinja2 | 3.1.6 | BSD License | metadata؛ https://pypi.org/project/Jinja2/3.1.6/ |
| MarkupSafe | 3.0.4 | BSD-3-Clause | metadata و override نسخه‌محور؛ https://pypi.org/project/MarkupSafe/3.0.4/ |
| Werkzeug | 3.1.9 | BSD-3-Clause | metadata و override نسخه‌محور؛ https://pypi.org/project/Werkzeug/3.1.9/ |
| blinker | 1.9.0 | MIT License | metadata؛ https://pypi.org/project/blinker/1.9.0/ |
| click | 8.5.1 | BSD-3-Clause | metadata و override نسخه‌محور؛ https://pypi.org/project/click/8.5.1/ |
| itsdangerous | 2.2.0 | BSD License | metadata؛ https://pypi.org/project/itsdangerous/2.2.0/ |

ابزار موجودی خام، metadata مجوز چهار بستهٔ Flask، MarkupSafe، Werkzeug و click را UNKNOWN گزارش کرده است. این موارد با overrideهای انسانیِ بازبینی‌شده و محدود به نسخهٔ دقیق پوشش داده می‌شوند. تغییر نسخه باعث شکست اعتبارسنجی می‌شود تا نسخهٔ جدید جداگانه بررسی شود. سه بستهٔ دیگر از metadata خود بسته خوانده می‌شوند.

فایل‌های JSON خام و بازبینی‌شده در artifact گردش‌کار License Compliance قرار می‌گیرند و شواهد همان اجرای CI هستند. برای هر انتشار، artifact متناظر همان commit را بررسی کنید؛ این جدول جایگزین موجودی به‌روز آن build نیست.

این بازبینی فقط شناسایی مجوز را ثبت می‌کند و نظر حقوقی دربارهٔ سازگاری همهٔ مجوزها با همهٔ کاربردها نیست. هنگام بازتوزیع وابستگی‌ها، اعلان‌های حق نشر و مجوزهای لازم را حفظ کنید. جزئیات در [اعلان‌های نرم‌افزار ثالث](THIRD_PARTY_NOTICES_FA.md) آمده است.

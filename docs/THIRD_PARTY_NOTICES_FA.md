# اعلان‌های نرم‌افزارها و اجزای ثالث

[English version](THIRD_PARTY_NOTICES.md)

این فایل نرم‌افزارها و اجزای مدل ثالث مورد اشاره در LabManager را معرفی می‌کند. این فهرست جایگزین متن مجوز یا اعلان‌های منتشرشده توسط صاحبان اصلی آن‌ها نیست.

## کد نوشته‌شده در پروژه

کد اصیل LabManager و مستندات نوشته‌شده در پروژه تحت مجوز MIT هستند. متن مجوز در فایل LICENSE در ریشهٔ مخزن قرار دارد.

## وابستگی‌های runtime پایتون

هفت وابستگی runtime در requirements.in با نسخهٔ دقیق تعریف شده‌اند و requirements-lock.txt نسخه‌ها و هش‌های SHA-256 مجاز را ثبت می‌کند. نصب در CI با گزینهٔ --require-hashes انجام می‌شود. جدول زیر نسخه‌ها و شناسهٔ مجوزهای بررسی‌شده را نشان می‌دهد:

| مؤلفه | نسخهٔ بررسی‌شده | مجوز گزارش‌شده | منبع upstream |
|---|---:|---|---|
| Flask | 3.1.3 | BSD-3-Clause | https://pypi.org/project/Flask/3.1.3/ |
| Jinja2 | 3.1.6 | BSD License | https://pypi.org/project/Jinja2/3.1.6/ |
| MarkupSafe | 3.0.4 | BSD-3-Clause | https://pypi.org/project/MarkupSafe/3.0.4/ |
| Werkzeug | 3.1.9 | BSD-3-Clause | https://pypi.org/project/Werkzeug/3.1.9/ |
| blinker | 1.9.0 | MIT License | https://pypi.org/project/blinker/1.9.0/ |
| click | 8.5.1 | BSD-3-Clause | https://pypi.org/project/click/8.5.1/ |
| itsdangerous | 2.2.0 | BSD License | https://pypi.org/project/itsdangerous/2.2.0/ |

ابزار موجودی خام، metadata مجوز چهار بستهٔ Flask، MarkupSafe، Werkzeug و click را UNKNOWN گزارش کرده است. این موارد با overrideهای انسانیِ بازبینی‌شده و محدود به نسخهٔ دقیق پوشش داده می‌شوند. Jinja2، blinker و itsdangerous از metadata خود بسته گزارش شده‌اند. فایل بازبینی مجوز وابستگی‌ها جزئیات این تفکیک و شواهد بررسی را ثبت می‌کند.

برای هر build، artifact با نام python-dependency-license-inventory را از اجرای همان commit در گردش‌کار License Compliance دریافت کنید. نسخه‌ها و هش‌ها در قفل وابستگی ثبت شده‌اند، اما artifact موجودی مجوز باید برای هر build جداگانه بررسی شود. این مخزن در حال حاضر بسته‌های Python را vendoring نمی‌کند.

## runtime اختیاری هوش مصنوعی محلی

| مؤلفه | نسخه یا شناسه | وضعیت مجوز | منبع upstream |
|---|---|---|---|
| Ollama | runtime محلی نصب‌شده توسط کاربر؛ نسخه توسط LabManager قفل نشده است | مخزن منبع Ollama مجوز MIT را اعلام می‌کند. این موضوع ثابت نمی‌کند همهٔ binaryها یا اجزای بسته‌بندی‌شده صرفاً MIT هستند. | https://github.com/ollama/ollama |
| Qwen2.5 7B Instruct | شناسهٔ پیش‌فرض Ollama: qwen2.5:7b | خانوادهٔ مدل Qwen2.5 7B و مخزن رسمی 7B Instruct تحت Apache License 2.0 منتشر شده‌اند. manifest و مجوز artifact دقیق دانلودشده را بررسی کنید. | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct و https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF |

Ollama و وزن‌های مدل اجزای اختیاری هستند که کاربر جداگانه دانلود و نصب می‌کند؛ آن‌ها در توزیع منبع LabManager قرار ندارند. مجوز MIT برنامه، Ollama، وزن‌های Qwen، tokenizer، فایل‌های پیکربندی یا سایر artifactهای مدل را مجدداً مجوزدهی نمی‌کند.

اگر انتشار آینده Ollama، مدل Qwen یا artifact دیگری را همراه برنامه بسته‌بندی کند، مسئول انتشار باید مخزن upstream، tag مدل، digest یا revision تغییرناپذیر، نسخه، منبع دانلود و مجوز دقیق را ثبت کند؛ متن مجوز و اعلان‌های لازم را همراه بسته قرار دهد؛ اجزای داخلی installer/runtime را جداگانه بررسی کند؛ و این فایل و SBOM انتشار را به‌روزرسانی کند.

## سایر دارایی‌ها

در فهرست وابستگی‌های runtime پایتون، فونت، آیکون، تصویر، مجموعه‌داده یا بستهٔ frontend ثالث جداگانه‌ای اعلام نشده است. این گزاره فقط به فایل‌های ردیابی‌شده و فهرست وابستگی‌های اعلام‌شده محدود است. هر دارایی خارجی جدید باید پیش از commit با نام سازنده، منبع، مجوز و انتساب لازم مستند شود.

## بازبینی انتشار

این موجودی صرفاً اطلاع‌رسانی است و مشاورهٔ حقوقی نیست. سازگاری مجوز به artifact دقیق، شیوهٔ استفاده و نحوهٔ توزیع برنامه بستگی دارد. برای هر انتشار که اجزای ثالث را بسته‌بندی یا بازتوزیع می‌کند، ممیزی تازهٔ وابستگی‌ها، مدل‌ها و دارایی‌ها انجام دهید.

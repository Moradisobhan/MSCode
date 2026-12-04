# معماری MS Code — سند فنی (۴.۱۳.۰)

> این سند برای توسعه‌دهنده‌ای است که تازه وارد پروژه می‌شود؛ رفع یافتهٔ
> O-01/P-08 گزارش دودوسیل (نبود مستند فنی). نقشهٔ کامل ماژول‌ها، جریان
> داده‌ها و قراردادهای مهم اینجا است.

## ۱. نمای کلی

MS Code یک دستیار کدنویسی مبتنی بر LLM است که **کاملاً محلی** اجرا
می‌شود: یک سرور HTTP فقط-loopback (پایتون استاندارد، بدون وابستگی pip)
که UI را در مرورگر سرو می‌کند. دو مسیر هوش: سرویس‌های ابری سازگار با
OpenAI (۷ سرویس) و موتور آفلاین llama.cpp.

```
مرورگر (UI فارسی RTL)
   │  http://127.0.0.1:8517-8556  + کلید بوت یک‌بارمصرف (۴.۱۳.۰)
   ▼
server.py (ThreadingHTTPServer) ── گارد: Host/Origin/توکن(هدر یا کوکی HttpOnly)
   ├── agent_loop.py ── حلقهٔ ایجنت (تا ۱۸ گام) ── agent_exec.py (ابزارها)
   │       └── permissions.py (دروازهٔ مجوز ask/auto/bypass) + cmdguard.py (خط قرمز)
   ├── providers.py ── سرویس‌های ابری (OpenAI-compatible)
   ├── localmodel.py ── llama.cpp (دانلود با sha256 پین‌شده، llama-server:8577)
   ├── checkpoints.py ── چک‌پوینت SHA-1 با تایم‌لاین و دلتا
   ├── systools.py ── اسکن/نصب ابزار (winget/choco) با Job ماندگار
   └── runner.py / packager.py / webtools.py / livebrowser.py
```

## ۲. ماژول‌های بک‌اند (app/)

| ماژول | نقش | نکات کلیدی |
|---|---|---|
| `version.py` | تک‌منبع حقیقت نسخه | فقط همین‌جا `APP_VERSION` تعریف می‌شود |
| `server.py` (۳.۰k خط) | سرور + ۳۰+ مسیر API + امنیت | گارد سه‌لایه؛ صفحهٔ اصلی با کلید بوت (۴.۱۳.۰) |
| `agent_loop.py` / `agent_exec.py` | حلقه و ابزارهای ایجنت | ۲۵+ ابزار؛ run_command ساده‌ها بدون شل (۴.۱۳.۰) |
| `agent_defs.py` | ثابت‌ها + رجیستری ابزارها | CMD_TIMEOUT داینامیک از config (۴.۱۳.۰) |
| `permissions.py` | حالت‌های مجوز | bypass با تأیید صریح + لاگ security.log (۴.۱۳.۰) |
| `cmdguard.py` | فهرست سیاه دستورات خطرناک | ~۶۷ الگو؛ غیرمستقیم‌سازی پوشش داده شد (۴.۱۳.۰) |
| `providers.py` | ۷ سرویس ابری | سازگار OpenAI؛ کلیدها با secretstore |
| `secretstore.py` | رمزنگاری کلید روی دیسک | ویندوز: DPAPI؛ لینوکس/مک: keyring یا XOR مقید به uid (۴.۱۳.۰) |
| `localmodel.py` | هوش آفلاین llama.cpp | موتور با sha256 پین شده؛ ادامهٔ دانلود .part |
| `systools.py` | اسکن/نصب ابزار سیستم | Jobها روی دیسک ماندگارند (۴.۱۳.۰) |
| `checkpoints.py` | چک‌پوینت خودکار پروژه | SHA-1 + دلتا + بازگردانی با تأیید |
| `runner.py` | اجرای پروژه + پراکسی /run | فقط پورت‌های اجرای فعلی (ضد SSRF) |
| `packager.py` | بسته‌بندی خروجی پروژه | Electron/Python/Android |
| `webtools.py` | جستجو/خواندن وب | SSRF-guard روی ریدایرکت‌ها |
| `updater.py` | به‌روزرسانی | sha256 الزامی + آینهٔ مانیفست (۴.۱۳.۰) |
| `chathist.py` | تاریخچهٔ گفتگو | نوشتن اتمیک tmp+replace |
| `logs.py` | لاگ برنامه | RotatingFileHandler |

## ۳. قراردادهای مهم

- **نسخه:** فقط `app/version.py`؛ ارتقا فقط با `python tools/sync_version.py X.Y.Z`
  (پین‌های فارسی سرور/چک‌پوینت/تست‌ها را هم می‌گیرد).
- **API همیشه پشت توکن** (`X-MSCode-Token` یا کوکی `mscode_auth`) —
  استثنا فقط `/api/ping` (بدون نسخه).
- **صفحهٔ اصلی:** `GET /` فقط با کلید بوت یک‌بارمصرف یا کوکی — توکن
  دیگر در HTML نوشته نمی‌شود (۴.۱۳.۰).
- **دسترسی فایل:** همهٔ مسیرها از `safe_path()` می‌گذرند (نرمال‌سازی +
  realpath + مقید به ریشهٔ پروژه).
- **لاگ‌ها:** `logs/app.log` (برنامه)، `logs/commands.log` (همهٔ
  دستورات)، `logs/security.log` (bypass + رخدادهای امنیتی، ۴.۱۳.۰).

## ۴. فرانت‌اند (static/)

`index.html` (۱.۱k) + `app.js` (۷.4k، Vanilla JS بدون بیلد) +
`style.css` + موناکو (`vendor/monaco-vs`) که فقط وقتی کاربر فایل کد
باز می‌کند لود می‌شود. توکن از کوکی HttpOnly می‌آید (۴.۱۳.۰)؛ CSP
سخت‌گیرانه روی همهٔ پاسخ‌ها فعال است.

## ۵. داده‌ها (data/)

`chats.json` (گفتگوها)، `config.json` (تنظیمات؛ کلیدها رمز شده)،
`localmodel/` (موتور + مدل‌ها)، `jobs-systools.json` (Jobهای نصب،
۴.۱۳.۰)، `scenarios/` (تست سناریو)، `user_habits.json` (حافظهٔ یادگیری).

## ۶. تست (tests/)

~۱۲۱۰ تست، اجرای استاندارد: `cd tests && python -m unittest discover`.
CI (`.github/workflows/ci.yml`) روی ubuntu + windows اجرا می‌کند؛
ویندوز برای مسیرهای واقعی winget/DPAPI/رجیستری حیاتی است.

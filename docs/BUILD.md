# ساخت و انتشار MS Code (۴.۱۳.۰)

> رفع یافته‌های O-02/P-08 دودوسیل: فرایند بیلد مستند و کاملاً داخل مخزن.

## پیش‌نیازها

| ابزار | برای | لینک |
|---|---|---|
| Python 3.12 | اجرای اسکریپت‌ها | python.org |
| NSIS 3 | نصاب ویندوز | nsis.sourceforge.io (ویندوز) / `apt install nsis` (لینوکس) |
| `makensis` در PATH | همان NSIS | — |

پروژه **هیچ وابستگی pip** ندارد — فقط کتابخانهٔ استاندارد.

## ۱. تست قبل از هر بیلد

```bash
cd tests && python -m unittest discover        # کل مجموعه (~۱۲۱۰ تست)
cd .. && python tools/sync_version.py --check  # هماهنگی نسخه
node --check app/static/js/app.js              # سینتکس UI
```

## ۲. ارتقای نسخه (مهم: هرگز دستی نکن)

```bash
python tools/sync_version.py 4.13.0
```

این دستور `app/version.py` را ارتقا می‌دهد و پین‌های رشته‌ای فارسی
(server/checkpoints/localmodel/تست‌ها) را هم به‌روز می‌کند — همان
درسی که چرخهٔ ۴.۱۲.۰ گرفت (پین‌های جاافتاده = تست قرمز).

## ۳. بستهٔ پرتابل

```bash
python tools/build_portable.py
# خروجی: build-portable/output/MSCode-<v>-Portable.zip
```

شامل app/ + python/ (ران‌تایم جاسازی‌شده) + tests/ + مجوزها؛
`config.json` همیشه خالی می‌شود (کلید توسعه‌دهنده هرگز راه نمی‌افتد).

## ۴. نصاب ویندوز

```bash
cd build-installer
python build_installer.py            # NSIS را خودکار پیدا می‌کند
# خروجی: build-installer/output/MSCode-Setup-<v>.exe
```

نصاب از ۴.۱۳.۰ صفحهٔ **EULA** دارد (`EULA-fa.txt`) و
`THIRD-PARTY-LICENSES.txt` + `licenses/` را هم نصب می‌کند.

### ۴.۱. مؤلفهٔ «مرورگر داخلی» (۴.۱۴.۰)

بخش اختیاری نصاب که **Chromium بهینه** (~۱۹۰MB) را در `<ProgramFiles>\MSCode\browser`
استخراج می‌کند (Expand-Archive ویندوز ۱۰ 1803+ با fallback به `tar`).
پیش‌نیاز: `build-installer/browser-internal/browser-internal.zip` که با
`scripts/make_browser_internal.py` (خارج از مخزن) از snapshot رسمی گوگل ساخته
می‌شود — منبع و هش در `browser-internal/README.txt` مستند است. اگر بسته
نباشد، نصاب بدون این مؤلفه ساخته می‌شود (هشدار در خروجی بیلد).
کاربر برنامه: `livebrowser.py` مسیر `browser\chrome.exe` را در اولویت
جستجو دارد؛ بدون آن، به Edge/Chrome سیستم برمی‌گردد.

### ۴.۲. کامپایل روی لینوکس (۴.۱۴.۰)

`build_installer.py` مسیر `/tmp/nsis-native/root/usr/bin/makensis`
(بستهٔ Debian استخراج‌شده) را می‌شناسد و `NSISDIR` را خودکار ست می‌کند.
برای آماده‌سازی محیط:

```bash
mkdir -p /tmp/nsis-native/root && cd /tmp/nsis-native
curl -sLO http://ftp.debian.org/debian/pool/main/n/nsis/nsis_3.08-3+deb12u1_amd64.deb
curl -sLO http://ftp.debian.org/debian/pool/main/n/nsis/nsis-common_3.08-3+deb12u1_all.deb
dpkg-deb -x nsis_3.08-3+deb12u1_amd64.deb root/
dpkg-deb -x nsis-common_3.08-3+deb12u1_all.deb root/
```

## ۵. انتشار (چک‌لیست)

1. [ ] تست کامل سبز (روی ویندوز هم — CI job `windows`)
2. [ ] `sync_version.py --check` سبز
3. [ ] دودی بوت: `python app/main.py --no-browser` → ping جواب بدهد
   (برای دودیِ پردازهٔ مستقل، `PYTHONUNBUFFERED=1` بدهید تا کلید بوت
   بدون تأخیر در stdout بیاید — الگو: scripts/smoke_boot_4150.py)
4. [ ] بیلد پرتابل + نصاب
5. [ ] `sha256sum` هر دو فایل → کنارشان `.sha256` منتشر شود
6. [ ] مانیفست `version.json` (سایت اصلی + آینهٔ GitHub Pages) با
      `latest`، `url`، `sha256` (الزامی!)، `notes_fa` به‌روز شود
7. [ ] تست آپدیتر: برنامهٔ نسخهٔ قبل باید آپدیت را ببیند و هش را قبول کند

## ۶. امضای کد (توصیهٔ دودوسیل S-05/L-02 — هنوز باز)

تا زمان خرید گواهی Authenticode، هش SHA-256 منتشر‌شده تنها راه
راستی‌آزمایی بسته است. با گواهی:
`signtool sign /fd SHA256 /tr <timestamp-server> /td SHA256 MSCode-Setup-<v>.exe`
پیش از گام ۵.۵ اجرا شود.

## ۷. CI

`.github/workflows/ci.yml` روی هر push/PR: job لینوکس (تست کامل +
سینتکس + check) و job ویندوز (تست کامل روی windows-latest + دودی
بوت واقعی). PR بدون سبزِ هر دو job مرج نشود.

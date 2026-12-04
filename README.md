# MS Code (MSCode)

**دستیار هوشمند برنامه‌نویسی — ایجنت کدنویسی + ویرایشگر + ترمینال + وب و مرورگر، کاملاً محلی**

MS Code یک دستیار کدنویسی مبتنی بر LLM شبیه Cursor است که کاملاً روی سیستم خودتان اجرا می‌شود:
یک سرور HTTP فقط-loopback (پایتون استاندارد، **بدون هیچ وابستگی pip**) که رابط کاربری فارسی را در مرورگر سرو می‌کند.

- **نسخهٔ فعلی:** `4.15.0` (تک‌منبع حقیقت: `app/version.py`)
- **نویسنده:** سبحان مرادی (Sobhan Moradi) — [MoradiSobhan@gmail.com](mailto:MoradiSobhan@gmail.com) | [Sobhan-Moradi.ir](https://Sobhan-Moradi.ir)
- **پلتفرم:** ویندوز (نسخهٔ پرتابل) — منطق سرور مستقل از پلتفرم است

---

## ✨ ویژگی‌ها

- 🤖 **ایجنت برنامه‌نویسی** — حلقهٔ چندگامی با ۲۵+ ابزار استاندارد (ساخت/ویرایش فایل، اجرای دستور، جستجو، وب)، چک‌پوینت خودکار پروژه با بازگردانی (Undo)، دروازهٔ مجوز سه‌حالته (تأیید / خودکار / آزاد)
- 🧠 **هوش دو مسیره** — ۷ سرویس ابری سازگار با OpenAI (شامل سرویس‌های ایرانی) + **مدل محلی** با موتور llama.cpp: بدون اینترنت، بدون کلید، با دانلود امن sha256-pinned و پیشنهاد خودکار مدل متناسب با RAM
- 🖥 **ویرایشگر موناکو (Monaco)** — همان ویرایشگر VS Code، به‌همراه ترمینال داخلی، پیش‌نمایش زندهٔ HTML و مرورگر داخلی
- 🔐 **امنیت لایه‌لایه** — کلید بوت یک‌بارمصرف + کوکی HttpOnly، CSP سخت‌گیرانه، نگهبان دستورات خطرناک (cmdguard با ~۶۷ الگو)، رمزنگاری کلیدهای API با DPAPI/keyring، گارد SSRF و مسیر امن (realpath)
- 🇮🇷 **رابط کاربری کاملاً فارسی (RTL)** — با فونت وزیرمتن، تم تیره/روشن و پیام‌های خطای فارسی
- 📦 **بسته‌بندی خروجی** — ساخت خروجی Electron / Python / Android از پروژهٔ شما

## 🚀 اجرا (نسخهٔ پرتابل)

۱) فایل ZIP را کامل استخراج کنید (اگر از داخل ZIP اجرا کنید برنامه کار نمی‌کند)
۲) روی `MSCode.bat` دوبار کلیک کنید
۳) مرورگر باز می‌شود و برنامه بالا می‌آید — آدرس: `http://127.0.0.1:8517`

> نسخهٔ بدون پنجرهٔ کنسول: `MSCode-Silent.bat`

## 🗂 ساختار مخزن

```
app/            سورس برنامه (۴۴ ماژول پایتون + رابط کاربری static)
  version.py      تک‌منبع حقیقت نسخه (APP_VERSION فقط اینجا)
  server.py       سرور HTTP + ۳۰+ مسیر API + گارد امنیتی سه‌لایه
  agent_*.py      لایه‌های ایجنت (defs / prompt / exec / loop)
  providers.py    رجیستری سرویس‌های ابری
  localmodel.py   هوش آفلاین llama.cpp
  cmdguard.py     نگهبان دستورات خطرناک
  ...
app/static/     UI فارسی (index.html, app.js, style.css) + vendor (Monaco)
tests/          مجموعهٔ تست (~۱۲۱۰ تست) — اجرا با tests/run_tests.sh
docs/           مستندات فنی: ARCHITECTURE, SECURITY, BUILD, ROADMAP
tools/          build_portable.py و sync_version.py
licenses/       مجوز اجزای شخص ثالث (Python, Monaco, Vazirmatn, llama.cpp, ...)
```

> پوشهٔ `python/` (ران‌تایم جاسازی‌شدهٔ ویندوز) و `data/` (دادهٔ کاربر) جزو سورس نیستند
> و در بیلد پرتابل به‌صورت خودکار کنار برنامه قرار می‌گیرند — `.gitignore` این‌ها را پوشش می‌دهد.

## 🧪 تست‌ها

```bash
cd tests && python -m unittest discover        # کل مجموعه
python tools/sync_version.py --check           # هماهنگی نسخه در همهٔ فایل‌ها
```

## 🔨 بیلد نسخهٔ پرتابل

```bash
python tools/build_portable.py
# خروجی: build-portable/output/MSCode-<version>-Portable.zip
```

پیش‌نیازها و مراحل کامل: [docs/BUILD.md](docs/BUILD.md) — پروژه هیچ وابستگی pip ندارد.

## 📚 مستندات

| سند | موضوع |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | معماری فنی، نقشهٔ ماژول‌ها و جریان داده |
| [docs/SECURITY.md](docs/SECURITY.md) | مدل تهدید و لایه‌های دفاعی |
| [docs/BUILD.md](docs/BUILD.md) | فرایند بیلد و انتشار |
| [docs/ROADMAP.md](docs/ROADMAP.md) | نقشهٔ راه |

## 📄 مجوز

MS Code تحت مجوز اختصاصی خودش منتشر می‌شود (استفادهٔ رایگان شخصی/تجاری؛ بازنشر تحت برند دیگر ممنوع) — [LICENSE.txt](LICENSE.txt).
اجزای شخص ثالث تحت مجوزهای خودشان هستند: [THIRD-PARTY-LICENSES.txt](THIRD-PARTY-LICENSES.txt) و پوشهٔ [licenses/](licenses/).

---

© ۲۰۲۶ سبحان مرادی — تمامی حقوق محفوظ است.

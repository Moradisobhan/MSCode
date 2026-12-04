# MS Code — Sync نسخه (۴.۱۳.۰ به بعد)
# تک‌منبع حقیقت: app/version.py → همهٔ پین‌های نسخه در کد/تست/مستندات همگام می‌شوند.
#
# استفاده:
#   python tools/sync_version.py 4.13.0            ← ارتقا به نسخهٔ جدید
#   python tools/sync_version.py --check            ← فقط گزارش ناهماهنگی‌ها (خروجی ۱ اگر بود)
#
# یافته‌های O-02/T-05 دودوسیل: اسکریپت sync چرخه‌های قبل بیرون از مخزن
# بود و در بازیافت ماشین توسعه از دست می‌رفت؛ از این نسخه داخل مخزن است
# و CI هم --check را روی هر PR اجرا می‌کند.
# -*- coding: utf-8 -*-
import io
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# نگاشت فایل → الگوی جایگزینی نسخه. فقط «نخستین» رخدادِ هر الگو عوض می‌شود
# تا کامنت‌های تاریخچه دست نخورند.
FA_DIGITS = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")


def fa_num(ver):
    # ۴.۱۲.۰ با ممیز فارسی — سبک نوشتاری پروژه
    return ver.translate(FA_DIGITS).replace("٫", ".")


TARGETS = [
    # (فایل نسبت به ریشه، الگوی regex با گروه نسخه)
    ("app/version.py", r'(APP_VERSION = ")[^"]+(")'),
    ("app/extension/mscode-autofill/manifest.json", r'("version": ")[^"]+(")'),
    ("build-installer/MSCode.iss", r'(#define MyAppVersion ")[^"]+(")'),
    # ۴.۱۳.۰ — نشانگرهای نسخهٔ فارسی در UI هم ارتقا می‌یابند
    ("app/static/index.html", r'(۴\.۱۲\.)[۱۲]( —|")'),  # نمونه؛ عملاً زیر می‌آید
    ("build-installer/version.nsh", r'(!define VERSION ")[^"]+(")'),
]

# پین‌های رشته‌ای فارسی — الگوی درس‌گیری‌شده از چرخهٔ ۴.۱۲.۱:
# هر جا نسخهٔ فارسی (۴.۱۲.۰) در کد پین شده، هنگام ارتقا باید به‌روز شود.
FA_PIN_FILES = [
    "app/server.py",
    "app/checkpoints.py",
    "app/localmodel.py",
    "app/systools.py",
    "app/static/index.html",
    "app/static/css/style.css",
    "app/static/js/app.js",
    "app/static/js/highlight.js",
    "README.txt",
]


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def write(p, s):
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        f.write(s)


def bump(new_ver, check_only=False):
    old = re.search(r'APP_VERSION = "([^"]+)"', read("app/version.py")).group(1)
    if old == new_ver:
        print("نسخه همین است:", old)
        return 0
    print("ارتقا: %s → %s" % (old, new_ver))
    if check_only:
        print("ناهماهنگی: نسخهٔ فعلی %s ولی درخواست %s" % (old, new_ver))
        return 1
    changes = []
    old_fa = fa_num(old)
    new_fa = fa_num(new_ver)
    for path, pat in TARGETS:
        if not os.path.isfile(os.path.join(ROOT, path)):
            continue
        src = read(path)
        new_src, n = re.subn(pat, lambda m: m.group(1) + new_ver + m.group(2), src, count=1)
        if n:
            write(path, new_src)
            changes.append("%s (۱ پین)" % path)
    # version4 در version.nsh (4.13.0.0)
    vn = "build-installer/version.nsh"
    if os.path.isfile(os.path.join(ROOT, vn)):
        src = read(vn)
        new_src = re.sub(r'(!define VERSION4 "[\d.]+(")',
                         lambda m: m.group(1) + new_ver + ".0" + m.group(2), src, count=1)
        if new_src != src:
            write(vn, new_src)
            changes.append("%s (VERSION4)" % vn)
    # README: سطر «نسخهٔ پرتابل» بالای فایل + بنر «تازه‌های» جدید (زیر عنوان بند)
    rd = "README.txt"
    if os.path.isfile(os.path.join(ROOT, rd)):
        src = read(rd)
        src2 = src.replace("نسخهٔ %s — نسخهٔ پرتابل" % old_fa,
                           "نسخهٔ %s — نسخهٔ پرتابل" % new_fa, 1)
        if src2 != src:
            write(rd, src2)
            changes.append("%s (سطر نسخه)" % rd)
    # پین‌های فارسی: کامنت‌ها/پیام‌های نسخهٔ فعلی به‌روز می‌شوند؛
    # تاریخچهٔ چرخه‌های قبل در README دست نمی‌خورد (فقط نخستین رخدارِ
    # «نسخهٔ X — نسخهٔ پرتابل» عوض می‌شود که سطر سربرگ است).
    # پین‌های فارسی: فقط «نسخهٔ قبلیِ جاری» (old_fa) ارتقا می‌یابد — نه هر عددی.
    # درس ۴.۱۳/۴.۱۴: regex همه‌گیرِ ۴\.[۱۲]… تاریخچهٔ README/UI (۴.۱.۰،
    # ۴.۲.۲ و…) را هم قلابی می‌کرد و تست‌های چرخه‌ها را می‌شکست. اینجا
    # فقط رشتهٔ دقیق old_fa (نسخهٔ version.py پیش از ارتقا) جایگزین می‌شود —
    # همان رفتار درست چرخه‌های قبل از ۴.۱۳.
    for path in FA_PIN_FILES:
        if not os.path.isfile(os.path.join(ROOT, path)):
            continue
        src = read(path)
        if old_fa in src:
            new_src = src.replace(old_fa, new_fa)
            if new_src != src:
                write(path, new_src)
                changes.append("%s (پین فارسی)" % path)
    print("به‌روز شد:")
    for c in changes:
        print("  •", c)
    if not changes:
        print("  (فقط version.py)")
    return 0


def check():
    """حالت CI: هشدار اگر منبع نسخه‌ها ناهماهنگ باشد.

    test_version.py نسخه را از version.py import می‌کند (خوب)؛ اینجا
    خود تست را اجرا می‌کنیم تا مطمئن شویم iss/nsi/readme هم با
    APP_VERSION می‌خوانند — همان چیزی که ارتقای دستی می‌شکست."""
    ver = re.search(r'APP_VERSION = "([^"]+)"', read("app/version.py")).group(1)
    import subprocess
    r = subprocess.run([sys.executable, "-m", "unittest", "test_version", "-v"],
                       cwd=os.path.join(ROOT, "tests"),
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("✗ تست نسخه رد شد:\n%s" % (r.stderr or r.stdout)[-600:])
        return 1
    print("✓ هماهنگی نسخه: %s (test_version سبز)" % ver)
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    if args[0] == "--check":
        sys.exit(check())
    if not re.match(r"^\d+\.\d+\.\d+$", args[0]):
        print("قالب نسخه: X.Y.Z")
        sys.exit(2)
    sys.exit(bump(args[0]))

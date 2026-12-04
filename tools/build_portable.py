# MS Code — ساخت بستهٔ پرتابل (۴.۱۳.۰)
# رفع یافتهٔ O-02 دودوسیل: اسکریپت بیلد بیرون از مخزن بود؛ از این نسخه
# داخل مخزن است و همان مسیر را در CI/ماشین تازه هم قابل تکرار می‌کند.
#
# استفاده:
#   python tools/build_portable.py            ← خروجی در build-portable/output/
#   python tools/build_portable.py --out DIR
#
# آنچه می‌سازد: پوشهٔ MSCode-Portable/<نسخه> شامل app/ + python/ + tests/ +
# راه‌اندازها + مجوزها (THIRD-PARTY-LICENSES + licenses/) و در انتها ZIP.
# -*- coding: utf-8 -*-
import argparse
import io
import os
import shutil
import sys
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ۴.۱۳.۰ — «tools» و «.github» عمداً در بسته می‌مانند (فرایند داخل مخزن؛
# یافتهٔ O-02): کاربر بستهٔ پرتابل هم باید بتواند همان تست/بیلد را اجرا کند.
SKIP = {"build-installer", "output", "staging", ".git", ".mscode", "logs",
        "data", "__pycache__", "build-portable"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="پوشهٔ خروجی (پیش‌فرض build-portable/output)")
    args = ap.parse_args()

    sys.path.insert(0, os.path.join(ROOT, "app"))
    from version import APP_VERSION  # noqa: E402
    name_dir = "MSCode-Portable"
    out_root = args.out or os.path.join(ROOT, "build-portable", "output")
    os.makedirs(out_root, exist_ok=True)
    dest = os.path.join(out_root, name_dir)
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)

    print("▸ stage — نسخهٔ %s" % APP_VERSION)
    for item in os.listdir(ROOT):
        if item in SKIP:
            continue
        # ۴.۱۳.۰ — .github (CI) صریحاً می‌آید؛ سایر dotfileهای توسعه نه
        if item.startswith(".") and item != ".github":
            continue
        src = os.path.join(ROOT, item)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(dest, item),
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(src, os.path.join(dest, item))

    # ۴.۱۳.۰ (L-02) — متن EULA هم در بستهٔ پرتابل هست (کنار مجوزها)
    eula_src = os.path.join(ROOT, "build-installer", "EULA-fa.txt")
    if os.path.isfile(eula_src):
        shutil.copy2(eula_src, os.path.join(dest, "EULA-fa.txt"))

    # config.json خالی — هرگز کلید توسعه‌دهنده راه نمی‌افتد
    with open(os.path.join(dest, "config.json"), "w", encoding="utf-8") as f:
        f.write("{}\n")

    print("▸ ZIP")
    zip_name = "MSCode-%s-Portable.zip" % APP_VERSION.replace(".", "_")
    zip_path = os.path.join(out_root, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, dirs, files in os.walk(dest):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in files:
                if fn.endswith(".pyc"):
                    continue
                full = os.path.join(root, fn)
                z.write(full, os.path.join(name_dir, os.path.relpath(full, dest)))
    size_mb = os.path.getsize(zip_path) / 1048576.0
    print("✓ %s (%.2f MB)" % (zip_path, size_mb))
    return 0


if __name__ == "__main__":
    sys.exit(main())

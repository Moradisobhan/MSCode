# -*- coding: utf-8 -*-
"""ابزار مشترک تست‌های MS Code — افزودن مسیر ماژول‌های برنامه به sys.path."""
import os
import sys

# ریشهٔ بسته: tests/ → والد آن
TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TESTS_DIR)
APP = os.path.join(ROOT, "app")

for p in (ROOT, APP):
    if p not in sys.path:
        sys.path.insert(0, p)


class OnlineNet:
    """۴.۲.۱ — جایگزین بی‌خطر netstate برای تست‌هایی که لایهٔ HTTP را مُock
    می‌کنند: همیشه «آنلاین»، بدون هیچ پروب واقعی. قرارداد مجموعهٔ تست:
    هیچ شبکه‌ای در تست‌ها نباید درگیر شود — نه حتی پروب وضعیت اینترنت."""

    class NetStateError(Exception):
        pass

    @staticmethod
    def require_online(context=""):
        return None

    @staticmethod
    def explain_network_error(exc, context="ارتباط با سرور"):
        return "خطای شبکه آزمایشی: %s" % exc

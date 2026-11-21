"""Che dữ liệu cá nhân bằng regex (Task 7). Presidio là hướng mở rộng."""
import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Số di động Việt Nam: 0xxxxxxxxx hoặc +84/84xxxxxxxxx, cho phép dấu cách/chấm/gạch.
PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){9}(?!\d)")


def mask_pii(text: str) -> str:
    if not text:
        return text
    text = EMAIL_RE.sub("[EMAIL]", text)
    return PHONE_RE.sub("[PHONE_NUMBER]", text)

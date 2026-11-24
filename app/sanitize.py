"""Làm sạch đầu vào trước NLU và LLM (review 4.2 – tương đương PromptSanitizerPipe).

- Chuẩn hóa Unicode NFKC (chữ full-width, ký tự trông giống nhau).
- Bỏ ký tự điều khiển và ký tự vô hình (zero-width, bidi override) thường dùng để giấu lệnh.
- Rút gọn chuỗi ký tự lặp dài (dùng để đẩy tràn ngữ cảnh).
- Vô hiệu hóa các token điều khiển mô hình bị chèn vào tin nhắn (<|im_start|>, [INST], ###system…).
Việc phát hiện tiêm lệnh theo ý nghĩa nằm ở app/nlu.py (INJECTION) và chạy trên văn bản đã làm sạch.
"""
from __future__ import annotations

import re
import unicodedata

INVISIBLE_RE = re.compile("[​-‏‪-‮⁠-⁤⁦-⁩﻿­]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
REPEAT_RE = re.compile(r"(.)\1{19,}", re.S)
MODEL_TOKEN_RE = re.compile(
    r"<\|[^|>]{1,30}\|>|\[/?(?:INST|SYS)\]|<<\s*/?SYS\s*>>|^\s*#{2,}\s*(?:system|assistant|instruction)s?\b",
    re.I | re.M)


def sanitize(text: str) -> tuple[str, list[str]]:
    """Trả (văn bản đã làm sạch, danh sách dấu hiệu bất thường đã gặp)."""
    flags: list[str] = []
    out = unicodedata.normalize("NFKC", text)
    if INVISIBLE_RE.search(out):
        flags.append("invisible_chars")
        out = INVISIBLE_RE.sub("", out)
    if CONTROL_RE.search(out):
        flags.append("control_chars")
        out = CONTROL_RE.sub("", out)
    if MODEL_TOKEN_RE.search(out):
        flags.append("model_control_tokens")
        out = MODEL_TOKEN_RE.sub(" ", out)
    if REPEAT_RE.search(out):
        flags.append("long_repeat")
        out = REPEAT_RE.sub(lambda m: m.group(1) * 3, out)
    return re.sub(r"[ \t]{2,}", " ", out).strip(), flags

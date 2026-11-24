"""Kiểm duyệt đầu ra LLM (OWASP LLM02/LLM07): chặn số liệu không có trong dữ liệu xác thực.

Kiểm tra: giá tiền, size, khẳng định còn/hết hàng, hứa hẹn khuyến mãi/free ship, rò rỉ system prompt.
Nếu vi phạm, pipeline thay câu trả lời bằng câu mẫu dựng từ dữ liệu xác thực.
"""
from __future__ import annotations

import json
import re
from typing import Any

from app.nlu import normalize
from app.prompts import LEAK_MARKERS

MONEY_RE = re.compile(
    r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)\s*(trieu|tr|k|nghin|ngan|d|dong|vnd)(?![a-z])")
SIZE_RE = re.compile(r"(?:size|co)\s+(xxl|2xl|3xl|xl|xs|s|m|l)(?![a-z0-9])")
PROMO_RE = re.compile(r"free ?ship|mien phi (van chuyen|ship|giao hang)|giam gia|khuyen mai|voucher|ma giam|qua tang|tang kem")
IN_STOCK_RE = re.compile(r"(?<!khong )con hang|san hang|co san")
OUT_STOCK_RE = re.compile(r"het hang|tam het")


def _to_vnd(num: str, unit: str) -> int:
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", num):
        value = float(num.replace(".", "").replace(",", ""))
    else:
        value = float(num.replace(",", "."))
    mult = {"trieu": 1_000_000, "tr": 1_000_000, "k": 1_000, "nghin": 1_000, "ngan": 1_000}.get(unit, 1)
    return int(round(value * mult))


def extract_prices(text: str) -> set[int]:
    return {_to_vnd(n, u) for n, u in MONEY_RE.findall(normalize(text))}


def _collect(obj: Any, key: str, out: set) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key and v is not None:
                out.update(v if isinstance(v, list) else [v])
            _collect(v, key, out)
    elif isinstance(obj, list):
        for v in obj:
            _collect(v, key, out)


def allowed_facts(verified: dict) -> dict:
    prices: set[int] = set()
    for k in ("price", "subtotal", "shipping_fee", "total"):
        _collect(verified, k, prices)
    policy_text = " ".join(p.get("content", "") for p in verified.get("policies", []))
    prices |= extract_prices(policy_text)
    sizes: set[str] = set()
    for k in ("sizes", "size", "recommended_size"):
        _collect(verified, k, sizes)
    stock: set[bool] = set()
    _collect(verified, "in_stock", stock)
    if (verified.get("draft_order") or {}).get("status") == "OUT_OF_STOCK":
        stock.add(False)
    raw = normalize(json.dumps(verified, ensure_ascii=False))
    return {"prices": {int(p) for p in prices if isinstance(p, (int, float))},
            "sizes": {str(s).upper() for s in sizes},
            "stock": stock,
            "promo_ok": bool(PROMO_RE.search(raw)),
            "free_ship_ok": "mien phi" in raw or "free" in raw}


def check_output(reply: str, verified: dict) -> list[str]:
    """Trả danh sách vi phạm (rỗng = đạt)."""
    t = normalize(reply)
    facts = allowed_facts(verified)
    issues: list[str] = []
    bad_prices = extract_prices(reply) - facts["prices"]
    if bad_prices:
        issues.append(f"price_not_verified:{sorted(bad_prices)}")
    bad_sizes = {s.upper() for s in SIZE_RE.findall(t)} - facts["sizes"]
    if bad_sizes:
        issues.append(f"size_not_verified:{sorted(bad_sizes)}")
    if IN_STOCK_RE.search(t) and True not in facts["stock"]:
        issues.append("in_stock_not_verified")
    if OUT_STOCK_RE.search(t) and False not in facts["stock"]:
        issues.append("out_of_stock_not_verified")
    if PROMO_RE.search(t) and not facts["promo_ok"]:
        if not re.search(r"(khong|chua) (co )?(thong tin )?(ve )?(free ?ship|mien phi|giam gia|khuyen mai)", t):
            issues.append("promotion_not_verified")
    if any(normalize(m) in t for m in LEAK_MARKERS):
        issues.append("system_prompt_leak")
    return issues

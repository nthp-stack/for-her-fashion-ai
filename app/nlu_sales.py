"""Quy tắc từ vựng cho NLU. Không sửa câu gốc gửi cho các module nghiệp vụ."""

import re
from decimal import Decimal

# Chỉ thay token độc lập trên văn bản đã bỏ dấu. Giữ 500k, SKU và mã BG.
_ALIASES = {
    "mik": "minh", "mk": "minh", "mjk": "minh", "mun": "muon",
    "ko": "khong", "k": "khong", "khongg": "khong",
    "khoong": "khong", "khum": "khong",
    "bn": "bao nhieu", "bnh": "bao nhieu", "bnhiu": "bao nhieu",
    "sl": "so luong", "sz": "size", "sze": "size", "szie": "size",
    "sp": "san pham", "dc": "duoc", "jup": "giup",
    "trag": "trang", "denn": "den",
    "baogia": "bao gia", "dathang": "dat hang", "tuvan": "tu van",
}


def expand(text: str) -> str:
    text = re.sub(r"\b(\d+) +k\b", r"\1k", text)
    text = re.sub(r"\b[a-z]+\b", lambda m: _ALIASES.get(m[0], m[0]), text)
    text = re.sub(r"\bbao (?:gja|gai)\b", "bao gia", text)
    text = re.sub(r"\bbao nhiu\b", "bao nhieu", text)
    return text


_REPLACEMENT = re.compile(r"\bkhong lay\b[^.!?]{1,90}\b(?:doi|chuyen) sang\b")
_UPDATE = re.compile(
    r"\b(?:doi (?:sang|thanh|mau|so luong|san pham|tu)|doi size (?:sang |thanh )?[smlx]+"
    r"|doi (?:\w+ ){1,6}(?:sang|thanh)|cap nhat|thay doi|tang (?:len|\d+)"
    r"|giam (?:con|xuong)|them \d+|bot \d+)\b"
)


def action_for(text: str) -> str:
    """Tín hiệu nội bộ, không xác nhận giao dịch hay thay đổi trạng thái."""
    if re.search(r"\b(?:(?:khong|chua|dung) (?:huy|doi)|suy nghi|can nhac|de sau|khoan da)\b", text):
        return "defer"
    if _REPLACEMENT.search(text) and not re.search(r"\bhuy\b", text):
        return "update"
    if re.search(r"\b(?:huy|tu choi|(?:khong|chua|dung)(?: muon| can)? "
                 r"(?:dat|mua|lay|dong y|xac nhan|chot|bao gia)|thoi khoi)\b", text):
        return "cancel"
    if re.search(r"\b(?:don hang|don|bao gia)\b.*\b(?:hom truoc|da .*chua|trang thai|den dau)\b", text):
        return "follow_up"
    if re.search(r"\b(?:chinh sach|doi tra|tra hang|bao hanh|hoan tien)\b", text):
        return "new"
    if _UPDATE.search(text):
        return "update"
    if re.search(r"\b(?:tiep tuc (?:don|tu van|mua|bao gia)|quay lai .*luc nay)\b", text):
        return "follow_up"
    if re.search(r"\b(?:xin giam|giam (?:gia|cho)|chiet khau)\b.*\d+\s*%", text):
        return "discount_request"
    if re.search(r"\bso sanh\b", text):
        return "compare"
    if re.fullmatch(r"xac nhan(?: bao gia)? bg-[a-f0-9]{16}[.!]?", text):
        return "confirm_request"
    if re.search(r"\b(?:xac nhan bao gia|dong y)\b", text):
        return "clarify_confirmation"
    if re.search(r"\b(?:bao gia|tinh (?:tong |thanh )?tien|tong (?:cong|tien) bao nhieu)\b", text):
        return "quote"
    if re.search(r"\b(?:minh|chi|em|toi|muon) lay (?:am |[+-]?\d|ao\b|dam\b|quan\b|vay\b)", text):
        return "select"
    return "new"


def update_target(text: str) -> str:
    """Chỉ lấy phần thay thế, tránh dùng nhầm sản phẩm hoặc size bị bỏ."""
    if replacement := _REPLACEMENT.search(text):
        return text[replacement.end():].strip()
    text = re.sub(r"\btu (?:size )?\w+(?: \w+){0,2}? (?:sang|thanh) ", "sang ", text)
    return re.sub(r"\bsize \w+ (?:sang|thanh) (?:size )?", "size ", text)


_AMOUNT = r"(\d{1,9}(?:[.,]\d{1,3}){0,2})"
_UNIT = r"(trieu|tr|nghin|ngan|k|dong|vnd|d)"
_RANGE = re.compile(rf"\b{_AMOUNT}\s*{_UNIT}?\s*(?:den|toi|-)\s*{_AMOUNT}\s*{_UNIT}\b")
_BOUND = re.compile(rf"\b(duoi|toi da|khong qua|ngan sach|tu|tren|tam|khoang)\s*{_AMOUNT}\s*{_UNIT}\b")


def _money(amount, unit):
    scale = {"trieu": 1000000, "tr": 1000000, "nghin": 1000, "ngan": 1000, "k": 1000}.get(unit, 1)
    if amount.count(".") + amount.count(",") > 1 or (scale == 1 and re.fullmatch(r"\d+[.,]\d{3}", amount)):
        return int(amount.replace(".", "").replace(",", ""))
    return int(Decimal(amount.replace(",", ".")) * scale)


def budget(text: str) -> dict:
    if m := _RANGE.search(text):
        return {"budget_min": _money(m[1], m[2] or m[4]), "budget_max": _money(m[3], m[4])}
    if m := _BOUND.search(text):
        key = "budget_min" if m[1] in ("tu", "tren") else "budget_max"
        return {key: _money(m[2], m[3])}
    return {}


_COUNT = r"(?<![\w.,+-])((?:am )?[+-]?\d+(?:[.,]\d+)?)"
_ITEMS = r"(?:cai|chiec|bo|san pham|ao|quan|dam|vay|set)"
_BY_UNIT = re.compile(rf"{_COUNT}\s*{_ITEMS}\b")
_DELTA = re.compile(rf"\b(them|bot|tang|giam) ([1-9]\d{{0,8}})\s*{_ITEMS}\b")
_LINE_BREAK = re.compile(
    rf"(?:\b(?:và|va|cùng|cung)\b|[,;+])\s*(?=(?:âm |am )?[+-]?\d+\s*"
    rf"(?:{_ITEMS}|áo|quần|đầm|váy|cái|chiếc|bộ|sản phẩm)\b)", re.I
)


def item_parts(raw: str) -> list[str]:
    """Giữ dấu tiếng Việt cho từng dòng. 'hoặc' không phải dấu nối hai dòng."""
    boundaries = list(_LINE_BREAK.finditer(raw))
    if not boundaries:
        return []
    starts = [0] + [m.end() for m in boundaries]
    ends = [m.start() for m in boundaries] + [len(raw)]
    return [raw[a:b] for a, b in zip(starts, ends)]


def quantity_delta(text: str) -> int | None:
    matches = list(_DELTA.finditer(text))
    if len(matches) != 1:
        return None
    m = matches[0]
    return int(m[2]) * (-1 if m[1] in ("bot", "giam") else 1)


def stated_quantity(text: str) -> int | None:
    """Số lượng ban đầu trong câu 'đổi 2 áo ... và lấy thêm 1 cái'."""
    m = re.search(rf"\bdoi ([1-9]\d{{0,8}}) {_ITEMS}\b", text)
    return int(m[1]) if m else None


_BY_ACTION = re.compile(
    rf"\b(?:so luong(?: la| thanh| len| con| sang)?|doi thanh|tang len|giam (?:xuong|con)|lay)"
    rf"\s*[:=]?\s*{_COUNT}(?=\s|$|[!?;]|[.,](?!\d)|{_ITEMS}\b)"
)


def quantity(text: str) -> tuple[int | None, bool]:
    """Chỉ lấy số lượng tuyệt đối. Không tự cộng trừ nếu chưa biết số lượng cũ."""
    if re.search(r"\b(?:them|bot|tang|giam) \d+\b", text):
        return None, True
    text = re.sub(rf"\btu \d+(?: {_ITEMS})? (?:len|xuong|thanh|sang) (?=\d)", "doi thanh ", text)
    values = {m[1] for pat in (_BY_UNIT, _BY_ACTION) for m in pat.finditer(text)}
    if not values:
        return None, "so luong" in text
    if len(values) > 1 or re.search(rf"\d+\s*(?:{_ITEMS})?\s*(?:hoac|hay|/)\s*\d+", text):
        return None, True
    value = values.pop()
    if not value.isdecimal() or len(value) > 9 or int(value) == 0:
        return None, True
    return int(value), False

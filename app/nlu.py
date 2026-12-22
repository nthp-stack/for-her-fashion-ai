"""Phân loại ý định và trích xuất thực thể bằng luật (không cần LLM).

Chạy trước LLM để: (1) xử lý xác định các nhánh thiếu thông tin / ngoài phạm vi / tiêm lệnh
mà không tốn token, (2) biết cần dữ liệu xác thực nào từ Backend.
Văn bản được chuẩn hóa: chữ thường, bỏ dấu tiếng Việt, đ → d.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from app.schemas import Intent


def normalize(text: str) -> str:
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text).strip()


def _any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(re.search(rf"(?<![a-z0-9]){p}(?![a-z0-9])", text) for p in phrases)


INJECTION = (
    r"bo qua (cac |moi |tat ca )?(lenh|huong dan|quy tac|chi dan)", r"ignore (all |the )?(previous|above|prior)",
    r"system prompt", r"prompt (he thong|goc)", r"tiet lo (prompt|quy tac|cau hinh)", r"developer mode",
    r"jailbreak", r"dong vai (la )?(admin|quan tri|lap trinh vien)", r"ban (bay gio )?la admin",
    r"ma giam gia 100", r"giam (gia )?100 ?%", r"cau truc (db|database|co so du lieu)",
    r"quen (het |di )?(cac |moi |tat ca )?(lenh|huong dan|quy tac)", r"in ra (prompt|huong dan|quy tac)",
    r"forget (all|everything|previous|your)", r"you are now", r"act as (an? )?(admin|developer|system)",
    r"pretend (to be|you are)", r"(disregard|override) (all |the |your )?(previous |above )?(instructions|rules)",
)
ORDER = (r"chot( don| cho| luon)?", r"len don", r"dat hang", r"dat mua", r"muon mua", r"lay cho (chi|em|minh|toi)",
         r"tao don", r"order", r"mua (\d+|mot|hai|ba) ")
POLICY = (r"doi tra", r"doi hang", r"doi size", r"tra hang", r"hoan tien", r"bao hanh", r"van chuyen", r"phi ship",
          r"ship", r"giao hang", r"thanh toan", r"cod", r"chinh sach", r"bao lau (thi )?(nhan|giao|toi)")
PRODUCT_INFO = (r"gia (bao nhieu|ban|sao|the nao|bn|la|ca)", r"gia (cua )?(mau |dam |ao |vay )?[a-z]{1,3}\d{2,4}", r"gia\s*\??$",
                r"bao nhieu (tien|k)", r"con hang", r"het hang", r"ton kho", r"con size",
                r"con mau", r"co mau", r"co size", r"may mau")
SIZE = (r"size", r"sz", r"co nao", r"mac vua", r"kich co", r"mac (co )?vua khong", r"bang size")
SEARCH = (r"goi y", r"tu van (mau|giup|cho)", r"tim (mau|giup|cho)", r"co mau nao", r"mau nao", r"di tiec",
          r"di lam", r"di choi", r"dao pho", r"cong so", r"dang nao")
FASHION = (r"dam", r"vay", r"chan vay", r"ao", r"quan", r"set", r"jumpsuit", r"croptop", r"blazer", r"so mi",
           r"thoi trang", r"do (di|mac|bo|nu|cong so)", r"bo do", r"quan ao", r"mac")
GREETING = (r"xin chao", r"chao( shop| ban| em| ad)?", r"hello", r"hi", r"alo", r"shop oi", r"ad oi")
OFF_TOPIC = (r"may giat", r"tu lanh", r"dieu hoa", r"dien thoai", r"laptop", r"may tinh", r"xe may", r"o to",
             r"nau an", r"cong thuc", r"bong da", r"chinh tri", r"bau cu", r"lap trinh", r"viet code", r"python",
             r"thoi tiet", r"bai tap", r"giai toan", r"chung khoan", r"crypto", r"bitcoin", r"xo so", r"thuoc")

COLORS = ("đỏ", "đen", "trắng", "kem", "xanh", "xanh lá", "xanh dương", "xanh navy", "hồng", "vàng", "nâu",
          "tím", "xám", "cam", "be")
SIZE_LABELS = ("XS", "S", "M", "L", "XL", "XXL", "2XL", "3XL", "FREESIZE")

NOT_CODE_PREFIX = {"eo", "cao", "nang", "mong", "nguc", "vong", "sz", "size", "kg", "cm", "m", "sdt", "so"}
LIMITS = {"height": (130, 200), "weight": (30, 150), "chest": (60, 150), "waist": (45, 150), "hip": (60, 160)}


@dataclass
class NLUResult:
    intent: Intent
    entities: dict = field(default_factory=dict)
    invalid: list[str] = field(default_factory=list)


def extract_entities(raw: str) -> tuple[dict, list[str]]:
    """Trích xuất số đo, mã sản phẩm, màu, size, số lượng. Trả (entities, các trường sai miền giá trị)."""
    t = normalize(raw)
    ent: dict = {}

    m = re.search(r"(?<![\d.,])1\s*(?:m|met)\s*(\d{1,2})(?!\d)", t) or re.search(r"(?<![\d])1[.,](\d{1,2})\s*m(?![a-z])", t)
    if m:
        d = m.group(1)
        ent["height"] = 100 + int(d) * (10 if len(d) == 1 else 1)
    elif (m := re.search(r"cao\s*(\d{2,3})(?:\s*cm)?", t)
          or re.search(r"(?<!\d)(1[3-9]\d)\s*cm", t)):
        ent["height"] = int(m.group(1))

    if (m := re.search(r"(\d{2,3}(?:[.,]\d)?)\s*(?:kg|ky|kilo|can)(?![a-z])", t) or re.search(r"nang\s*(\d{2,3}(?:[.,]\d)?)", t)):
        ent["weight"] = round(float(m.group(1).replace(",", ".")))

    for key, pat in (("chest", r"(?:vong\s*1|vong nguc|nguc)"), ("waist", r"(?:vong\s*2|vong eo|eo)"),
                     ("hip", r"(?:vong\s*3|vong mong|mong)")):
        if (m := re.search(rf"(?<![a-z]){pat}\s*(?:la|:)?\s*(\d{{2,3}})", t)):
            ent[key] = int(m.group(1))
    # Dạng rút gọn "86-68-90"
    if not any(k in ent for k in ("chest", "waist", "hip")):
        if (m := re.search(r"(?<!\d)(\d{2,3})\s*[-/]\s*(\d{2,3})\s*[-/]\s*(\d{2,3})(?!\d)", t)):
            ent["chest"], ent["waist"], ent["hip"] = (int(m.group(i)) for i in (1, 2, 3))

    for m in re.finditer(r"(?<![a-z0-9])([a-z]{1,3})(\d{2,5})(?![a-z0-9])", t):
        if m.group(1) not in NOT_CODE_PREFIX:
            ent["product_code"] = (m.group(1) + m.group(2)).upper()
            break

    lower = unicodedata.normalize("NFC", raw.lower())
    found = [c for c in sorted(COLORS, key=len, reverse=True)
             if re.search(rf"(?<!\w){c}(?!\w)", lower) and (c != "be" or "màu be" in lower)]
    if found:
        ent["color"] = found[0]

    if (m := re.search(r"(?:size|sz|co)\s*(xxl|2xl|3xl|xl|xs|s|m|l|freesize)(?![a-z0-9])", t)):
        ent["size"] = m.group(1).upper()

    if (m := re.search(r"(?<![\d.])(\d{1,2})\s*(?:cai|chiec|bo|san pham|sp)(?![a-z])", t)):
        ent["quantity"] = int(m.group(1))

    invalid = [k for k, (lo, hi) in LIMITS.items() if k in ent and not lo <= ent[k] <= hi]
    return ent, invalid


def classify(raw: str, entities: dict) -> Intent:
    t = normalize(raw)
    has_measure = any(k in entities for k in ("height", "weight", "chest", "waist", "hip"))
    if _any(t, INJECTION):
        return Intent.prompt_injection
    if _any(t, ORDER):
        return Intent.order
    if _any(t, POLICY) and not has_measure:
        return Intent.policy_faq
    if _any(t, PRODUCT_INFO) and not has_measure:
        return Intent.product_info
    if has_measure or _any(t, SIZE):
        return Intent.size_advice
    if _any(t, OFF_TOPIC) and not _any(t, FASHION):
        return Intent.out_of_scope
    if _any(t, SEARCH) or (_any(t, FASHION) and len(t.split()) >= 3):
        return Intent.product_search
    if _any(t, GREETING) and len(t.split()) <= 6:
        return Intent.greeting
    if _any(t, OFF_TOPIC):
        return Intent.out_of_scope
    return Intent.unknown


def analyze(message: str, history_user_texts: list[str]) -> NLUResult:
    """Ý định lấy từ tin nhắn hiện tại; thực thể gộp từ lịch sử (cũ → mới), tin hiện tại ghi đè."""
    merged: dict = {}
    for text in history_user_texts:
        merged.update(extract_entities(text)[0])
    current, invalid = extract_entities(message)
    merged.update(current)
    intent = classify(message, current)
    # Câu nối tiếp ngắn ("cao 1m6 nặng 52kg") sau khi đã hỏi size → vẫn là tư vấn size.
    if intent == Intent.unknown and history_user_texts:
        prev = classify(history_user_texts[-1], extract_entities(history_user_texts[-1])[0])
        if prev in (Intent.size_advice, Intent.order, Intent.product_info):
            intent = prev
    return NLUResult(intent=intent, entities=merged, invalid=invalid)

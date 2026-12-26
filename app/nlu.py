"""Phân loại ý định và trích xuất thực thể bằng luật (không cần LLM).

Chạy trước LLM để: (1) xử lý xác định các nhánh thiếu thông tin / ngoài phạm vi / tiêm lệnh
mà không tốn token, (2) biết cần dữ liệu xác thực nào từ Backend.
Văn bản được chuẩn hóa: chữ thường, bỏ dấu tiếng Việt, đ → d.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from app import nlu_sales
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

COLORS = ("đỏ", "đen", "trắng", "kem", "xanh", "xanh lá", "xanh dương", "xanh navy", "xanh nhạt", "hồng", "vàng", "nâu",
          "tím", "xám", "cam", "be")
SIZE_LABELS = ("XS", "S", "M", "L", "XL", "XXL", "2XL", "3XL", "FREESIZE")

NOT_CODE_PREFIX = {"eo", "cao", "nang", "mong", "nguc", "vong", "sz", "size", "kg", "cm", "m", "sdt", "so"}
LIMITS = {"height": (130, 200), "weight": (30, 150), "chest": (60, 150), "waist": (45, 150), "hip": (60, 160)}


@dataclass
class NLUResult:
    intent: Intent
    entities: dict = field(default_factory=dict)
    invalid: list[str] = field(default_factory=list)
    action: str = "new"
    clarify: list[str] = field(default_factory=list)
    items: list[dict] = field(default_factory=list)
    quantity_delta: int | None = None
    stated_quantity: int | None = None
    history_quantity: int | None = None
    requested_discount_percent: int | None = None

    @property
    def clarification(self) -> str | None:
        """Câu hỏi gợi ý cho Orchestrator, không tự gửi hoặc ghi phiên."""
        if not self.clarify:
            return None
        labels = {"product_code": "mã sản phẩm", "color": "màu", "size": "size",
                  "quantity": "số lượng (số nguyên dương)", "selection": "thông tin muốn đổi",
                  "height": "chiều cao", "weight": "cân nặng", "chest": "vòng ngực",
                  "waist": "vòng eo", "hip": "vòng mông", "budget": "khoảng ngân sách",
                  "quote_id": "mã báo giá mới nhất", "target": "sản phẩm muốn cập nhật",
                  "conversation": "yêu cầu muốn tiếp tục"}
        fields = ", ".join(labels[k] for k in self.clarify)
        return f"Dạ, chị cho em biết rõ {fields} được không ạ?"


_CODE = re.compile(r"\b(?:fh-demo-\d{3}|([a-z]{1,5})\d{2,6}(?:c\d+[a-z0-9]+)?)\b")
_SIZE = "|".join(s.lower() for s in SIZE_LABELS) + "|fs|xxxl"
_COLOR_NAMES = {normalize(c): c for c in COLORS}
_COLOR = re.compile(r"\b(?:" + "|".join(sorted(_COLOR_NAMES, key=len, reverse=True)) + r")\b")
_MEASURE_LINK = r"\s*(?:(?:cua )?(?:minh|chi|em|toi|ban) )?(?:hien tai )?(?:la |: *)?(?:tam |khoang |gan )?"
_ITEM_FIELDS = ("product_code", "color", "size", "quantity")


def _codes(text: str) -> list[str]:
    return list(dict.fromkeys(m[0].upper() for m in _CODE.finditer(text) if m[1] not in NOT_CODE_PREFIX))


def _colors(raw: str, text: str) -> set[str]:
    # "tìm", "số đo", "đến 500k" không phải tên màu.
    result = set()
    for m in _COLOR.finditer(text):
        color = _COLOR_NAMES[m[0]]
        before = text[:m.start()]
        after = text[m.end():]
        if m[0] in {"tim", "do", "den", "be", "cam", "hong"}:
            explicit = re.search(rf"\b{color}\b", raw) and color != "be"
            if not explicit and not re.search(r"\b(?:mau|sang|ao|dam|quan|vay|hoac|hay) $", before):
                continue
            if m[0] == "den" and re.match(r"\s*\d+", after) and not explicit:
                continue
        result.add(color)
    return result


def _selection(raw: str, text: str, ent: dict, invalid: list[str]) -> None:
    # Khi khách nêu cả giá trị cũ và mới, chỉ lấy đích của thay đổi.
    if nlu_sales.action_for(text) == "update":
        text = nlu_sales.update_target(text)
    codes = _codes(text)
    colors = _colors(unicodedata.normalize("NFC", raw.lower()), text)
    sizes = set(re.findall(rf"\b(?:size|sz|co)\s*({_SIZE})\b", text))
    if sizes:
        sizes.update(re.findall(rf"(?:\bhoac |\bhay |/)\s*({_SIZE})\b", text))
    elif m := re.fullmatch(rf"(?:doi sang )?({_SIZE})[.!]?", text):
        sizes.add(m[1])
    elif m := re.search(rf"\b(?:sang|thanh) ({_SIZE})\b", text):
        sizes.add(m[1])
    elif colors and (m := re.search(rf"{_COLOR.pattern} ({_SIZE})\b", text)):
        sizes.add(m[1])
    sizes = {"FREESIZE" if s == "fs" else s.upper() for s in sizes}
    for key, values in (("product_code", codes), ("color", colors), ("size", sizes)):
        if len(values) == 1:
            ent[key] = values.pop()
        elif len(values) > 1 and not re.search(r"\b(?:so sanh|re hon|dat hon)\b", text):
            invalid.append(key)


def extract_entities(raw: str) -> tuple[dict, list[str]]:
    """Trích xuất số đo, mã sản phẩm, màu, size, số lượng. Trả (entities, các trường sai miền giá trị)."""
    t = nlu_sales.expand(normalize(raw))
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
        if (m := re.search(rf"(?<![a-z]){pat}{_MEASURE_LINK}(\d{{2,3}})(?!\d)", t)):
            ent[key] = int(m.group(1))
    # Dạng rút gọn "86-68-90"
    if not any(k in ent for k in ("chest", "waist", "hip")):
        if (m := re.search(r"(?<!\d)(\d{2,3})\s*[-/]\s*(\d{2,3})\s*[-/]\s*(\d{2,3})(?!\d)", t)):
            ent["chest"], ent["waist"], ent["hip"] = (int(m.group(i)) for i in (1, 2, 3))

    invalid = [k for k, (lo, hi) in LIMITS.items() if k in ent and not lo <= ent[k] <= hi]
    _selection(raw, t, ent, invalid)
    qty, bad = nlu_sales.quantity(t)
    if bad:
        invalid.append("quantity")
    elif qty is not None:
        ent["quantity"] = qty
    budget = nlu_sales.budget(t)
    if "budget_min" in budget and "budget_max" in budget and budget["budget_min"] > budget["budget_max"]:
        invalid.append("budget")
    else:
        ent.update(budget)
    return ent, invalid


def classify(raw: str, entities: dict) -> Intent:
    t = nlu_sales.expand(normalize(raw))
    has_measure = any(k in entities for k in ("height", "weight", "chest", "waist", "hip"))
    if _any(t, INJECTION):
        return Intent.prompt_injection
    action = nlu_sales.action_for(t)
    if action in {"cancel", "defer", "update", "follow_up", "confirm_request", "clarify_confirmation"}:
        return Intent.unknown
    # Không kích hoạt propose_draft_order của Task 8 chỉ vì khách hỏi báo giá.
    if action in {"quote", "select", "compare"}:
        return Intent.product_info
    if action == "discount_request":
        return Intent.policy_faq
    if _any(t, ORDER) or re.search(r"\bmuon dat\b", t):
        return Intent.order
    if _any(t, POLICY) and not has_measure:
        return Intent.policy_faq
    if not has_measure and re.search(r"\b(?:thong tin|co (?:nhung |cac )?size nao|cac size hien co)\b", t):
        return Intent.product_info
    if not has_measure and re.search(r"\b(?:bao nhieu tien|gia nhiu|gia may|gia bao nhieu|bao nhieu$)\b", t):
        return Intent.product_info
    if _any(t, PRODUCT_INFO) and not has_measure:
        return Intent.product_info
    if not has_measure and not _any(t, OFF_TOPIC) and re.search(
        r"\b(?:tim|goi y|cho (?:minh|chi|em) xem|muon xem|xem mau)\b", t
    ) and (_any(t, FASHION) or "xem mau" in t or "budget_max" in entities):
        return Intent.product_search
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


def _merge_fields(merged: dict, values: dict, errors: list[str]) -> None:
    if "product_code" in errors or (
        "product_code" in values and merged.get("product_code") not in (None, values["product_code"])
    ):
        for key in ("color", "size", "quantity"):
            merged.pop(key, None)
    if "budget" in errors or {"budget_min", "budget_max"} & values.keys():
        merged.pop("budget_min", None)
        merged.pop("budget_max", None)
    for key in errors:
        merged.pop(key, None)
    merged.update(values)


def _line_items(message: str) -> list[dict]:
    parts = nlu_sales.item_parts(message)
    items = []
    previous_kind = None
    for part in parts:
        text = nlu_sales.expand(normalize(part))
        values, invalid = extract_entities(part)
        if invalid or "quantity" not in values:
            return []
        item = {k: values[k] for k in _ITEM_FIELDS if k in values}
        kind = re.search(r"\b(?:ao|dam|vay|quan|set)\b", text)
        # Chỉ kế thừa mã khi hai dòng cùng loại và có mô tả biến thể.
        if (items and "product_code" not in item and kind and kind[0] == previous_kind
                and ("size" in item or "color" in item) and "product_code" in items[-1]):
            item["product_code"] = items[-1]["product_code"]
        previous_kind = kind[0] if kind else None
        items.append(item)
    return items


def analyze(message: str, history_user_texts: list[str]) -> NLUResult:
    """Ý định lấy từ tin nhắn hiện tại; thực thể gộp từ lịch sử (cũ → mới), tin hiện tại ghi đè."""
    merged: dict = {}
    current, invalid = extract_entities(message)
    intent = classify(message, current)
    text_now = nlu_sales.expand(normalize(message))
    action = nlu_sales.action_for(text_now)
    if intent == Intent.prompt_injection:
        return NLUResult(intent, current, invalid)
    if action == "compare":
        codes = _codes(text_now)
        return NLUResult(intent, action=action, items=[{"product_code": code} for code in codes],
                         clarify=["product_code"] if len(codes) < 2 else [])
    if action == "discount_request":
        percent = re.search(r"(?<![\d.,-])(\d{1,3})\s*%", text_now)
        requested = int(percent[1]) if percent and int(percent[1]) <= 100 else None
        return NLUResult(intent, action=action, requested_discount_percent=requested)
    if action in {"quote", "select"} and (items := _line_items(message)):
        missing = [k for k in _ITEM_FIELDS if any(k not in item for item in items)]
        return NLUResult(intent, action=action, items=items, clarify=missing)
    delta = nlu_sales.quantity_delta(text_now) if action == "update" else None
    base = nlu_sales.stated_quantity(text_now) if delta is not None else None
    prev = Intent.unknown
    for text in history_user_texts:
        values, errors = extract_entities(text)
        previous_action = nlu_sales.action_for(nlu_sales.expand(normalize(text)))
        prev = classify(text, values)
        if previous_action == "cancel" and "chua muon dat" in normalize(text):
            continue
        if previous_action in {"cancel", "compare"} or nlu_sales.item_parts(text):
            merged.clear()
            continue
        if previous_action != "defer" and prev != Intent.prompt_injection:
            _merge_fields(merged, values, errors)
    history_quantity = merged.get("quantity") if delta is not None else None
    if delta is not None and base is not None and base == history_quantity and base + delta > 0:
        # Chuyển phép thay đổi cho Context, không ghi số lượng cuối vào phiên.
        if "quantity" in invalid:
            invalid.remove("quantity")
        merged.pop("quantity")
    if action == "cancel":
        if "chua muon dat" not in text_now:
            merged.clear()
    elif action != "defer":
        _merge_fields(merged, current, invalid)
    # Câu nối tiếp ngắn ("cao 1m6 nặng 52kg") sau khi đã hỏi size → vẫn là tư vấn size.
    if intent == Intent.unknown and history_user_texts and action == "new" and current:
        if prev in (Intent.size_advice, Intent.product_info):
            intent = prev
        elif prev == Intent.order and current.keys() & {"product_code", "color", "size", "quantity"}:
            intent = prev
    clarify = invalid.copy()
    if action in {"quote", "select"}:
        clarify.extend(k for k in _ITEM_FIELDS
                       if k not in merged and k not in clarify)
    if intent == Intent.order and "product_code" not in merged and "product_code" not in clarify:
        clarify.append("product_code")
    if action == "follow_up" and "tiep tuc" in text_now and "product_code" not in merged:
        clarify.append("conversation")
    if action == "update":
        if "mau khac" in text_now and "color" not in current:
            merged.pop("color", None)
            clarify.append("color")
        if not current and not clarify:
            clarify.append("selection")
        if "product_code" not in merged and "product_code" not in clarify:
            clarify.append("target")
    if action == "clarify_confirmation":
        clarify.append("quote_id")
    if intent == Intent.order and invalid:
        intent = Intent.unknown
    return NLUResult(intent, merged, invalid, action, clarify, quantity_delta=delta,
                     stated_quantity=base, history_quantity=history_quantity)

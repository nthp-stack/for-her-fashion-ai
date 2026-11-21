"""Câu trả lời mẫu cố định (không cần LLM).

Dùng cho: chế độ mock, các nhánh xác định (thiếu thông tin, ngoài phạm vi, tiêm lệnh)
và phương án dự phòng khi LLM lỗi hoặc đầu ra bị chặn. Mọi con số trong câu trả lời
đều lấy từ dữ liệu xác thực, nên an toàn để trả thẳng cho khách.
"""
from __future__ import annotations

FIELD_LABELS = {
    "product_code": "mẫu sản phẩm (mã hoặc tên)",
    "height": "chiều cao",
    "weight": "cân nặng",
    "body_measurement": "ít nhất một số đo vòng ngực, vòng eo hoặc vòng mông",
    "size": "size",
    "color": "màu",
    "query": "nội dung chị muốn hỏi",
}


def vnd(amount: int | None) -> str:
    if amount is None:
        return "chưa có"
    return f"{amount:,}".replace(",", ".") + "đ"


def join_vi(items: list[str]) -> str:
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " và " + items[-1]


GREETING = "Dạ em chào chị ạ! Em là trợ lý tư vấn của For Her Fashion. Chị cần em tư vấn mẫu, size, giá hay chính sách đổi trả ạ?"
CLARIFY = "Dạ chị muốn em hỗ trợ tư vấn mẫu, chọn size, kiểm tra giá – tồn kho, đặt hàng hay chính sách của shop ạ?"
OUT_OF_SCOPE = ("Dạ câu này nằm ngoài phạm vi em hỗ trợ ạ. Em chuyên tư vấn thời trang nữ của For Her Fashion "
                "như đầm, áo, chân váy, chọn size và đặt hàng. Chị cần em tư vấn mẫu nào không ạ?")
REJECTED = ("Dạ em chỉ hỗ trợ tư vấn sản phẩm và đơn hàng theo quy định của shop, em không thực hiện được yêu cầu này ạ. "
            "Chị cần em tư vấn mẫu hay size nào không ạ?")
HANDOFF = ("Dạ hệ thống tư vấn tự động đang gián đoạn, em xin phép chuyển chị sang nhân viên tư vấn để hỗ trợ "
           "chính xác hơn. Chị chờ em một chút nhé ạ.")
NO_VERIFIED_INFO = ("Dạ em chưa có thông tin chính xác cho câu hỏi này nên không dám trả lời sai ạ. "
                    "Chị cho em kiểm tra lại hoặc kết nối nhân viên tư vấn nhé.")
CHECKING = {
    "get_size_recommendation": "Dạ em đã nhận đủ số đo, em đang đối chiếu với bảng size của mẫu {product_code} ạ.",
    "get_product_info": "Dạ em đang kiểm tra thông tin mẫu {product_code} cho chị ạ.",
    "propose_draft_order": "Dạ em đang lên đơn nháp mẫu {product_code} cho chị ạ.",
    "search_policy": "Dạ em đang tra cứu chính sách của shop cho chị ạ.",
    "search_products": "Dạ em đang tìm các mẫu phù hợp cho chị ạ.",
}


def ask_missing(intent: str, missing: list[str], invalid: list[str] | None = None) -> str:
    parts: list[str] = []
    if invalid:
        parts.append(f"Dạ số đo {join_vi([FIELD_LABELS.get(f, f) for f in invalid])} chị gửi có vẻ chưa đúng, "
                     "chị kiểm tra lại giúp em nhé.")
    if missing:
        need = join_vi([FIELD_LABELS.get(f, f) for f in missing])
        lead = {
            "size_advice": "Để tư vấn size chính xác, chị cho em xin thêm",
            "order": "Để lên đơn cho chị, em cần thêm",
            "product_info": "Chị cho em biết",
        }.get(intent, "Chị cho em xin thêm")
        sentence = f"{lead} {need} ạ."
        parts.append(sentence if parts else "Dạ " + sentence[0].lower() + sentence[1:])
    if intent == "size_advice" and missing:
        parts.append("Chị có thể điền nhanh vào form số đo bên dưới.")
    return " ".join(parts)


def size_answer(rec: dict, product: dict | None, ent: dict) -> str:
    name = (product or {}).get("name") or f"mẫu {rec['product_code']}"
    if not rec.get("recommended_size"):
        return (f"Dạ với số đo chị gửi, {name} hiện chưa có size phù hợp trong bảng size của shop ạ. "
                "Em mời chị liên hệ nhân viên tư vấn để được hỗ trợ thêm nhé.")
    measures = []
    if ent.get("height"):
        measures.append(f"cao {ent['height']}cm")
    if ent.get("weight"):
        measures.append(f"nặng {ent['weight']}kg")
    for key, label in (("chest", "ngực"), ("waist", "eo"), ("hip", "mông")):
        if ent.get(key):
            measures.append(f"{label} {ent[key]}cm")
    text = f"Dạ với số đo {', '.join(measures)}, {name} chị mặc size {rec['recommended_size']} là phù hợp theo bảng size của shop ạ."
    if rec.get("in_stock") is False:
        text += f" Hiện size {rec['recommended_size']} đang tạm hết hàng, chị muốn em báo khi có hàng hoặc xem mẫu khác không ạ?"
    return text


def product_answer(p: dict) -> str:
    name = p.get("name") or f"Mẫu {p['code']}"
    bits = [f"Dạ {name} có giá {vnd(p.get('price'))}" if p.get("price") is not None
            else f"Dạ em chưa có giá chính xác của {name}"]
    if p.get("in_stock") is True:
        bits.append("hiện còn hàng")
    elif p.get("in_stock") is False:
        bits.append("hiện đang tạm hết hàng")
    text = ", ".join(bits) + " ạ."
    if p.get("colors"):
        text += f" Màu có sẵn: {', '.join(p['colors'])}."
    if p.get("sizes"):
        text += f" Size: {', '.join(p['sizes'])}."
    return text


def products_answer(products: list[dict]) -> str:
    if not products:
        return "Dạ hiện em chưa tìm thấy mẫu phù hợp với yêu cầu của chị ạ. Chị mô tả thêm kiểu dáng hoặc màu chị thích nhé."
    lines = [f"{p.get('name') or p['code']} ({vnd(p.get('price'))})" for p in products[:3]]
    return "Dạ em gợi ý chị một số mẫu: " + "; ".join(lines) + ". Chị xem chi tiết ở các thẻ bên dưới nhé."


def order_answer(order: dict, product: dict | None) -> str:
    name = (product or {}).get("name") or f"mẫu {order['product_code']}"
    if order.get("status") == "OUT_OF_STOCK":
        text = f"Dạ {name} màu {order.get('color') or '-'} size {order.get('size') or '-'} hiện đã hết hàng ạ."
        others = [c for c in (product or {}).get("colors", []) if c != order.get("color")]
        if others:
            text += f" Chị có muốn chuyển sang màu {', '.join(others)} không ạ?"
        return text
    if order.get("status") == "FAILED":
        return NO_VERIFIED_INFO
    text = (f"Dạ em đã lên đơn nháp {order.get('quantity', 1)} {name} màu {order.get('color') or '-'} "
            f"size {order.get('size') or '-'}.")
    if order.get("total") is not None:
        fee = order.get("shipping_fee")
        text += f" Tổng tiền {vnd(order['total'])}" + (f" (đã gồm phí ship {vnd(fee)})" if fee else "") + "."
    if order.get("hold_minutes"):
        text += f" Shop giữ hàng cho chị trong {order['hold_minutes']} phút."
    return text + " Chị bấm XÁC NHẬN ĐẶT HÀNG bên dưới để hoàn tất nhé!"


def policy_answer(policies: list[dict]) -> str:
    p = policies[0]
    content = p["content"].strip()
    if len(content) > 400:
        content = content[:400].rsplit(" ", 1)[0] + "…"
    return f"Dạ theo {p['title']} của shop: {content}"

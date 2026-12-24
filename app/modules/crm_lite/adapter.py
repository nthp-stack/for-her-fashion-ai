"""Ánh xạ dữ liệu có cấu trúc vào CRM. Không phân tích văn bản hội thoại."""
from __future__ import annotations

from dataclasses import dataclass

from app.schemas import Intent, OrchestrateResponse, Status

from .models import Commerce, ConfirmedUpdate, Identity, PurchaseNeed
from .storage import IdentityConflict


def commerce_event(response: OrchestrateResponse) -> Commerce | None:
    if response.intent != Intent.order:
        return None
    cards = [c for c in response.ui_components if c.type in {"quotation_card", "order_confirmation"}]
    if len(cards) > 1:
        raise ValueError("Chưa hỗ trợ nhiều thẻ giao dịch trong một lượt")
    if not cards:
        # Task 11 không gửi ID trong hai trường hợp này. Không ghép vào báo giá cũ.
        state = response.entities.get("quote_status")
        if state in ("CANCELLED", "OUT_OF_STOCK"):
            return Commerce(quote_status=state)
        return None

    card = cards[0]
    data = card.data
    keys = ("quote_id", "quote_version", "product_code", "sku", "color", "unit_price",
            "quantity", "currency", "is_sample_data", "total_price", "subtotal",
            "discount_amount", "shipping_fee", "total")
    event = {k: data[k] for k in keys if k in data}
    event["size_code"] = data.get("size_code", data.get("size"))
    if card.type == "quotation_card":
        event["quote_status"] = data.get("quote_status", data.get("status"))
        if "status" in data and data["status"] != event["quote_status"]:
            raise ValueError("Trạng thái báo giá không nhất quán")
    else:
        # Thẻ của luồng cũ có thể chỉ là đề xuất, chưa có mã đơn.
        if response.status != Status.success or data.get("order_id") is None:
            return None
        event["order_id"] = data["order_id"]
        event["order_status"] = data.get("status")
    return Commerce.model_validate(event)


@dataclass(frozen=True)
class Task13Turn:
    """Kết quả đọc mẫu. Các trường chờ xác nhận ở ngoài bản cập nhật hồ sơ."""
    identity: Identity
    intent: Intent
    update: ConfirmedUpdate | None
    needs_for_review: tuple[PurchaseNeed, ...]
    size_code: str | None
    size_chart_id: int | None


def _alias(context: dict, key: str, legacy: str):
    value, old = context.get(key), context.get(legacy)
    if value is not None and old is not None and value != old:
        raise ValueError(f"Hai trường {key} và {legacy} không nhất quán")
    return value if value is not None else old


def _confirmed_values(items: list, *, interest: bool = False) -> set[str]:
    return {item["value"] for item in items if isinstance(item, dict)
            and item.get("confirmed") is True and isinstance(item.get("value"), str)
            and (not interest or item.get("source") == "customer_message")}


def prepare_task13(identity: Identity | None, profile: dict, conversation: dict) -> Task13Turn | None:
    """Đối chiếu một cặp mẫu 13.3 có nguồn tin cậy. Không tự cấp ID, không ghi tệp."""
    if identity is None:
        return None
    identity = Identity.model_validate(identity)
    cid, conv = identity.customer_id, identity.conversation_id
    for row in (profile, conversation):
        if type(row.get("customer_id")) is not type(cid) or row["customer_id"] != cid:
            raise IdentityConflict("Khác chủ hồ sơ hoặc hội thoại")
    links = profile.get("linked_conversation_ids")
    if (not isinstance(links, list) or conv not in links or conversation.get("conversation_id") != conv
            or conversation.get("session_id", identity.session_id) != identity.session_id):
        raise IdentityConflict("Chưa xác minh liên kết với hội thoại")
    if profile.get("customer_type") == "guest":
        if cid != "guest_" + conv or links != [conv]:
            raise IdentityConflict("Guest vượt phạm vi một hội thoại")
    elif profile.get("customer_type") != "registered" or not isinstance(cid, int):
        raise IdentityConflict("Chưa có định danh đăng nhập hợp lệ theo mẫu 13.3")

    context = conversation.get("context") or {}
    edits = conversation.get("crm_updates") or {}
    if not isinstance(edits, dict) or not isinstance(context, dict):
        raise ValueError("context và crm_updates phải là object")
    aliases = {"size_consultation": "size_advice", "quotation": "order", "order_follow_up": "order"}
    raw = conversation.get("current_intent") or "unknown"
    intent = Intent(aliases.get(raw, raw))

    # Không lấy toàn bộ sở thích từ ảnh chụp hồ sơ để áp vào một lượt cũ.
    known = _confirmed_values(profile.get("interests") or [], interest=True)
    incoming = _confirmed_values(edits.get("interests") or [], interest=True)
    interests = sorted(known & incoming)
    prefs = {}
    for key in ("preferred_colors", "preferred_sizes"):
        if (key == "preferred_sizes" and "customer_size_confirmed" in context
                and context["customer_size_confirmed"] is not True):
            continue
        allowed = _confirmed_values((profile.get("confirmed_preferences") or {}).get(key) or [])
        values = (edits.get("confirmed_preferences") or {}).get(key) or []
        if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
            raise ValueError("Sai định dạng sở thích trong crm_updates")
        if values and all(value in allowed for value in values):
            prefs[key] = list(dict.fromkeys(values))

    update = None
    if interests or prefs:
        update = ConfirmedUpdate(source="customer", confirmed=True, list_mode="append",
                                 interests=interests or None, confirmed_preferences=prefs or None)

    # Bản mẫu không có cờ xác nhận riêng cho nhu cầu hay ngân sách.
    # Không sao chép ngân sách chung cho nhiều nhu cầu trong cùng lượt.
    needs = edits.get("purchase_needs") or []
    if not isinstance(needs, list) or any(not isinstance(entry, dict) for entry in needs):
        raise ValueError("purchase_needs trong crm_updates phải là danh sách object")
    pending = []
    for entry in needs:
        fields = dict(entry)
        if len(needs) == 1:
            for key in ("budget_min", "budget_max"):
                if key not in fields and key in context:
                    fields[key] = context[key]
        pending.append(PurchaseNeed.model_validate(fields))

    return Task13Turn(identity, intent, update, tuple(pending), _alias(context, "size_code", "size"),
                      _alias(context, "size_chart_id", "chart_id"))

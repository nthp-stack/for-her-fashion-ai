"""Deterministic fixture quotations and local draft orders for Task 11."""

import re
from collections import OrderedDict
from dataclasses import dataclass, field
from threading import Lock
from uuid import uuid4

from app.modules.sales_assistant.catalog import CODE_PATTERN, FIXTURE, Catalog, matching_variants
from app.nlu import NOT_CODE_PREFIX, normalize
from app.schemas import Intent, OrchestrateResponse, Status, UIComponent


QUOTATION_FIXTURE = FIXTURE.with_name("ForHer_AI_Quotation_Order_Assistant_v2.11.1.json")
START = re.compile(r"\b(?:(?:bao gia|dat hang|dat mua|muon mua|muon dat|len don|tao don)\b|mua\s+(?=\d))")
CONFIRM = re.compile(r"xac nhan(?: bao gia)? (bg-[a-f0-9]{16})[.!]?")
CONFIRM_INTENT = re.compile(r"\b(?:xac nhan|dong y|chot)\b")
AMBIGUOUS_CONFIRM = re.compile(r"(?:ok(?:e)?|duoc|vang|u|uh|da)[.!]?")
CANCEL = re.compile(r"\b(?:huy|khong (?:dat|mua|dong y|xac nhan|chot)|tu choi|dung bao gia)\b")
CHANGE = re.compile(r"\b(?:doi sang|doi (?:mau|size|so luong|san pham)|cap nhat|thay doi|them)\b")
PAYMENT = re.compile(r"\b(?:link thanh toan|thanh toan ngay|chuyen khoan)\b")
QUANTITY = re.compile(
    r"\bso luong\s*(?:la\s*|[:=]\s*)?([^\s;!?]+)|"
    r"(?<![\w.,+-])((?:am\s+)?[+-]?\d+(?:[.,]\d+)?)\s*(?:cai|chiec|bo|san pham|sp|ao|quan|dam)\b"
)
SHORT_SIZE = r"(?:freesize|3xl|2xl|xxxl|xxl|xl|xs|fs|s|m|l)"
COLOR = re.compile(
    rf"\bmau\s+([^,;!?]+?)(?=\s+(?:size|sz|co|{SHORT_SIZE}|so luong|voi|va|[+-]?\d+|nhe|giup)\b|[,;!?.]|$)"
)
SIZE = re.compile(r"\b(?:size|sz|co)\s+([a-z0-9]+)\b")
SWITCH = re.compile(r"\b(?:doi(?:\s+\w+){0,6}\s+sang|sang)\s+(.+)")
QUANTITY_CHANGE = re.compile(r"\bdoi\s+tu\s+\d+\s+(?:len|thanh|xuong)\s+([+-]?\d+(?:[.,]\d+)?)")
LABELS = {"product_code": "mã hoặc tên sản phẩm", "color": "màu", "size": "size", "quantity": "số lượng"}
CHANGE_LABELS = {"product_code": "sản phẩm", "color": "màu", "size": "size", "quantity": "số lượng"}


@dataclass
class Conversation:
    selection: dict = field(default_factory=dict)
    quote: dict | None = None
    draft: dict | None = None
    quote_version: int = 0


class QuotationOrder:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self.sessions: OrderedDict[str, Conversation] = OrderedDict()
        self.lock = Lock()

    def respond(self, conversation_id, message, history):
        text = normalize(message)
        with self.lock:
            state = self.sessions.get(conversation_id)
            if state is None and PAYMENT.search(text):
                return None
            if state:
                self.sessions.move_to_end(conversation_id)
            return self._respond(conversation_id, text, message, history, state)

    def require_confirmation(self):
        return self._confirmation_required(None)

    def _respond(self, conversation_id, text, message, history, state):
        start = START.search(text)
        confirmation = CONFIRM.fullmatch(text)
        cancel = CANCEL.search(text)
        updates = self._extract(text, message)
        if cancel and (state or start):
            self.sessions.pop(conversation_id, None)
            return self._reply("Đã dừng yêu cầu báo giá. Chị có thể bắt đầu báo giá mới khi cần.",
                               {"quote_status": "CANCELLED"})
        if confirmation:
            return self._confirm(state, confirmation[1])
        if state and (CONFIRM_INTENT.search(text) or AMBIGUOUS_CONFIRM.fullmatch(text)) \
                and not updates and not CHANGE.search(text):
            return self._confirmation_required(state)
        follow_up = bool(updates or CHANGE.search(text))
        if not start and not follow_up:
            if CONFIRM_INTENT.search(text) or AMBIGUOUS_CONFIRM.fullmatch(text):
                return self._confirmation_required(state)
            return None
        if state is None or (state.draft and start):
            had_draft = state is not None
            state = Conversation()
            recovered = not had_draft and self._recover_selection(state, history)
            if not (start or recovered):
                return None
            self.sessions[conversation_id] = state
            if len(self.sessions) > 1024:
                self.sessions.popitem(last=False)
        if state.draft:
            return self._reply("Đơn nháp đã được ghi nhận. Chị gửi yêu cầu báo giá mới để chọn lại.",
                               state.selection)

        # Invalidate before validating replacements, including incomplete or invalid ones.
        had_quote = state.quote is not None
        previous = dict(state.selection)
        state.quote = None
        if not updates and CHANGE.search(text):
            return self._reply("Chị cho em biết lựa chọn mới cần cập nhật ạ.", state.selection,
                               status=Status.need_more_info)
        self._update(state, updates)
        changed = ([key for key in CHANGE_LABELS
                    if previous.get(key) != state.selection.get(key)] if had_quote else [])
        return self._quote(state, changed)

    def _recover_selection(self, state, history):
        active = False
        for turn in history:
            if turn["role"] != "user":
                continue
            raw = turn["content"]
            text = normalize(raw)
            if CANCEL.search(text):
                active = False
                state.selection.clear()
            elif CONFIRM.fullmatch(text):
                active = False
                state.selection.clear()
            elif START.search(text) and not CONFIRM_INTENT.search(text):
                active = True
                self._update(state, self._extract(text, raw))
            elif active and not CONFIRM_INTENT.search(text):
                self._update(state, self._extract(text, raw))
        return active

    def _extract(self, text, message):
        codes = self.catalog.codes(message)
        for match in CODE_PATTERN.finditer(text):
            prefix = re.match(r"[a-z]+", match[0])[0]
            code = match[0].upper()
            if prefix not in NOT_CODE_PREFIX and code not in codes:
                codes.append(code)
        codes = codes or self.catalog.named_codes(text)
        fields = {}
        if codes:
            fields["product_code"] = codes[0] if len(codes) == 1 else None
        # Use the destination of a change such as "đổi từ trắng sang đen" or "từ M sang L".
        selection_text = SWITCH.search(text)
        selection_text = selection_text[1] if selection_text else text
        color_text = normalize(re.sub(r"\bmẫu\b", "mau_san_pham", message, flags=re.IGNORECASE))
        if match := SWITCH.search(color_text):
            color_text = match[1]
        known_color = next((c for c in self.catalog.colors
                            if re.search(rf"\b{re.escape(c)}\b", color_text)
                            and (c not in {"tim", "do"} or re.search(
                                r"\b(?:tím|đỏ|màu tím|màu đỏ)\b", message, flags=re.IGNORECASE))), None)
        match = SIZE.search(selection_text)
        if not match and known_color:
            match = re.search(rf"\b{re.escape(known_color)}\s+({SHORT_SIZE})\b", selection_text)
        if not match and selection_text != text:
            match = re.match(rf"({SHORT_SIZE})\b", selection_text)
        if match:
            fields["size"] = "FREESIZE" if match[1] == "fs" else match[1].upper()
        if match := COLOR.search(color_text):
            fields["color"] = match[1].strip()
        elif known_color:
            fields["color"] = known_color
        quantities = list(QUANTITY.finditer(text))
        change = QUANTITY_CHANGE.search(text)
        if quantities or change:
            raw = (change[1] if change else next(
                group for group in quantities[-1].groups() if group is not None
            )).rstrip(".")
            fields["quantity"] = int(raw) if re.fullmatch(r"\+?\d{1,9}", raw) and int(raw) > 0 else None
        elif "so luong" in text:
            fields["quantity"] = None
        fields.update(self._bare_selection(text))
        return fields

    def _bare_selection(self, text):
        value = text.rstrip(".!")
        if value in self.catalog.colors:
            return {"color": value}
        if re.fullmatch(r"(?:xs|s|m|l|xl|xxl|2xl|3xl|freesize|fs)", value):
            return {"size": "FREESIZE" if value == "fs" else value.upper()}
        if re.fullmatch(r"\+?\d{1,9}", value):
            return {"quantity": int(value) or None}
        return {}

    def _update(self, state, updates):
        previous = state.selection.get("product_code")
        code = updates.get("product_code", previous)
        if code != previous:
            # A new product or SKU requires rechecking color and size for that selection.
            for key in ("color", "size"):
                state.selection.pop(key, None)
        if code and "product_code" not in updates and ("color" in updates or "size" in updates):
            product, exact = self.catalog.resolve(code)
            if product and exact:
                state.selection.update(product_code=product.code, size=exact.size,
                                       color=normalize(exact.color) if exact.color else None)
        state.selection.update(updates)

    def _quote(self, state, changed_fields=()):
        fields = state.selection
        code = fields.get("product_code")
        product, exact = self.catalog.resolve(code) if code else (None, None)
        if code and not product:
            return self._annotate_update(
                self._reply("Em chưa tìm thấy sản phẩm trong dữ liệu mẫu. Chị kiểm tra lại mã hoặc tên mẫu.",
                            fields, missing=["product_code"]), changed_fields)
        color = fields.get("color") or (normalize(exact.color) if exact and exact.color else None)
        options = [exact] if exact else product.variants if product else []
        if product and color:
            options = [v for v in matching_variants(options, color, None)
                       if normalize(v.color) == color]
        size = fields.get("size") or (exact.size if exact else None)
        if not size and options and all(v.size == "FREESIZE" for v in options):
            size = "FREESIZE"
        quantity = fields.get("quantity")
        missing = []
        if not product:
            missing.append("product_code")
        if not color and product and any(v.color for v in product.variants):
            missing.append("color")
        if not size and product:
            missing.append("size")
        if not quantity:
            missing.append("quantity")
        if missing:
            return self._annotate_update(
                self._reply("Chị cho em biết " + ", ".join(LABELS[k] for k in missing) +
                            " để lập báo giá. Số lượng phải là số nguyên dương.", fields, missing=missing),
                changed_fields)
        variants = [v for v in options if v.size == size]
        if len(variants) != 1:
            return self._annotate_update(
                self._reply("Em chưa xác định được một biến thể khớp màu và size. "
                            "Chị kiểm tra lại lựa chọn hoặc gửi mã biến thể.", fields, missing=["color", "size"]),
                changed_fields)
        variant = variants[0]
        price = variant.price
        if type(price) is not int or price < 0:
            return self._annotate_update(
                self._reply("Biến thể này chưa có đơn giá hợp lệ trong dữ liệu mẫu.",
                            fields, status=Status.need_more_info), changed_fields)
        if variant.stock is False:
            return self._annotate_update(
                self._reply("Biến thể này đang được ghi nhận hết hàng trong dữ liệu mẫu nên em chưa thể lập "
                            "báo giá. Chị vui lòng chọn màu hoặc size khác ạ.",
                            fields, status=Status.need_more_info, missing=["variant"]), changed_fields)

        quote_id = "BG-" + uuid4().hex[:16].upper()
        total = price * quantity
        state.quote_version += 1
        state.quote = {
            "quote_id": quote_id, "status": "PENDING_CONFIRMATION", "product_code": product.code,
            "quote_status": "PENDING_CONFIRMATION", "quote_version": state.quote_version,
            "product_name": product.name, "sku": variant.sku, "color": variant.color, "size": variant.size,
            "quantity": quantity, "unit_price": price, "total_price": total, "currency": "VND",
            "in_stock": variant.stock, "is_sample_data": True, "requires_confirmation": True,
            "confirmation_message": f"Xác nhận báo giá {quote_id}", "data_source": "sample_catalog",
        }
        option = ", ".join(value for value in (variant.color, variant.size) if value)
        price_text = f"{price:,}".replace(",", ".")
        total_text = f"{total:,}".replace(",", ".")
        return self._annotate_update(
            self._reply(
                f"Báo giá mẫu {quote_id}: {product.name} ({option}), {quantity} × {price_text} đ = {total_text} đ. "
                f"Để tạo đơn nháp thử nghiệm, chị gửi: Xác nhận báo giá {quote_id}.",
                fields, component=state.quote,
            ),
            changed_fields,
        )

    @staticmethod
    def _annotate_update(response, changed_fields):
        labels = [CHANGE_LABELS[key] for key in changed_fields]
        if labels:
            response.reply_text = f"Em đã cập nhật {', '.join(labels)} theo lựa chọn mới. " + response.reply_text
        return response

    def _confirmation_required(self, state):
        quote = state.quote if state else None
        selection = state.selection if state else {}
        if quote and not state.draft:
            return self._reply(
                f"Chị kiểm tra báo giá mới nhất và gửi: {quote['confirmation_message']}.",
                selection, component=quote, status=Status.need_more_info,
            )
        return self._reply("Chưa có báo giá đang chờ xác nhận. Chị gửi yêu cầu báo giá mới ạ.",
                           selection, status=Status.need_more_info)

    def _confirm(self, state, quote_id):
        if not state or not state.quote or state.quote["quote_id"] != quote_id.upper():
            return self._confirmation_required(state)
        if state.draft is None:
            quote = state.quote
            state.draft = {
                **{key: quote[key] for key in (
                    "quote_id", "quote_version", "product_code", "product_name", "sku", "color",
                    "size", "quantity", "unit_price", "currency", "is_sample_data",
                )},
                "order_id": "DRAFT-" + uuid4().hex[:16].upper(), "status": "DRAFT",
                "subtotal": quote["total_price"], "total": quote["total_price"],
            }
        return self._reply(
            f"Đã ghi nhận đơn nháp thử nghiệm {state.draft['order_id']} theo báo giá {state.quote['quote_id']}.",
            state.selection, component=state.draft,
        )

    @staticmethod
    def _reply(text, fields, *, missing=None, status=Status.success, component=None):
        cards = []
        if component:
            component_type = "order_confirmation" if component["status"] == "DRAFT" else "quotation_card"
            cards.append(UIComponent(type=component_type, data=component))
        return OrchestrateResponse(
            reply_text=text, intent=Intent.order, status=Status.need_more_info if missing else status,
            entities={key: value for key, value in fields.items() if value is not None},
            missing_fields=missing or [], tools_used=["catalog_fixture"] if component else [],
            ui_components=cards,
        )

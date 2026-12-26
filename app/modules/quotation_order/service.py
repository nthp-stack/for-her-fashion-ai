"""Deterministic fixture quotations and local draft orders for Task 11."""

import re
from collections import OrderedDict
from dataclasses import dataclass, field
from threading import Lock
from uuid import uuid4

from app.modules.sales_assistant.catalog import CODE_PATTERN, FIXTURE, Catalog, matching_variants
from app.nlu import NOT_CODE_PREFIX, NLUResult, analyze, normalize
from app.nlu_sales import expand
from app.schemas import Intent, OrchestrateResponse, Status, UIComponent


QUOTATION_FIXTURE = FIXTURE.with_name("ForHer_AI_Quotation_Order_Assistant_v2.11.1.json")
START = re.compile(r"\b(?:(?:bao gia|dat hang|dat mua|muon mua|muon dat|len don|tao don)\b|mua\s+(?=\d))")
CONFIRM = re.compile(r"xac nhan(?: bao gia)? (bg-[a-f0-9]{16})[.!]?")
CONFIRM_INTENT = re.compile(r"\b(?:xac nhan|dong y|chot)\b")
AMBIGUOUS_CONFIRM = re.compile(r"(?:ok(?:e)?|duoc|vang|u|uh|da)[.!]?")
CANCEL = re.compile(
    r"\b(?:(?<!khong )(?<!dung )(?<!chua )huy|tu choi|dung bao gia|(?:khong|chua)(?: muon| can)? "
    r"(?:dat|mua|lay|dong y|xac nhan|chot)|thoi (?:bo qua|khoi dat))\b"
)
DEFER = re.compile(
    r"\b(?:suy nghi|can nhac|xem lai|xem them|de sau|khoan (?:da|dat|chot)|"
    r"cho (?:minh|toi|chi|em) (?:mot )?(?:chut|lat)|(?:khong|dung|chua) huy)\b"
)
CHANGE = re.compile(r"\b(?:doi sang|doi (?:mau|size|so luong|san pham|thanh)|cap nhat|thay doi|them|bot|tang|giam)\b")
PAYMENT = re.compile(r"\b(?:link thanh toan|thanh toan ngay|chuyen khoan)\b")
NUMBER = r"(?:am\s+)?[+-]?\d+(?:[.,]\d+)?"
UNIT = r"(?:cai|chiec|bo|san pham|sp|ao|quan|dam)"
QUANTITY = re.compile(rf"(?<![\w.,+-])({NUMBER})\s*{UNIT}\b")
QUANTITY_CHANGE = re.compile(
    rf"\b(?:tu \d+(?: {UNIT})? (?:len|thanh|xuong|sang)|"
    r"so luong(?: (?:la|thanh|len|xuong|con|sang))?(?: con)?\s*[:=]?|"
    r"doi (?:thanh|len|xuong|sang)|tang len|giam (?:xuong(?: con)?|con)|lay|"
    r"(?P<delta>them|bot|tang|giam))\s*"
    rf"(?P<number>{NUMBER})(?=\s|$|{UNIT}\b|[!?;]|[.,](?!\d))"
)
SHORT_SIZE = r"(?:freesize|3xl|2xl|xxxl|xxl|xl|xs|fs|s|m|l)"
COLOR = re.compile(
    rf"\bmau\s+([^,;!?]+?)(?=\s+(?:size|sz|co|{SHORT_SIZE}|so luong|voi|va|[+-]?\d+|nhe|giup)\b|[,;!?.]|$)"
)
SIZE = re.compile(r"\b(?:size|sz|co)\s+([a-z0-9]+)\b")
SWITCH = re.compile(r"\b(?:doi(?:\s+\w+){0,6}\s+sang|sang)\s+(.+)")
LABELS = {"product_code": "mã hoặc tên sản phẩm", "color": "màu", "size": "size", "quantity": "số lượng"}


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

    def respond(self, conversation_id, message, history, *, nlu: NLUResult | None = None, selection=None):
        nlu = nlu or analyze(message, [])
        selection = selection or {}
        text = expand(normalize(message))
        with self.lock:
            state = self.sessions.get(conversation_id)
            if state is None and PAYMENT.search(text):
                return None
            if state:
                self.sessions.move_to_end(conversation_id)
            return self._respond(conversation_id, text, message, history, state, nlu, selection)

    def _respond(self, conversation_id, text, message, history, state, nlu, selection):
        start = START.search(text) or nlu.action == "quote"
        confirmation = CONFIRM.fullmatch(normalize(message))
        if nlu.action == "clarify_confirmation" and not nlu.entities and not CHANGE.search(text):
            return self._confirmation_required(state)
        if nlu.action == "follow_up" and state and "tiep tuc" in text and not nlu.entities:
            return self._confirmation_required(state) if state.quote else self._quote(state)
        if nlu.items:
            if state and not state.draft:
                self.sessions.pop(conversation_id, None)
            return self._reply("Em đã nhận nhiều lựa chọn. Chị chọn một sản phẩm và một biến thể "
                               "để em kiểm tra và báo giá trước nhé.", {"items": nlu.items},
                               missing=["selection"])
        replacing = nlu.action == "update" and "khong lay" in text and "sang" in text
        if (nlu.action == "cancel" or CANCEL.search(text) and not replacing) and (state or start):
            self.sessions.pop(conversation_id, None)
            return self._reply("Đã dừng yêu cầu báo giá. Chị có thể bắt đầu báo giá mới khi cần.",
                               {"quote_status": "CANCELLED"})
        if (nlu.action == "defer" or DEFER.search(text)) and (state or start):
            if state and state.quote and not state.draft:
                return self._reply("Dạ, chị cứ cân nhắc thêm. Em giữ báo giá trong phiên này và chờ chị xác nhận.",
                                   state.selection, component=state.quote, status=Status.need_more_info)
            return self._reply("Dạ, chị cứ cân nhắc thêm. Khi cần báo giá, chị nhắn em nhé.",
                               {}, status=Status.need_more_info)
        if confirmation:
            return self._confirm(state, confirmation[1])
        updates = self._extract(text, message)
        if replacing:
            updates = {}
        if nlu.action == "update":
            for key in ("product_code", "size", "color", "quantity"):
                if key in selection and key in nlu.entities and (key not in updates or key == "size"):
                    updates[key] = normalize(selection[key]) if key == "color" else selection[key]
            if "color" in nlu.clarify:
                updates["color"] = None
        for key in ("size", "color", "quantity"):
            if key in nlu.invalid and not (key == "quantity" and nlu.quantity_delta is not None):
                updates[key] = None
        if state and (CONFIRM_INTENT.search(text) or AMBIGUOUS_CONFIRM.fullmatch(text)) \
                and not updates and not CHANGE.search(text):
            return self._confirmation_required(state)
        follow_up = bool(updates or CHANGE.search(text))
        if not start and not follow_up:
            return None
        if state is None or (state.draft and start):
            had_draft = state is not None
            state = Conversation()
            recovered = not had_draft and self._recover_selection(state, history)
            if (start and not recovered and not had_draft and selection.get("product_code")
                    and updates.get("product_code", selection["product_code"]) == selection["product_code"]):
                for key in ("product_code", "size", "color", "quantity"):
                    if key in selection:
                        state.selection[key] = normalize(selection[key]) if key == "color" else selection[key]
            if not (start or recovered):
                return None
            self.sessions[conversation_id] = state
            if len(self.sessions) > 1024:
                self.sessions.popitem(last=False)
        if state.draft:
            return self._reply("Đơn nháp đã được ghi nhận. Chị gửi yêu cầu báo giá mới để chọn lại.",
                               state.selection)

        # Invalidate before validating replacements, including incomplete or invalid ones.
        state.quote = None
        if nlu.quantity_delta is not None:
            # Recheck the source under the quote lock, including recovered history.
            base = state.selection.get("quantity")
            updates.pop("quantity_delta", None)
            if base and nlu.stated_quantity in (None, base):
                updates["quantity_delta"] = nlu.quantity_delta
                updates.pop("quantity", None)
            else:
                updates["quantity"] = None
        if not updates and CHANGE.search(text):
            return self._reply("Chị cho em biết lựa chọn mới cần cập nhật ạ.", state.selection,
                               status=Status.need_more_info)
        self._update(state, updates)
        return self._quote(state)

    def _recover_selection(self, state, history):
        active = False
        for turn in history:
            if turn["role"] != "user":
                continue
            raw = turn["content"]
            text = normalize(raw)
            if CANCEL.search(text) or CONFIRM.fullmatch(text):
                active = False
                state.selection.clear()
            elif DEFER.search(text):
                continue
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
        fields.update(self._quantity(text))
        fields.update(self._bare_selection(text))
        return fields

    @staticmethod
    def _quantity(text):
        # A target ("tăng lên 4") replaces the count. A delta ("thêm 4") needs a base.
        changes = list(QUANTITY_CHANGE.finditer(text))
        amounts = list(QUANTITY.finditer(text))
        if len(changes) > 1 or re.search(rf"\d(?:\s*{UNIT})?\s+(?:hoac|hay)\s+{NUMBER}", text):
            return {"quantity": None}
        delta = None
        if changes:
            change = changes[0]
            # In "từ 2 cái lên 4 cái", the first amount is the source, not another target.
            if any(not change.start() <= m.start(1) < change.end() for m in amounts):
                return {"quantity": None}
            raw, delta = change["number"], change["delta"]
        elif len(amounts) > 1:
            return {"quantity": None}
        elif amounts:
            raw = amounts[0][1]
        elif re.fullmatch(NUMBER, text.rstrip(".!")):
            raw = text.rstrip(".!")
        elif "so luong" in text:
            return {"quantity": None}
        else:
            return {}
        if not re.fullmatch(r"\+?\d{1,9}", raw) or int(raw) == 0:
            return {"quantity": None}
        if delta:
            return {"quantity_delta": -int(raw) if delta in ("bot", "giam") else int(raw)}
        return {"quantity": int(raw)}

    def _bare_selection(self, text):
        value = text.rstrip(".!")
        if value in self.catalog.colors:
            return {"color": value}
        if re.fullmatch(r"(?:xs|s|m|l|xl|xxl|2xl|3xl|freesize|fs)", value):
            return {"size": "FREESIZE" if value == "fs" else value.upper()}
        return {}

    def _update(self, state, updates):
        previous = state.selection.get("product_code")
        code = updates.get("product_code", previous)
        if "quantity_delta" in updates:
            delta = updates.pop("quantity_delta")
            base = state.selection.get("quantity")
            total = base + delta if base and code == previous else 0
            updates["quantity"] = total if 0 < total <= 999_999_999 else None
        if code != previous:
            # A new product or SKU requires rechecking color and size for that selection.
            for key in ("color", "size", "quantity"):
                state.selection.pop(key, None)
        if code and "product_code" not in updates and ("color" in updates or "size" in updates):
            product, exact = self.catalog.resolve(code)
            if product and exact:
                state.selection.update(product_code=product.code, size=exact.size,
                                       color=normalize(exact.color) if exact.color else None)
        state.selection.update(updates)

    def _quote(self, state):
        fields = state.selection
        code = fields.get("product_code")
        product, exact = self.catalog.resolve(code) if code else (None, None)
        if code and not product:
            return self._reply("Em chưa tìm thấy sản phẩm trong dữ liệu mẫu. Chị kiểm tra lại mã hoặc tên mẫu.",
                               fields, missing=["product_code"])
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
            return self._reply("Chị cho em biết " + ", ".join(LABELS[k] for k in missing) +
                               " để lập báo giá. Số lượng phải là số nguyên dương.", fields, missing=missing)
        variants = [v for v in options if v.size == size]
        if len(variants) != 1:
            return self._reply("Em chưa xác định được một biến thể khớp màu và size. "
                               "Chị kiểm tra lại lựa chọn hoặc gửi mã biến thể.", fields, missing=["color", "size"])
        variant = variants[0]
        if variant.stock is False:
            return self._out_of_stock(state)
        price = variant.price
        if type(price) is not int or price < 0:
            return self._reply("Biến thể này chưa có đơn giá hợp lệ trong dữ liệu mẫu.",
                               fields, status=Status.need_more_info)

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
        return self._reply(
            f"Báo giá mẫu {quote_id}: {product.name} ({option}), {quantity} × {price_text} đ = {total_text} đ. "
            f"Để tạo đơn nháp thử nghiệm, chị gửi: Xác nhận báo giá {quote_id}.",
            fields, component=state.quote,
        )

    def _out_of_stock(self, state):
        state.quote = None
        return self._reply("Biến thể này đã hết hàng theo dữ liệu mẫu. Chị chọn màu hoặc size khác giúp em ạ.",
                           {**state.selection, "quote_status": "OUT_OF_STOCK"}, missing=["variant"])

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
            _, variant = self.catalog.resolve(quote["sku"])
            if variant is None:
                state.quote = None
                return self._reply("Em chưa xác minh được biến thể. Chị yêu cầu báo giá mới giúp em ạ.",
                                   state.selection, missing=["variant"])
            if variant.stock is False:
                return self._out_of_stock(state)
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

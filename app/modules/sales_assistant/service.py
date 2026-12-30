"""Catalog-backed replies that reuse the Task 8 response contract."""

import re

from app.modules.sales_assistant.catalog import Catalog, Product, Variant, matching_variants
from app.modules.size_consultant.sizing import MEASURE_LABELS
from app.modules.size_consultant.consultant import SizeConsultant, detect_product_type
from app.nlu import LIMITS, extract_entities, normalize
from app.schemas import Intent, OrchestrateResponse, Status, UIComponent

SOURCE = "catalog_fixture"
SIZE = re.compile(r"\b(?:size|sz|co)\s*(freesize|xl|xs|xxl|s|m|l|fs)\b")
BUDGET = re.compile(
    r"\b(toi da|khong qua|duoi|tu|tren|hon|den|ngan sach|tam)\s*"
    r"([0-9]{1,9}(?:[.,][0-9]{1,3}){0,2})\s*(nghin|ngan|trieu|k|vnd|dong|d)?\b"
)
STOP_WORDS = set(
    "shop oi tim cho minh toi em chi ban muon xem co mau nao nhung cac loai san pham "
    "giup voi nhe a goi y tu van tham khao mot vai chiec nay trong va size sz gia tam toi "
    "da duoi tu tren hon den khoang khong qua vnd dong ngan nghin trieu ngan sach di "
    "lam tiec choi dep hop phu nhe mau do nao la mac them con lich su chat lieu".split()
)
OCCASION = re.compile(r"\b(?:de )?(?:di lam|di tiec|di choi|dao pho|cong so)\b")
OCCASION_PRODUCT_TERMS = {"ao", "chan", "dam", "quan", "vay"}
PROMOTION = re.compile(
    r"\b(?:khuyen\s*ma[iy]|uu dai|giam gia|coupon|voucher|ma giam|ma uu dai)\b"
)
EXCHANGE_POLICY_REQUEST = re.compile(
    r"\b(?:doi hang|doi tra|tra hang|hoan tien|doi size|doi san pham)\b"
)
SEARCH_ACTION = re.compile(r"\b(?:tim|goi y|cho (?:minh|chi|em) xem|tu van)\b")
SIZE_ADVICE_REQUEST = re.compile(r"\b(?:tu van|chon|mac) (?:size|sz|kich co)\b")
REFERENCE = re.compile(r"\b(?:mau (?:nay|do)|chiec (?:nay|do)|con|the|bao nhieu|gia sao|mau gi|size gi)\b")
SPECIFIC_REFERENCE = re.compile(r"\b(?:mau|chiec) (?:nay|do)\b")
COMPARE = re.compile(
    r"\b(?:so sanh|re hon|dat hon|chenh lech|khac nhau(?: the nao| gi| ra sao)?|"
    r"khac gi|khac diem nao|mau nao phu hop hon|phu hop hon)\b"
)
HANDOFF = re.compile(r"\b(?:gap nhan vien|gap (?:nguoi that|tu van vien)|noi chuyen voi nhan vien)\b")


def _price(value: int) -> str:
    return f"{value:,}".replace(",", ".") + "đ"


def _stock(variants: list[Variant]) -> bool | None:
    if any(v.stock is True for v in variants):
        return True
    return False if variants and all(v.stock is False for v in variants) else None


def _budget_amount(digits: str, unit: str | None) -> int:
    if unit in {"k", "nghin", "ngan", "trieu"}:
        scale = 1_000_000 if unit == "trieu" else 1000
        if digits.count(".") + digits.count(",") <= 1:
            return round(float(digits.replace(",", ".")) * scale)
    return int(digits.replace(",", "").replace(".", ""))


def _reply(text, intent, *, status=Status.success, cards=(), missing=(), tools=(), handoff=False):
    return OrchestrateResponse(reply_text=text, intent=intent, status=status, ui_components=list(cards),
                               missing_fields=list(missing), tools_used=list(tools), handoff=handoff)


OCCASION_NOTE = " Danh mục chưa có nhãn dịp mặc để xác nhận mức độ phù hợp."


def search_reply(cards, has_occasion):
    names = ", ".join(f"{card.data['name']} ({card.data['code']})" for card in cards)
    note = OCCASION_NOTE if has_occasion else ""
    return f"Dạ, em tìm được các mẫu sau trong danh mục mẫu: {names}.{note}"


class SalesAssistant:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self.sizer = SizeConsultant(catalog)  # Task 10

    @classmethod
    def from_fixture(cls):
        return cls(Catalog())

    def respond(self, message, history, intent, entities, invalid):
        text = normalize(message)
        codes = self.catalog.codes(message) or self.catalog.named_codes(text)
        users = [turn["content"] for turn in history if turn["role"] == "user"]
        previous = self._previous_product(users)
        if HANDOFF.search(text):
            return _reply("Chị có thể liên hệ nhân viên để được hỗ trợ thêm ạ.", Intent.unknown, handoff=True,
                          cards=[UIComponent(type="handoff_button", data={"label": "Liên hệ nhân viên"})])
        if PROMOTION.search(text):
            return _reply("Dạ, em chưa có nguồn đã xác nhận để kiểm tra chương trình ưu đãi hoặc mã giảm giá. "
                          "Chị có thể liên hệ cửa hàng để kiểm tra điều kiện áp dụng ạ.", Intent.policy_faq)
        if intent == Intent.order:
            return _reply("Dạ, bản thử nghiệm hỗ trợ tra cứu và tư vấn sản phẩm. "
                          "Chị có thể liên hệ cửa hàng để đặt hàng hoặc thanh toán ạ.", intent)
        if intent == Intent.policy_faq:
            policy = self.catalog.exchange_policy
            if policy and EXCHANGE_POLICY_REQUEST.search(text):
                return _reply(
                    "Dạ, theo thông tin chính sách trong dữ liệu sản phẩm của For Her: "
                    f"{policy} "
                    "Chị có thể liên hệ cửa hàng để xác nhận điều kiện áp dụng ạ.",
                    intent,
                )
            return _reply(
                "Dạ, hiện tại em chưa có nguồn chính sách đã xác nhận về nội dung này trong dữ liệu mẫu. "
                "Chị có thể liên hệ cửa hàng để kiểm tra ạ.",
                intent,
            )
        if COMPARE.search(text):
            return self._compare(codes)
        follow_up = REFERENCE.search(text) or text.startswith(("mau ", "size ", "sz "))
        if not codes and previous and follow_up and not SEARCH_ACTION.search(text):
            codes = [previous]
        elif not codes and previous and intent == Intent.size_advice and not SEARCH_ACTION.search(text):
            codes = [previous]
        if len(codes) == 1:
            product, variant = self.catalog.resolve(codes[0])
            response = self._detail(product, variant, codes[0], message, text, intent, entities, invalid)
            response.entities = {**entities, "product_code": product.code if product else codes[0]}
            return response
        if len(codes) > 1:
            return _reply("Dạ, chị muốn em xem chi tiết mẫu nào hoặc so sánh các mẫu theo tiêu chí gì ạ?",
                          Intent.product_info, status=Status.need_more_info, missing=["query"])
        if intent == Intent.size_advice:
            current, _ = extract_entities(message)
            if current.get("product_code"):  # Task 10: khách nêu mã nhưng mã không có trong dữ liệu
                return _reply(f"Dạ, em chưa tìm thấy mã {current['product_code']} trong danh mục mẫu nên chưa có "
                              "bảng size để đối chiếu. Chị kiểm tra lại mã hoặc gửi tên sản phẩm giúp em ạ.",
                              intent, status=Status.need_more_info, missing=["product_code"], tools=[SOURCE])
            # Task 10: khách nêu loại sản phẩm + số đo → gợi ý mẫu kèm size phù hợp.
            kind = detect_product_type(text) or self._previous_type(users)
            measured = MEASURE_LABELS.keys() & entities.keys() or {"height", "weight"} & entities.keys()
            if kind and measured:
                budgets = [m for m in BUDGET.finditer(text) if m[1] in {"duoi", "toi da", "khong qua", "tam"}]
                limit = min((_budget_amount(m[2], m[3]) - (1 if m[1] == "duoi" else 0)) for m in budgets) \
                    if budgets else None
                color, size = self._filters(BUDGET.sub("", text), message)
                response = self.sizer.recommend_products(
                    *kind, entities, invalid, color=color, max_price=limit, requested_size=size
                )
                response.entities = {**entities, "product_type": kind[0]}
                return response
            if SIZE_ADVICE_REQUEST.search(text) or LIMITS.keys() & current.keys():
                response = _reply(
                    "Dạ, em đối chiếu số đo theo bảng size của từng sản phẩm. "
                    "Chị gửi giúp em mã hoặc tên mẫu đang quan tâm, hoặc loại sản phẩm "
                    "(đầm, quần, áo, áo dài) để em gợi ý mẫu kèm size ạ.",
                    intent, status=Status.need_more_info, missing=["product_code"],
                )
                response.entities = entities
                return response
        query = message if SPECIFIC_REFERENCE.search(text) else self._search_context(message, text, users)
        if intent == Intent.product_search or SEARCH_ACTION.search(text) or query != message:
            return self._search(query)
        if intent in {Intent.product_info, Intent.size_advice} or follow_up:
            return _reply("Dạ, chị gửi giúp em mã hoặc tên mẫu đang quan tâm để em kiểm tra ạ.",
                          intent, status=Status.need_more_info, missing=["product_code"])
        return _reply("Dạ, chị đang tìm loại sản phẩm nào? Chị có thể cho em biết kiểu dáng, "
                      "màu hoặc ngân sách để em tìm mẫu phù hợp hơn ạ.", Intent.unknown,
                      status=Status.need_more_info, missing=["query"])

    def _previous_product(self, users):
        for turn in reversed(users):
            text = normalize(turn)
            codes = self.catalog.codes(turn) or self.catalog.named_codes(text)
            if codes:
                return codes[0] if len(codes) == 1 else None
            if SEARCH_ACTION.search(text):
                return None
        return None

    def _filters(self, text, raw):
        color = next((color for color in self.catalog.colors
                      if re.search(rf"(?<!\w){re.escape(color)}(?!\w)", text)
                      and (color != "be" or "mau be" in text)
                      and (color != "tim" or "mau tim" in text or re.search(r"\btím\b", raw, re.IGNORECASE))
                      and (color != "do" or "mau do" in text or re.search(r"\bđỏ\b", raw, re.IGNORECASE))), None)
        match = SIZE.search(text)
        size = match[1].upper() if match else None
        return color, "FREESIZE" if size == "FS" else size

    @staticmethod
    def _variants(product, color, size, exact=None):
        return matching_variants([exact] if exact else product.variants, color, size)

    @staticmethod
    def _card(product: Product, variants: list[Variant], *, variant_price=False):
        prices = {v.price for v in variants}
        price = (next(iter(prices)) if len(prices) == 1 else None) if variant_price else product.price
        return UIComponent(type="product_card", data={
            "code": product.code, "name": product.name, "price": price, "currency": "VND",
            "colors": list(dict.fromkeys(v.color for v in variants if v.color)),
            "sizes": list(dict.fromkeys(v.size for v in variants)), "in_stock": _stock(variants),
            "data_source": "sample_catalog", "stock_is_sample": True,
            "material": product.material,
        })

    def _detail(self, product, exact, code, message, text, intent, entities, invalid):
        intent = Intent.size_advice if intent == Intent.size_advice else Intent.product_info
        if product is None:
            return _reply(f"Dạ, em chưa tìm thấy mã {code} trong danh mục mẫu. "
                          "Chị kiểm tra lại mã hoặc gửi tên sản phẩm giúp em ạ.", intent, tools=[SOURCE])
        color, size = self._filters(text, message)
        variants = self._variants(product, color, size, exact)
        current, _ = extract_entities(message)
        is_sizing = intent == Intent.size_advice and (
            text == normalize(code)
            or bool(re.search(r"\b(?:mac|chon|tu van|so do)\b", text))
            or bool(MEASURE_LABELS.keys() & current.keys())
        )
        if not variants and (color or size):
            return _reply(f"Dạ, em chưa thấy biến thể với màu và size chị yêu cầu cho {product.code} "
                          "trong dữ liệu mẫu. Chị muốn thử màu hoặc size khác không ạ?", intent, tools=[SOURCE])
        if is_sizing:
            return self._size_reference(product, variants, size, entities, invalid)
        filtered = bool(exact or color or size)
        card = self._card(product, variants, variant_price=filtered)
        price = card.data["price"]
        price_text = f"Giá mẫu: {_price(price)}." if price is not None else "Giá mẫu thay đổi theo biến thể."
        colors = ", ".join(card.data["colors"])
        sizes = ", ".join(card.data["sizes"])
        stock = {True: "Có biến thể còn hàng trong dữ liệu mẫu.",
                 False: "Các biến thể này hết hàng trong dữ liệu mẫu.",
                 None: "Tồn kho mẫu chưa được xác nhận."}[card.data["in_stock"]]
        details = [f"Dạ, {product.name} ({product.code}).", price_text]
        if product.material:
            details.append(f"Chất liệu theo mô tả mẫu: {product.material.rstrip('.')}.")
        elif "chat lieu" in text:
            details.append("Dữ liệu mẫu chưa có thông tin chất liệu đã xác minh.")
                    # Chỉ đọc thông số có ghi trong dòng bảng size tham khảo.
        description = product.description or ""
        spec_match = re.search(
            r"(?im)^\s*[-–•]?\s*bảng size tham khảo\s*:\s*(.+)$",
            description,
        )

        if spec_match:
            spec_text = normalize(spec_match.group(1))

            spec_fields = {
                "Vòng 1": (
                    r"\bvong\s*1\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\bvong\s*1\b|\bvong nguc\b",
                ),
                "Vòng 2": (
                    r"\bvong\s*2\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\bvong\s*2\b|\bvong eo\b",
                ),
                "Vòng 3": (
                    r"\bvong\s*3\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\bvong\s*3\b|\bvong mong\b",
                ),
                "Chiều dài": (
                    r"\bdai\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\bdai\b|\bchieu dai\b",
                ),
                "Tay áo": (
                    r"\btay\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\btay ao\b|\btay\b",
                ),
                "Bắp tay": (
                    r"\bbap tay\s*[:\-]?\s*(\d+(?:[.,]\d+)?)\s*cm",
                    r"\bbap tay\b",
                ),
            }

            show_all = bool(re.search(r"\b(thong so|kich thuoc)\b", text))
            found_specs = []

            for label, (value_pattern, question_pattern) in spec_fields.items():
                if not show_all and not re.search(question_pattern, text):
                    continue

                value_match = re.search(value_pattern, spec_text)
                if value_match:
                    found_specs.append(
                        f"{label}: {value_match.group(1)} cm"
                    )

            if found_specs:
                details.append(
                    "Thông số tham khảo theo mô tả sản phẩm: "
                    + ", ".join(found_specs)
                    + "."
                )
        if colors:
            details.append(f"Màu được ghi nhận: {colors}.")
        if sizes:
            details.append(f"Size có biến thể: {sizes}.")
        if any(v.color is None for v in variants):
            details.append("Một số biến thể chưa có tên màu cụ thể.")
        details.append(stock)
        return _reply(" ".join(details), intent, cards=[card], tools=[SOURCE])

    def _size_reference(self, product, variants, size, entities, invalid):
        return self.sizer.advise(product, variants, size, entities, invalid)

    def _previous_type(self, users):
        for turn in reversed(users[-3:]):
            kind = detect_product_type(normalize(turn))
            if kind:
                return kind
        return None

    def _compare(self, codes):
        if len(codes) != 2:
            return _reply("Dạ, chị gửi giúp em đúng hai mã sản phẩm hoặc mã biến thể muốn so sánh ạ.",
                          Intent.product_info, status=Status.need_more_info, missing=["product_code"])
        resolved = [self.catalog.resolve(code) for code in codes]
        unknown = [code for code, (product, _) in zip(codes, resolved) if product is None]
        if unknown:
            return _reply(f"Dạ, em chưa tìm thấy mã {', '.join(unknown)} trong dữ liệu mẫu.",
                          Intent.product_info, tools=[SOURCE])
        prices = [variant.price if variant else product.price for product, variant in resolved]
        difference = abs(prices[0] - prices[1])
        verdict = (f"{codes[prices.index(min(prices))]} rẻ hơn {_price(difference)}."
                   if difference else "Hai mẫu có cùng mức giá.")
        details = []
        names = [product.name for product, _ in resolved]
        if names[0] != names[1]:
            details.append(f"Tên mẫu: {codes[0]} là {names[0]}; {codes[1]} là {names[1]}")
            details.append(f"Giá: {codes[0]} {_price(prices[0])}; " f"{codes[1]} {_price(prices[1])}")
        selected_variants = [([variant] if variant else list(product.variants))
                             for product, variant in resolved]
        colors = [", ".join(dict.fromkeys(v.color for v in variants if v.color)) or "chưa có dữ liệu"
                  for variants in selected_variants]
        sizes = [", ".join(dict.fromkeys(v.size for v in variants)) or "chưa có dữ liệu"
                 for variants in selected_variants]
        if colors[0] != colors[1]:
            details.append(f"Màu sắc: {codes[0]} {colors[0]}; {codes[1]} {colors[1]}")
        if sizes[0] != sizes[1]:
            details.append(f"Size có biến thể: {codes[0]} {sizes[0]}; {codes[1]} {sizes[1]}")
        materials = [product.material or "chưa có dữ liệu" for product, _ in resolved]
        if materials[0] != materials[1]:
            details.append(f"Chất liệu: {codes[0]} {materials[0]}; {codes[1]} {materials[1]}")
        cards = [self._card(product, [variant] if variant else list(product.variants), variant_price=bool(variant))
                 for product, variant in resolved]
        comparison = "; ".join(details) or "Chưa ghi nhận thuộc tính khác nhau trong dữ liệu hiện có."
        return _reply(f"Dạ, theo dữ liệu mẫu: {comparison}. {verdict}", Intent.product_info,
                      cards=cards, tools=[SOURCE])

    def _search_context(self, message, text, users):
        # A short refinement inherits the prior search, while a new search replaces it.
        is_refinement = text.startswith(("con ", "chi ", "mau ", "size ")) or BUDGET.match(text)
        if not SEARCH_ACTION.search(text) and is_refinement:
            for prior in reversed(users):
                if SEARCH_ACTION.search(normalize(prior)) and not self.catalog.codes(prior):
                    return f"{prior} {message}"
        return message

    def _search(self, message):
        normalized = normalize(message)
        budgets = list(BUDGET.finditer(normalized))
        without_budget = BUDGET.sub("", normalized)
        color, size = self._filters(without_budget, message)
        text = SIZE.sub("", without_budget).replace("quan tam", "")
        if color:
            text = re.sub(rf"(?<!\w){re.escape(color)}(?!\w)", "", text)
        has_occasion = OCCASION.search(text) is not None
        text = OCCASION.sub("", text)
        tokens = set(re.findall(r"[a-z0-9]+", text)) - STOP_WORDS
        if has_occasion and not (color or size or budgets) and tokens <= OCCASION_PRODUCT_TERMS:
            if not tokens:
                return _reply("Dạ, chị muốn tìm đầm, áo hay quần cho dịp này ạ?",
                              Intent.product_search, status=Status.need_more_info, missing=["query"])
            return _reply("Dạ, chị muốn tìm trong khoảng ngân sách bao nhiêu cho dịp này ạ?",
                          Intent.product_search, status=Status.need_more_info, missing=["budget"])
        if tokens == {"moi"} and not (color or size or budgets):
            newest = list(self.catalog.products.values())[-3:]
            cards = [self._card(p, self._variants(p, None, None), variant_price=True) for p in reversed(newest)]
            return _reply("Dạ, dưới đây là một số mẫu mới trong dữ liệu mẫu:",
                          Intent.product_search, cards=cards, tools=[SOURCE])
        if not tokens and not (color or size or budgets):
            return _reply("Dạ, chị muốn tìm đầm, áo hay quần? Chị có thể cho em biết thêm màu "
                          "hoặc mức giá mong muốn ạ.", Intent.product_search,
                          status=Status.need_more_info, missing=["query"])
        def within_budget(price):
            for match in budgets:
                direction, digits, unit = match.groups()
                amount = _budget_amount(digits, unit)
                if direction in {"tren", "hon"} and price <= amount:
                    return False
                if direction == "tu" and price < amount:
                    return False
                if direction == "duoi" and price >= amount:
                    return False
                if direction in {"toi da", "khong qua", "den", "ngan sach", "tam"} and price > amount:
                    return False
            return True

        matches = []
        for product in self.catalog.products.values():
            keywords = " ".join((product.name, *product.categories, product.material or ""))
            words = set(re.findall(r"[a-z0-9]+", normalize(keywords)))
            if words & {"dam", "vay"}:
                words.update({"dam", "vay"})
            if not tokens <= words:
                continue
            variants = [v for v in self._variants(product, color, size) if within_budget(v.price)]
            if variants:
                matches.append((product, variants))
        matches.sort(key=lambda item: (_stock(item[1]) is not True, min(v.price for v in item[1]), item[0].code))
        if not matches:
            return _reply("Dạ, em chưa tìm thấy mẫu phù hợp với các tiêu chí này trong dữ liệu mẫu. "
                          "Chị muốn thử màu, size hoặc ngân sách khác không ạ?", Intent.product_search, tools=[SOURCE])
        cards = [self._card(product, variants, variant_price=True) for product, variants in matches[:3]]
        return _reply(search_reply(cards, has_occasion), Intent.product_search, cards=cards, tools=[SOURCE])

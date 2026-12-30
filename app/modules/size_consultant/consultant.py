"""Luồng tư vấn kích cỡ và tư vấn sản phẩm theo số đo – Task 10.

Quy trình (theo tài liệu cấu trúc dữ liệu size v2.10, mục 7):
1. Xác định sản phẩm khách quan tâm.
2. Lấy bảng size gán cho sản phẩm; nếu không có, kế thừa bảng của danh mục.
3. Lấy các dòng SizeChartRow đã xác nhận, chỉ giữ size có biến thể đang bán.
4. Kiểm tra số đo khách gửi: hợp lệ, đủ trường mà bảng yêu cầu.
5. Đề xuất size nhỏ nhất thỏa mọi giới hạn "tối đa" (so sánh nghiêm ngặt "dưới ... cm").
6. Giải thích căn cứ; nếu thiếu dữ liệu hoặc dữ liệu chưa xác nhận thì nói rõ, không suy đoán.

Không bao giờ:
- suy ra size từ chiều cao/cân nặng (bảng size v2.10 không có cột này);
- dùng dòng XL nội suy (ước tính) để đề xuất;
- biến số đo thành phẩm (vd. FREESIZE "vòng 1 96") thành cam kết vừa cơ thể;
- chọn "size gần nhất" khi số đo nằm ngoài bảng.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from app.modules.sales_assistant.catalog import Catalog, Product, Variant, matching_variants
from app.modules.size_consultant.sizing import MEASURE_LABELS, limits_by_size, smallest_match
from app.nlu import LIMITS, normalize
from app.schemas import Intent, OrchestrateResponse, Status, UIComponent

SOURCE = "catalog_fixture"
RULE = "fixture_strict_upper_bounds"
BODY_ONLY = ("height", "weight")
BODY_LABELS = {"height": "chiều cao", "weight": "cân nặng"}
UNITS = {"height": "cm", "weight": "kg", "chest": "cm", "waist": "cm", "hip": "cm"}

# Loại sản phẩm khách có thể nêu khi nhờ tư vấn theo số đo. Thứ tự quan trọng: "áo dài" trước "áo".
PRODUCT_TYPES: tuple[tuple[str, str, str], ...] = (
    ("ao_dai", r"\bao dai\b", "áo dài"),
    ("ao_ba_ba", r"\bao (?:ba ba|yem)\b", "áo bà ba"),
    ("dam", r"\b(?:dam|vay|chan vay)\b", "đầm/váy"),
    ("quan", r"\bquan\b", "quần"),
    ("ao", r"\bao\b", "áo"),
)


def _matches_type(product: Product, key: str) -> bool:
    words = normalize(" ".join((product.name, *product.categories)))
    if key == "ao_dai":
        return "ao dai" in words
    if key == "ao_ba_ba":
        return "ao ba ba" in words or "ao yem" in words
    if key == "dam":
        return bool(re.search(r"\b(?:dam|vay)\b", words))
    if key == "quan":
        return bool(re.search(r"\bquan\b", words))
    # "áo" chung: loại trừ áo dài để không lẫn nhóm có bảng size khác hẳn.
    return bool(re.search(r"\bao\b", words)) and "ao dai" not in words


def detect_product_type(text: str) -> tuple[str, str] | None:
    """text đã normalize. Trả (khóa, nhãn hiển thị) của loại sản phẩm khách nêu."""
    for key, pattern, label in PRODUCT_TYPES:
        if re.search(pattern, text):
            return key, label
    return None


def _fmt(value) -> str:
    return f"{value:g}" if isinstance(value, float) else str(value)


def _reply(text, *, status=Status.success, cards=(), missing=(), handoff=False, entities=None):
    return OrchestrateResponse(reply_text=text, intent=Intent.size_advice, status=status,
                               ui_components=list(cards), missing_fields=list(missing),
                               tools_used=[SOURCE], handoff=handoff, entities=entities or {})


def _stock(variants: list[Variant]) -> bool | None:
    if any(v.stock is True for v in variants):
        return True
    return False if variants and all(v.stock is False for v in variants) else None


@dataclass
class MeasureCheck:
    """Kết quả kiểm tra số đo khách gửi."""
    measures: dict          # số đo cơ thể hợp lệ dùng để đối chiếu (chest/waist/hip)
    invalid: list[str]      # trường có giá trị ngoài miền hợp lý → hỏi lại
    body_only: dict         # chiều cao/cân nặng: chỉ ghi nhận, không dùng để suy size

    @classmethod
    def from_entities(cls, entities: dict, invalid: list[str]) -> "MeasureCheck":
        # Context removes rejected values before dispatch but preserves their field names.
        bad = [k for k in (*MEASURE_LABELS, *BODY_ONLY) if k in invalid
               or (k in entities and not LIMITS[k][0] <= entities[k] <= LIMITS[k][1])]
        measures = {k: entities[k] for k in MEASURE_LABELS if k in entities and k not in bad}
        body = {k: entities[k] for k in BODY_ONLY if k in entities and k not in bad}
        return cls(measures, bad, body)

    def provided(self) -> dict:
        return {**self.body_only, **self.measures}


def _short(name: str, code: str) -> str:
    """Bỏ mã lặp lại ở cuối tên sản phẩm ("Quần baggy QUA0115" → "Quần baggy")."""
    return re.sub(rf"\s*{re.escape(code)}\b.*$", "", name).strip() or name


def _codes(codes) -> str:
    return ("Các mẫu " if len(codes) > 1 else "Mẫu ") + ", ".join(codes)


def _labels(keys) -> str:
    return ", ".join(MEASURE_LABELS.get(k) or BODY_LABELS[k] for k in keys)


def _invalid_text(keys) -> str:
    parts = [f"{MEASURE_LABELS.get(k) or BODY_LABELS[k]} (khoảng hợp lệ {LIMITS[k][0]}–{LIMITS[k][1]} {UNITS[k]})"
             for k in keys]
    return "số đo " + ", ".join(parts) + " chưa hợp lệ, chị kiểm tra lại giúp em ạ."


class SizeConsultant:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog

    # ------------------------------------------------------------ 1 sản phẩm ---
    def advise(self, product: Product, variants: list[Variant], size: str | None,
               entities: dict, invalid: list[str]) -> OrchestrateResponse:
        """Tư vấn size cho một sản phẩm đã xác định."""
        check = MeasureCheck.from_entities(entities, invalid)
        available = {v.size for v in variants}
        rows = {label: values for label, values in product.chart.items()
                if label in available and (size is None or size == label)}
        limits = limits_by_size(rows) if product.strict_size_limits else {}
        required = sorted(set().union(*(row.keys() for row in limits.values())),
                          key=list(MEASURE_LABELS).index)
        base = {"product_code": product.code, "chart_id": product.chart_id,
                "chart_name": product.chart_name, "chart_source": product.chart_source,
                "measurements_used": check.provided(), "stock_is_sample": True}

        # (a) Không có bảng size nào cho sản phẩm (kể cả bảng danh mục).
        if not product.chart:
            return _reply(f"Dạ, {product.code} hiện chưa có bảng size đã xác minh trong dữ liệu mẫu, "
                          "nên em chưa đủ căn cứ để đề xuất kích cỡ. Chị có thể nhờ nhân viên đo đối chiếu "
                          "trực tiếp ạ.", handoff=True, entities=entities, cards=[
                              UIComponent(type="size_result", data={**base, "recommended_size": None,
                                                                    "reason": "no_size_chart"}),
                              UIComponent(type="handoff_button", data={"label": "Liên hệ nhân viên"})])

        # (b) Bảng tham khảo không có quy tắc để đề xuất độ vừa.
        if not required:
            if (product.chart_source == "product" and rows
                    and not check.measures and not check.invalid):
                form = UIComponent(type="measurement_form", data={
                    "missing_fields": ["body_measurement"], "invalid_fields": [],
                    "prefill": {"product_code": product.code}})
                note = (f" Bảng size của {product.code} không dùng {_labels(check.body_only)} để chọn size."
                        if check.body_only else "")
                return _reply(f"Dạ, chị cho em số đo vòng ngực, eo hoặc mông để đối chiếu bảng của {product.code} ạ."
                              + note, status=Status.need_more_info, cards=[form],
                              missing=["body_measurement"], entities=entities)
            return self._reference_only(product, rows, base, check, entities)

        # (c) Có quy tắc giới hạn số đo cơ thể: kiểm tra hợp lệ và đủ thông tin.
        missing = [k for k in required if k not in check.measures]
        if check.invalid or missing:
            fields = list(dict.fromkeys([*missing, *check.invalid]))
            notes = []
            if check.invalid:
                notes.append(_invalid_text(check.invalid))
            if check.body_only and missing:
                notes.append(f"Bảng size của {product.code} không dùng {_labels(check.body_only)} "
                             "để chọn size nên em cần số đo cơ thể.")
            if check.measures and missing:
                notes.append(f"Em đã ghi nhận {_labels(check.measures)}.")
            verb = "gửi lại" if set(missing) <= set(check.invalid) else "cho em thêm"
            ask = (f"Chị {verb} {_labels(missing)} (cm) để em đối chiếu bảng size của {product.code} ạ."
                   if missing else "")
            form = UIComponent(type="measurement_form", data={
                "missing_fields": fields, "invalid_fields": check.invalid,
                "required_fields": required,
                "prefill": {"product_code": product.code, **check.measures}})
            body = " ".join([*notes, ask]).strip()
            return _reply("Dạ, " + body[:1].lower() + body[1:],
                          status=Status.need_more_info, cards=[form], missing=fields, entities=entities)

        recommended = smallest_match(limits, check.measures)
        explanation = self._explain(product, limits, recommended, check.measures)
        result = UIComponent(type="size_result", data={
            **base, "recommended_size": recommended, "rule_applied": RULE,
            "required_fields": required,
            "in_stock": _stock([v for v in variants if v.size == recommended]) if recommended else None,
            "show_size_chart": True, "explanation": explanation,
            "size_chart": {k: rows[k] for k in limits},
        })
        if recommended is None:
            estimated = self._estimated_note(product, available)
            if estimated:
                result.data["estimated_rows"] = estimated
            text = (f"Dạ, số đo của chị ({self._measure_text(check.measures)}) vượt giới hạn size lớn nhất "
                    f"đã xác nhận trong bảng của {product.code}, nên em không tự chọn size gần nhất.")
            if estimated:
                text += (" Dòng XL trong dữ liệu chỉ là số liệu ước tính, chưa được xác nhận nên em không "
                         "dùng để tư vấn.")
            text += " Chị có thể nhờ nhân viên tư vấn thêm ạ."
            return _reply(text, cards=[result, UIComponent(type="handoff_button",
                                                            data={"label": "Liên hệ nhân viên"})],
                          handoff=True, entities=entities)
        source = "bảng size dùng chung của danh mục" if product.chart_source == "category" else "bảng size của sản phẩm"
        text = (f"Dạ, size {recommended} của {product.code} là gợi ý tham khảo theo {source} ({explanation}). "
                "Độ vừa thực tế còn tùy form và sở thích của chị ạ.")
        if result.data["in_stock"] is False:
            text += f" Lưu ý: size {recommended} đang hết hàng trong dữ liệu mẫu."
        return _reply(text, cards=[result], entities=entities)

    def _reference_only(self, product, rows, base, check, entities):
        summary = "; ".join(f"{label}: " + ", ".join(f"{key} {_fmt(value)} cm" for key, value in row.items())
                            for label, row in rows.items())
        if not summary:
            return _reply(f"Dạ, em chưa có dòng bảng size đã xác minh cho lựa chọn này của {product.code}. "
                          "Chị có thể nhờ nhân viên đối chiếu ạ.", entities=entities, cards=[
                              UIComponent(type="size_result", data={**base, "recommended_size": None,
                                                                    "reason": "no_matching_row"})])
         # Ước lượng riêng từ bảng tham khảo.
        limits = limits_by_size(rows)
        required = set().union(*(values.keys() for values in limits.values()))
        estimated_size = None
        alternative_sizes = []

        # Chỉ ước lượng khi có đủ số đo cần thiết và không có số đo lỗi.
        if required and not check.invalid and required.issubset(check.measures):
            candidates = [
                size for size, size_limits in limits.items()
                if size_limits
                and all(
                    check.measures[key] <= maximum
                    for key, maximum in size_limits.items()
                )
            ]

            if candidates:
                estimated_size = candidates[0]
                alternative_sizes = candidates[1:]

        source = (
            " (bảng dùng chung của danh mục)"
            if product.chart_source == "category" else ""
        )

        text = (
            f"Dạ, bảng số đo tham khảo của {product.code}{source}: {summary}. "
        )

        if check.invalid:
            text += _invalid_text(check.invalid).capitalize() + " "

        if estimated_size:
            text += (
                f"Dựa trên số đo chị cung cấp, em ước lượng chị có thể tham khảo "
                f"size {estimated_size}"
            )
            if alternative_sizes:
                text += f", hoặc size {', '.join(alternative_sizes)} nếu muốn rộng hơn"
            text += ". "
        else:
            text += "Hiện bảng size này chưa có quy tắc xác nhận size phù hợp, "
            "nên em chưa thể đề xuất size chính xác cho chị. "

        text += (
            "Đây chỉ là ước lượng theo bảng tham khảo, chưa phải size được xác nhận "
            "vừa cơ thể. Chị có thể nhờ nhân viên đối chiếu độ vừa thực tế ạ."
        )

        return _reply(text, entities=entities, cards=[
            UIComponent(type="size_result", data={
                **base,
                "recommended_size": None,
                "estimated_size": estimated_size,
                "alternative_sizes": alternative_sizes,
                "estimation_status": "unconfirmed" if estimated_size else None,
                "reason": "reference_only",
                "show_size_chart": True,
                "size_chart": rows
            })
        ])

    @staticmethod
    def _measure_text(measures: dict) -> str:
        return ", ".join(f"{MEASURE_LABELS[k]} {v} cm" for k, v in measures.items())

    @staticmethod
    def _explain(product, limits, recommended, measures) -> str:
        if recommended is None:
            return "số đo vượt giới hạn size lớn nhất đã xác nhận"
        rule = ", ".join(f"{MEASURE_LABELS[k]} dưới {_fmt(v)} cm" for k, v in limits[recommended].items())
        given = ", ".join(f"{MEASURE_LABELS[k]} của chị {measures[k]} cm" for k in limits[recommended])
        return f"size {recommended}: {rule}; {given}"

    @staticmethod
    def _estimated_note(product, available) -> dict:
        return {k: v for k, v in (product.estimated_chart or {}).items() if k in available}

    # ---------------------------------------------- nhiều sản phẩm theo số đo ---
    def recommend_products(self, type_key: str, type_label: str, entities: dict, invalid: list[str],
                           *, color: str | None = None, max_price: int | None = None,
                           requested_size: str | None = None) -> OrchestrateResponse:
        """Khách nêu loại sản phẩm + số đo → mẫu có size phù hợp trong dữ liệu mẫu."""
        check = MeasureCheck.from_entities(entities, invalid)
        candidates = [
            (p, matching_variants(p.variants, color, requested_size))
            for p in self.catalog.products.values()
            if _matches_type(p, type_key) and (max_price is None or p.price <= max_price)
        ]
        candidates = [(p, variants) for p, variants in candidates if variants]
        if not candidates:
            return _reply(f"Dạ, em chưa tìm thấy mẫu {type_label} phù hợp các tiêu chí này trong dữ liệu mẫu. "
                          "Chị muốn đổi màu, size, ngân sách hoặc loại sản phẩm khác không ạ?", entities=entities)
        if check.invalid:
            return _reply("Dạ, " + _invalid_text(check.invalid), status=Status.need_more_info,
                          missing=check.invalid, entities=entities,
                          cards=[UIComponent(type="measurement_form", data={
                              "missing_fields": check.invalid, "invalid_fields": check.invalid,
                              "prefill": check.measures})])

        rated = []
        for product, variants in candidates:
            sizes = {v.size for v in variants}
            limits = limits_by_size({s: r for s, r in product.chart.items() if s in sizes}) \
                if product.strict_size_limits else {}
            if limits:
                rated.append((product, variants, limits))
        needed = sorted(set().union(*(set().union(*(r.keys() for r in lim.values())) for _, _, lim in rated)),
                        key=list(MEASURE_LABELS).index) if rated else []
        missing = [k for k in needed if k not in check.measures]
        if rated and (missing and not any(set().union(*(r.keys() for r in lim.values())) <= check.measures.keys()
                                          for _, _, lim in rated)):
            note = (f" Bảng size không dùng {_labels(check.body_only)} để chọn size." if check.body_only else "")
            return _reply(f"Dạ, để tư vấn {type_label} theo bảng size, chị cho em thêm {_labels(missing)} (cm) ạ."
                          + note, status=Status.need_more_info, missing=missing, entities=entities,
                          cards=[UIComponent(type="measurement_form", data={
                              "missing_fields": missing, "invalid_fields": [], "required_fields": needed,
                              "prefill": check.measures})])

        fits, outside = [], []
        for product, variants, limits in rated:
            keys = set().union(*(r.keys() for r in limits.values()))
            if not keys <= check.measures.keys():
                continue
            size = smallest_match(limits, check.measures)
            if size is None:
                outside.append(product.code)
                continue
            stock = _stock([v for v in variants if v.size == size])
            fits.append((product, size, limits[size], stock, variants))
        unrated = [p.code for p, _ in candidates if p.code not in {f[0].code for f in fits} and p.code not in outside]
        fits.sort(key=lambda f: (f[3] is not True, f[0].price, f[0].code))

        cards = []
        for product, size, limit, stock, variants in fits[:3]:
            cards.append(UIComponent(type="product_card", data={
                "code": product.code, "name": product.name, "price": product.price, "currency": "VND",
                "colors": list(dict.fromkeys(v.color for v in variants if v.color)),
                "sizes": list(dict.fromkeys(v.size for v in variants)),
                "in_stock": stock, "suggested_size": size,
                "size_rule": ", ".join(f"{MEASURE_LABELS[k]} dưới {_fmt(v)} cm" for k, v in limit.items()),
                "chart_source": product.chart_source, "data_source": "sample_catalog", "stock_is_sample": True,
            }))
        measured = self._measure_text(check.measures)
        if not cards:
            text = f"Dạ, với số đo {measured}, em chưa tìm được mẫu {type_label} có size phù hợp đã xác nhận trong dữ liệu mẫu."
            if outside:
                text += f" Số đo của chị không thỏa giới hạn bảng size cho lựa chọn ở {', '.join(outside)}."
            if unrated:
                text += f" {_codes(unrated)} chưa có quy tắc size đủ để đối chiếu."
            components = []
            for product, _ in candidates[:2]:
                if product.size_chart:
                    components.append(UIComponent(type="size_result", data={
                        "product_code": product.code,
                        "chart_id": product.chart_id,
                        "chart_name": product.chart_name or f"Bảng size {product.code}",
                        "chart_source": product.chart_source,
                        "recommended_size": None,
                        "show_size_chart": True,
                        "size_chart": product.size_chart,
                    }))
            components.append(UIComponent(type="handoff_button", data={"label": "Liên hệ nhân viên"}))
            return _reply(text + " Chị có thể nhờ nhân viên tư vấn thêm ạ.", handoff=True,
                          cards=components, entities=entities)
        listed = "; ".join(f"{_short(c.data['name'], c.data['code'])} ({c.data['code']}) – gợi ý size {c.data['suggested_size']} "
                           f"({c.data['size_rule']})" for c in cards)
        text = f"Dạ, với số đo {measured}, em gợi ý các mẫu {type_label} sau theo bảng size mẫu: {listed}."
        if unrated:
            text += f" {_codes(unrated[:3])} chưa có quy tắc size xác nhận nên em chưa đưa vào gợi ý."
        text += " Size là gợi ý tham khảo, độ vừa thực tế còn tùy form ạ."
        return _reply(text, cards=cards, entities=entities)

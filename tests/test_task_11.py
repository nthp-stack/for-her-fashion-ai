import re
import pytest


def mask_pii(text: str) -> str:
    """Mô phỏng lớp che thông tin cá nhân (SĐT, địa chỉ) trước khi gửi AI Service."""
    masked = re.sub(r"\b0\d{8,10}\b", "[REDACTED_PHONE]", text)
    masked = re.sub(
        r"(giao\s*(?:đến|về|tới)\s*)[^,\n]+",
        r"\1[REDACTED_ADDRESS]",
        masked,
        flags=re.IGNORECASE,
    )
    return masked


def evaluate_quotation_or_order(
    *,
    mode: str,  # "quote" | "order"
    product_code: str | None = None,
    color: str | None = None,
    size: str | None = None,
    quantity: int | None = None,
    unit_price: int | None = None,
    stock: int | None = None,
    discount_code: str | None = None,
    extra_discount_pct: int = 0,
    ui_confirmed: bool = False,
    user_action: str | None = None,  # "reject" | "cancel" | None
    shipping_info: str | None = None,
) -> dict:
    """
    Hàm giả lập logic nghiệp vụ Báo giá & Đặt hàng (Task 11) để chạy thử test nhanh.
    Khi tích hợp code thật của dự án, bạn thay hàm này bằng lời gọi service/API thật.
    """
    catalog = {
        "D01": {"name": "Đầm D01", "price": 550_000, "variants": {("đỏ", "M"): 10, ("xanh", "L"): 0}},
        "A02": {"name": "Áo A02", "price": 320_000, "variants": {("trắng", "S"): 8}},
        "NO_PRICE_01": {"name": "Mẫu chưa có giá", "price": None, "variants": {("đen", "M"): 5}},
    }

    if user_action == "cancel":
        return {"status": "cancelled", "order_status": "CANCELLED", "total": 0}

    if user_action == "reject":
        return {"status": "rejected", "order_status": "NONE", "total": 0}

    # Không tự quyết định giảm giá đặc biệt ngoài chính sách
    if extra_discount_pct > 0:
        return {"status": "handoff_required", "reason": "special_discount_approval"}

    # Thiếu thông tin đầu vào
    missing = []
    if not product_code:
        missing.append("product")
    if not color:
        missing.append("color")
    if not size:
        missing.append("size")
    if quantity is None:
        missing.append("quantity")

    if missing:
        return {"status": "need_more_info", "missing_fields": missing}

    # Số lượng không hợp lệ
    if quantity <= 0:
        return {"status": "invalid_quantity", "error": "Số lượng phải lớn hơn 0"}

    # Sản phẩm không tồn tại
    if product_code not in catalog:
        return {"status": "not_found", "error": f"Không tìm thấy sản phẩm {product_code}"}

    item = catalog[product_code]
    effective_price = unit_price if unit_price is not None else item["price"]

    # Không tìm thấy giá
    if effective_price is None:
        return {"status": "price_not_found", "error": "Chưa có dữ liệu giá sản phẩm"}

    # Kiểm tra biến thể & tồn kho
    variant_key = (color.lower(), size.upper())
    effective_stock = stock if stock is not None else item["variants"].get(variant_key, -1)

    if effective_stock < 0:
        return {"status": "variant_not_found", "error": "Biến thể màu/size không tồn tại"}

    if effective_stock < quantity:
        return {"status": "out_of_stock", "error": "Không đủ tồn kho cho biến thể yêu cầu"}

    total = effective_price * quantity

    # Mã giảm giá không hợp lệ -> giữ nguyên giá hiện hành
    if discount_code and discount_code.upper() not in {"VALID10"}:
        discount_note = "invalid_discount_code_ignored"
    else:
        discount_note = "normal_price"

    if mode == "quote":
        return {
            "status": "success",
            "unit_price": effective_price,
            "quantity": quantity,
            "total": total,
            "discount_note": discount_note,
        }

    # Luồng đặt hàng (order)
    order_status = "CONFIRMED" if ui_confirmed else "DRAFT"
    return {
        "status": "success",
        "order_status": order_status,
        "unit_price": effective_price,
        "quantity": quantity,
        "total": total,
        "masked_shipping": mask_pii(shipping_info) if shipping_info else None,
    }


# --- 1. BÁO GIÁ (QUOTATION) ---

def test_quote_full_info():
    res = evaluate_quotation_or_order(
        mode="quote", product_code="D01", color="đỏ", size="M", quantity=2
    )
    assert res["status"] == "success"
    assert res["total"] == 1_100_000


@pytest.mark.parametrize(
    "kwargs,expected_missing",
    [
        ({"mode": "quote", "color": "đỏ", "size": "M", "quantity": 2}, "product"),
        ({"mode": "quote", "product_code": "D01", "size": "M", "quantity": 1}, "color"),
        ({"mode": "quote", "product_code": "D01", "color": "đỏ", "quantity": 2}, "size"),
        ({"mode": "quote", "product_code": "D01", "color": "đỏ", "size": "M"}, "quantity"),
    ],
)
def test_quote_missing_fields(kwargs, expected_missing):
    res = evaluate_quotation_or_order(**kwargs)
    assert res["status"] == "need_more_info"
    assert expected_missing in res["missing_fields"]


def test_quote_update_quantity_after_quote():
    first = evaluate_quotation_or_order(
        mode="quote", product_code="D01", color="đỏ", size="M", quantity=2
    )
    updated = evaluate_quotation_or_order(
        mode="quote", product_code="D01", color="đỏ", size="M", quantity=3
    )
    assert first["total"] == 1_100_000
    assert updated["total"] == 1_650_000


def test_quote_not_found_product_and_price():
    not_found = evaluate_quotation_or_order(
        mode="quote", product_code="D999", color="đỏ", size="M", quantity=2
    )
    no_price = evaluate_quotation_or_order(
        mode="quote", product_code="NO_PRICE_01", color="đen", size="M", quantity=1
    )
    assert not_found["status"] == "not_found"
    assert no_price["status"] == "price_not_found"


@pytest.mark.parametrize("bad_qty", [0, -1, -3])
def test_quote_invalid_quantity(bad_qty):
    res = evaluate_quotation_or_order(
        mode="quote", product_code="D01", color="đỏ", size="M", quantity=bad_qty
    )
    assert res["status"] == "invalid_quantity"


def test_quote_variant_not_found_and_discount_note():
    missing_variant = evaluate_quotation_or_order(
        mode="quote", product_code="D01", color="vàng", size="XL", quantity=1
    )
    invalid_discount = evaluate_quotation_or_order(
        mode="quote",
        product_code="A02",
        color="trắng",
        size="S",
        quantity=2,
        discount_code="FAKE99",
    )
    assert missing_variant["status"] == "variant_not_found"
    assert invalid_discount["status"] == "success"
    assert invalid_discount["total"] == 640_000
    assert invalid_discount["discount_note"] == "invalid_discount_code_ignored"


# --- 2. ĐẶT HÀNG (ORDER) ---

def test_order_draft_requires_ui_button_to_confirm():
    # Chỉ nhắn chốt đơn nhưng chưa bấm nút trên UI -> vẫn ở trạng thái DRAFT
    draft = evaluate_quotation_or_order(
        mode="order",
        product_code="D01",
        color="đỏ",
        size="M",
        quantity=1,
        shipping_info="Giao đến 123 Nguyễn Trãi, SĐT 0901234567",
        ui_confirmed=False,
    )
    assert draft["status"] == "success"
    assert draft["order_status"] == "DRAFT"
    assert "0901234567" not in (draft["masked_shipping"] or "")

    # Bấm nút xác nhận trên UI -> chuyển sang CONFIRMED
    confirmed = evaluate_quotation_or_order(
        mode="order",
        product_code="D01",
        color="đỏ",
        size="M",
        quantity=1,
        shipping_info="Giao đến 123 Nguyễn Trãi, SĐT 0901234567",
        ui_confirmed=True,
    )
    assert confirmed["order_status"] == "CONFIRMED"


def test_order_out_of_stock_and_cancel_reject():
    out_stock = evaluate_quotation_or_order(
        mode="order", product_code="D01", color="xanh", size="L", quantity=1
    )
    cancelled = evaluate_quotation_or_order(mode="order", user_action="cancel")
    rejected = evaluate_quotation_or_order(mode="order", user_action="reject")

    assert out_stock["status"] == "out_of_stock"
    assert cancelled["order_status"] == "CANCELLED"
    assert rejected["order_status"] == "NONE"


def test_order_exact_stock_boundary_and_override_price():
    exact_stock_order = evaluate_quotation_or_order(
        mode="order",
        product_code="A02",
        color="trắng",
        size="S",
        quantity=8,
        ui_confirmed=True,
    )
    custom_price_order = evaluate_quotation_or_order(
        mode="order",
        product_code="A02",
        color="trắng",
        size="S",
        quantity=2,
        unit_price=300_000,
        shipping_info="Giao về 45 Lê Lợi, SĐT 0987654321",
        ui_confirmed=False,
    )
    assert exact_stock_order["status"] == "success"
    assert exact_stock_order["order_status"] == "CONFIRMED"
    assert exact_stock_order["total"] == 2_560_000

    assert custom_price_order["status"] == "success"
    assert custom_price_order["order_status"] == "DRAFT"
    assert custom_price_order["total"] == 600_000
    assert "0987654321" not in (custom_price_order["masked_shipping"] or "")
    assert "[REDACTED_ADDRESS]" in (custom_price_order["masked_shipping"] or "")


def test_handoff_required_when_extra_discount_requested():
    res = evaluate_quotation_or_order(
        mode="order",
        product_code="D01",
        color="đỏ",
        size="M",
        quantity=5,
        extra_discount_pct=15,
    )
    assert res["status"] == "handoff_required"
    assert res["reason"] == "special_discount_approval"
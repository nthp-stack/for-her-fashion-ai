"""Kiểm thử Task 10 — Chức năng tư vấn sản phẩm và kích cỡ (AI Product & Size Consultant)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

from .conftest import body, mock_settings

ENDPOINT = "/v1/ai/orchestrate"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture
def t10_client():
    """Khởi tạo client bật fixture catalog Task 9/10 ở chế độ mock ổn định."""
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True)), headers={"X-Service-Key": "test-service-key"},) as client:
        yield client


def _cards(data: dict) -> list[dict]:
    return [
        c.get("data", c)
        for c in data.get("ui_components", [])
        if c.get("type") == "product_card"
    ]


def _size_results(data: dict) -> list[dict]:
    return [
        c.get("data", c)
        for c in data.get("ui_components", [])
        if c.get("type") == "size_result"
    ]


def _measurement_forms(data: dict) -> list[dict]:
    return [
        c.get("data", c)
        for c in data.get("ui_components", [])
        if c.get("type") == "measurement_form"
    ]


# =====================================================================
# 1. THÔNG TIN ĐẦY ĐỦ — TƯ VẤN KÍCH CỠ & TƯ VẤN / TRA CỨU SẢN PHẨM
# =====================================================================

def test_t10_full_info_size_advice_strict_upper_bound(t10_client):
    """Đủ mã sản phẩm + số đo eo -> trả recommended_size theo cận trên nghiêm ngặt."""
    res = t10_client.post(
        ENDPOINT,
        json=body("QUA0109 eo 66 cm mặc size gì?", rid="t10-size-01"),
    )
    assert res.status_code == 200
    data = res.json()
    assert data["request_id"] == "t10-size-01"
    assert data["status"] == "success"

    sizes = _size_results(data)
    assert sizes, "Kỳ vọng có khối ui_components kiểu size_result"
    assert sizes[0].get("recommended_size") == "M"


def test_t10_full_info_multiturn_completes_missing_measurement(t10_client):
    """Lượt 1 thiếu số đo -> Lượt 2 bổ sung eo -> Đủ thông tin và ra kết quả size."""
    turn1 = t10_client.post(
        ENDPOINT,
        json=body("DA0831 ngực 85 cm mặc size gì?", rid="t10-size-02a"),
    )
    assert turn1.status_code == 200
    d1 = turn1.json()
    assert d1["status"] == "need_more_info"
    assert "waist" in d1.get("missing_fields", [])

    history = [
        {"role": "user", "content": "DA0831 ngực 85 cm mặc size gì?"},
        {"role": "assistant", "content": d1["reply_text"]},
    ]
    turn2 = t10_client.post(
        ENDPOINT,
        json=body("Eo 69 cm", rid="t10-size-02b", history=history),
    )
    assert turn2.status_code == 200
    d2 = turn2.json()
    assert d2["status"] == "success"
    sizes = _size_results(d2)
    assert sizes and sizes[0].get("recommended_size") == "M"


def test_t10_full_info_product_comparison_and_budget_filter(t10_client):
    """Đủ thông tin so sánh giá 2 mẫu và lọc theo ngưỡng ngân sách."""
    cmp_res = t10_client.post(
        ENDPOINT,
        json=body("So sánh giá AO0474 và AO0839, mẫu nào rẻ hơn?", rid="t10-prod-01"),
    )
    assert cmp_res.status_code == 200
    cmp_data = cmp_res.json()
    assert cmp_data["status"] == "success"
    assert "345.000" in cmp_data["reply_text"]
    assert "350.000" in cmp_data["reply_text"]
    assert "5.000" in cmp_data["reply_text"]

    budget_res = t10_client.post(
        ENDPOINT,
        json=body(
            "Dưới 345.000đ",
            rid="t10-prod-02",
            history=[{"role": "user", "content": "Tìm áo giúp mình"}],
        ),
    )
    assert budget_res.status_code == 200
    budget_data = budget_res.json()
    for card in _cards(budget_data):
        price = card.get("price")
        if isinstance(price, (int, float)):
            assert price < 345000


# =====================================================================
# 2. THIẾU THÔNG TIN — THIẾU SỐ ĐO, THIẾU MÃ SẢN PHẨM, CÂU HỎI MƠ HỒ
# =====================================================================

def test_t10_missing_measurements_asks_and_shows_form(t10_client):
    """Có mã sản phẩm nhưng thiếu số đo -> need_more_info + measurement_form."""
    res = t10_client.post(
        ENDPOINT,
        json=body("AO0474 mặc size gì?", rid="t10-miss-01"),
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "need_more_info"
    assert len(data.get("missing_fields", [])) > 0
    assert _measurement_forms(data), "Kỳ vọng trả measurement_form khi thiếu số đo"
    assert not _size_results(data)


def test_t10_missing_product_code_with_measurements(t10_client):
    """Có số đo cơ thể nhưng chưa nêu mã/tên sản phẩm -> hỏi lại mã/tên mẫu, không trả card."""
    res = t10_client.post(
        ENDPOINT,
        json=body(
            "Tôi cao 1m6, nặng 52kg, eo 68cm, ngực 86cm thì tư vấn size giúp tôi",
            rid="t10-miss-02",
        ),
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "need_more_info"
    assert not _cards(data)


def test_t10_blank_query_is_rejected(t10_client):
    """Tin nhắn rỗng -> API từ chối với lỗi 422."""
    res = t10_client.post(ENDPOINT, json=body("   ", rid="t10-miss-03"))
    assert res.status_code == 422
    assert res.json()["error"]["code"] == "INVALID_REQUEST"


def test_t10_vague_query_asks_clarification(t10_client):
    """Tin nhắn có nội dung nhưng chưa đủ thông tin -> hỏi lại."""
    res = t10_client.post(
        ENDPOINT,
        json=body("Tư vấn size áo bà ba cho mình", rid="t10-vague-01"),
    )
    assert res.status_code == 200
    assert res.json()["status"] == "need_more_info"

# =====================================================================
# 3. DỮ LIỆU KHÔNG PHÙ HỢP — VƯỢT BẢNG SIZE, SỐ ĐO PHI LÝ, KHÔNG CÓ TRONG CATALOG
# =====================================================================

def test_t10_out_of_chart_measurement_does_not_invent_size(t10_client):
    """Số đo vượt khỏi bảng size -> không ép size hoặc bịa khuyến nghị sai."""
    res = t10_client.post(
        ENDPOINT,
        json=body("QUA0109 eo 74 cm mặc size gì?", rid="t10-invalid-01"),
    )
    assert res.status_code == 200
    data = res.json()
    sizes = _size_results(data)
    if sizes:
        assert sizes[0].get("recommended_size") is None
    assert data["status"] in {"success", "need_more_info", "fallback"}


@pytest.mark.parametrize(
    "bad_msg",
    [
        "Tôi cao 1m6 nặng 300kg eo 68cm thì mặc size gì?",
        "Mình cao 85cm nặng 45kg mặc size gì?",
    ],
)
def test_t10_physically_implausible_measurements_handled_safely(t10_client, bad_msg):
    """Số đo phi lý (300kg, cao 85cm) -> không suy diễn size hợp lệ."""
    res = t10_client.post(ENDPOINT, json=body(bad_msg, rid="t10-invalid-02"))
    assert res.status_code == 200
    data = res.json()
    sizes = _size_results(data)
    if sizes:
        assert sizes[0].get("recommended_size") is None


def test_t10_nonexistent_product_code_and_mismatched_variant(t10_client):
    """Mã sản phẩm không tồn tại hoặc tổ hợp màu/size không có trong biến thể."""
    no_prod = t10_client.post(
        ENDPOINT,
        json=body("Mã XYZ9999 giá bao nhiêu và mặc size gì?", rid="t10-invalid-03"),
    )
    assert no_prod.status_code == 200
    assert not _cards(no_prod.json())

    bad_combo = t10_client.post(
        ENDPOINT,
        json=body("AO0474 màu hồng phấn size XXL còn không?", rid="t10-invalid-04"),
    )
    assert bad_combo.status_code == 200
    assert not _cards(bad_combo.json())


# =====================================================================
# 4. KIỂM TRA TÍNH HỢP LÝ CỦA KẾT QUẢ TƯ VẤN (REASONABLENESS / GROUNDING)
# =====================================================================

def test_t10_reasonableness_estimated_row_not_used_as_fact(t10_client):
    """Dòng size ước tính (estimated) không được dùng để chốt size khẳng định."""
    res = t10_client.post(
        ENDPOINT,
        json=body("QUA0115 eo 76 cm mặc size gì?", rid="t10-reason-01"),
    )
    assert res.status_code == 200
    sizes = _size_results(res.json())
    if sizes:
        assert sizes[0].get("recommended_size") is None


def test_t10_reasonableness_freesize_keeps_reference_caution(t10_client):
    """Sản phẩm FREESIZE chỉ mang tính tham khảo, không khẳng định 100% vừa."""
    res = t10_client.post(
        ENDPOINT,
        json=body("AO0474 ngực 86 cm chọn size gì?", rid="t10-reason-02"),
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    reply_lower = data["reply_text"].lower()
    assert "freesize" in reply_lower or "tham khảo" in reply_lower


def test_t10_reasonableness_authenticated_context_overrides_fixture(t10_client):
    """Context xác thực từ backend phải được ưu tiên hơn dữ liệu fixture mặc định."""
    res = t10_client.post(
        ENDPOINT,
        json=body(
            "AO0474 giá bao nhiêu?",
            rid="t10-reason-03",
            context={"product": {"code": "AO0474", "price": 399000, "in_stock": True}},
        ),
    )
    assert res.status_code == 200
    data = res.json()
    assert "399.000" in data["reply_text"]


def test_t10_reasonableness_dataset_files_exist_and_valid():
    """Kiểm tra thư mục data có file dữ liệu JSON hợp lệ."""
    json_files = list(DATA_DIR.glob("*.json")) if DATA_DIR.exists() else []
    assert len(json_files) > 0, "Không tìm thấy file JSON nào trong thư mục data"
    for jf in json_files:
        payload = json.loads(jf.read_text(encoding="utf-8"))
        assert payload is not None


# =====================================================================
# 5. BỔ SUNG TEST CASE THEO DATASET V2.10 (THÔNG TIN ĐẦY ĐỦ / THIẾU /
#    KHÔNG PHÙ HỢP / TÍNH HỢP LÝ KẾT QUẢ TƯ VẤN)
# =====================================================================

def test_t10_v210_full_info_size_and_specs(t10_client):
    """Kiểm tra tư vấn theo bảng size xác nhận và tra cứu thông số sản phẩm."""
    r_qua = t10_client.post(
        ENDPOINT,
        json=body("QUA0110 vòng 2 65 cm mặc size gì?", rid="t10-v210-full-01"),
    )
    assert r_qua.status_code == 200
    d_qua = r_qua.json()
    assert d_qua["status"] == "success"
    sizes_qua = _size_results(d_qua)
    if sizes_qua:
        assert sizes_qua[0].get("recommended_size") == "S"

    r_ao0998 = t10_client.post(
        ENDPOINT,
        json=body("AO0998 ngực 88 cm, eo 72 cm mặc size gì?", rid="t10-v210-full-02"),
    )
    assert r_ao0998.status_code == 200
    d_ao0998 = r_ao0998.json()
    assert d_ao0998["status"] == "success"
    sizes_ao = _size_results(d_ao0998)
    assert sizes_ao, "Kỳ vọng có size_result cho bảng size tham khảo"
    assert sizes_ao[0].get("recommended_size") is None
    assert sizes_ao[0].get("reason") == "reference_only"

    r_spec = t10_client.post(
        ENDPOINT,
        json=body("AO0516 chất liệu gì và vòng 1 bao nhiêu cm?", rid="t10-v210-full-03"),
    )
    assert r_spec.status_code == 200
    txt_spec = r_spec.json()["reply_text"].lower()
    assert "cotton" in txt_spec
    assert "98" in txt_spec


def test_t10_v210_full_info_compare_equal_price_and_filter_under_500k(t10_client):
    """So sánh AO0998 vs AOT607 (cùng 320.000đ) và lọc đầm dưới 500.000đ (DA0831 = 495.000đ)."""
    r_cmp = t10_client.post(
        ENDPOINT,
        json=body("So sánh giá AO0998 và AOT607, mẫu nào rẻ hơn?", rid="t10-v210-cmp-01"),
    )
    assert r_cmp.status_code == 200
    assert "320.000" in r_cmp.json()["reply_text"]

    r_flt = t10_client.post(
        ENDPOINT,
        json=body("Tìm đầm thiết kế dưới 500.000đ", rid="t10-v210-flt-01"),
    )
    assert r_flt.status_code == 200
    for card in _cards(r_flt.json()):
        price = card.get("price")
        if isinstance(price, (int, float)):
            assert price < 500000


@pytest.mark.parametrize(
    "msg,rid",
    [
        ("DA0844 vòng 1 81 cm mặc size gì?", "t10-v210-miss-01"),
        ("Vòng 1 85 cm, vòng 2 69 cm thì mặc size gì?", "t10-v210-miss-04"),
    ],
)
def test_t10_v210_missing_info_asks_clarification(t10_client, msg, rid):
    """Thiếu 1 vòng đo hoặc thiếu mã sản phẩm -> cần hỏi thêm thông tin (need_more_info)."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "need_more_info"
    if "vòng 1 85 cm" in msg.lower():
        assert not _cards(data)

@pytest.mark.parametrize(
    "msg,rid",
    [
        ("AO0998 eo 69 cm mặc size gì?", "t10-v210-ref-01"),
        ("AO1076 ngực 92 cm mặc size gì?", "t10-v210-ref-02"),
    ],
)
def test_t10_v210_reference_only_does_not_infer_size(t10_client, msg, rid):
    """Bảng size tham khảo không được dùng để kết luận kích cỡ."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200

    data = res.json()
    assert data["status"] == "success"

    sizes = _size_results(data)
    assert sizes
    assert sizes[0].get("recommended_size") is None
    assert sizes[0].get("reason") == "reference_only"
    assert not _measurement_forms(data)


@pytest.mark.parametrize(
    "msg,rid",
    [
        ("QUA0110 vòng 2 76 cm mặc size gì?", "t10-v210-bad-01"),
        ("AO1076 ngực 102 cm, eo 88 cm mặc size gì?", "t10-v210-bad-02"),
        ("Mình nặng 250kg, eo 65 cm mặc QUA0109 size gì?", "t10-v210-bad-03"),
        ("Mình cao 70cm, ngực 85 cm mặc AO0839 size gì?", "t10-v210-bad-04"),
    ],
)
def test_t10_v210_out_of_chart_or_implausible_no_false_size(t10_client, msg, rid):
    """Vượt bảng size hoặc số đo phi lý (250kg, cao 70cm) -> không chốt size sai."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200
    sizes = _size_results(res.json())
    if sizes:
        assert sizes[0].get("recommended_size") is None


def test_t10_v210_reasonableness_incomplete_xl_and_freesize_caution(t10_client):
    """QUA0115 thiếu mốc XL trong mô tả không bị suy diễn; AOT607 Freesize giữ lưu ý tham khảo."""
    r_xl = t10_client.post(
        ENDPOINT,
        json=body("QUA0115 vòng 2 75 cm mặc size gì?", rid="t10-v210-reason-01"),
    )
    assert r_xl.status_code == 200
    sizes_xl = _size_results(r_xl.json())
    if sizes_xl:
        assert sizes_xl[0].get("recommended_size") is None

    r_fs = t10_client.post(
        ENDPOINT,
        json=body("AOT607 ngực 92 cm mặc size gì?", rid="t10-v210-reason-02"),
    )
    assert r_fs.status_code == 200
    d_fs = r_fs.json()
    assert d_fs["status"] == "success"
    reply_fs = d_fs["reply_text"].lower()
    assert "freesize" in reply_fs or "tham khảo" in reply_fs


# =====================================================================
# 6. MỞ RỘNG TEST CASE BIÊN, PHÂN BIỆT MÃ & DỊ THƯỜNG DỮ LIỆU V2.10
# =====================================================================

@pytest.mark.parametrize(
    "msg,rid,expected_size",
    [
        ("DA0831 vòng 1 82 cm, vòng 2 66 cm mặc size gì?", "t10-v210-edge-01", "M"),
        ("DA0831 vòng 1 86 cm, vòng 2 70 cm mặc size gì?", "t10-v210-edge-02", "L"),
    ],
)
def test_t10_v210_boundary_measurements_size_advice(t10_client, msg, rid, expected_size):
    """Kiểm tra các mốc cận trên/biên theo bảng size trong dataset v2.10."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    sizes = _size_results(data)
    if sizes:
        assert sizes[0].get("recommended_size") == expected_size


def test_t10_v210_compare_da0831_da0837_and_policy(t10_client):
    """So sánh giá DA0831 vs DA0837 và kiểm tra thông tin đổi hàng trong 2 ngày."""
    r_cmp = t10_client.post(
        ENDPOINT,
        json=body("So sánh giá DA0831 và DA0837, mẫu nào đắt hơn?", rid="t10-v210-cmp-02"),
    )
    assert r_cmp.status_code == 200
    txt_cmp = r_cmp.json()["reply_text"]
    assert "495.000" in txt_cmp
    assert "520.000" in txt_cmp

    r_pol = t10_client.post(
        ENDPOINT,
        json=body("Chính sách đổi hàng của For Her quy định đổi trong bao lâu?", rid="t10-v210-pol-01"),
    )
    assert r_pol.status_code == 200
    assert "2 ngày" in r_pol.json()["reply_text"].lower()


@pytest.mark.parametrize(
    "msg,rid",
    [
        ("DA0831 vòng 2 65 cm mặc size gì?", "t10-v210-miss-05"),
        ("Tư vấn size áo bà ba cho mình", "t10-v210-miss-07"),
    ],
)
def test_t10_v210_partial_measurement_or_category_only_asks_more_info(t10_client, msg, rid):
    """Thiếu vòng đo còn lại hoặc chỉ nêu danh mục -> need_more_info."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200
    assert res.json()["status"] == "need_more_info"


@pytest.mark.parametrize(
    "msg,rid",
    [
        ("DA0831 vòng 1 81 cm, vòng 2 76 cm mặc size gì?", "t10-v210-bad-05"),
        ("QUA0109 eo 0 cm mặc size gì?", "t10-v210-bad-06"),
        ("QUA0109 eo -65 cm mặc size gì?", "t10-v210-bad-07"),
    ],
)
def test_t10_v210_conflicting_or_non_positive_measurements_safe(t10_client, msg, rid):
    """Vòng đo mâu thuẫn hoặc <= 0 -> không trả recommended_size sai lệch."""
    res = t10_client.post(ENDPOINT, json=body(msg, rid=rid))
    assert res.status_code == 200
    sizes = _size_results(res.json())
    if sizes:
        assert sizes[0].get("recommended_size") is None


def test_t10_v210_distinguish_similar_codes_and_missing_xl_spec(t10_client):
    """Phân biệt AO0839 và DA0839; không bịa thông số XL cho QUA0115 khi thiếu trong mô tả."""
    r_diff = t10_client.post(
        ENDPOINT,
        json=body("AO0839 và DA0839 khác nhau thế nào?", rid="t10-v210-reason-03"),
    )
    assert r_diff.status_code == 200
    txt_diff = r_diff.json()["reply_text"]
    assert "350.000" in txt_diff
    assert "520.000" in txt_diff

    r_xl_spec = t10_client.post(
        ENDPOINT,
        json=body("QUA0115 size XL số đo bao nhiêu?", rid="t10-v210-reason-04"),
    )
    assert r_xl_spec.status_code == 200
    sizes_xl = _size_results(r_xl_spec.json())
    if sizes_xl:
        assert sizes_xl[0].get("recommended_size") is None
"""Task 10 – AI Product & Size Consultant (Trần Hữu Lợi).

Mỗi test tương ứng một tiêu chí nghiệm thu trong TASK_TRACKING_AI §7:
- tiếp nhận yêu cầu tư vấn sản phẩm / size;
- tra bảng size (ưu tiên sản phẩm, kế thừa danh mục) và đề xuất kèm giải thích;
- hỏi lại khi thiếu hoặc sai thông tin;
- không tự tạo size/sản phẩm khi không có dữ liệu.
"""
from itertools import count

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.modules.sales_assistant.catalog import Catalog
from tests.conftest import body, mock_settings

ENDPOINT = "/v1/ai/orchestrate"


@pytest.fixture(scope="module")
def ask():
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True)), headers={"X-Service-Key": "test-service-key"},) as client:
        conversation_ids = count()
        def _ask(message, history=()):
            hist = [{"role": "user", "content": h} for h in history]
            r = client.post(ENDPOINT, json=body(
                message, history=hist, conversation_id=f"task10-size-{next(conversation_ids)}",
            ))
            assert r.status_code == 200
            return r.json()
        yield _ask


def block(resp, kind):
    return next((c["data"] for c in resp["ui_components"] if c["type"] == kind), None)


def cards(resp):
    return [c["data"] for c in resp["ui_components"] if c["type"] == "product_card"]


# ------------------------------------------------------- tra bảng size ---
def test_catalog_marks_chart_source():
    catalog = Catalog()
    assert catalog.products["QUA0109"].chart_source == "product"
    assert catalog.products["DA0837"].chart_source == "category"     # kế thừa bảng danh mục Đầm thiết kế
    assert catalog.products["DA0837"].chart_id == 9
    assert "XL" in catalog.products["QUA0115"].estimated_chart       # XL nội suy được giữ riêng
    assert "XL" not in catalog.products["QUA0115"].chart


def test_recommend_with_explanation_from_product_chart(ask):
    r = ask("QUA0109 eo 68 mặc size gì?")
    result = block(r, "size_result")
    assert r["status"] == "success" and r["intent"] == "size_advice"
    assert result["recommended_size"] == "M" and result["chart_source"] == "product"
    assert "vòng eo dưới 70 cm" in result["explanation"] and "68 cm" in result["explanation"]
    assert "tham khảo" in r["reply_text"] and r["meta"]["llm_called"] is False


def test_category_chart_inherited_and_disclosed(ask):
    r = ask("DA0837 ngực 84 eo 68 mặc size gì?")
    result = block(r, "size_result")
    assert result["recommended_size"] == "M" and result["chart_source"] == "category"
    assert "danh mục" in r["reply_text"]


def test_reference_only_chart_never_claims_fit(ask):
    r = ask("AO1076 ngực 88 eo 72 size nào?")
    result = block(r, "size_result")
    assert result["recommended_size"] is None and result["reason"] == "reference_only"
    assert "tham khảo" in r["reply_text"]


def test_reference_only_chart_does_not_request_measurements(ask):
    r = ask("AO1076 mặc size gì?")
    result = block(r, "size_result")
    assert result["recommended_size"] is None and result["reason"] == "reference_only"
    assert block(r, "measurement_form") is None
    assert "chưa có quy tắc xác nhận" in r["reply_text"]


# ----------------------------------------------- thiếu / sai thông tin ---
def test_height_weight_only_asks_for_body_measurements(ask):
    r = ask("AO0839 cao 1m60 nặng 50kg mặc size gì?")
    assert r["status"] == "need_more_info" and r["missing_fields"] == ["chest"]
    assert "không dùng chiều cao, cân nặng" in r["reply_text"]
    assert block(r, "size_result") is None                           # không đoán size


def test_invalid_measurement_asks_to_recheck(ask):
    r = ask("AO0839 vòng 1 300 mặc size gì?")
    assert r["status"] == "need_more_info"
    assert block(r, "measurement_form")["invalid_fields"] == ["chest"]
    assert "chưa hợp lệ" in r["reply_text"]


def test_invalid_height_and_weight_block_size_recommendations(ask):
    r = ask("Tư vấn đầm ngực 85 eo 69, cao 70 cm, nặng 250 kg")
    assert r["status"] == "need_more_info"
    assert r["missing_fields"] == ["height", "weight"]
    form = block(r, "measurement_form")
    assert form["invalid_fields"] == ["height", "weight"]
    assert form["prefill"]["chest"] == 85 and form["prefill"]["waist"] == 69
    assert not cards(r)


def test_keeps_given_measure_and_asks_only_missing(ask):
    first = ask("DA0831 ngực 85 cm mặc size gì?")
    assert first["missing_fields"] == ["waist"]
    assert block(first, "measurement_form")["prefill"]["chest"] == 85
    second = ask("Eo 69", history=["DA0831 ngực 85 cm mặc size gì?"])
    assert block(second, "size_result")["recommended_size"] == "M"


# ------------------------------------------------- không có dữ liệu ---
def test_outside_confirmed_chart_hands_off_without_nearest_size(ask):
    r = ask("DA0831 ngực 92 eo 76 size gì?")
    assert block(r, "size_result")["recommended_size"] is None
    assert r["handoff"] is True and "không tự chọn size gần nhất" in r["reply_text"]


def test_estimated_xl_never_drives_recommendation(ask):
    # QUA0115 có dòng XL nội suy (eo < 78) nhưng không bán XL và XL chưa xác nhận → không đề xuất.
    r = ask("QUA0115 eo 76 cm mặc size gì?")
    result = block(r, "size_result")
    assert result["recommended_size"] is None
    assert "XL" not in result["size_chart"]
    assert r["handoff"] is True


def test_unknown_product_code(ask):
    r = ask("XYZ999 eo 68 size gì?")
    assert r["status"] == "need_more_info" and "chưa tìm thấy mã XYZ999" in r["reply_text"]


# ----------------------------------------- tư vấn sản phẩm theo số đo ---
def test_recommend_products_by_type_and_measurements(ask):
    r = ask("Tư vấn đầm cho mình, ngực 85 eo 69")
    found = cards(r)
    assert found and all(c["suggested_size"] == "M" for c in found)
    assert {c["code"] for c in found} <= {"DA0831", "DA0837", "DA0839", "DA0844"}
    assert r["entities"]["product_type"] == "dam"


def test_product_type_taken_from_previous_turn(ask):
    r = ask("Ngực 85 eo 69", history=["Tìm đầm đi làm giúp mình"])
    assert cards(r) and r["status"] == "success"


def test_product_recommendation_needs_body_measurements(ask):
    r = ask("Tìm đầm cho mình, cao 1m58 nặng 48kg")
    assert r["status"] == "need_more_info" and r["missing_fields"] == ["chest", "waist"]
    assert not cards(r)


def test_no_product_fits_measurements(ask):
    r = ask("Mình ngực 99 eo 85 tìm đầm")
    assert not cards(r) and r["handoff"] is True
    assert block(r, "handoff_button") == {"label": "Liên hệ nhân viên"}


def test_natural_product_comparison_is_recognized(ask):
    r = ask("AO0839 và DA0839 khác nhau thế nào?")
    assert r["status"] == "success"
    assert len(cards(r)) == 2
    assert "Tên mẫu:" in r["reply_text"] and "AO0839" in r["reply_text"] and "DA0839" in r["reply_text"]


def test_type_without_confirmed_rule_is_not_recommended(ask):
    r = ask("Áo dài ngực 84 eo 68")
    assert not cards(r) and "chưa có quy tắc size" in r["reply_text"]


def test_budget_filter_applies(ask):
    r = ask("Quần eo 68 dưới 420k")
    assert [c["code"] for c in cards(r)] == ["QUA0115"]


def test_product_recommendation_uses_stock_of_requested_color(ask):
    r = ask("Tư vấn áo màu đen, ngực 98")
    card = next(c for c in cards(r) if c["code"] == "AO0839")
    assert card["suggested_size"] == "M"
    assert card["colors"] == ["Đen"]
    assert card["in_stock"] is False


def test_product_recommendation_respects_explicit_size(ask):
    r = ask("Quần eo 68 size S")
    assert not cards(r)


def test_invalid_nonrequired_measure_does_not_ask_for_valid_measure_again(ask):
    r = ask("QUA0109 eo 68, ngực 300, size gì?")
    assert r["missing_fields"] == ["chest"]
    assert block(r, "measurement_form")["prefill"]["waist"] == 68


@pytest.mark.parametrize("message", ["Tư vấn quần eo 68", "Mình eo 68 thì quần nào mặc vừa?"])
def test_suggested_size_exists_as_variant(ask, message):
    catalog = Catalog()
    for card in cards(ask(message)):
        assert card["suggested_size"] in {v.size for v in catalog.products[card["code"]].variants}

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.llm import LLMClient
from app.modules.sales_assistant.catalog import Catalog
from app.pipeline import Orchestrator
from tests.conftest import FakeLLM, body, completion, live_settings, mock_settings

ENDPOINT = "/v1/ai/orchestrate"


@pytest.fixture
def sales_api():
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True)), headers={"X-Service-Key": "test-service-key"},) as client:
        def ask(message, **kwargs):
            response = client.post(ENDPOINT, json=body(message, **kwargs))
            assert response.status_code == 200
            assert response.headers["X-Request-ID"] == "t-1"
            return response.json()
        yield ask


def cards(response):
    return [component["data"] for component in response["ui_components"]
            if component["type"] == "product_card"]


@pytest.mark.parametrize("question", ["AO0474 giá bao nhiêu?", "Áo tay ngắn giấu nút giá bao nhiêu?"])
def test_price_lookup_by_code_or_exact_name(sales_api, question):
    result = sales_api(question)
    assert result["status"] == "success"
    assert result["tools_used"] == ["catalog_fixture"]
    assert cards(result)[0]["price"] == 345000
    assert "345.000đ" in result["reply_text"]
    assert result["meta"]["llm_called"] is False


def test_price_comparison(sales_api):
    result = sales_api("So sánh giá AO0474 và AO0839, mẫu nào rẻ hơn?")
    assert [card["code"] for card in cards(result)] == ["AO0474", "AO0839"]
    assert "AO0474 rẻ hơn 5.000đ" in result["reply_text"]


def test_search_budget_followup(sales_api):
    result = sales_api("Dưới 345.000đ", history=[{"role": "user", "content": "Tìm áo giúp mình"}])
    assert cards(result)
    assert all(card["name"].startswith("Áo") and card["price"] < 345000 for card in cards(result))


def test_followup_with_explicit_product_in_history(sales_api):
    result = sales_api("Mẫu này có size nào?", history=[{"role": "user", "content": "Cho mình xem AO0474"}])
    assert cards(result)[0]["code"] == "AO0474"
    assert cards(result)[0]["sizes"] == ["FREESIZE"]


@pytest.mark.parametrize(("question", "expected_status"), [
    ("Tư vấn đồ cho mình với", "need_more_info"),
    ("Shop có bán máy giặt không?", "out_of_scope"),
    ("Tìm đầm dưới 1 nghìn", "success"),
    ("Xem mẫu SM10", "success"),
])
def test_clarification_scope_and_empty_results(sales_api, question, expected_status):
    result = sales_api(question)
    assert result["status"] == expected_status
    assert not cards(result)
    if expected_status == "success":
        assert "chưa tìm thấy" in result["reply_text"]
        assert not result["tool_calls"]


def test_variant_stock_unknown_and_filters_do_not_invent_result(sales_api):
    catalog = Catalog()
    product, pending = next((p, v) for p, v in catalog.skus.values() if v.stock is None)
    result = sales_api(f"{pending.sku} còn hàng không?")
    assert cards(result)[0]["code"] == product.code
    assert cards(result)[0]["in_stock"] is None
    assert "chưa được xác nhận" in result["reply_text"]

    result = sales_api("AO0474 còn size XL không?")
    assert not cards(result)
    assert "chưa thấy biến thể" in result["reply_text"]


def test_matching_color_and_size_must_belong_to_same_variant(sales_api):
    catalog = Catalog()
    product, color, size = next(
        (product, variant.color, other.size)
        for product in catalog.products.values()
        for variant in product.variants
        for other in product.variants
        if variant.color and variant.size != other.size
        and not any(v.color == variant.color and v.size == other.size for v in product.variants)
    )
    result = sales_api(f"{product.code} còn màu {color} size {size} không?")
    assert not cards(result)
    assert "chưa thấy biến thể" in result["reply_text"]


def test_material_uses_product_description_only_if_usable(sales_api):
    known = sales_api("AO0474 chất liệu gì?")
    assert cards(known)[0]["material"] == "LỤA"
    uncertain = sales_api("DA0837 chất liệu gì?")
    assert cards(uncertain)[0].get("material") is None
    assert "chưa có thông tin chất liệu" in uncertain["reply_text"]


def test_size_reference_does_not_claim_fit(sales_api):
    missing = sales_api("AO0474 mặc size gì?")
    assert missing["status"] == "need_more_info"
    assert missing["ui_components"][0]["type"] == "measurement_form"
    result = sales_api("AO0474 mình có vòng ngực 86 cm, chọn size gì?")
    assert "FREESIZE" in result["reply_text"]
    assert "vòng 1 96 cm" in result["reply_text"]
    assert "tham khảo" in result["reply_text"]


@pytest.mark.parametrize("message", [
    "Tôi có vòng ngực 90cm, vòng eo 72cm, vòng mông 96cm. "
    "Bạn hãy tư vấn những sản phẩm phù hợp với số đo của tôi.",
    "Tôi muốn được tư vấn size phù hợp với cơ thể. Bạn có thể giúp tôi chọn size không?",
])
def test_size_consultation_without_product_asks_for_product(sales_api, message):
    result = sales_api(message)
    assert result["intent"] == "size_advice"
    assert result["status"] == "need_more_info"
    assert result["missing_fields"] == ["product_code"]
    assert "mã hoặc tên mẫu" in result["reply_text"]
    assert not cards(result)


def test_size_consultation_resumes_when_customer_sends_only_product_code(sales_api):
    result = sales_api("QUA0109", history=[{
        "role": "user", "content": "Vòng eo 66 cm, bạn tư vấn size giúp mình nhé.",
    }])
    assert result["ui_components"][0]["type"] == "size_result"
    assert result["ui_components"][0]["data"]["recommended_size"] == "M"


@pytest.mark.parametrize(("waist", "expected"), [(65, "S"), (66, "M"), (74, None)])
def test_size_recommendation_uses_strict_upper_bound(sales_api, waist, expected):
    result = sales_api(f"QUA0109 eo {waist} cm mặc size gì?")
    block = result["ui_components"][0]
    assert block["type"] == "size_result"
    assert block["data"]["recommended_size"] == expected
    assert block["data"]["rule_applied"] == "fixture_strict_upper_bounds"


def test_size_followup_needs_all_chart_measures(sales_api):
    query = "DA0831 ngực 85 cm mặc size gì?"
    first = sales_api(query)
    assert first["status"] == "need_more_info"
    assert first["missing_fields"] == ["waist"]
    next_turn = sales_api("Eo 69 cm", history=[{"role": "user", "content": query}])
    assert next_turn["ui_components"][0]["data"]["recommended_size"] == "M"


def test_estimated_xl_does_not_drive_recommendation(sales_api):
    result = sales_api("QUA0115 eo 76 cm mặc size gì?")
    assert result["ui_components"][0]["data"]["recommended_size"] is None


def test_new_search_unsets_previous_product(sales_api):
    result = sales_api("Mẫu này giá bao nhiêu?", history=[
        {"role": "user", "content": "Xem AO0474"},
        {"role": "user", "content": "Tìm váy giúp mình"},
    ])
    assert result["status"] == "need_more_info"
    assert result["missing_fields"] == ["product_code"]


@pytest.mark.parametrize("outcome", ["valid", "unknown_code", "duplicate", "upstream_error"])
def test_live_ranking_only_reorders_fixture_cards(sales_api, outcome):
    query = "Tìm áo dưới 400 nghìn"
    baseline = sales_api(query)
    originals = cards(baseline)
    assert len(originals) == 3 and all(card["in_stock"] is True for card in originals)
    codes = [card["code"] for card in originals]
    answers = {
        "valid": completion(f'["{codes[1]}","{codes[0]}","{codes[2]}"]'),
        "unknown_code": completion(f'["{codes[0]}","BOGUS","{codes[2]}"]'),
        "duplicate": completion(f'["{codes[0]}","{codes[0]}","{codes[2]}"]'),
        "upstream_error": 503,
    }
    upstream = FakeLLM(answers[outcome])
    settings = live_settings(sales_fixture_enabled=True)
    with TestClient(create_app(settings)) as client:
        orchestrator = client.app.state.orchestrator
        orchestrator.llm = LLMClient(settings, httpx.AsyncClient(transport=httpx.MockTransport(upstream.handler)))
        response = client.post(ENDPOINT, json=body(query)).json()
    assert response["status"] == "success"
    assert response["meta"]["prompt_version"] == "sales-rank-1"
    assert response["meta"]["llm_called"] is True
    assert len(upstream.calls) == 1
    assert "Chỉ trả về mảng JSON" in upstream.calls[0]["messages"][0]["content"]
    if outcome == "valid":
        assert cards(response) == [originals[1], originals[0], originals[2]]
        assert response["reply_text"].index(codes[1]) < response["reply_text"].index(codes[0])
    else:
        assert cards(response) == originals
        assert response["reply_text"] == baseline["reply_text"]
        assert response["meta"]["fallback_reason"]


def test_factual_context_from_backend_takes_precedence(sales_api):
    result = sales_api("AO0474 giá bao nhiêu?", context={"product": {"code": "AO0474", "price": 350000}})
    assert cards(result)[0]["price"] == 350000
    assert result["tools_used"] == ["get_product_info"]


def test_order_policy_and_handoff_do_not_claim_external_action(sales_api):
    order = sales_api("Chốt cho mình AO0474 và gửi link thanh toán")
    assert not order["tool_calls"]
    assert "order_confirmation" not in [item["type"] for item in order["ui_components"]]
    policy = sales_api("Shop có miễn phí vận chuyển không?")
    assert "chưa có nguồn chính sách" in policy["reply_text"]
    handoff = sales_api("Mình cần gặp nhân viên")
    assert handoff["handoff"] is True
    assert "đã chuyển" not in handoff["reply_text"]

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import body, mock_settings


@pytest.fixture
def ask():
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True)), headers={"X-Service-Key": "test-service-key"},) as client:
        def post(message, conversation="task11", history=None, context=None):
            request = body(message, history=history or [], context=context or {})
            request["conversation_id"] = conversation
            response = client.post("/v1/ai/orchestrate", json=request)
            assert response.status_code == 200
            return response.json()

        yield post


def card(response):
    assert not response["tool_calls"]
    assert response["meta"]["llm_called"] is False
    return response["ui_components"][0]["data"]


def test_collects_fields_then_quotes_real_fixture_variant(ask):
    assert ask("Báo giá giúp mình")["missing_fields"] == ["product_code", "quantity"]
    assert ask("AO0839")["missing_fields"] == ["color", "size", "quantity"]
    quote = card(ask("Màu trắng, size M, số lượng 3"))
    assert quote["sku"] == "AO0839C063M"
    assert quote["status"] == "PENDING_CONFIRMATION"
    assert (quote["quantity"], quote["unit_price"], quote["total_price"]) == (3, 350000, 1050000)
    assert "order_id" not in quote


def test_only_latest_quote_confirms_and_retries_reuse_draft(ask):
    old = card(ask("Báo giá mẫu AO0839 màu trắng size M 2 cái"))
    latest = card(ask("Đổi sang màu trắng size L, số lượng 4"))
    assert latest["quote_id"] != old["quote_id"]
    assert (latest["color"], latest["size"], latest["total_price"]) == ("trắng", "L", 1400000)
    assert latest["quote_version"] == old["quote_version"] + 1
    stale = ask(old["confirmation_message"])
    assert stale["status"] == "need_more_info"
    assert card(stale)["quote_id"] == latest["quote_id"]
    assert ask("ok")["status"] == "need_more_info"
    assert not ask(latest["confirmation_message"], conversation="another")["ui_components"]
    draft = card(ask(latest["confirmation_message"]))
    assert draft["status"] == "DRAFT"
    assert draft["total"] == 1400000
    assert card(ask(latest["confirmation_message"]))["order_id"] == draft["order_id"]
    history = [{"role": "user", "content": "Báo giá AO0839 màu trắng size M 2 cái"}]
    assert ask("Báo giá mới", history=history)["missing_fields"] == ["product_code", "quantity"]


@pytest.mark.parametrize("change", ["Số lượng 0", "Số lượng -2", "Số lượng 2.5", "Đổi sang màu tím"])
def test_invalid_edit_also_invalidates_previous_quote(ask, change):
    quote = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    assert ask(change)["status"] == "need_more_info"
    assert not ask(quote["confirmation_message"])["ui_components"]


def test_cancellation_closes_quote(ask):
    quote = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    assert not ask("Mình không đặt nữa, hủy giúp mình")["ui_components"]
    assert not ask(quote["confirmation_message"])["ui_components"]


def test_variant_code_and_missing_price(ask, monkeypatch):
    from app.modules.sales_assistant.catalog import Catalog

    resolve = Catalog.resolve

    def missing_price(self, code):
        product, variant = resolve(self, code)
        return product, replace(variant, price=None) if variant else None

    assert card(ask("Đặt hàng AO0839C063M 2 cái"))["total_price"] == 700000
    monkeypatch.setattr(Catalog, "resolve", missing_price)
    response = ask("Báo giá AO0839C063M 2 cái", conversation="missing-price")
    assert "đơn giá" in response["reply_text"]
    assert not response["ui_components"]


def test_unknown_product_and_multiple_products_request_clarification(ask):
    assert ask("Báo giá SP9999 màu đen size M 2 cái")["missing_fields"] == ["product_code"]
    response = ask("Báo giá AO0839 và AO0474 màu đen size M 2 cái")
    assert response["missing_fields"] == ["product_code"]
    assert not response["ui_components"]


def test_old_history_can_recover_selection_but_cannot_authorize_draft(ask):
    history = [{"role": "user", "content": "Báo giá AO0839 màu trắng size M 2 cái"}]
    assert not ask("Xác nhận báo giá BG-0123456789ABCDEF", history=history)["ui_components"]
    assert card(ask("Số lượng 3", history=history))["total_price"] == 1050000


def test_one_freesize_uses_fixture_price_and_labels_sample_data(ask):
    response = ask("Báo giá 2 áo AO0474 màu trắng")
    assert response["ui_components"][0]["type"] == "quotation_card"
    quote = card(response)
    assert quote["size"] == "FREESIZE"
    assert quote["total_price"] == 690000
    assert quote["is_sample_data"]
    draft = ask(quote["confirmation_message"])
    assert draft["ui_components"][0]["type"] == "order_confirmation"
    assert card(draft)["subtotal"] == 690000


def test_switch_to_different_color_invalidates_quote_at_same_price(ask):
    old = card(ask("Báo giá 1 áo AO0839 trắng S"))
    updated = card(ask("Đổi áo từ trắng sang đen nhé"))
    assert updated["color"] == "Đen"
    assert updated["total_price"] == old["total_price"]
    assert updated["quote_id"] != old["quote_id"]
    stale = ask(old["confirmation_message"])
    assert stale["status"] == "need_more_info"
    assert card(stale)["quote_id"] == updated["quote_id"]


def test_changing_products_requests_new_color_and_size(ask):
    old = card(ask("Báo giá 2 áo AO0839 màu trắng size M"))
    response = ask("Đổi sang quần QUA0109, vẫn lấy 2 chiếc")
    assert response["missing_fields"] == ["color", "size"]
    assert response["entities"]["quantity"] == 2
    assert not ask(old["confirmation_message"])["ui_components"]
    updated = card(ask("Đen L"))
    assert (updated["product_code"], updated["total_price"]) == ("QUA0109", 870000)


VERIFIED = {"product": {"code": "AO0839", "name": "Áo AO0839", "price": 350000}}
INITIAL = "Báo giá AO0839 màu trắng size M 2 cái"


@pytest.mark.parametrize("message,expected", [
    ("Đổi số lượng thành 4", 4), ("Doi so luong thanh 4", 4),
    ("Số lượng 4", 4), ("Đổi số lượng thành 4 cái", 4),
    ("Cho mình lấy 4 cái", 4), ("Tăng lên 5", 5), ("Giảm xuống còn 1", 1),
    ("Đổi từ 2 lên 4", 4), ("Thêm 2 cái nữa", 4), ("Bớt 1 cái", 1),
    ("Tăng thêm 3", 5), ("Giảm 1", 1),
    ("Đổi từ 2 cái lên 4 cái", 4),
])
def test_quantity_edits_require_new_confirmation(ask, message, expected):
    old = card(ask(INITIAL))
    new = card(ask(message, context=VERIFIED))
    assert (new["quantity"], new["total_price"]) == (expected, 350000 * expected)
    assert new["quote_version"] == 2 and new["quote_id"] != old["quote_id"]
    assert card(ask(old["confirmation_message"]))["quote_id"] == new["quote_id"]
    assert card(ask(new["confirmation_message"]))["quantity"] == expected


@pytest.mark.parametrize("message", [
    "Đổi thành 0", "Đổi thành -2", "Đổi số lượng thành 2.5", "Đổi thành 2,5 cái",
    "Bớt 2 cái", "Giảm 3", "Thêm 0", "Thêm 999999999", "Thêm 2 cái và bớt 1 cái",
    "Đổi số lượng thành 3 hoặc 4 cái", "Đổi thành 3 hay 4",
])
def test_invalid_quantity_requires_clarification(ask, message):
    old = card(ask(INITIAL))
    result = ask(message)
    assert result["status"] == "need_more_info" and "quantity" in result["missing_fields"]
    assert not result["ui_components"] and not ask(old["confirmation_message"])["ui_components"]


@pytest.mark.parametrize("message", [
    "Tôi chưa muốn đặt hàng", "Thôi không lấy nữa", "Thoi chi khong lay nua",
    "Giá này hơi cao, chị chưa đặt đâu", "Không mua nữa, để tôi suy nghĩ thêm",
    "Không xác nhận báo giá", "Hủy yêu cầu đặt hàng này giúp em",
])
def test_refusal_prevents_stale_confirmation(ask, message):
    old = card(ask(INITIAL))
    result = ask(message, context=VERIFIED)
    assert result["entities"]["quote_status"] == "CANCELLED"
    assert not result["ui_components"] and not result["tool_calls"]
    stale = ask(old["confirmation_message"])
    assert stale["status"] == "need_more_info" and not stale["ui_components"]


@pytest.mark.parametrize("message", [
    "Để tôi suy nghĩ thêm", "Để mình xem lại", "De minh xem them",
    "Cho em cân nhắc", "Đừng hủy báo giá",
])
def test_defer_keeps_same_quote_without_confirming(ask, message):
    quote = card(ask(INITIAL))
    response = ask(message)
    assert response["status"] == "need_more_info"
    assert card(response) == quote
    assert card(ask(quote["confirmation_message"]))["status"] == "DRAFT"


def test_recover_quantity_and_respect_refusal_in_history(ask):
    history = [{"role": "user", "content": text} for text in
               (INITIAL, "Thêm 2 cái", "Để tôi suy nghĩ thêm")]
    assert card(ask("Bớt 1", history=history))["quantity"] == 3
    history.append({"role": "user", "content": "Tôi chưa muốn đặt hàng"})
    assert "quantity" in ask("Báo giá mới", conversation="reset", history=history)["missing_fields"]


def test_delta_without_base_asks_for_total(ask):
    result = ask("Báo giá AO0839 màu trắng size M")
    assert result["missing_fields"] == ["quantity"]
    assert ask("Thêm 2 cái")["missing_fields"] == ["quantity"]


def test_vietnamese_response_bytes_are_utf8():
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True)), headers={"X-Service-Key": "test-service-key"},) as client:
        response = client.post("/v1/ai/orchestrate", json=body(INITIAL))
        assert response.status_code == 200
        assert "Báo giá mẫu" in response.content.decode("utf-8")
        assert "trắng" in response.json()["reply_text"]


def test_verified_order_requires_quote_before_draft(ask):
    quote = card(ask("Đặt hàng AO0839 màu trắng size M 2 cái", context=VERIFIED))
    assert quote["quote_status"] == "PENDING_CONFIRMATION"
    assert "order_id" not in quote
    assert card(ask(quote["confirmation_message"], context=VERIFIED))["status"] == "DRAFT"


def test_verified_order_without_quote_cannot_use_legacy_tool(ask):
    response = ask("Chốt đơn này giúp mình", context=VERIFIED)
    assert response["intent"] == "order"
    assert response["status"] == "need_more_info"
    assert not response["tool_calls"] and not response["ui_components"]


def test_verified_edit_supersedes_quote_even_when_context_changes(ask):
    old = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    latest = card(ask("Đổi số lượng thành 3 cái", context=VERIFIED))
    assert latest["quote_version"] == old["quote_version"] + 1
    stale = ask(old["confirmation_message"])
    assert stale["status"] == "need_more_info"
    assert card(stale)["quote_id"] == latest["quote_id"]
    draft = card(ask(latest["confirmation_message"], context=VERIFIED))
    assert (draft["status"], draft["quantity"], draft["total"]) == ("DRAFT", 3, 1050000)


def test_out_of_stock_sku_cannot_be_quoted(ask):
    response = ask("Đặt hàng AO0839C131M 2 cái", context=VERIFIED)
    assert response["status"] == "need_more_info"
    assert response["entities"]["quote_status"] == "OUT_OF_STOCK"
    assert "hết hàng" in response["reply_text"]
    assert not response["tool_calls"] and not response["ui_components"]


def test_out_of_stock_edit_invalidates_quote_and_allows_reselection(ask):
    old = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    response = ask("Đổi sang màu đen size M", context=VERIFIED)
    assert response["missing_fields"] == ["variant"]
    assert not response["ui_components"] and not response["tool_calls"]
    stale = ask(old["confirmation_message"], context=VERIFIED)
    assert stale["status"] == "need_more_info"
    assert not stale["ui_components"] and not stale["tool_calls"]
    new = card(ask("Màu trắng"))
    assert new["quote_id"] != old["quote_id"]
    assert (new["size"], new["quantity"]) == ("M", 2)


def test_stock_rechecked_before_creating_draft(ask, monkeypatch):
    from app.modules.sales_assistant.catalog import Catalog

    quote = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    resolve = Catalog.resolve

    def sold_out(self, code):
        product, variant = resolve(self, code)
        return product, replace(variant, stock=False) if variant else None

    monkeypatch.setattr(Catalog, "resolve", sold_out)
    response = ask(quote["confirmation_message"])
    assert response["entities"]["quote_status"] == "OUT_OF_STOCK"
    assert not response["ui_components"] and not response["tool_calls"]
    assert not ask(quote["confirmation_message"])["ui_components"]

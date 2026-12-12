from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import body, mock_settings


@pytest.fixture
def ask():
    with TestClient(create_app(mock_settings(sales_fixture_enabled=True))) as client:
        def post(message, conversation="task11", history=None, context=None):
            request = body(message, history=history or [])
            request["conversation_id"] = conversation
            if context is not None:
                request["context"] = context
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
    latest_response = ask("Đổi sang màu trắng size L, số lượng 4")
    latest = card(latest_response)
    assert latest["quote_id"] != old["quote_id"]
    assert (latest["color"], latest["size"], latest["total_price"]) == ("trắng", "L", 1400000)
    assert latest["quote_version"] == old["quote_version"] + 1
    assert "cập nhật size, số lượng" in latest_response["reply_text"]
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


def test_out_of_stock_variant_cannot_be_quoted_or_drafted(ask):
    previous = card(ask("Báo giá AO0839 màu trắng size M 2 cái"))
    response = ask("Đổi sang màu đen size M")
    assert response["status"] == "need_more_info"
    assert response["missing_fields"] == ["variant"]
    assert "hết hàng" in response["reply_text"]
    assert "cập nhật màu" in response["reply_text"]
    assert not response["ui_components"]
    assert not ask(previous["confirmation_message"])["ui_components"]


def test_verified_context_still_requires_latest_quote_confirmation(ask):
    context = {"product": {"code": "AO0839", "name": "Áo AO0839", "price": 350000}}
    quote = card(ask("Đặt hàng AO0839 màu trắng size M 2 cái", context=context))
    assert quote["quote_status"] == "PENDING_CONFIRMATION"
    draft = card(ask(quote["confirmation_message"], context=context))
    assert draft["status"] == "DRAFT"
    assert draft["quote_id"] == quote["quote_id"]


def test_order_confirmation_without_quote_never_emits_draft_tool(ask):
    response = ask("Chốt đơn này giúp mình",
                   context={"product": {"code": "AO0839", "name": "Áo AO0839", "price": 350000}})
    assert response["status"] == "need_more_info"
    assert not response["tool_calls"]
    assert not response["ui_components"]

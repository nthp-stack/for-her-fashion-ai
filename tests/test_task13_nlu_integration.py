"""Task 13.4 – API boundary between NLU, session context and fixture modules."""
from itertools import count
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app.config import Settings
from app.main import create_app
from app.modules.conversation_context import ConversationContextStore
from app.schemas import Intent, OrchestrateResponse

INITIAL = "Báo giá AO0839 màu trắng size M 2 cái"
SELECT = "Mình lấy 2 áo AO0839 màu trắng size M"


@pytest.fixture(scope="module")
def client():
    settings = Settings(_env_file=None, ai_service_key="test-service-key", llm_mode="mock", sales_fixture_enabled=True)
    with TestClient(create_app(settings), headers={"X-Service-Key": "test-service-key"},) as c:
        yield c


@pytest.fixture
def ask(client):
    ids = count()
    session = uuid4().hex

    def send(message, history=(), suffix=""):
        response = client.post("/v1/ai/orchestrate", json={
            "conversation_id": session + suffix, "request_id": f"{session}-{next(ids)}",
            "message": message, "history": [{"role": "user", "content": h} for h in history],
        })
        assert response.status_code == 200
        data = response.json()
        assert not data["tool_calls"]
        return data
    return send


def card(response, kind="quotation_card"):
    component, = response["ui_components"]
    assert component["type"] == kind
    return component["data"]


def test_select_then_quote_and_edit_without_replaying_history(ask):
    ask(SELECT)
    quote = card(ask("Báo giá giúp mình"))
    assert quote["total_price"] == 700000
    changed = card(ask("doi sl thanh 4"))
    assert changed["total_price"] == 1400000
    assert changed["quote_id"] != quote["quote_id"]
    assert card(ask(quote["confirmation_message"]))["quote_id"] == changed["quote_id"]
    draft = card(ask(changed["confirmation_message"]), "order_confirmation")
    assert draft["total"] == 1400000
    assert card(ask(changed["confirmation_message"]), "order_confirmation")["order_id"] == draft["order_id"]


def test_combined_size_and_delta_uses_latest_server_state(ask):
    ask(INITIAL)
    revised = card(ask("Mình đổi 2 áo size M thành size S và lấy thêm 1 cái nữa."))
    assert (revised["size"], revised["quantity"], revised["total_price"]) == ("S", 3, 1050000)
    assert card(ask("Thêm 1 cái", [INITIAL]))["quantity"] == 4


def test_delta_conflict_cannot_confirm_previous_quote(ask):
    quote = card(ask(INITIAL))
    result = ask("Mình đổi 4 áo size M thành size S và lấy thêm 1 cái nữa.")
    assert result["missing_fields"] == ["quantity"]
    assert not result["ui_components"]
    assert not ask(quote["confirmation_message"])["ui_components"]


def test_history_only_conflict_requires_clarification(ask):
    response = ask("Mình đổi 4 áo size M thành size S và lấy thêm 1 cái nữa.", [SELECT])
    assert response["missing_fields"] == ["quantity"]
    assert "quantity" not in response["entities"]


def test_switch_product_does_not_cancel_or_reuse_previous_variant(ask):
    old = card(ask(INITIAL))
    result = ask("Mình không lấy áo AO0839 nữa, đổi sang áo AO0474 được không?")
    assert result["entities"] == {"product_code": "AO0474"}
    assert "quantity" in result["missing_fields"]
    assert not ask(old["confirmation_message"])["ui_components"]
    new = card(ask("Màu trắng, số lượng 1", [INITIAL]))
    assert (new["product_code"], new["quantity"]) == ("AO0474", 1)


@pytest.mark.parametrize("message", ["size M hoặc L", "Đổi cái đó sang màu khác giúp mình."])
def test_ambiguous_change_blocks_stale_confirmation(ask, message):
    old = card(ask(INITIAL))
    result = ask(message)
    assert result["missing_fields"] == (["size"] if "size" in message else ["color"])
    assert not result["ui_components"]
    assert not ask(old["confirmation_message"])["ui_components"]


def test_missing_target_and_isolation(ask):
    ask(INITIAL)
    assert set(ask("Đổi cái đó sang màu khác giúp mình.", suffix="-other")["missing_fields"]) == {"target", "color"}
    assert card(ask("Đổi số lượng thành 3"))["quantity"] == 3


def test_cancel_blocks_history_replay(ask):
    old = card(ask(INITIAL))
    assert ask("thoi k lay nua")["entities"]["quote_status"] == "CANCELLED"
    assert not ask(old["confirmation_message"], [INITIAL])["ui_components"]
    assert "product_code" in ask("Báo giá giúp mình", [INITIAL])["missing_fields"]


def test_discount_request_never_changes_price(ask):
    quote = card(ask(INITIAL))
    result = ask("Mình lấy nhiều sản phẩm, shop giảm cho mình 20% nhé.")
    assert result["entities"]["requested_discount_percent"] == 20
    assert result["handoff"] and not result["ui_components"]
    assert card(ask("Tiếp tục đơn hàng lúc nãy"))["quote_id"] == quote["quote_id"]


@pytest.mark.parametrize("message", [
    "Mình lấy 2 áo SM01 màu trắng size S và 1 áo màu xanh nhạt size M nhé.",
    "Mình muốn lấy 2 áo SM01 và 1 quần Q01, tính tổng tiền giúp mình.",
])
def test_multiple_lines_do_not_create_partial_quote(ask, message):
    old = card(ask(INITIAL))
    result = ask(message)
    assert len(result["entities"]["items"]) == 2
    assert result["missing_fields"] == ["selection"]
    assert not result["ui_components"]
    assert not ask(old["confirmation_message"])["ui_components"]


def test_comparison_does_not_replace_active_quote(ask):
    old = card(ask(INITIAL))
    assert not any(c["type"] == "quotation_card" for c in ask("So sánh AO0839 và AO0474")["ui_components"])
    assert card(ask("Mình đồng ý với báo giá trên"))["quote_id"] == old["quote_id"]


def test_revised_budget_and_invalid_fields_override_replayed_history():
    store = ConversationContextStore()
    old = {"budget_min": 200000, "budget_max": 400000, "size": "M", "product_code": "AO0839"}
    store.record("session", intent=Intent.product_info, action="new", entities=old,
                 response=OrchestrateResponse(reply_text="OK", intent=Intent.product_info))
    revised = store.resolve("session", intent=Intent.product_search, action="update",
                            nlu_entities=old, current_entities={"budget_max": 300000, "size": "L"},
                            invalid_fields=["size"])
    assert revised.entities == {"product_code": "AO0839", "budget_max": 300000}
    store.record("session", intent=revised.intent, action="update", entities=revised.entities,
                 response=OrchestrateResponse(reply_text="OK", intent=revised.intent))
    resumed = store.resolve("session", intent=Intent.unknown, action="follow_up",
                            nlu_entities=old, current_entities={}, invalid_fields=[])
    assert resumed.entities == revised.entities

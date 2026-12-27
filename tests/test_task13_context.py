"""Task 13.5 — Conversation Context tests."""

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.modules.conversation_context import ConversationContextStore
from app.schemas import Intent, OrchestrateResponse, Status, UIComponent


def _record(store, conversation_id, entities, intent=Intent.product_info):
    response = OrchestrateResponse(reply_text="OK", intent=intent)
    store.record(
        conversation_id,
        intent=intent,
        action="new",
        entities=entities,
        response=response,
    )


def test_context_continues_without_history_and_is_conversation_scoped():
    store = ConversationContextStore()
    _record(store, "c1", {
        "product_code": "AO0839", "color": "trắng", "size": "M", "quantity": 2, "chest": 88,
    })

    resumed = store.resolve(
        "c1", intent=Intent.size_advice, action="new", nlu_entities={}, current_entities={},
        invalid_fields=[],
    )
    isolated = store.resolve(
        "c2", intent=Intent.size_advice, action="new", nlu_entities={}, current_entities={},
        invalid_fields=[],
    )

    assert resumed.entities == {
        "product_code": "AO0839", "color": "trắng", "size": "M", "quantity": 2, "chest": 88,
    }
    assert isolated.entities == {}


def test_product_change_invalidates_dependent_selection_but_keeps_measurements():
    store = ConversationContextStore()
    _record(store, "c1", {
        "product_code": "AO0839", "color": "trắng", "size": "M", "quantity": 2, "chest": 88,
    })

    result = store.resolve(
        "c1", intent=Intent.product_info, action="update",
        nlu_entities={"product_code": "AO0839", "color": "trắng", "size": "M", "quantity": 2},
        current_entities={"product_code": "AO0474", "color": "đen"}, invalid_fields=[],
    )

    assert result.entities == {"product_code": "AO0474", "color": "đen", "chest": 88}


def test_invalid_current_value_clears_previous_value():
    store = ConversationContextStore()
    _record(store, "c1", {"product_code": "AO0839", "color": "trắng"})

    result = store.resolve(
        "c1", intent=Intent.product_info, action="update", nlu_entities={}, current_entities={},
        invalid_fields=["color"],
    )

    assert "color" not in result.entities
    assert result.invalid_fields == ["color"]


def test_conflicting_product_clears_entire_previous_selection():
    store = ConversationContextStore()
    _record(store, "c1", {
        "product_code": "AO0839", "color": "trắng", "size": "M", "quantity": 2, "chest": 88,
    })

    result = store.resolve(
        "c1", intent=Intent.product_info, action="update",
        nlu_entities={}, current_entities={}, invalid_fields=["product_code"],
    )

    assert result.entities == {"chest": 88}


def test_quantity_delta_requires_matching_known_baseline():
    store = ConversationContextStore()
    _record(store, "c1", {"product_code": "AO0839", "quantity": 2})

    valid = store.resolve(
        "c1", intent=Intent.order, action="update", nlu_entities={}, current_entities={},
        invalid_fields=[], quantity_delta=1,
    )
    conflict = store.resolve(
        "c1", intent=Intent.order, action="update", nlu_entities={}, current_entities={},
        invalid_fields=[], quantity_delta=1, stated_quantity=4,
    )

    assert valid.entities["quantity"] == 3
    assert conflict.missing_quantity_baseline
    assert "quantity" not in conflict.entities
    assert "quantity" in conflict.invalid_fields


def test_hesitation_preserves_selection_and_does_not_resume_order_intent():
    store = ConversationContextStore()
    _record(store, "c1", {"product_code": "AO0839", "size": "M"}, intent=Intent.order)

    result = store.resolve(
        "c1", intent=Intent.unknown, action="cancel", nlu_entities={}, current_entities={},
        invalid_fields=[],
    )

    assert result.intent == Intent.unknown
    assert result.entities == {"product_code": "AO0839", "size": "M"}


def test_cancellation_clears_selection_but_retains_measurements():
    store = ConversationContextStore()
    _record(store, "c1", {"product_code": "AO0839", "size": "M", "quantity": 2, "waist": 70})
    result = store.resolve(
        "c1", intent=Intent.unknown, action="cancel", nlu_entities={}, current_entities={},
        invalid_fields=[], clear_selection=True,
    )

    assert result.entities == {"waist": 70}


def test_store_is_bounded_and_returned_snapshots_cannot_mutate_state():
    store = ConversationContextStore(max_conversations=1)
    _record(store, "c1", {"product_code": "AO0839"})
    snapshot = store.get("c1")
    snapshot.entities["product_code"] = "CHANGED"
    _record(store, "c2", {"product_code": "AO0474"})

    assert store.get("c1") is None
    assert store.get("c2").entities == {"product_code": "AO0474"}


def test_orchestrator_reuses_context_between_requests_without_client_history():
    settings = Settings(
        _env_file=None, llm_mode="mock", sales_fixture_enabled=False, ai_service_key="test-service-key",
    )
    with TestClient(create_app(settings), headers={"X-Service-Key": "test-service-key"},) as client:
        first = client.post("/v1/ai/orchestrate", json={
            "request_id": "context-1", "conversation_id": "context-flow",
            "message": "Mình cao 1m60, nặng 52kg, tư vấn size giúp mình",
        })
        second = client.post("/v1/ai/orchestrate", json={
            "request_id": "context-2", "conversation_id": "context-flow", "message": "AO0839",
        })
        third = client.post("/v1/ai/orchestrate", json={
            "request_id": "context-3", "conversation_id": "context-flow",
            "message": "Tư vấn size cho mình",
        })

    assert first.status_code == second.status_code == third.status_code == 200
    assert first.json()["status"] == Status.need_more_info.value
    assert second.json()["entities"]["height"] == 160
    assert second.json()["entities"]["weight"] == 52
    assert third.json()["entities"]["product_code"] == "AO0839"
    assert third.json()["entities"]["height"] == 160
    assert third.json()["entities"]["weight"] == 52
    assert third.json()["missing_fields"] == ["body_measurement"]


def test_orchestrator_asks_for_quantity_baseline_instead_of_defaulting():
    settings = Settings(
        _env_file=None, llm_mode="mock", sales_fixture_enabled=False, ai_service_key="",
    )
    with TestClient(create_app(settings), headers={"X-Service-Key": "test-service-key"},) as client:
        response = client.post("/v1/ai/orchestrate", json={
            "request_id": "context-quantity", "conversation_id": "context-quantity-flow",
            "message": "Tăng thêm 1 cái",
        })

    assert response.status_code == 200
    assert response.json()["status"] == Status.need_more_info.value
    assert response.json()["missing_fields"] == ["quantity"]

def test_context_records_recent_product_search_results():
    store = ConversationContextStore()
    response = OrchestrateResponse(
        reply_text="Đây là các mẫu phù hợp.",
        intent=Intent.product_search,
        ui_components=[
            UIComponent(type="product_card", data={"code": "DA0839"}),
            UIComponent(type="product_card", data={"code": "DA0474"}),
        ],
    )

    store.record(
        "c1", intent=Intent.product_search, action="new",
        entities={}, response=response,
    )

    assert store.get("c1").recent_product_codes == ["DA0839", "DA0474"]


def test_new_product_search_replaces_previous_search_results():
    store = ConversationContextStore()

    first = OrchestrateResponse(
        reply_text="Kết quả cũ.",
        intent=Intent.product_search,
        ui_components=[
            UIComponent(type="product_card", data={"code": "DA0839"}),
            UIComponent(type="product_card", data={"code": "DA0474"}),
        ],
    )
    second = OrchestrateResponse(
        reply_text="Kết quả mới.",
        intent=Intent.product_search,
        ui_components=[
            UIComponent(type="product_card", data={"code": "AO0123"}),
        ],
    )

    store.record("c1", intent=Intent.product_search, action="new",
                 entities={}, response=first)
    store.record("c1", intent=Intent.product_search, action="new",
                 entities={}, response=second)

    assert store.get("c1").recent_product_codes == ["AO0123"]


def test_empty_product_search_clears_previous_search_results():
    store = ConversationContextStore()

    first = OrchestrateResponse(
        reply_text="Có sản phẩm phù hợp.",
        intent=Intent.product_search,
        ui_components=[
            UIComponent(type="product_card", data={"code": "DA0839"}),
        ],
    )
    empty = OrchestrateResponse(
        reply_text="Chưa tìm thấy sản phẩm phù hợp.",
        intent=Intent.product_search,
        ui_components=[],
    )

    store.record("c1", intent=Intent.product_search, action="new",
                 entities={}, response=first)
    store.record("c1", intent=Intent.product_search, action="new",
                 entities={}, response=empty)

    assert store.get("c1").recent_product_codes == []

"""TASK 13.7 - AI MODULE INTEGRATION TESTS"""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.modules.crm_lite import CRMService, ConfirmedUpdate, Identity
from app.schemas import OrchestrateRequest, OrchestrateResponse


API_URL = "/v1/ai/orchestrate"


# ============================================================
# FIXTURES AND HELPER FUNCTIONS
# ============================================================

@pytest.fixture
def integration_client(tmp_path):
    """Khởi tạo FastAPI app với dữ liệu sản phẩm mẫu."""
    settings = Settings(
        _env_file=None,
        llm_mode="mock",
        sales_fixture_enabled=True,
        ai_service_key="test-service-key",
        crm_lite_path=tmp_path / "crm_lite.json",
    )

    with TestClient(create_app(settings), headers={"X-Service-Key": "test-service-key"},) as client:
        yield client


def request_payload(
    message: str,
    request_id: str,
    conversation_id: str = "task13-7-integration",
    *,
    history: list[dict] | None = None,
    context: dict | None = None,
) -> dict:
    """Tạo Request theo cấu trúc API hiện tại."""
    return {
        "request_id": request_id,
        "conversation_id": conversation_id,
        "message": message,
        "history": history or [],
        "context": context or {},
    }


def post_message(
    client: TestClient,
    message: str,
    request_id: str,
    conversation_id: str = "task13-7-integration",
    *,
    history: list[dict] | None = None,
    context: dict | None = None,
):
    """Gửi yêu cầu đến AI Orchestrator."""
    return client.post(
        API_URL,
        json=request_payload(
            message,
            request_id,
            conversation_id,
            history=history,
            context=context,
        ),
    )


def assert_response_contract(data: dict, request_id: str) -> None:
    """Kiểm tra cấu trúc Response API."""
    expected_fields = {
        "reply_text",
        "ui_components",
        "handoff",
        "intent",
        "tools_used",
        "request_id",
        "status",
        "entities",
        "missing_fields",
        "tool_calls",
        "meta",
    }

    assert expected_fields.issubset(data.keys())
    assert data["request_id"] == request_id
    assert isinstance(data["reply_text"], str)
    assert isinstance(data["ui_components"], list)
    assert isinstance(data["handoff"], bool)
    assert isinstance(data["entities"], dict)
    assert isinstance(data["tools_used"], list)
    assert isinstance(data["missing_fields"], list)
    assert isinstance(data["tool_calls"], list)
    assert data["meta"]["mode"] == "mock"
    assert isinstance(data["meta"]["llm_called"], bool)


def component_data(data: dict, component_type: str) -> dict:
    """Lấy dữ liệu của UI component theo type."""
    matches = [
        component["data"]
        for component in data["ui_components"]
        if component["type"] == component_type
    ]

    assert len(matches) == 1, (
        f"Expected exactly one {component_type}; "
        f"got {len(matches)}. Response: {data}"
    )

    return matches[0]


# ============================================================
# NHÓM 1 - SALES ASSISTANT VÀ DỮ LIỆU SẢN PHẨM
# Nhiệm vụ 1, 2, 3, 6
# ============================================================

def test_sales_assistant_returns_verified_product_card(integration_client):
    """Kiểm tra Sales Assistant trả về thông tin sản phẩm."""
    response = post_message(
        integration_client,
        "AO0839 giá bao nhiêu?",
        "task13-7-sales-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert_response_contract(data, "task13-7-sales-001")

    assert data["intent"] == "product_info"
    assert data["status"] == "success"
    assert data["entities"]["product_code"] == "AO0839"

    product = component_data(data, "product_card")

    assert product["code"] == "AO0839"
    assert isinstance(product["price"], int)
    assert product["price"] >= 0
    assert product["data_source"] == "sample_catalog"


def test_explicit_product_code_takes_precedence_over_context(
    integration_client,
):
    """Mã sản phẩm khách nhập phải được ưu tiên hơn context khác."""
    response = post_message(
        integration_client,
        "AO0839 giá bao nhiêu?",
        "task13-7-context-product-001",
        context={
            "product": {
                "code": "AO0474",
                "name": "Áo AO0474",
                "price": 345000,
            }
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["entities"]["product_code"] == "AO0839"
    assert data["status"] == "need_backend_data"
    assert data["tool_calls"]
    assert data["tool_calls"][0]["name"] == "get_product_info"
    assert (
        data["tool_calls"][0]["parameters"]["product_code"]
        == "AO0839"
    )

    assert "345000" not in data["reply_text"]


def test_verified_product_context_is_used_for_follow_up_question(
    integration_client,
):
    """Kiểm tra context sản phẩm khi khách hỏi mẫu này."""
    verified_product = {
        "code": "D01",
        "name": "Đầm D01",
        "price": 550000,
        "in_stock": True,
        "colors": ["đỏ", "đen"],
        "sizes": ["S", "M", "L"],
    }

    response = post_message(
        integration_client,
        "Mẫu này giá bao nhiêu?",
        "task13-7-context-product-002",
        context={"product": verified_product},
    )

    assert response.status_code == 200

    data = response.json()

    assert_response_contract(data, "task13-7-context-product-002")
    assert data["status"] == "success"
    assert data["entities"]["product_code"] == "D01"

    product = component_data(data, "product_card")

    assert product["code"] == "D01"
    assert product["price"] == 550000


# ============================================================
# NHÓM 2 - SIZE CONSULTANT
# Nhiệm vụ 1, 2, 3, 5
# ============================================================

def test_size_consultant_returns_recommendation_for_measurements(
    integration_client,
):
    """Kiểm tra tư vấn size khi có thông tin số đo."""
    response = post_message(
        integration_client,
        "AO0839 mình cao 165cm nặng 55kg, ngực 86cm eo 68cm",
        "task13-7-size-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert_response_contract(data, "task13-7-size-001")

    assert data["intent"] == "size_advice"
    assert data["status"] == "success"

    size = component_data(data, "size_result")

    assert size["product_code"] == "AO0839"
    assert size["recommended_size"] in {"S", "M", "L"}
    assert size["measurements_used"]["chest"] == 86
    assert size["measurements_used"]["height"] == 165


def test_size_consultant_requests_missing_measurements(integration_client):
    """Không tự đoán size khi khách chưa cung cấp số đo."""
    response = post_message(
        integration_client,
        "AO0839 tư vấn size giúp mình",
        "task13-7-size-missing-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == "size_advice"
    assert data["status"] == "need_more_info"
    assert data["missing_fields"]
    assert "chest" in data["missing_fields"]

    assert not any(
        item["type"] == "size_result"
        for item in data["ui_components"]
    )

    assert any(
        item["type"] == "measurement_form"
        for item in data["ui_components"]
    )


def test_size_recommendation_for_another_product_is_not_reused(
    integration_client,
):
    """Không sử dụng kết quả size của sản phẩm khác."""
    response = post_message(
        integration_client,
        "AO0839 tư vấn size, cao 165cm nặng 55kg, ngực 86cm",
        "task13-7-size-context-mismatch-001",
        context={
            "size_recommendation": {
                "product_code": "AO0474",
                "recommended_size": "FREESIZE",
                "rule_applied": "test_rule",
            }
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "need_backend_data"
    assert data["tool_calls"]

    size_tool = next(
        tool for tool in data["tool_calls"]
        if tool["name"] == "get_size_recommendation"
    )

    assert size_tool["parameters"]["product_code"] == "AO0839"


# ============================================================
# NHÓM 3 - QUOTATION & ORDER ASSISTANT
# Nhiệm vụ 1, 2, 4, 5
# ============================================================

def test_quotation_uses_product_variant_and_calculates_total(
    integration_client,
):
    """Kiểm tra báo giá dựa trên dữ liệu sản phẩm và biến thể."""
    response = post_message(
        integration_client,
        "Báo giá AO0839 màu trắng size M 2 cái",
        "task13-7-quote-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert_response_contract(data, "task13-7-quote-001")

    assert data["intent"] == "order"
    assert data["status"] == "success"

    quote = component_data(data, "quotation_card")

    assert quote["product_code"] == "AO0839"
    assert quote["color"].lower() == "trắng"
    assert quote["size"] == "M"
    assert quote["quantity"] == 2

    assert quote["total_price"] == (
        quote["unit_price"] * quote["quantity"]
    )

    assert quote["status"] == "PENDING_CONFIRMATION"
    assert quote["is_sample_data"] is True
    assert "order_id" not in quote


def test_quotation_requests_required_fields_before_creation(
    integration_client,
):
    """Không tạo báo giá khi thiếu mã sản phẩm và số lượng."""
    response = post_message(
        integration_client,
        "Báo giá giúp mình",
        "task13-7-quote-missing-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "need_more_info"
    assert "product_code" in data["missing_fields"]
    assert "quantity" in data["missing_fields"]

    assert not any(
        item["type"] in {
            "quotation_card",
            "order_confirmation",
        }
        for item in data["ui_components"]
    )


def test_invalid_product_variant_does_not_create_quotation(
    integration_client,
):
    """Không tạo báo giá với màu sản phẩm không hợp lệ."""
    response = post_message(
        integration_client,
        "Báo giá AO0839 màu tím size M 2 cái",
        "task13-7-quote-invalid-variant-001",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "need_more_info"

    assert not any(
        item["type"] in {
            "quotation_card",
            "order_confirmation",
        }
        for item in data["ui_components"]
    )


def test_quote_confirmation_creates_draft_not_official_order(
    integration_client,
):
    """Xác nhận báo giá chỉ tạo đơn nháp."""
    conversation_id = "task13-7-confirm-flow-001"

    quote_response = post_message(
        integration_client,
        "Báo giá AO0839 màu trắng size M 2 cái",
        "task13-7-confirm-quote-001",
        conversation_id,
    )

    assert quote_response.status_code == 200

    quote_data = quote_response.json()
    quote = component_data(quote_data, "quotation_card")

    confirm_response = post_message(
        integration_client,
        quote["confirmation_message"],
        "task13-7-confirm-draft-001",
        conversation_id,
        history=[
            {
                "role": "user",
                "content": "Báo giá AO0839 màu trắng size M 2 cái",
            },
            {
                "role": "assistant",
                "content": quote_data["reply_text"],
            },
        ],
    )

    assert confirm_response.status_code == 200

    data = confirm_response.json()

    assert_response_contract(data, "task13-7-confirm-draft-001")

    draft = component_data(data, "order_confirmation")

    assert data["status"] == "success"
    assert draft["status"] == "DRAFT"
    assert draft["order_id"]
    assert draft["total"] == quote["total_price"]


def test_old_quote_confirmation_cannot_confirm_revised_quote(
    integration_client,
):
    """Không cho phép xác nhận báo giá cũ sau khi đã thay đổi."""
    conversation_id = "task13-7-stale-quote-001"

    first = post_message(
        integration_client,
        "Báo giá AO0839 màu trắng size M 2 cái",
        "task13-7-stale-first-001",
        conversation_id,
    ).json()

    old_quote = component_data(first, "quotation_card")

    revised = post_message(
        integration_client,
        "Đổi sang màu trắng size L, số lượng 4",
        "task13-7-stale-revised-001",
        conversation_id,
    ).json()

    new_quote = component_data(revised, "quotation_card")

    assert new_quote["quote_id"] != old_quote["quote_id"]

    stale_confirmation = post_message(
        integration_client,
        old_quote["confirmation_message"],
        "task13-7-stale-confirm-001",
        conversation_id,
    )

    assert stale_confirmation.status_code == 200

    stale_data = stale_confirmation.json()

    assert stale_data["status"] == "need_more_info"

    assert not any(
        item["type"] == "order_confirmation"
        for item in stale_data["ui_components"]
    )


def test_quote_state_is_isolated_between_conversations(integration_client):
    """Không sử dụng báo giá của cuộc hội thoại khác."""
    first = post_message(
        integration_client,
        "Báo giá AO0839 màu trắng size M 2 cái",
        "task13-7-isolation-quote-001",
        "task13-7-customer-conversation-A",
    ).json()

    quote = component_data(first, "quotation_card")

    other_conversation = post_message(
        integration_client,
        quote["confirmation_message"],
        "task13-7-isolation-confirm-001",
        "task13-7-customer-conversation-B",
    )

    assert other_conversation.status_code == 200

    data = other_conversation.json()

    assert data["status"] == "need_more_info"

    assert not any(
        item["type"] == "order_confirmation"
        for item in data["ui_components"]
    )


# ============================================================
# NHÓM 4 - CHUYỂN TIẾP VÀ LUỒNG BÁN HÀNG END-TO-END
# Nhiệm vụ 1, 3, 4, 7
# ============================================================

def test_end_to_end_product_to_size_to_quote_to_draft_order(
    integration_client,
):
    """Kiểm tra luồng sản phẩm -> size -> báo giá -> đơn nháp."""
    conversation_id = "task13-7-e2e-customer-001"

    # Bước 1: Khách hỏi thông tin sản phẩm.
    product_response = post_message(
        integration_client,
        "AO0839 giá bao nhiêu?",
        "task13-7-e2e-001",
        conversation_id,
    )

    assert product_response.status_code == 200

    product_data = product_response.json()

    assert product_data["intent"] == "product_info"

    assert (
        component_data(product_data, "product_card")["code"]
        == "AO0839"
    )

    # Bước 2: Khách tiếp tục hỏi size.
    size_response = post_message(
        integration_client,
        "AO0839 mình cao 165cm nặng 55kg, ngực 86cm eo 68cm",
        "task13-7-e2e-002",
        conversation_id,
        history=[
            {
                "role": "user",
                "content": "AO0839 giá bao nhiêu?",
            },
            {
                "role": "assistant",
                "content": product_data["reply_text"],
            },
        ],
    )

    assert size_response.status_code == 200

    size_data = size_response.json()

    assert size_data["intent"] == "size_advice"

    assert (
        component_data(size_data, "size_result")["product_code"]
        == "AO0839"
    )

    # Bước 3: Khách yêu cầu báo giá.
    quote_response = post_message(
        integration_client,
        "Báo giá AO0839 màu trắng size S 2 cái",
        "task13-7-e2e-003",
        conversation_id,
        history=[
            {
                "role": "user",
                "content": "AO0839 giá bao nhiêu?",
            },
            {
                "role": "assistant",
                "content": product_data["reply_text"],
            },
            {
                "role": "user",
                "content": (
                    "AO0839 mình cao 165cm nặng 55kg, "
                    "ngực 86cm eo 68cm"
                ),
            },
            {
                "role": "assistant",
                "content": size_data["reply_text"],
            },
        ],
    )

    assert quote_response.status_code == 200

    quote_data = quote_response.json()

    quote = component_data(quote_data, "quotation_card")

    assert quote["product_code"] == "AO0839"
    assert quote["size"] == "S"
    assert quote["quantity"] == 2

    # Bước 4: Khách xác nhận để tạo đơn nháp.
    draft_response = post_message(
        integration_client,
        quote["confirmation_message"],
        "task13-7-e2e-004",
        conversation_id,
        history=[
            {
                "role": "user",
                "content": "Báo giá AO0839 màu trắng size S 2 cái",
            },
            {
                "role": "assistant",
                "content": quote_data["reply_text"],
            },
        ],
    )

    assert draft_response.status_code == 200

    draft_data = draft_response.json()

    draft = component_data(
        draft_data,
        "order_confirmation",
    )

    assert draft_data["status"] == "success"
    assert draft["status"] == "DRAFT"
    assert draft["product_code"] == quote["product_code"]
    assert draft["quantity"] == quote["quantity"]
    assert draft["total"] == quote["total_price"]


# ============================================================
# NHÓM 5 - CRM LITE VÀ HỒ SƠ KHÁCH HÀNG
# Nhiệm vụ 3
# ============================================================

def test_crm_records_confirmed_profile_and_resumes_customer_context(
    tmp_path,
):
    """Lưu thông tin khách hàng đã xác nhận và khôi phục hồ sơ."""
    crm = CRMService(Path(tmp_path) / "task13_7_crm.json")

    identity = Identity(
        customer_id=1306,
        session_id="task13-7-session-001",
        conversation_id="task13-7-crm-conversation-001",
    )

    request = OrchestrateRequest(
        request_id="task13-7-crm-request-001",
        conversation_id=identity.conversation_id,
        message="Mình thích màu trắng và quan tâm AO0474.",
    )

    response = OrchestrateResponse(
        request_id=request.request_id,
        reply_text="Dạ em đã ghi nhận thông tin chị xác nhận.",
        intent="product_info",
        status="success",
    )

    update = ConfirmedUpdate(
        confirmed=True,
        source="customer",
        interests=["AO0474"],
        confirmed_preferences={
            "preferred_colors": ["trắng"],
        },
    )

    assert crm.record(
        identity,
        request,
        response,
        update=update,
    ) is True

    resumed = crm.resume(identity)

    assert resumed is not None
    assert resumed["interests"] == ["AO0474"]

    assert (
        resumed["confirmed_preferences"]["preferred_colors"]
        == ["trắng"]
    )

    assert "customer_id" not in resumed
    assert "phone" not in resumed
    assert "email" not in resumed


def test_crm_records_quotation_and_draft_order_events_from_api(
    integration_client,
    tmp_path,
):
    """Lưu sự kiện báo giá và đơn nháp vào CRM."""
    crm = CRMService(
        Path(tmp_path) / "task13_7_commerce.json"
    )

    conversation_id = "task13-7-crm-commerce-001"

    identity = Identity(
        customer_id=1307,
        session_id="task13-7-session-commerce",
        conversation_id=conversation_id,
    )

    # Tạo báo giá.
    quote_payload = request_payload(
        "Báo giá AO0839 màu trắng size M 2 cái",
        "task13-7-crm-quote-001",
        conversation_id,
    )

    quote_http = integration_client.post(
        API_URL,
        json=quote_payload,
    )

    assert quote_http.status_code == 200

    quote_response = OrchestrateResponse.model_validate(
        quote_http.json()
    )

    quote_request = OrchestrateRequest.model_validate(
        quote_payload
    )

    assert crm.record(
        identity,
        quote_request,
        quote_response,
    ) is True

    quote_card = component_data(
        quote_http.json(),
        "quotation_card",
    )

    # Tạo đơn nháp.
    draft_payload = request_payload(
        quote_card["confirmation_message"],
        "task13-7-crm-draft-001",
        conversation_id,
    )

    draft_http = integration_client.post(
        API_URL,
        json=draft_payload,
    )

    assert draft_http.status_code == 200

    draft_response = OrchestrateResponse.model_validate(
        draft_http.json()
    )

    draft_request = OrchestrateRequest.model_validate(
        draft_payload
    )

    assert crm.record(
        identity,
        draft_request,
        draft_response,
    ) is True

    # Khôi phục lịch sử thương mại.
    resumed = crm.resume(identity)

    assert resumed is not None

    events = resumed["recent_commerce_history"]

    assert len(events) == 2

    assert events[0]["product_code"] == "AO0839"
    assert events[0]["quote_status"] == "PENDING_CONFIRMATION"

    assert events[1]["product_code"] == "AO0839"
    assert events[1]["order_status"] == "DRAFT"


def test_crm_does_not_save_unconfirmed_temporary_entities(tmp_path):
    """Không tự lưu entity tạm thành sở thích khách hàng."""
    crm = CRMService(
        Path(tmp_path) / "task13_7_unconfirmed.json"
    )

    identity = Identity(
        customer_id=1308,
        session_id="task13-7-session-unconfirmed",
        conversation_id="task13-7-crm-unconfirmed-001",
    )

    request = OrchestrateRequest(
        request_id="task13-7-crm-unconfirmed-request",
        conversation_id=identity.conversation_id,
        message="Mình đang xem áo AO0474 màu trắng size M.",
    )

    response = OrchestrateResponse(
        request_id=request.request_id,
        reply_text="Dạ em hỗ trợ chị.",
        intent="product_info",
        status="success",
        entities={
            "product_code": "AO0474",
            "color": "trắng",
            "size": "M",
        },
    )

    assert crm.record(
        identity,
        request,
        response,
    ) is True

    resumed = crm.resume(identity)

    assert resumed is not None
    assert resumed["interests"] == []
    assert resumed["confirmed_preferences"] == {}


def test_crm_customer_profiles_are_isolated_by_identity(tmp_path):
    """Không sử dụng nhầm hồ sơ giữa hai khách hàng."""
    crm = CRMService(
        Path(tmp_path) / "task13_7_isolation.json"
    )

    first = Identity(
        customer_id=1309,
        session_id="task13-7-session-a",
        conversation_id="task13-7-crm-a",
    )

    second = Identity(
        customer_id=1310,
        session_id="task13-7-session-b",
        conversation_id="task13-7-crm-b",
    )

    request = OrchestrateRequest(
        request_id="task13-7-crm-isolation-request",
        conversation_id=first.conversation_id,
        message="Mình thích màu đen.",
    )

    response = OrchestrateResponse(
        request_id=request.request_id,
        reply_text="Dạ em ghi nhận.",
        intent="product_info",
        status="success",
    )

    update = ConfirmedUpdate(
        confirmed=True,
        source="customer",
        confirmed_preferences={
            "preferred_colors": ["đen"],
        },
    )

    assert crm.record(
        first,
        request,
        response,
        update=update,
    ) is True

    assert (
        crm.resume(first)["confirmed_preferences"]["preferred_colors"]
        == ["đen"]
    )

    assert crm.resume(second) is None


# ============================================================
# NHÓM 6 - THIẾU DỮ LIỆU VÀ THÔNG TIN KHÔNG HỢP LỆ
# Nhiệm vụ 2, 5
# ============================================================

def test_invalid_context_product_price_is_rejected_by_api(
    integration_client,
):
    """Từ chối context có giá sản phẩm sai kiểu dữ liệu."""
    response = post_message(
        integration_client,
        "Mẫu này giá bao nhiêu?",
        "task13-7-invalid-context-001",
        context={
            "product": {
                "code": "D01",
                "price": "không phải số",
            }
        },
    )

    assert response.status_code == 422

    data = response.json()

    assert data["status"] == "error"
    assert data["error"]["code"] == "INVALID_REQUEST"


def test_invalid_request_id_is_rejected(integration_client):
    """Kiểm tra request_id không hợp lệ."""
    response = post_message(
        integration_client,
        "AO0839 giá bao nhiêu?",
        "invalid request id with spaces",
    )

    assert response.status_code == 422

    assert (
        response.json()["error"]["code"]
        == "INVALID_REQUEST"
    )


def test_request_id_header_must_match_request_body(integration_client):
    """Kiểm tra request_id ở header và body phải thống nhất."""
    payload = request_payload(
        "AO0839 giá bao nhiêu?",
        "task13-7-header-body-001",
    )

    response = integration_client.post(
        API_URL,
        json=payload,
        headers={
            "X-Request-ID": "different-request-id",
        },
    )

    assert response.status_code == 422

    assert (
        response.json()["error"]["code"]
        == "REQUEST_ID_MISMATCH"
    )


# ============================================================
# NHÓM 7 - KIỂM TRA TÍNH THỐNG NHẤT RESPONSE API
# Nhiệm vụ 2, 6
# ============================================================

def test_response_contract_is_consistent_for_success_and_missing_data(
    integration_client,
):
    """Response thành công và thiếu dữ liệu cùng cấu trúc API."""
    cases = [
        (
            "AO0839 giá bao nhiêu?",
            "task13-7-contract-success-001",
        ),
        (
            "Báo giá giúp mình",
            "task13-7-contract-missing-001",
        ),
    ]

    for message, request_id in cases:
        response = post_message(
            integration_client,
            message,
            request_id,
        )

        assert response.status_code == 200

        data = response.json()

        assert_response_contract(data, request_id)

def test_api_persists_crm_profile_after_successful_request(integration_client):
    """API tự lưu hồ sơ CRM Lite sau một lượt tư vấn."""
    response = post_message(
        integration_client,
        "Xin chào",
        "task13-crm-persist-001",
        conversation_id="task13-crm-persist",
    )

    assert response.status_code == 200

    crm_path = (
        integration_client.app.state.settings.crm_lite_path
    )
    assert crm_path.exists()

    from app.modules.crm_lite.storage import JsonStore

    database = JsonStore(crm_path).read()

    assert len(database.profiles) == 1
    profile = database.profiles[0]
    assert profile.conversation_history
    assert profile.conversation_history[-1].request_id == "task13-crm-persist-001"

def test_api_persists_multiple_interactions_in_same_crm_profile(integration_client):
    """Hai request cùng hội thoại được lưu vào một hồ sơ CRM."""
    conversation_id = "task13-crm-multi"

    first = post_message(
        integration_client,
        "Xin chào",
        "task13-crm-multi-001",
        conversation_id=conversation_id,
    )
    second = post_message(
        integration_client,
        "Tôi muốn tìm sản phẩm",
        "task13-crm-multi-002",
        conversation_id=conversation_id,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    from app.modules.crm_lite.storage import JsonStore

    crm_path = integration_client.app.state.settings.crm_lite_path
    database = JsonStore(crm_path).read()

    assert len(database.profiles) == 1

    profile = database.profiles[0]
    assert len(profile.conversation_history) == 2
    assert [
        item.request_id for item in profile.conversation_history
    ] == [
        "task13-crm-multi-001",
        "task13-crm-multi-002",
    ]

def test_api_can_resume_persisted_crm_context(integration_client):
    """CRM Lite khôi phục được ngữ cảnh sau nhiều lượt tư vấn."""
    from app.modules.crm_lite import CRMService, Identity

    conversation_id = "task13-crm-resume"

    post_message(
        integration_client,
        "Xin chào",
        "task13-crm-resume-001",
        conversation_id=conversation_id,
    )

    post_message(
        integration_client,
        "Tôi muốn tìm sản phẩm",
        "task13-crm-resume-002",
        conversation_id=conversation_id,
    )

    crm_path = integration_client.app.state.settings.crm_lite_path
    service = CRMService(crm_path)

    identity = Identity(
        customer_id=f"guest_{conversation_id}",
        session_id=conversation_id,
        conversation_id=conversation_id,
    )

    context = service.resume(identity)

    assert context is not None
    assert "last_intent" in context
    assert "last_interaction_at" in context
    assert isinstance(context["recent_commerce_history"], list)


def test_live_llm_receives_resumed_crm_context_with_pii_masked(tmp_path):
    """CRM context được khôi phục vào live prompt và PII phải được che."""
    import httpx

    from .conftest import FakeLLM, completion, live_settings
    from app.llm import LLMClient
    from app.pipeline import Orchestrator

    conversation_id = "task13-live-crm-context-001"

    crm = CRMService(Path(tmp_path) / "live_crm.json")

    identity = Identity(
        customer_id=f"guest_{conversation_id}",
        session_id=conversation_id,
        conversation_id=conversation_id,
    )

    # Seed dữ liệu CRM bằng đúng cơ chế ghi nhận của hệ thống.
    seed_request = OrchestrateRequest(
        request_id="task13-live-crm-seed-001",
        conversation_id=conversation_id,
        message="Tôi thích đầm dự tiệc. Liên hệ 0901234567 hoặc khach@example.com.",
    )

    seed_response = OrchestrateResponse(
        request_id=seed_request.request_id,
        reply_text="Đã ghi nhận.",
        intent="product_info",
        status="success",
    )

    update = ConfirmedUpdate(
        confirmed=True,
        source="customer",
        interests=["đầm dự tiệc"],
        purchase_needs=[
            "Liên hệ 0901234567 hoặc khach@example.com"
        ],
    )

    assert crm.record(
        identity,
        seed_request,
        seed_response,
        update=update,
    ) is True

    # Khởi tạo LLM live giả lập và gắn CRM vào Orchestrator.
    fake = FakeLLM(
        completion("Dạ em có thể tư vấn mẫu D01 ạ.")
    )

    settings = live_settings()
    http = httpx.AsyncClient(
        transport=httpx.MockTransport(fake.handler)
    )

    orchestrator = Orchestrator(
        settings,
        LLMClient(settings, http),
        crm_service=crm,
    )

    # Xác nhận context CRM được đưa vào request gửi LLM.
    import asyncio

    request = OrchestrateRequest(
        request_id="task13-live-crm-request-001",
        conversation_id=conversation_id,
        message="Tôi có một câu hỏi",
        context={
            "product": {
                "code": "D01",
                "name": "Đầm D01",
                "price": 550000,
                "in_stock": True,
                "colors": ["đỏ", "đen"],
                "sizes": ["S", "M", "L"],
            }
        },
    )

    asyncio.run(orchestrator.handle(request))

    assert len(fake.calls) == 1

    messages = fake.calls[0]["messages"]
    system_text = "\n".join(
        str(message.get("content", ""))
        for message in messages
        if message.get("role") == "system"
    )

    assert "Ngữ cảnh CRM Lite" in system_text
    assert "đầm dự tiệc" in system_text
    assert "[PHONE]" in system_text
    assert "[EMAIL]" in system_text

    assert "0901234567" not in system_text
    assert "khach@example.com" not in system_text


# ============================================================
# END OF TASK 13.7 INTEGRATION TESTS
# ============================================================

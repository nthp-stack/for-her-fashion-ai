import asyncio
import logging

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import Settings
from app.main import create_app

PATH = "/v1/ai/orchestrate"
BODY = {"request_id": "test-1", "conversation_id": "test", "message": "Xin chào"}


@pytest.fixture
def client():
    with TestClient(create_app(Settings(_env_file=None))) as test_client:
        yield test_client


def test_health_and_docs(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert PATH in client.get("/openapi.json").json()["paths"]


def test_mock_response_and_request_id(client, caplog):
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        response = client.post(PATH, json=BODY, headers={"X-Request-ID": "test-1"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-1"
    assert response.json() == {
        "reply_text": "Dịch vụ AI đã nhận yêu cầu.",
        "ui_components": [],
        "handoff": False,
        "intent": "unknown",
        "tools_used": [],
    }
    assert "request_id=test-1 status=200 tokens=0 latency_ms=" in caplog.text


@pytest.mark.parametrize(
    "body",
    [
        {"request_id": "test-1", "conversation_id": "test"},
        {**BODY, "message": " "},
        {**BODY, "message": "a" * 2001},
        {**BODY, "message": "a" + " " * 2000},
        {**BODY, "history": [{"role": "user", "content": "Hi"}] * 7},
    ],
)
def test_invalid_request_never_calls_llm(client, monkeypatch, body):
    async def unexpected_call(*args):
        pytest.fail("Validation should run before the LLM")

    monkeypatch.setattr("app.main.complete", unexpected_call)
    response = client.post(PATH, json=body, headers={"X-Request-ID": "test-1"})
    assert response.status_code == 422
    assert response.headers["X-Request-ID"] == "test-1"
    assert "input" not in response.json()["detail"][0]


def test_service_key_and_mismatched_request_id():
    settings = Settings(_env_file=None, ai_service_key="test-key")
    with TestClient(create_app(settings)) as client:
        assert client.post(PATH, json=BODY).status_code == 401
        headers = {"X-Service-Key": "test-key", "X-Request-ID": "different"}
        response = client.post(PATH, json=BODY, headers=headers)
        assert response.status_code == 422
        assert response.headers["X-Request-ID"] == "different"
        response = client.post(PATH, json=BODY, headers={"X-Service-Key": "test-key"})
        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == "test-1"


def test_live_requires_configuration():
    with pytest.raises(ValidationError, match="Live mode requires"):
        Settings(_env_file=None, llm_mode="live")


def test_live_adapter_masks_pii_retries_and_handles_failure(monkeypatch, caplog):
    calls = []

    async def provider_request(url, *, headers, json):
        calls.append((url, headers, json))
        status = 200 if len(calls) == 2 else 503
        return httpx.Response(
            status,
            request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": "Đã nhận"}}], "usage": {"total_tokens": 12}},
        )

    async def post(self, url, *, headers, json):
        return await provider_request(url, headers=headers, json=json)

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    settings = Settings(
        _env_file=None, llm_mode="live", llm_base_url="https://example.invalid/v1",
        llm_model="test-model", llm_api_key="test-only", llm_retries=1,
    )
    body = {
        **BODY, "message": "Gọi 0901234567",
        "history": [{"role": "user", "content": "Email test@example.com"}],
        "context": {"address": "Synthetic address"},
    }
    with TestClient(create_app(settings)) as client, caplog.at_level(logging.INFO, logger="uvicorn.error"):
        response = client.post(PATH, json=body)
        fallback = client.post(PATH, json=body)
    assert response.status_code == 200
    assert response.json()["reply_text"] == "Đã nhận"
    assert fallback.status_code == 503
    assert len(calls) == 4
    url, headers, payload = calls[0]
    assert url == "https://example.invalid/v1/chat/completions"
    assert headers == {"Authorization": "Bearer test-only"}
    assert payload["messages"][-2]["content"] == "Email [EMAIL]"
    assert payload["messages"][-1]["content"] == "Gọi [PHONE]"
    assert "Synthetic address" not in str(payload)
    assert "tokens=12" in caplog.text
    assert "0901234567" not in caplog.text


def test_live_timeout(monkeypatch):
    async def slow_response(self, *args, **kwargs):
        await asyncio.sleep(10)
        pytest.fail("The upstream request should have been cancelled")

    monkeypatch.setattr(httpx.AsyncClient, "post", slow_response)
    settings = Settings(
        _env_file=None, llm_mode="live", llm_base_url="https://example.invalid/v1",
        llm_model="test-model", llm_api_key="test-only", llm_timeout_seconds=0.01,
    )
    with TestClient(create_app(settings)) as client:
        response = client.post(PATH, json=BODY)
    assert response.status_code == 503
    assert response.headers["X-Request-ID"] == "test-1"

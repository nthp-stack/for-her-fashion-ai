"""Hồi quy các đảm bảo của Task 7 (chuyển từ tests/test_service.py của Đặng Ngọc Anh Đức).

Thay đổi có chủ đích ở Task 8: mock trả câu tư vấn thay vì câu cố định; lỗi 422 dùng body chuẩn
{status, error.code, error.details.fields}; LLM lỗi trả 200 status=fallback thay cho 503.
"""
import asyncio
import logging

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app

from .conftest import live_settings, mock_settings

PATH = "/v1/ai/orchestrate"
BODY = {"request_id": "test-1", "conversation_id": "test", "message": "Xin chào"}


def test_health_and_docs(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/docs").status_code == 200
    assert PATH in client.get("/openapi.json").json()["paths"]


def test_mock_response_request_id_and_log(client, caplog):
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        response = client.post(PATH, json=BODY, headers={"X-Request-ID": "test-1"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-1"
    data = response.json()
    for key in ("reply_text", "ui_components", "handoff", "intent", "tools_used"):
        assert key in data
    assert data["intent"] == "greeting"
    assert "request_id=test-1 status=200" in caplog.text and "tokens=0" in caplog.text


@pytest.mark.parametrize("body", [
    {"request_id": "test-1", "conversation_id": "test"},
    {**BODY, "message": " "},
    {**BODY, "message": "a" * 2001},
    {**BODY, "message": "a" + " " * 2000},
    {**BODY, "history": [{"role": "user", "content": "Hi"}] * 7},
])
def test_invalid_request_never_calls_llm(client, monkeypatch, body):
    async def unexpected_call(*args, **kwargs):
        pytest.fail("Validation should run before the LLM")

    monkeypatch.setattr(client.app.state.orchestrator, "handle", unexpected_call)
    response = client.post(PATH, json=body, headers={"X-Request-ID": "test-1"})
    assert response.status_code == 422
    assert response.headers["X-Request-ID"] == "test-1"
    fields = response.json()["error"]["details"]["fields"]
    assert fields and "input" not in fields[0]


def test_service_key_and_mismatched_request_id():
    with TestClient(create_app(mock_settings(ai_service_key="test-key"))) as client:
        assert client.post(PATH, json=BODY).status_code == 401
        headers = {"X-Service-Key": "test-key", "X-Request-ID": "different"}
        response = client.post(PATH, json=BODY, headers=headers)
        assert response.status_code == 422
        assert response.headers["X-Request-ID"] == "different"
        response = client.post(PATH, json=BODY, headers={"X-Service-Key": "test-key"})
        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == "test-1"


def test_live_masks_pii_retries_and_keeps_secrets_out_of_logs(monkeypatch, caplog):
    calls = []

    async def post(self, url, *, headers, json):
        calls.append((url, headers, json))
        status = 200 if len(calls) == 2 else 503
        return httpx.Response(status, request=httpx.Request("POST", url),
                              json={"choices": [{"message": {"content": "Dạ em chào chị ạ."}}],
                                    "usage": {"total_tokens": 12}})

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    settings = live_settings(llm_base_url="https://example.invalid/v1", llm_api_key="test-only", llm_retries=1,
                             llm_backoff_base=0.01)
    body = {**BODY, "message": "Gọi 0901234567 hỏi chuyện gì đó",
            "history": [{"role": "user", "content": "Email test@example.com"}],
            "context": {"address": "Synthetic address"}}
    with TestClient(create_app(settings)) as client, caplog.at_level(logging.INFO, logger="uvicorn.error"):
        ok = client.post(PATH, json=body)
        failed = client.post(PATH, json=body)
    assert ok.status_code == 200 and ok.json()["reply_text"] == "Dạ em chào chị ạ."
    assert failed.status_code == 200 and failed.json()["status"] == "fallback"
    assert len(calls) == 4
    url, headers, payload = calls[0]
    assert url == "https://example.invalid/v1/chat/completions"
    assert headers == {"Authorization": "Bearer test-only"}
    assert payload["messages"][-2]["content"] == "Email [EMAIL]"
    assert "[PHONE]" in payload["messages"][-1]["content"]
    assert "Synthetic address" not in str(payload)
    assert "tokens=12" in caplog.text
    assert "0901234567" not in caplog.text and "test-only" not in caplog.text


def test_live_timeout_cancels_upstream(monkeypatch):
    async def slow_response(self, *args, **kwargs):
        await asyncio.sleep(10)
        pytest.fail("The upstream request should have been cancelled")

    monkeypatch.setattr(httpx.AsyncClient, "post", slow_response)
    with TestClient(create_app(live_settings(llm_timeout_seconds=0.01))) as client:
        response = client.post(PATH, json={**BODY, "message": "ừm để mình nghĩ"})
    assert response.status_code == 200
    assert response.json()["error"]["code"] == "LLM_TIMEOUT"
    assert response.headers["X-Request-ID"] == "test-1"

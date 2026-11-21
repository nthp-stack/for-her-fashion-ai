import json
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.llm import LLMClient
from app.main import app
from app.pipeline import Orchestrator

SCENARIOS = json.loads((Path(__file__).parent / "scenarios.json").read_text(encoding="utf-8"))


@pytest.fixture
def client(monkeypatch):
    for k in ("LLM_MODE", "AI_SERVICE_KEY", "LLM_BASE_URL", "LLM_MODEL", "LLM_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("LLM_MODE", "mock")
    get_settings.cache_clear()
    with TestClient(app) as c:
        yield c
    get_settings.cache_clear()


class FakeLLM:
    """Upstream giả lập: nhận danh sách phản hồi (dict JSON, int HTTP status, hoặc Exception)."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls: list[dict] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls.append(json.loads(request.content))
        r = self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]
        if isinstance(r, Exception):
            raise r
        if isinstance(r, int):
            return httpx.Response(r, json={"error": "x"})
        if isinstance(r, str):
            return httpx.Response(200, text=r)
        return httpx.Response(200, json=r)


def completion(text, tokens=120):
    return {"choices": [{"message": {"role": "assistant", "content": text}}], "usage": {"total_tokens": tokens}}


@pytest.fixture
def live(client):
    """Chuyển orchestrator sang live với upstream giả lập. Dùng: fake = live(FakeLLM(...), retries=0)."""
    def _make(fake: FakeLLM, retries=0, timeout=8.0):
        s = Settings(llm_mode="live", llm_base_url="https://llm.example.com/v1", llm_model="test-model",
                     llm_api_key="sk-test", llm_retries=retries, llm_timeout_seconds=timeout)
        http = httpx.AsyncClient(transport=httpx.MockTransport(fake.handler))
        client.app.state.orchestrator = Orchestrator(s, LLMClient(s, http))
        return fake
    return _make


def body(message, rid="t-1", **kw):
    return {"request_id": rid, "conversation_id": "conv-test", "message": message, **kw}

"""Kết nối LLM: mock và live qua API tương thích OpenAI.

Task 7 (Đặng Ngọc Anh Đức): timeout mỗi lần gọi, retry với 429/5xx, LLMUnavailable.
Task 8 v2 (theo review): provider chính + dự phòng, circuit breaker cho từng provider,
backoff mũ + jitter, phân loại lỗi rõ ràng; hủy tác vụ thì hủy luôn request đang gọi LLM.
"""
import asyncio
import random
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

import httpx

from app.breaker import CircuitBreaker
from app.config import Settings

RETRY_STATUS = {429, 500, 502, 503, 504}
MOCK_REPLY = "Dịch vụ AI đã nhận yêu cầu."


class LLMUnavailable(Exception):
    """Lỗi chung khi không lấy được câu trả lời từ LLM (giữ tên từ Task 7)."""

    code = "LLM_UNAVAILABLE"
    retryable = True


class LLMTimeout(LLMUnavailable):
    code = "LLM_TIMEOUT"


class LLMRateLimited(LLMUnavailable):
    code = "LLM_RATE_LIMITED"


class LLMUpstreamError(LLMUnavailable):
    code = "LLM_UPSTREAM_ERROR"


class LLMBadResponse(LLMUnavailable):
    code = "LLM_BAD_RESPONSE"
    retryable = False


class LLMContextTooLong(LLMUnavailable):
    code = "LLM_CONTEXT_TOO_LONG"
    retryable = False


class LLMCircuitOpen(LLMUnavailable):
    code = "LLM_CIRCUIT_OPEN"


@dataclass(frozen=True)
class Completion:
    text: str
    tokens: int | None = None
    provider: str = "mock"
    attempts: int = 1


@dataclass
class Provider:
    name: str
    base_url: str
    model: str
    api_key: str
    breaker: CircuitBreaker = field(repr=False)


def _is_context_error(response: httpx.Response) -> bool:
    body = response.text.lower()
    return any(k in body for k in ("context_length", "context length", "maximum context", "too many tokens",
                                   "token limit"))


class LLMClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None, *,
                 sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
                 rng: random.Random | None = None, clock: Callable[[], float] | None = None):
        self.settings = settings
        self.client = client
        self._sleep = sleep
        self._rng = rng or random.Random()
        breaker_kw = {"failure_rate": settings.cb_failure_rate, "min_requests": settings.cb_min_requests,
                      "window_seconds": settings.cb_window_seconds, "open_seconds": settings.cb_open_seconds}
        if clock is not None:
            breaker_kw["clock"] = clock
        self.providers: list[Provider] = []
        if settings.llm_mode == "live":
            key = settings.llm_api_key.get_secret_value()
            self.providers.append(Provider("primary", settings.llm_base_url, settings.llm_model, key,
                                           CircuitBreaker("primary", **breaker_kw)))
            if settings.has_fallback:
                self.providers.append(Provider(
                    "fallback", settings.llm_fallback_base_url, settings.llm_fallback_model,
                    settings.llm_fallback_api_key.get_secret_value() or key,
                    CircuitBreaker("fallback", **breaker_kw)))

    @property
    def is_live(self) -> bool:
        return self.settings.llm_mode == "live"

    def breaker_status(self) -> list[dict]:
        return [p.breaker.snapshot() for p in self.providers]

    def backoff(self, attempt: int) -> float:
        """base * 2^(attempt-1), giới hạn bởi max, nhân hệ số ngẫu nhiên 0,5–1."""
        s = self.settings
        raw = min(s.llm_backoff_max, s.llm_backoff_base * (2 ** (attempt - 1)))
        return raw * (0.5 + self._rng.random() / 2)

    async def complete(self, messages: list[dict[str, str]]) -> Completion:
        if not self.is_live:
            return Completion(MOCK_REPLY, tokens=0)
        assert self.client is not None, "HTTP client is not initialised"
        last: LLMUnavailable = LLMCircuitOpen("All providers are blocked by the circuit breaker")
        for provider in self.providers:
            if not provider.breaker.allow():
                continue
            try:
                result = await self._call(provider, messages)
            except LLMContextTooLong:
                provider.breaker.record(True)  # lỗi do request quá dài, provider vẫn khỏe
                raise
            except LLMUnavailable as exc:
                provider.breaker.record(False)
                last = exc
                continue
            provider.breaker.record(True)
            return result
        raise last

    async def _call(self, p: Provider, messages: list[dict[str, str]]) -> Completion:
        s = self.settings
        url = p.base_url.rstrip("/") + "/chat/completions"
        payload = {"model": p.model, "messages": messages,
                   "temperature": s.llm_temperature, "max_tokens": s.llm_max_tokens}
        last: LLMUnavailable = LLMUpstreamError(f"{p.name}: unavailable")
        for attempt in range(s.llm_retries + 1):
            if attempt:
                await self._sleep(self.backoff(attempt))
            try:
                async with asyncio.timeout(s.llm_timeout_seconds):
                    response = await self.client.post(
                        url, headers={"Authorization": f"Bearer {p.api_key}"}, json=payload)
            except (TimeoutError, httpx.TimeoutException):
                last = LLMTimeout(f"{p.name}: no response within {s.llm_timeout_seconds:g}s")
                continue
            except httpx.TransportError as exc:
                last = LLMUpstreamError(f"{p.name}: connection error {type(exc).__name__}")
                continue
            if response.status_code == 429:
                last = LLMRateLimited(f"{p.name}: HTTP 429")
                continue
            if response.status_code in RETRY_STATUS:
                last = LLMUpstreamError(f"{p.name}: HTTP {response.status_code}")
                continue
            if response.status_code in (400, 413) and _is_context_error(response):
                raise LLMContextTooLong(f"{p.name}: context window exceeded")
            if response.status_code >= 400:
                raise LLMUpstreamError(f"{p.name}: HTTP {response.status_code}")
            return self._parse(response, p.name, attempt + 1)
        raise last

    @staticmethod
    def _parse(response: httpx.Response, provider: str, attempts: int) -> Completion:
        try:
            payload = response.json()
            content = payload["choices"][0]["message"]["content"]
        except (ValueError, TypeError, KeyError, IndexError):
            raise LLMBadResponse("Unreadable LLM response") from None
        if not isinstance(content, str) or not content.strip():
            raise LLMBadResponse("Empty completion")
        usage = payload.get("usage")
        count = usage.get("total_tokens") if isinstance(usage, dict) else None
        tokens = count if type(count) is int and count >= 0 else None
        return Completion(content.strip(), tokens, provider, attempts)

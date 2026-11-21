"""Adapter LLM (kế thừa Task 7): mock và live qua API tương thích OpenAI.

Task 8 bổ sung: phân loại lỗi (timeout / upstream / phản hồi hỏng) để pipeline chọn
phương án dự phòng, cùng temperature và max_tokens.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass

import httpx

from .config import Settings

RETRY_STATUS = {429, 500, 502, 503, 504}
MOCK_REPLY = "Dịch vụ AI đã nhận yêu cầu."


class LLMError(Exception):
    code = "LLM_UNAVAILABLE"
    retryable = True


class LLMTimeout(LLMError):
    code = "LLM_TIMEOUT"


class LLMUpstreamError(LLMError):
    code = "LLM_UPSTREAM_ERROR"


class LLMBadResponse(LLMError):
    code = "LLM_BAD_RESPONSE"
    retryable = False


@dataclass
class LLMResult:
    text: str
    total_tokens: int | None = None
    attempts: int = 1


class LLMClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient | None = None):
        self.s = settings
        self.http = http

    @property
    def is_live(self) -> bool:
        return self.s.llm_mode == "live"

    async def complete(self, messages: list[dict]) -> LLMResult:
        if not self.is_live:
            return LLMResult(text=MOCK_REPLY, total_tokens=0)
        assert self.http is not None, "HTTP client chưa được khởi tạo"
        url = self.s.llm_base_url.rstrip("/") + "/chat/completions"
        payload = {"model": self.s.llm_model, "messages": messages,
                   "temperature": self.s.llm_temperature, "max_tokens": self.s.llm_max_tokens}
        headers = {"Authorization": f"Bearer {self.s.llm_api_key}"}
        last: LLMError = LLMError("LLM unavailable")
        for attempt in range(self.s.llm_retries + 1):
            if attempt:
                await asyncio.sleep(0.25 * attempt)
            try:
                resp = await asyncio.wait_for(
                    self.http.post(url, json=payload, headers=headers, timeout=self.s.llm_timeout_seconds),
                    timeout=self.s.llm_timeout_seconds)
            except (asyncio.TimeoutError, httpx.TimeoutException):
                last = LLMTimeout(f"LLM không phản hồi trong {self.s.llm_timeout_seconds:g}s")
                continue
            except httpx.TransportError as exc:
                last = LLMUpstreamError(f"Lỗi kết nối LLM: {type(exc).__name__}")
                continue
            if resp.status_code in RETRY_STATUS:
                last = LLMUpstreamError(f"LLM trả HTTP {resp.status_code}")
                continue
            if resp.status_code >= 400:
                raise LLMUpstreamError(f"LLM trả HTTP {resp.status_code}")
            return self._parse(resp, attempt + 1)
        raise last

    @staticmethod
    def _parse(resp: httpx.Response, attempts: int) -> LLMResult:
        try:
            body = resp.json()
            text = body["choices"][0]["message"]["content"]
        except Exception as exc:  # noqa: BLE001
            raise LLMBadResponse("Phản hồi LLM không đọc được") from exc
        if not isinstance(text, str) or not text.strip():
            raise LLMBadResponse("LLM trả nội dung rỗng")
        usage = body.get("usage") or {}
        tokens = usage.get("total_tokens")
        tokens = tokens if isinstance(tokens, int) and tokens >= 0 else None
        return LLMResult(text=text.strip(), total_tokens=tokens, attempts=attempts)

import asyncio
from dataclasses import dataclass

import httpx

from app.config import Settings


@dataclass(frozen=True)
class Completion:
    text: str
    tokens: int | None = None


class LLMUnavailable(Exception):
    pass


async def complete(
    settings: Settings, client: httpx.AsyncClient, messages: list[dict[str, str]]
) -> Completion:
    if settings.llm_mode == "mock":
        return Completion("Dịch vụ AI đã nhận yêu cầu.", tokens=0)

    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    for attempt in range(settings.llm_retries + 1):
        try:
            async with asyncio.timeout(settings.llm_timeout_seconds):
                response = await client.post(
                    url,
                    headers={"Authorization": f"Bearer {settings.llm_api_key.get_secret_value()}"},
                    json={"model": settings.llm_model, "messages": messages},
                )
                response.raise_for_status()
                payload = response.json()
            content = payload["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Empty completion")
            usage = payload.get("usage")
            count = usage.get("total_tokens") if isinstance(usage, dict) else None
            return Completion(content.strip(), count if type(count) is int and count >= 0 else None)
        except (httpx.TransportError, TimeoutError):
            pass
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code not in {429, 500, 502, 503, 504}:
                raise LLMUnavailable from None
        except (ValueError, TypeError, KeyError, IndexError):
            raise LLMUnavailable from None
        if attempt < settings.llm_retries:
            await asyncio.sleep(0.25 * (attempt + 1))
    raise LLMUnavailable

"""Đếm token và cắt ngữ cảnh theo ngân sách (review 2.1).

Mặc định dùng ước lượng bảo thủ, không cần tải dữ liệu bên ngoài: tiếng Việt có dấu
trung bình khoảng 2,5 ký tự / token với các tokenizer BPE phổ biến. Nếu cài tiktoken
và tải được bảng mã, đếm chính xác theo cl100k_base (tương thích OpenAI).
Ước lượng thiên về dư để không vượt context window của nhà cung cấp.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

CHARS_PER_TOKEN = 2.5
MESSAGE_OVERHEAD = 4  # token định dạng cho mỗi message (role, phân cách)

try:  # pragma: no cover - phụ thuộc môi trường
    import tiktoken

    _ENC = tiktoken.get_encoding("cl100k_base")
except Exception:  # noqa: BLE001 - không có thư viện hoặc không tải được bảng mã
    _ENC = None


def count_tokens(text: str) -> int:
    if not text:
        return 0
    if _ENC is not None:  # pragma: no cover
        return len(_ENC.encode(text))
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def count_messages(messages: list[dict]) -> int:
    return sum(count_tokens(m.get("content", "")) + MESSAGE_OVERHEAD for m in messages)


def tokenizer_name() -> str:
    return "tiktoken:cl100k_base" if _ENC is not None else "estimate:2.5chars"


@dataclass
class TrimResult:
    messages: list[dict]
    input_tokens: int
    dropped_turns: int
    within_budget: bool


def fit_messages(system: str, history: list[dict], user: dict, budget: int) -> TrimResult:
    """Sliding window: giữ system và tin nhắn hiện tại, bỏ dần lượt cũ nhất của history
    cho tới khi tổng token nằm trong ngân sách."""
    sys_msg = {"role": "system", "content": system}
    kept = list(history)
    dropped = 0
    while True:
        messages = [sys_msg, *kept, user]
        total = count_messages(messages)
        if total <= budget or not kept:
            return TrimResult(messages, total, dropped, total <= budget)
        kept.pop(0)
        dropped += 1

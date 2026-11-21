"""Thành phần Prompt tách riêng: system prompt, hướng dẫn theo tình huống, câu mẫu cố định."""
import json
from typing import Any

from .intents import instruction_for
from .system import LEAK_MARKERS, PROMPT_VERSION, SYSTEM_PROMPT

__all__ = ["PROMPT_VERSION", "LEAK_MARKERS", "build_messages"]


def build_messages(intent: str, verified: dict[str, Any], history: list[dict], message: str) -> list[dict]:
    """Ghép messages cho /chat/completions.

    system = quy tắc chung + hướng dẫn tình huống + DỮ LIỆU XÁC THỰC (JSON).
    Sau đó là lịch sử (đúng thứ tự) và tin nhắn hiện tại. Mọi nội dung đã che PII trước khi vào đây.
    """
    data = json.dumps(verified, ensure_ascii=False, indent=None) if verified else "(không có)"
    system = (f"{SYSTEM_PROMPT}\nHƯỚNG DẪN TÌNH HUỐNG ({intent}):\n{instruction_for(intent)}\n\n"
              f"DỮ LIỆU XÁC THỰC:\n{data}")
    return [{"role": "system", "content": system}, *history, {"role": "user", "content": message}]

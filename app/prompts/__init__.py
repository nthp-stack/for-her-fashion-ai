"""Thành phần Prompt tách riêng: system prompt, hướng dẫn theo tình huống, câu mẫu cố định."""
import json
from typing import Any

from app.prompts.intents import instruction_for
from app.prompts.system import LEAK_MARKERS, PROMPT_VERSION, SYSTEM_PROMPT

__all__ = ["PROMPT_VERSION", "LEAK_MARKERS", "build_system", "build_messages", "compact_verified"]


def build_system(intent: str, verified: dict[str, Any]) -> str:
    """Ghép quy tắc chung, hướng dẫn theo intent và dữ liệu xác thực."""
    data = json.dumps(verified, ensure_ascii=False, indent=None) if verified else "(không có)"
    instruction = instruction_for(intent)

    return (
        f"{SYSTEM_PROMPT}\n"
        f"HƯỚNG DẪN TÌNH HUỐNG ({intent}):\n"
        f"{instruction}\n\n"
        f"DỮ LIỆU XÁC THỰC:\n{data}"
    )


def compact_verified(verified: dict[str, Any], max_items: int = 3, max_chars: int = 600) -> dict[str, Any]:
    """Thu gọn dữ liệu xác thực khi vượt ngân sách token: giữ tối đa `max_items` sản phẩm/đoạn
    chính sách và cắt nội dung chính sách dài. Không làm thay đổi giá trị số (giá, tồn kho)."""
    out = dict(verified)
    if isinstance(out.get("products"), list):
        out["products"] = out["products"][:max_items]
    if isinstance(out.get("policies"), list):
        out["policies"] = [{**p, "content": p.get("content", "")[:max_chars]} for p in out["policies"][:max_items]]
    return out


def build_messages(intent: str, verified: dict[str, Any], history: list[dict], message: str) -> list[dict]:
    """Ghép messages cho /chat/completions.

    system = quy tắc chung + hướng dẫn tình huống + DỮ LIỆU XÁC THỰC (JSON).
    Sau đó là lịch sử (đúng thứ tự) và tin nhắn hiện tại. Mọi nội dung đã che PII trước khi vào đây.
    """
    return [{"role": "system", "content": build_system(intent, verified)}, *history, {"role": "user", "content": message}]

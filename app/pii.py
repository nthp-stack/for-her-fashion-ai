import re
from typing import Any, Protocol


class PIIMasker(Protocol):
    def mask(self, text: str) -> str: ...


class RegexPIIMasker:
    email = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
    phone = re.compile(r"(?<!\w)(?:\+84|0084|0)[ .-]?(?:[35789](?:[ .-]?\d){8})(?!\w)")

    def mask(self, text: str) -> str:
        return self.phone.sub("[PHONE]", self.email.sub("[EMAIL]", text))


def mask_obj(masker: PIIMasker, value: Any) -> Any:
    """Che PII trong mọi chuỗi của một cấu trúc dict/list (dùng cho dữ liệu context gửi lên LLM)."""
    if isinstance(value, str):
        return masker.mask(value)
    if isinstance(value, dict):
        return {k: mask_obj(masker, v) for k, v in value.items()}
    if isinstance(value, list):
        return [mask_obj(masker, v) for v in value]
    return value

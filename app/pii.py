import re
from typing import Protocol


class PIIMasker(Protocol):
    def mask(self, text: str) -> str: ...


class RegexPIIMasker:
    email = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.IGNORECASE)
    phone = re.compile(r"(?<!\w)(?:\+84|0084|0)[ .-]?(?:[35789](?:[ .-]?\d){8})(?!\w)")

    def mask(self, text: str) -> str:
        return self.phone.sub("[PHONE]", self.email.sub("[EMAIL]", text))

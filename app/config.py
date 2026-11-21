"""Cấu hình AI Service (kế thừa biến môi trường Task 7, bổ sung tham số Task 8)."""
from functools import lru_cache
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Task 7 ---
    llm_mode: Literal["mock", "live"] = "mock"
    llm_provider: Literal["openai-compatible"] = "openai-compatible"
    llm_base_url: str = ""
    llm_model: str = ""
    llm_api_key: str = ""
    llm_timeout_seconds: float = Field(8.0, gt=0)
    llm_retries: int = Field(0, ge=0, le=5)
    max_loops: int = Field(3, ge=1, le=10)
    ai_service_key: str = ""

    # --- Task 8 ---
    llm_temperature: float = Field(0.2, ge=0, le=1)
    llm_max_tokens: int = Field(400, ge=50, le=2000)
    output_guard_enabled: bool = True
    handoff_enabled: bool = True

    @model_validator(mode="after")
    def _check_live(self) -> "Settings":
        if self.llm_mode == "live":
            missing = [n for n in ("llm_base_url", "llm_model", "llm_api_key") if not getattr(self, n)]
            if missing:
                raise ValueError(f"LLM_MODE=live thiếu cấu hình: {', '.join(m.upper() for m in missing)}")
            u = urlparse(self.llm_base_url)
            if u.scheme != "https" or not u.netloc or u.username or u.password or u.query or u.fragment:
                raise ValueError("LLM_BASE_URL phải là HTTPS, không chứa thông tin đăng nhập, query hoặc fragment")
            if self.llm_base_url.rstrip("/").endswith("/chat/completions"):
                raise ValueError("LLM_BASE_URL không được lặp /chat/completions")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

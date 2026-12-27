from typing import Literal

from pydantic import Field, HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


def _check_https_base(value: str, name: str) -> None:
    url = HttpUrl(value)
    if url.scheme != "https" or url.username or url.password or url.query or url.fragment:
        raise ValueError(f"{name} must be an HTTPS API base URL without credentials, query or fragment")
    if value.rstrip("/").endswith("/chat/completions"):
        raise ValueError(f"{name} must not include /chat/completions")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True
    )

    # --- Task 7 ---
    llm_mode: Literal["mock", "live"] = "mock"
    llm_provider: Literal["openai-compatible"] = "openai-compatible"
    llm_base_url: str = ""
    llm_model: str = ""
    llm_api_key: SecretStr = SecretStr("")
    llm_timeout_seconds: float = Field(default=8, gt=0, allow_inf_nan=False)
    llm_retries: int = Field(default=0, ge=0, le=5)
    max_loops: int = Field(default=3, ge=1)
    ai_service_key: SecretStr = SecretStr("")

    # --- Task 8: sinh câu trả lời và kiểm duyệt ---
    llm_temperature: float = Field(default=0.2, ge=0, le=1)
    llm_max_tokens: int = Field(default=400, ge=50, le=2000)
    output_guard_enabled: bool = True
    handoff_enabled: bool = True

    # --- Task 8 v2 (theo review): token, failover, hủy yêu cầu ---
    llm_max_input_tokens: int = Field(default=3000, ge=500, le=200000)
    llm_backoff_base: float = Field(default=0.25, gt=0, le=10)
    llm_backoff_max: float = Field(default=2.0, gt=0, le=30)
    llm_fallback_base_url: str = ""
    llm_fallback_model: str = ""
    llm_fallback_api_key: SecretStr = SecretStr("")  # trống = dùng LLM_API_KEY
    cb_failure_rate: float = Field(default=0.15, gt=0, lt=1)
    cb_min_requests: int = Field(default=10, ge=1)
    cb_window_seconds: float = Field(default=60, gt=0)
    cb_open_seconds: float = Field(default=30, gt=0)
    disconnect_poll_seconds: float = Field(default=0.1, gt=0, le=2)

    # Task 9: dữ liệu mẫu chỉ bật chủ động trong môi trường PoC.
    sales_fixture_enabled: bool = False

    crm_lite_path: Path = Field(
    default_factory=lambda: Path.home() / ".for_her_fashion_ai" / "task13" / "crm_lite.json"
)

    @property
    def has_fallback(self) -> bool:
        return bool(self.llm_fallback_base_url and self.llm_fallback_model.strip())

    @model_validator(mode="after")
    def validate_live_settings(self):
        if self.llm_mode == "live":
            if not self.llm_base_url or not self.llm_model.strip() or not self.llm_api_key.get_secret_value().strip():
                raise ValueError("Live mode requires LLM_BASE_URL, LLM_MODEL and LLM_API_KEY")
            _check_https_base(self.llm_base_url, "LLM_BASE_URL")
            if bool(self.llm_fallback_base_url) != bool(self.llm_fallback_model.strip()):
                raise ValueError("Fallback provider requires both LLM_FALLBACK_BASE_URL and LLM_FALLBACK_MODEL")
            if self.llm_fallback_base_url:
                _check_https_base(self.llm_fallback_base_url, "LLM_FALLBACK_BASE_URL")
        return self

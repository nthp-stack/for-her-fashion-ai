from typing import Literal

from pydantic import Field, HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True
    )

    llm_mode: Literal["mock", "live"] = "mock"
    llm_provider: Literal["openai-compatible"] = "openai-compatible"
    llm_base_url: str = ""
    llm_model: str = ""
    llm_api_key: SecretStr = SecretStr("")
    llm_timeout_seconds: float = Field(default=8, gt=0, allow_inf_nan=False)
    llm_retries: int = Field(default=0, ge=0, le=5)
    max_loops: int = Field(default=3, ge=1)
    ai_service_key: SecretStr = SecretStr("")

    @model_validator(mode="after")
    def validate_live_settings(self):
        if self.llm_mode == "live":
            if not self.llm_base_url or not self.llm_model.strip() or not self.llm_api_key.get_secret_value().strip():
                raise ValueError("Live mode requires LLM_BASE_URL, LLM_MODEL and LLM_API_KEY")
            url = HttpUrl(self.llm_base_url)
            if url.scheme != "https" or url.username or url.password or url.query or url.fragment:
                raise ValueError("LLM_BASE_URL must be an HTTPS API base URL without credentials, query or fragment")
        return self

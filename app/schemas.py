"""Hợp đồng Request/Response thống nhất cho POST /v1/ai/orchestrate (Task 8).

Kế thừa schema Task 7: các trường cũ giữ nguyên tên và ý nghĩa, các trường mới
đều là tùy chọn hoặc có giá trị mặc định nên client Task 7 vẫn gọi được.
"""
from __future__ import annotations

import re
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
MAX_MESSAGE_CHARS = 2000
MAX_HISTORY = 6


# ---------------------------------------------------------------- Request ---
class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., max_length=MAX_MESSAGE_CHARS)

    @field_validator("content")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("content không được rỗng")
        return v


class VerifiedProduct(BaseModel):
    """Dữ liệu sản phẩm do Backend cung cấp – nguồn sự thật duy nhất về giá/tồn kho."""
    model_config = ConfigDict(extra="allow")
    code: str
    name: str | None = None
    price: int | None = Field(None, ge=0, description="Giá bán (VND)")
    in_stock: bool | None = None
    colors: list[str] = Field(default_factory=list)
    sizes: list[str] = Field(default_factory=list)
    url: str | None = None


class SizeRecommendation(BaseModel):
    """Kết quả Rule Engine của Backend (SizeRuleService)."""
    model_config = ConfigDict(extra="allow")
    product_code: str
    recommended_size: str | None = Field(None, description="null = số đo nằm ngoài bảng size")
    rule_applied: str | None = None
    in_stock: bool | None = None


class PolicyChunk(BaseModel):
    """Đoạn chính sách/FAQ đã xác thực (từ RAG hoặc Backend)."""
    model_config = ConfigDict(extra="allow")
    title: str
    content: str = Field(..., max_length=4000)
    source: str | None = None


class DraftOrder(BaseModel):
    """Đơn nháp do Backend tạo (OrderModule.createDraftOrder)."""
    model_config = ConfigDict(extra="allow")
    order_id: str | None = None
    status: Literal["DRAFT", "OUT_OF_STOCK", "FAILED"] = "DRAFT"
    product_code: str
    color: str | None = None
    size: str | None = None
    quantity: int = Field(1, ge=1)
    subtotal: int | None = Field(None, ge=0)
    shipping_fee: int | None = Field(None, ge=0)
    total: int | None = Field(None, ge=0)
    hold_minutes: int | None = None


class RequestContext(BaseModel):
    """Ngữ cảnh do NestJS gửi kèm. extra=allow để không phá vỡ payload Task 7 (vd. channel)."""
    model_config = ConfigDict(extra="allow")
    channel: str | None = None
    product: VerifiedProduct | None = None
    products: list[VerifiedProduct] = Field(default_factory=list, max_length=10)
    size_recommendation: SizeRecommendation | None = None
    policies: list[PolicyChunk] = Field(default_factory=list, max_length=5)
    draft_order: DraftOrder | None = None

    def has_verified_data(self) -> bool:
        return bool(self.product or self.products or self.size_recommendation
                    or self.policies or self.draft_order)


class OrchestrateRequest(BaseModel):
    request_id: str
    conversation_id: str
    message: str = Field(..., max_length=MAX_MESSAGE_CHARS)
    history: list[Turn] = Field(default_factory=list, max_length=MAX_HISTORY)
    context: RequestContext = Field(default_factory=RequestContext)

    @field_validator("request_id")
    @classmethod
    def _rid(cls, v: str) -> str:
        if not REQUEST_ID_RE.match(v):
            raise ValueError("request_id chỉ gồm A-Z a-z 0-9 . _ - (1–128 ký tự)")
        return v

    @field_validator("conversation_id")
    @classmethod
    def _cid(cls, v: str) -> str:
        v = v.strip()
        if not 1 <= len(v) <= 128:
            raise ValueError("conversation_id dài 1–128 ký tự sau khi trim")
        return v

    @field_validator("message")
    @classmethod
    def _msg(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message không được rỗng")
        return v


# --------------------------------------------------------------- Response ---
class Status(str, Enum):
    success = "success"                    # đã trả lời dựa trên dữ liệu xác thực
    need_more_info = "need_more_info"      # thiếu thông tin từ khách → hỏi lại
    need_backend_data = "need_backend_data"  # thiếu dữ liệu xác thực → Backend gọi tool rồi gọi lại
    out_of_scope = "out_of_scope"          # câu hỏi ngoài phạm vi thời trang
    rejected = "rejected"                  # nghi tiêm lệnh / yêu cầu vi phạm
    fallback = "fallback"                  # LLM lỗi/timeout hoặc đầu ra bị chặn → trả lời dự phòng
    error = "error"                        # lỗi request (401/422/500)


class Intent(str, Enum):
    greeting = "greeting"
    size_advice = "size_advice"
    product_info = "product_info"          # hỏi giá / tồn kho / màu / size còn
    product_search = "product_search"      # nhờ gợi ý sản phẩm
    order = "order"
    policy_faq = "policy_faq"
    out_of_scope = "out_of_scope"
    prompt_injection = "prompt_injection"
    unknown = "unknown"


class ToolCall(BaseModel):
    name: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class UIComponent(BaseModel):
    type: Literal["product_card", "size_result", "measurement_form", "order_confirmation",
                  "policy_source", "handoff_button", "quick_replies", "quotation_card"]
    data: dict[str, Any] = Field(default_factory=dict)


class ErrorInfo(BaseModel):
    code: str
    message: str
    retryable: bool = False
    details: dict[str, Any] = Field(default_factory=dict)


class ResponseMeta(BaseModel):
    mode: Literal["mock", "live"]
    prompt_version: str
    llm_called: bool = False
    tokens: int | None = None
    fallback_reason: str | None = None
    provider: str | None = None                       # primary / fallback (live)
    input_tokens: int | None = None                   # token đầu vào ước tính sau khi cắt
    history_trimmed: int = 0                          # số lượt lịch sử bị bỏ do vượt ngân sách
    sanitized: list[str] = Field(default_factory=list)  # dấu hiệu bất thường đã làm sạch


class OrchestrateResponse(BaseModel):
    # Trường Task 7 (giữ nguyên)
    reply_text: str
    ui_components: list[UIComponent] = Field(default_factory=list)
    handoff: bool = False
    intent: Intent = Intent.unknown
    tools_used: list[str] = Field(default_factory=list)
    # Trường bổ sung Task 8
    request_id: str | None = None
    status: Status = Status.success
    entities: dict[str, Any] = Field(default_factory=dict)
    missing_fields: list[str] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)
    error: ErrorInfo | None = None
    meta: ResponseMeta | None = None


class ErrorResponse(BaseModel):
    """Định dạng lỗi chuẩn (Task 5 §V.4) cho 401/422/500."""
    request_id: str | None = None
    status: Literal["error"] = "error"
    error: ErrorInfo
    handoff: bool = False

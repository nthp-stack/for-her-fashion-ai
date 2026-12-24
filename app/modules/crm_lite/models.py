"""DTO nội bộ của CRM Lite. Không thay đổi contract của /v1/ai/orchestrate."""
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (BaseModel, ConfigDict, Field, StrictBool, StrictInt, StringConstraints,
                      field_validator, model_validator)

from app.schemas import Intent, Status

Key = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
CustomerId = StrictInt | Annotated[str, StringConstraints(min_length=1, max_length=134, pattern=r"^\S+$")]
Amount = Annotated[StrictInt, Field(ge=0)]
Positive = Annotated[StrictInt, Field(gt=0)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Tags = Annotated[list[Text], Field(max_length=30)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, revalidate_instances="always")


class Identity(Model):
    """Các mã đã được bên gọi tin cậy kiểm tra, không dùng làm thông tin xác thực."""
    customer_id: CustomerId
    session_id: Key
    conversation_id: Key

    @model_validator(mode="after")
    def check_id(self):
        if isinstance(self.customer_id, int):
            if self.customer_id <= 0:
                raise ValueError("User.id phải dương")
        elif self.customer_id.startswith("guest_") and self.customer_id != "guest_" + self.conversation_id:
            raise ValueError("Guest chỉ có hiệu lực trong hội thoại đã cấp mã")
        return self


class PurchaseNeed(Model):
    """Một nhu cầu theo Task 13.3. Ngân sách là số nguyên VND."""
    category: Key
    occasion: Key | None = None
    budget_min: Amount | None = None
    budget_max: Amount | None = None
    status: Key | None = None

    @model_validator(mode="after")
    def check_budget(self):
        if self.budget_min is not None and self.budget_max is not None and self.budget_min > self.budget_max:
            raise ValueError("Ngân sách tối thiểu vượt tối đa")
        return self


Needs = Annotated[list[Text | PurchaseNeed], Field(max_length=30)]


class Preferences(Model):
    preferred_sizes: Tags | None = None
    preferred_colors: Tags | None = None
    materials: Tags | None = None
    styles: Tags | None = None
    size_code: Key | None = None
    max_price: Amount | None = None

    @model_validator(mode="after")
    def check_sizes(self):
        if self.size_code is not None and self.preferred_sizes is not None:
            raise ValueError("Chọn một trong hai cách gửi size yêu thích")
        return self


class Fields(Model):
    customer_name: Text | None = None
    phone: Annotated[str, StringConstraints(pattern=r"^\+?[0-9]{8,15}$")] | None = None
    email: Annotated[Text, Field(pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")] | None = None
    interests: Tags | None = None
    purchase_needs: Needs | None = None
    confirmed_preferences: Preferences | None = None


class ConfirmedUpdate(Fields):
    """Chỉ đưa vào đây các trường vừa được xác nhận rõ trong cùng lượt."""
    list_mode: Literal["replace", "append"] = "replace"
    confirmed: StrictBool
    source: Literal["customer", "backend"]

    @field_validator("confirmed")
    @classmethod
    def must_be_confirmed(cls, value):
        if not value:
            raise ValueError("Thông tin tạm chỉ thuộc Conversation Context")
        return value


class Commerce(Model):
    """Ảnh chụp một sự kiện. Không suy ra trạng thái tiếp theo từ lịch sử."""
    quote_id: Key | None = None
    quote_version: Positive | None = None
    quote_status: Literal["PENDING_CONFIRMATION", "CANCELLED", "OUT_OF_STOCK"] | None = None
    order_id: Positive | Key | None = None
    order_status: Literal["DRAFT", "OUT_OF_STOCK", "FAILED"] | None = None
    product_code: Key | None = None
    sku: Key | None = None
    color: Key | None = None
    size_code: Key | None = None
    quantity: Positive | None = None
    unit_price: Amount | None = None
    total_price: Amount | None = None
    subtotal: Amount | None = None
    discount_amount: Amount | None = None
    shipping_fee: Amount | None = None
    total: Amount | None = None
    currency: Key | None = None
    is_sample_data: StrictBool | None = None

    @model_validator(mode="after")
    def check_event(self):
        if bool(self.quote_status) == bool(self.order_status):
            raise ValueError("Cần đúng một loại sự kiện báo giá hoặc đơn nháp")
        if self.quote_status == "PENDING_CONFIRMATION" and not self.quote_id:
            raise ValueError("Thiếu mã báo giá")
        if self.order_status == "DRAFT" and self.order_id is None:
            raise ValueError("Thiếu mã đơn nháp")
        return self


class Interaction(Model):
    request_id: Key
    conversation_id: Key
    session_id: Key
    at: datetime
    current_intent: Intent
    status: Status
    conversation_summary: Text | None = None
    commerce: Commerce | None = None
    changed_fields: list[str] = Field(default_factory=list)
    source: Literal["customer", "backend"] | None = None


class Profile(Fields):
    customer_id: CustomerId
    interests: Tags = Field(default_factory=list)
    purchase_needs: Needs = Field(default_factory=list)
    confirmed_preferences: Preferences = Field(default_factory=Preferences)
    last_interaction_at: datetime
    conversation_history: list[Interaction] = Field(default_factory=list)

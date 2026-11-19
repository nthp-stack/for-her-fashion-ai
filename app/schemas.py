from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints

RequestID = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9._-]{1,128}$")]

def non_blank(text: str) -> str:
    value = text.strip()
    if not value:
        raise ValueError("Message must not be blank")
    return value


Message = Annotated[str, StringConstraints(min_length=1, max_length=2000), AfterValidator(non_blank)]


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: Message


class OrchestrateRequest(BaseModel):
    request_id: RequestID
    conversation_id: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]
    message: Message
    history: list[Turn] = Field(default_factory=list, max_length=6)
    context: dict[str, object] = Field(default_factory=dict)


class OrchestrateResponse(BaseModel):
    reply_text: str
    ui_components: list[dict[str, object]] = Field(default_factory=list)
    handoff: bool = False
    intent: Literal["unknown"] = "unknown"
    tools_used: list[str] = Field(default_factory=list)

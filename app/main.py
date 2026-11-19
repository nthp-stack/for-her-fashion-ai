import logging
import re
from contextlib import asynccontextmanager
from secrets import compare_digest
from time import perf_counter
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import Settings
from app.llm import LLMUnavailable, complete
from app.pii import PIIMasker, RegexPIIMasker
from app.schemas import OrchestrateRequest, OrchestrateResponse

logger = logging.getLogger("uvicorn.error")
request_id_pattern = re.compile(r"[a-zA-Z0-9._-]{1,128}")
system_prompt = (
    "Bạn đang chạy thử kết nối cho For Her Fashion. Hãy trả lời ngắn bằng tiếng Việt. "
    "Không xác nhận hoặc đưa ra giá, tồn kho, khuyến mãi hay trạng thái đơn hàng."
)


def create_app(settings: Settings | None = None, masker: PIIMasker | None = None) -> FastAPI:
    pii_masker = masker if masker is not None else RegexPIIMasker()

    @asynccontextmanager
    async def lifespan(service: FastAPI):
        service.state.settings = settings if settings is not None else Settings()
        async with httpx.AsyncClient(timeout=None) as client:
            service.state.client = client
            yield

    service = FastAPI(title="For Her Fashion AI Service", lifespan=lifespan)

    @service.middleware("http")
    async def track_request(request: Request, call_next):
        header = request.headers.get("X-Request-ID")
        request.state.request_id = header if header and request_id_pattern.fullmatch(header) else uuid4().hex
        request.state.tokens = None
        started = perf_counter()
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        if request.url.path == "/v1/ai/orchestrate":
            logger.info(
                "orchestrate request_id=%s status=%s tokens=%s latency_ms=%.2f",
                request.state.request_id, response.status_code, request.state.tokens,
                (perf_counter() - started) * 1000,
            )
        return response

    @service.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        errors = [{"loc": list(item["loc"]), "type": item["type"]} for item in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": errors})

    async def require_service_key(request: Request, x_service_key: str | None = Header(default=None)):
        expected = request.app.state.settings.ai_service_key.get_secret_value()
        if expected and not compare_digest(expected.encode(), (x_service_key or "").encode()):
            raise HTTPException(status_code=401, detail="Invalid service key")

    @service.get("/health")
    async def health():
        return {"status": "ok"}

    @service.post(
        "/v1/ai/orchestrate",
        response_model=OrchestrateResponse,
        dependencies=[Depends(require_service_key)],
        description="Provisional Backend-to-AI contract pending the shared Swagger specification.",
    )
    async def orchestrate(
        body: OrchestrateRequest, request: Request, x_request_id: str | None = Header(default=None)
    ):
        if x_request_id is not None and x_request_id != body.request_id:
            raise HTTPException(status_code=422, detail="X-Request-ID must match request_id")
        request.state.request_id = body.request_id
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend({"role": turn.role, "content": pii_masker.mask(turn.content)} for turn in body.history)
        messages.append({"role": "user", "content": pii_masker.mask(body.message)})
        try:
            result = await complete(request.app.state.settings, request.app.state.client, messages)
        except LLMUnavailable:
            raise HTTPException(status_code=503, detail="LLM unavailable") from None
        request.state.tokens = result.tokens
        return OrchestrateResponse(reply_text=pii_masker.mask(result.text))

    return service


app = create_app()

"""Điểm khởi chạy AI Service: route, vòng đời HTTP client, xác thực, request ID, log, lỗi chuẩn."""
from __future__ import annotations

import hmac
import logging
import time
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import Depends, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import Settings, get_settings
from .llm import LLMClient
from .pipeline import Orchestrator
from .prompts import PROMPT_VERSION
from .schemas import REQUEST_ID_RE, ErrorInfo, ErrorResponse, OrchestrateRequest, OrchestrateResponse

log = logging.getLogger("ai_service")
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    async with httpx.AsyncClient() as http:
        app.state.settings = settings
        app.state.orchestrator = Orchestrator(settings, LLMClient(settings, http))
        yield


app = FastAPI(title="For Her Fashion – AI Service", version="0.8.0", lifespan=lifespan)


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, details: dict | None = None):
        self.status, self.code, self.message, self.details = status, code, message, details or {}


def _error_json(request: Request, status: int, code: str, message: str, details: dict | None = None,
                retryable: bool = False) -> JSONResponse:
    body = ErrorResponse(request_id=request.state.request_id,
                         error=ErrorInfo(code=code, message=message, retryable=retryable, details=details or {}))
    return JSONResponse(status_code=status, content=body.model_dump())


@app.middleware("http")
async def request_context(request: Request, call_next):
    header_id = request.headers.get("x-request-id")
    request.state.request_id = header_id if header_id and REQUEST_ID_RE.match(header_id) else f"gen-{uuid.uuid4().hex[:16]}"
    request.state.tokens = None
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:  # noqa: BLE001 – lỗi ngoài dự kiến vẫn trả JSON chuẩn
        log.exception("unhandled request_id=%s", request.state.request_id)
        response = _error_json(request, 500, "INTERNAL_ERROR", "Lỗi hệ thống AI Service.", retryable=True)
    response.headers["X-Request-ID"] = request.state.request_id
    if request.url.path == "/v1/ai/orchestrate":
        log.info("orchestrate request_id=%s status=%s intent=%s ai_status=%s tokens=%s latency_ms=%.2f",
                 request.state.request_id, response.status_code, getattr(request.state, "intent", None),
                 getattr(request.state, "ai_status", None), request.state.tokens,
                 (time.perf_counter() - start) * 1000)
    return response


@app.exception_handler(ApiError)
async def _api_error(request: Request, exc: ApiError):
    return _error_json(request, exc.status, exc.code, exc.message, exc.details)


@app.exception_handler(RequestValidationError)
async def _validation_error(request: Request, exc: RequestValidationError):
    fields = [{"loc": list(e.get("loc", [])), "type": e.get("type"), "msg": e.get("msg")} for e in exc.errors()]
    return _error_json(request, 422, "INVALID_REQUEST", "Dữ liệu yêu cầu không hợp lệ.", {"fields": fields})


@app.exception_handler(StarletteHTTPException)
async def _http_error(request: Request, exc: StarletteHTTPException):
    return _error_json(request, exc.status_code, f"HTTP_{exc.status_code}", str(exc.detail))


def verify_service_key(x_service_key: str | None = Header(default=None),
                       settings: Settings = Depends(get_settings)) -> None:
    if settings.ai_service_key and not hmac.compare_digest(x_service_key or "", settings.ai_service_key):
        raise ApiError(401, "INVALID_SERVICE_KEY", "Invalid service key")


@app.get("/health")
async def health(request: Request):
    s: Settings = request.app.state.settings
    return {"status": "ok", "mode": s.llm_mode, "prompt_version": PROMPT_VERSION}


@app.post("/v1/ai/orchestrate", response_model=OrchestrateResponse, response_model_exclude_none=True,
          dependencies=[Depends(verify_service_key)],
          responses={401: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def orchestrate(body: OrchestrateRequest, request: Request,
                      x_request_id: str | None = Header(default=None)) -> OrchestrateResponse:
    if x_request_id is not None and x_request_id != body.request_id:
        raise ApiError(422, "REQUEST_ID_MISMATCH", "X-Request-ID không khớp request_id trong body.")
    request.state.request_id = body.request_id
    resp = await request.app.state.orchestrator.handle(body)
    request.state.intent, request.state.ai_status = resp.intent.value, resp.status.value
    request.state.tokens = resp.meta.tokens if resp.meta else None
    return resp

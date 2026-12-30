"""AI Service For Her Fashion.

Task 7 (Đặng Ngọc Anh Đức): create_app, xác thực X-Service-Key, request ID, log, Swagger.
Task 8 (Trần Hữu Lợi): bộ xử lý yêu cầu (app/pipeline.py), hợp đồng Response mở rộng, lỗi chuẩn.
Task 8 v2 (theo review Trần Phú Quốc): middleware ASGI thuần, hủy yêu cầu khi client ngắt,
/health báo trạng thái provider.
"""
import asyncio
import contextlib
import json
import logging
import re
import time
from contextlib import asynccontextmanager
from secrets import compare_digest
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.datastructures import MutableHeaders
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import Settings
from app.history_store import ChatHistoryStore
from app.llm import LLMClient
from app.modules.sales_assistant.service import SalesAssistant
from app.pii import PIIMasker, RegexPIIMasker
from app.pipeline import Orchestrator
from app.prompts import PROMPT_VERSION
from app.schemas import ErrorInfo, ErrorResponse, OrchestrateRequest, OrchestrateResponse
from app.modules.crm_lite import CRMService

logger = logging.getLogger("uvicorn.error")
request_id_pattern = re.compile(r"[a-zA-Z0-9._-]{1,128}")
ORCHESTRATE_PATH = "/v1/ai/orchestrate"


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, details: dict | None = None):
        self.status, self.code, self.message, self.details = status, code, message, details or {}


class ClientDisconnected(Exception):
    """NestJS đã ngắt kết nối trước khi có kết quả."""


async def run_until_disconnect(request: Request, coro, poll_seconds: float):
    """Chạy coro và theo dõi kết nối client; client ngắt thì hủy ngay, kéo theo hủy request tới LLM."""
    task = asyncio.ensure_future(coro)
    try:
        while True:
            done, _ = await asyncio.wait({task}, timeout=poll_seconds)
            if done:
                return task.result()
            if await request.is_disconnected():
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):
                    await task
                raise ClientDisconnected()
    finally:
        if not task.done():
            task.cancel()


def error_json(status: int, request_id: str | None, code: str, message: str,
               details: dict | None = None, retryable: bool = False) -> JSONResponse:
    body = ErrorResponse(request_id=request_id, error=ErrorInfo(
        code=code, message=message, retryable=retryable, details=details or {}))
    return JSONResponse(status_code=status, content=body.model_dump())


class RequestContextMiddleware:
    """Request ID, header X-Request-ID, log và lỗi 500 chuẩn.

    Dùng ASGI thuần thay cho @app.middleware("http") vì lớp đó che tín hiệu http.disconnect,
    làm request.is_disconnected() luôn False và không hủy được lời gọi LLM."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        state = scope.setdefault("state", {})
        header = dict(scope.get("headers") or []).get(b"x-request-id", b"").decode("latin-1")
        state["request_id"] = header if header and request_id_pattern.fullmatch(header) else uuid4().hex
        state["tokens"] = None
        started = time.perf_counter()
        status = {"code": 500, "started": False}

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status["code"], status["started"] = message["status"], True
                MutableHeaders(scope=message)["X-Request-ID"] = state["request_id"]
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception:  # noqa: BLE001 - lỗi ngoài dự kiến vẫn trả JSON chuẩn
            logger.exception("unhandled request_id=%s", state["request_id"])
            if not status["started"]:
                await error_json(500, state["request_id"], "INTERNAL_ERROR", "Lỗi hệ thống AI Service.",
                                 retryable=True)(scope, receive, send_wrapper)
        finally:
            if scope.get("path") == ORCHESTRATE_PATH:
                logger.info(
                    "orchestrate request_id=%s status=%s intent=%s ai_status=%s tokens=%s latency_ms=%.2f",
                    state["request_id"], status["code"], state.get("intent"), state.get("ai_status"),
                    state.get("tokens"), (time.perf_counter() - started) * 1000,
                )


def create_app(settings: Settings | None = None, masker: PIIMasker | None = None) -> FastAPI:
    pii_masker = masker if masker is not None else RegexPIIMasker()

    @asynccontextmanager
    async def lifespan(service: FastAPI):
        service.state.settings = settings if settings is not None else Settings()
        sales = SalesAssistant.from_fixture() if service.state.settings.sales_fixture_enabled else None
        crm_service = CRMService(service.state.settings.crm_lite_path)
        service.state.crm_service = crm_service
        service.state.history_store = ChatHistoryStore(
            service.state.settings.crm_lite_path.parent / "chat_history.db"
        )
        async with httpx.AsyncClient(timeout=None) as client:
            service.state.client = client
            service.state.orchestrator = Orchestrator(
                service.state.settings, LLMClient(service.state.settings, client), pii_masker, sales, crm_service)
            yield

    service = FastAPI(title="For Her Fashion AI Service", version="0.8.1", lifespan=lifespan)
    service.add_middleware(RequestContextMiddleware)
    service.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Request-ID", "X-Service-Key"],
)

    @service.exception_handler(ApiError)
    async def api_error(request: Request, exc: ApiError):
        return error_json(exc.status, request.state.request_id, exc.code, exc.message, exc.details)

    @service.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        fields = [{"loc": list(item["loc"]), "type": item["type"]} for item in exc.errors()]
        return error_json(422, request.state.request_id, "INVALID_REQUEST", "Dữ liệu yêu cầu không hợp lệ.",
                          {"fields": fields})

    @service.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        return error_json(exc.status_code, request.state.request_id, f"HTTP_{exc.status_code}", str(exc.detail))

    async def require_service_key(request: Request, x_service_key: str | None = Header(default=None)):
        expected = request.app.state.settings.ai_service_key.get_secret_value()
        if expected and not compare_digest(expected.encode(), (x_service_key or "").encode()):
            raise ApiError(401, "INVALID_SERVICE_KEY", "Invalid service key")

    @service.get("/health")
    async def health(request: Request):
        s: Settings = request.app.state.settings
        return {"status": "ok", "mode": s.llm_mode, "prompt_version": PROMPT_VERSION,
                "providers": request.app.state.orchestrator.llm.breaker_status()}

    @service.post(
        ORCHESTRATE_PATH,
        response_model=OrchestrateResponse,
        response_model_exclude_none=True,
        dependencies=[Depends(require_service_key)],
        responses={401: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 499: {"model": ErrorResponse},
                   500: {"model": ErrorResponse}},
        description="Backend-to-AI contract (Task 8). Xem docs/TASK8.md.",
    )
    async def orchestrate(body: OrchestrateRequest, request: Request,
                          x_request_id: str | None = Header(default=None)):
        if x_request_id is not None and x_request_id != body.request_id:
            raise ApiError(422, "REQUEST_ID_MISMATCH", "X-Request-ID must match request_id")
        request.state.request_id = body.request_id
        try:
            resp = await run_until_disconnect(request, request.app.state.orchestrator.handle(body),
                                              request.app.state.settings.disconnect_poll_seconds)
        except ClientDisconnected:
            request.state.ai_status = "client_disconnected"
            return error_json(499, body.request_id, "CLIENT_DISCONNECTED",
                              "Client đã ngắt kết nối, yêu cầu đã bị hủy.")
        request.state.intent, request.state.ai_status = resp.intent.value, resp.status.value
        request.state.tokens = resp.meta.tokens if resp.meta else None
        if hasattr(request.app.state, "history_store"):
            await asyncio.to_thread(
                request.app.state.history_store.append_turn,
                body.conversation_id,
                body.message,
                resp.model_dump(exclude_none=True),
            )
        return resp

    @service.post(
        "/v1/ai/orchestrate/stream",
        dependencies=[Depends(require_service_key)],
        description="SSE Streaming endpoint cho Chat UI.",
    )
    async def orchestrate_stream(body: OrchestrateRequest, request: Request,
                                 x_request_id: str | None = Header(default=None)):
        if x_request_id is not None and x_request_id != body.request_id:
            raise ApiError(422, "REQUEST_ID_MISMATCH", "X-Request-ID must match request_id")
        request.state.request_id = body.request_id
        resp = await run_until_disconnect(
            request,
            request.app.state.orchestrator.handle(body),
            request.app.state.settings.disconnect_poll_seconds,
        )
        payload = resp.model_dump(exclude_none=True)
        if hasattr(request.app.state, "history_store"):
            await asyncio.to_thread(
                request.app.state.history_store.append_turn,
                body.conversation_id,
                body.message,
                payload,
            )

        async def event_stream():
            words = (resp.reply_text or "").split(" ")
            for i, word in enumerate(words):
                if await request.is_disconnected():
                    return
                chunk = word if i == 0 else f" {word}"
                yield f"event: delta\ndata: {json.dumps({'text': chunk}, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.025)
            yield f"event: done\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @service.get(
        "/v1/ai/conversations/{conversation_id}/history",
        dependencies=[Depends(require_service_key)],
        description="Lấy lịch sử hội thoại đã lưu trong SQLite.",
    )
    async def get_conversation_history(conversation_id: str, request: Request):
        items = await asyncio.to_thread(request.app.state.history_store.get_history, conversation_id)
        return {"conversation_id": conversation_id, "messages": items}

    @service.delete(
        "/v1/ai/conversations/{conversation_id}/history",
        dependencies=[Depends(require_service_key)],
        description="Xóa lịch sử hội thoại theo conversation_id.",
    )
    async def clear_conversation_history(conversation_id: str, request: Request):
        await asyncio.to_thread(request.app.state.history_store.clear_history, conversation_id)
        return {"conversation_id": conversation_id, "cleared": True}

    return service


app = create_app()

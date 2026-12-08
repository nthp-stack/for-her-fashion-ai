# for-her-fashion-ai

AI Service cho For Her Fashion, chạy độc lập bằng FastAPI.

- Task 7 (Đặng Ngọc Anh Đức): nền tảng service, cấu hình, kết nối LLM, che PII.
- Task 8 (Trần Hữu Lợi): cơ chế xử lý yêu cầu AI – phân loại tình huống, hỏi lại khi thiếu thông tin,
  yêu cầu Backend cung cấp dữ liệu xác thực, Prompt, kiểm duyệt đầu ra, dự phòng khi LLM lỗi.
- Task 8 v2 (theo review của Trần Phú Quốc): kiểm soát token, provider dự phòng + circuit breaker,
  hủy yêu cầu khi client ngắt, làm sạch đầu vào chống tiêm lệnh ẩn.
- Task 10 (Trần Hữu Lợi): AI Product & Size Consultant – tra bảng size sản phẩm/danh mục, đề xuất size kèm giải thích, hỏi lại khi thiếu số đo, gợi ý mẫu theo số đo. Xem docs/task10/README.md.

## Cài và chạy

Yêu cầu Python 3.12 trở lên. Chạy các lệnh từ thư mục gốc của repo.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --port 8000
```

Trên Linux/macOS, dùng `source .venv/bin/activate` và `cp .env.example .env`.
Nếu PowerShell chặn kích hoạt, dùng `.\.venv\Scripts\python.exe` thay cho `python`.

Swagger ở http://127.0.0.1:8000/docs và OpenAPI ở http://127.0.0.1:8000/openapi.json.
Với Docker Compose v2.24 trở lên, chạy `docker compose up --build`.

## Thử AI Sales Assistant với dữ liệu mẫu

Đặt `SALES_FIXTURE_ENABLED=true` và `LLM_MODE=mock` trong `.env`, rồi khởi động lại.
Gọi `POST /v1/ai/orchestrate` với câu “AO0474 giá bao nhiêu?” hoặc
“So sánh AO0474 và AO0839, mẫu nào rẻ hơn?”. Xem [hướng dẫn Task 9](docs/task9/sales_assistant_poc.md)
để thử hội thoại và xem phạm vi kiểm chứng.

## Kiểm thử

```powershell
python -m pytest -q
python -m scripts.run_scenarios                       # 21 hội thoại mẫu → docs/scenario_results.md
python -m scripts.run_scenarios --url http://127.0.0.1:8000   # gọi service đang chạy (mock hoặc live)
```

| File test | Nội dung |
|---|---|
| `tests/test_task7_regression.py` | Đảm bảo của Task 7: validation trước LLM, X-Service-Key, X-Request-ID, che PII, log không lộ bí mật |
| `tests/test_service.py` | Hợp đồng Task 8, lỗi chuẩn, guard, live giả lập |
| `tests/test_scenarios.py` + `tests/scenarios.json` | 21 hội thoại mẫu – nhóm nghiệp vụ bổ sung trực tiếp vào JSON |
| `tests/test_review_v2.py` | Token, failover, circuit breaker, hủy yêu cầu, làm sạch đầu vào |

## Gọi thử

```powershell
curl.exe http://127.0.0.1:8000/health
'{"request_id":"demo-1","conversation_id":"demo","message":"Tu van size dam D01 giup chi"}' | curl.exe -i -H "Content-Type: application/json" -H "X-Request-ID: demo-1" --data-binary '@-' http://127.0.0.1:8000/v1/ai/orchestrate
```

Request: `request_id`, `conversation_id`, `message` (≤ 2.000 ký tự), `history` (≤ 6 lượt) và `context`
(dữ liệu xác thực từ Backend: `product`, `products`, `size_recommendation`, `policies`, `draft_order`).
Response giữ 5 trường Task 7 (`reply_text`, `ui_components`, `handoff`, `intent`, `tools_used`) và thêm
`status`, `entities`, `missing_fields`, `tool_calls`, `error`, `meta`. Khi `status = need_backend_data`,
NestJS gọi tool trong `tool_calls` rồi gửi lại kèm kết quả trong `context`. Chi tiết: [docs/TASK8.md](docs/TASK8.md).

## Cấu trúc

| File | Vai trò |
|---|---|
| `app/main.py` | `create_app`, route, middleware ASGI (request ID, log), X-Service-Key, lỗi chuẩn, hủy khi client ngắt |
| `app/config.py` | Biến môi trường Task 7 + Task 8, kiểm tra cấu hình live và provider dự phòng |
| `app/schemas.py` | Hợp đồng Request/Response, `context` dữ liệu xác thực, mã `status` |
| `app/pipeline.py` | Làm sạch → che PII → NLU → kiểm tra thông tin → cắt token → LLM → guard → dự phòng |
| `app/nlu.py` | Phân loại ý định, trích xuất số đo, mã sản phẩm, màu, size bằng luật |
| `app/prompts/` | `system.py` (quy tắc), `intents.py` (theo tình huống), `templates.py` (câu mẫu) |
| `app/guard.py` | Chặn giá, size, tồn kho, khuyến mãi không có trong dữ liệu; chặn rò rỉ prompt |
| `app/llm.py` | Mock/live, provider chính + dự phòng, backoff mũ + jitter, phân loại lỗi |
| `app/breaker.py` | Circuit breaker từng provider (lỗi > 15% thì chặn 30 giây) |
| `app/tokens.py` | Đếm token, cắt lịch sử theo ngân sách |
| `app/sanitize.py` | Bỏ ký tự vô hình/điều khiển, chặn token điều khiển mô hình |
| `app/pii.py` | Che email và số di động Việt Nam (`[EMAIL]`, `[PHONE]`) |

## Cấu hình

- `LLM_MODE=mock` là mặc định và không cần khóa. Chế độ live cần `LLM_BASE_URL` (HTTPS, gồm `/v1` nếu
  cần), `LLM_MODEL`, `LLM_API_KEY`. Provider dự phòng (tùy chọn): `LLM_FALLBACK_BASE_URL`,
  `LLM_FALLBACK_MODEL`, `LLM_FALLBACK_API_KEY` (trống thì dùng `LLM_API_KEY`).
- `LLM_TIMEOUT_SECONDS=8`, `LLM_RETRIES=0`; đề xuất production 6 giây, retry 1, gateway NestJS 30 giây.
- `LLM_MAX_INPUT_TOKENS=3000`: vượt thì bỏ lượt lịch sử cũ nhất.
- `CB_*`: ngưỡng circuit breaker. `AI_SERVICE_KEY` bật xác thực `X-Service-Key`.
- Khóa để trong biến môi trường hoặc `.env`. Chỉ dùng dữ liệu giả lập khi thử live. Che PII hiện
  chỉ gồm email và số di động.

## Lỗi thường gặp

401 `INVALID_SERVICE_KEY`: thiếu hoặc sai `X-Service-Key`. 422 `INVALID_REQUEST` / `REQUEST_ID_MISMATCH`:
kiểm tra schema và request ID. 499 `CLIENT_DISCONNECTED`: NestJS đã ngắt trước khi có kết quả.
LLM lỗi không trả 503 nữa mà trả 200 với `status = fallback` và `error.code` (`LLM_TIMEOUT`,
`LLM_RATE_LIMITED`, `LLM_UPSTREAM_ERROR`, `LLM_CONTEXT_TOO_LONG`, `LLM_CIRCUIT_OPEN`…); xem `/health`
để biết trạng thái circuit breaker.

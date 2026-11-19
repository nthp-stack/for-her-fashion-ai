# for-her-fashion-ai

AI Service mẫu cho For Her Fashion, chạy độc lập bằng FastAPI.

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
Nếu PowerShell chặn kích hoạt, dùng `.\.venv\Scripts\python.exe` thay cho `python`
trong lệnh cài, chạy và kiểm thử.

Swagger ở http://127.0.0.1:8000/docs và OpenAPI ở http://127.0.0.1:8000/openapi.json.
Với Docker Compose v2.24 trở lên, chạy `docker compose up --build`.

## Gọi thử

Windows PowerShell:

```powershell
curl.exe http://127.0.0.1:8000/health
'{"request_id":"demo-1","conversation_id":"demo","message":"Xin chao"}' | curl.exe -i -H "Content-Type: application/json" -H "X-Request-ID: demo-1" --data-binary '@-' http://127.0.0.1:8000/v1/ai/orchestrate
python -m pytest -q
```

Schema tạm dùng `request_id`, `conversation_id`, `message` (tối đa 2.000 ký tự),
`history` (tối đa 6 mục role/content) và `context`. Hai trường cuối mặc định trống.
Nếu có `X-Request-ID`, giá trị phải khớp `request_id`. Phản hồi mẫu có
`reply_text`, `ui_components`, `handoff`, `intent` và `tools_used`.

## Cấu hình

- `LLM_MODE=mock` là mặc định và không cần khóa. Để thử kết nối thật, chọn
  `live`, đặt `LLM_PROVIDER=openai-compatible`, `LLM_BASE_URL` (HTTPS, gồm
  tiền tố API do nhà cung cấp yêu cầu, ví dụ `/v1`), `LLM_MODEL` và `LLM_API_KEY`.
- `LLM_TIMEOUT_SECONDS=8` giới hạn mỗi lần gọi LLM và `LLM_RETRIES=0` mặc định
  tránh retry chồng với gateway. Ngân sách NestJS → FastAPI (Task 4 đề xuất
  15 giây, retry 1 lần) do NestJS quản lý. Tính tổng thời gian khi bật retry.
- `MAX_LOOPS=3` dành cho giai đoạn có tool calling. API mẫu chỉ gọi hoàn
  thành văn bản, chưa chạy tool. `AI_SERVICE_KEY` bật xác thực `X-Service-Key`
  khi được đặt. Chỉ chạy không khóa trong môi trường thử cục bộ.
- Khóa để trong biến môi trường hoặc `.env`. Chế độ live chỉ dùng dữ liệu giả
  lập trong PoC. Regex che email và số di động Việt Nam, với độ bao phủ giới
  hạn. Dịch vụ không chuyển `context` sang LLM.

`app/` chứa API, cấu hình, schema, kết nối LLM và bộ che PII. `tests/` chứa pytest.

Lỗi 401 thường do thiếu hoặc sai `X-Service-Key`. Lỗi 422 yêu cầu kiểm tra schema
và request ID. Với 503 ở chế độ live, kiểm tra URL, quyền dùng model, khóa và timeout.

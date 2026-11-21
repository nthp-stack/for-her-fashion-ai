<<<<<<< HEAD
# For Her Fashion – AI Service (Task 8)

AI Service Python/FastAPI tiếp nhận câu hỏi của khách, phân loại tình huống, hỏi lại khi thiếu thông tin,
yêu cầu Backend cung cấp dữ liệu xác thực và chỉ trả lời dựa trên dữ liệu đó. Kế thừa nền tảng Task 7.

## Chạy nhanh (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
$env:LLM_MODE = "mock"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

macOS/Linux: `python3 -m venv .venv && .venv/bin/python -m pip install -r requirements-dev.txt && LLM_MODE=mock .venv/bin/python -m uvicorn app.main:app --port 8000`

Swagger UI: http://127.0.0.1:8000/docs

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q                 # 44 ca: API, lỗi, guard, live giả lập, 21 hội thoại mẫu
.\.venv\Scripts\python.exe -m scripts.run_scenarios     # xuất docs/scenario_results.md
.\.venv\Scripts\python.exe -m scripts.run_scenarios --url http://127.0.0.1:8000   # gọi service đang chạy (mock hoặc live)
```

## Cấu trúc

| File | Vai trò |
|---|---|
| `app/main.py` | Route, request ID, xác thực `X-Service-Key`, log, lỗi chuẩn |
| `app/schemas.py` | Hợp đồng Request/Response, `context` dữ liệu xác thực, mã `status` |
| `app/pipeline.py` | Cơ chế xử lý: PII → NLU → kiểm tra thông tin → dữ liệu xác thực → sinh câu → guard → dự phòng |
| `app/nlu.py` | Phân loại ý định và trích xuất số đo, mã SP, màu, size bằng luật |
| `app/prompts/` | `system.py` (quy tắc), `intents.py` (hướng dẫn theo tình huống), `templates.py` (câu mẫu) |
| `app/guard.py` | Kiểm duyệt đầu ra LLM: giá, size, tồn kho, khuyến mãi, rò rỉ prompt |
| `app/llm.py` | Adapter mock/live OpenAI-compatible, timeout, retry, phân loại lỗi |
| `tests/scenarios.json` | Bộ hội thoại mẫu – nhóm nghiệp vụ có thể bổ sung trực tiếp |

Chi tiết hợp đồng và cách tích hợp NestJS: [docs/TASK8.md](docs/TASK8.md).
=======
# for-her-fashion-ai
>>>>>>> a6857fa6b5a955fa902db9340858f1e5ee781ae2

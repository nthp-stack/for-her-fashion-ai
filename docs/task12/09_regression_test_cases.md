# Danh sách Test Case Hồi quy & Kiểm thử Docker — Task 12.10

- **Người phụ trách chính:** Lê Nguyễn Ánh Nguyên
- **Người hỗ trợ:** Trần Hữu Lợi
- **Hạn hoàn thành:** 19/12/2026 (Ngày kiểm thử thực tế: 20/12/2026)
- **Nhánh / Commit kiểm thử:** `task11-quotation-order` / `d243a15`
- **Nhánh đối chiếu Docker prep:** `origin/task12-docker-integration-preparation` (`9b04142`)

## 1. Kiểm thử môi trường Docker & API cơ bản
| Mã TC | Hạng mục | Đầu vào / Thao tác | Kết quả mong đợi | Kết quả thực tế |
| :--- | :--- | :--- | :--- | :--- |
| **TC_1210_01** | Khởi động AI Service bằng Docker | `docker compose up -d --build`, `docker compose ps -a`, `docker compose logs --tail=120 ai` | Container `Up`, Uvicorn listen `0.0.0.0:8000`, map `127.0.0.1:8000->8000/tcp` | **Pass** (lần đầu lỗi pipe do Docker Desktop chưa bật; gọi ngay sau `up -d` đóng kết nối tạm thời do race condition) |
| **TC_1210_02** | Kiểm tra Swagger / OpenAPI | `GET http://127.0.0.1:8000/docs` | HTTP `200` | **Pass** (`DOCS_STATUS: 200`) |
| **TC_1210_03** | Kiểm tra `POST /v1/ai/orchestrate` (hợp lệ) | `request_id`, `conversation_id`, `message="Báo giá giúp chị 2 đầm D01 màu đỏ size M"`, UTF-8 | HTTP `200`, đúng schema, không lỗi `500` | **Pass (kèm ghi nhận)** — trả `need_more_info`, `mode: mock`, `intent: size_advice`, mojibake tiếng Việt khi đọc qua PowerShell |
| **TC_1210_03b** | Kiểm tra validate payload thiếu trường | Gửi camelCase `requestId`, thiếu `conversation_id` | Trả lỗi có cấu trúc `INVALID_REQUEST`, không `500` | **Pass** (`INVALID_REQUEST`, liệt kê `body.request_id` và `body.conversation_id`) |

## 2. Hồi quy chức năng (Local vs. Docker)
| Mã TC | Phạm vi | Bộ test thực thi | Baseline Local (`.venv`) | Đối chiếu Docker |
| :--- | :--- | :--- | :---: | :--- |
| **TC_1210_04** | Task 9 | `tests/test_task9_sales_assistant.py` | **28/28 passed** | N/A (image không chứa `tests/` & `pytest`) |
| **TC_1210_05** | Task 10 | `tests/test_task_10.py` | **35/35 passed** | N/A (image không chứa `tests/` & `pytest`) |
| **TC_1210_06** | Task 11 | `tests/test_task_11.py` + `tests/test_task11_quotation_order.py` | **73/73 passed** | N/A (image không chứa `tests/` & `pytest`) |

## 3. Đối chiếu & Lỗi sau đóng gói
| Mã TC | Nội dung | Mô tả | Kết quả mong đợi | Kết quả thực tế |
| :--- | :--- | :--- | :--- | :--- |
| **TC_1210_07** | Đối chiếu Local vs. Docker | So sánh kết quả test, status code, output API, encoding | Không lệch nghiệp vụ; ghi rõ giới hạn image & encoding | **Pass (có ghi nhận)** — lập `ENV-1210-01`, `PKG-1210-01/02/03` |
| **TC_1210_08** | Lỗi sau đóng gói | Rà `Dockerfile` (`python:3.12-slim`, `USER 10001`), `docker-compose.yml`, `data/`, UTF-8 | Ghi nhận rõ lỗi và chuyển người xử lý | **Pass** — bàn giao danh sách lỗi cho Trần Hữu Lợi |





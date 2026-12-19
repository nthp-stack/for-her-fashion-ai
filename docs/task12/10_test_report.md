# Báo cáo Kiểm thử Docker và Hồi quy Chức năng — Task 12.10

- **Người phụ trách chính:** Lê Nguyễn Ánh Nguyên
- **Người hỗ trợ:** Trần Hữu Lợi
- **Ngày kiểm thử:** 20/12/2026
- **Hạn hoàn thành:** 19/12/2026
- **Nhánh / Commit kiểm tra:** `task11-quotation-order` / `d243a15` (bàn giao `fc26a28`)
- **Nhánh đối chiếu Docker prep:** `origin/task12-docker-integration-preparation` (`9b04142`)
- **Image / Runtime:** `for-her-fashion-ai-ai:latest` (`python:3.12-slim`, `USER 10001`, `127.0.0.1:8000->8000/tcp`)

## 1. Kiểm tra AI Service khởi động được bằng Docker
- Build và khởi động qua `docker compose up -d --build` thành công; container `for-her-fashion-ai-ai-1` ở trạng thái `Up`, Uvicorn hoàn tất startup tại `0.0.0.0:8000` và map `127.0.0.1:8000->8000/tcp`.
- Lần đầu gặp lỗi pipe do Docker Desktop chưa bật; sau khi khởi động service, lần gọi ngay lập tức bị đóng kết nối tạm thời do race condition trước khi sẵn sàng.

## 2. Kiểm tra API `/docs`
- `GET http://127.0.0.1:8000/docs` trả **HTTP `200`**, xác nhận Swagger/OpenAPI hoạt động.

## 3. Kiểm tra endpoint `POST /v1/ai/orchestrate`
- **Case thiếu trường (`requestId`, thiếu `conversation_id`):** Trả lỗi có cấu trúc `INVALID_REQUEST`, liệt kê thiếu `body.request_id` và `body.conversation_id` (không lỗi `500`).
- **Case hợp lệ (`req-1210-01`):** Trả **HTTP `200`**, `status: "need_more_info"`, `handoff: false`, `meta.mode: "mock"`, `meta.prompt_version: "p8.1"`. Ghi nhận mojibake tiếng Việt khi đọc qua PowerShell `Invoke-RestMethod` và `intent: "size_advice"`.

## 4. Chạy lại bộ kiểm thử Task 9
- `tests/test_task9_sales_assistant.py` (`.venv`): **28/28 passed**.

## 5. Chạy lại bộ kiểm thử Task 10
- `tests/test_task_10.py` (`.venv`): **35/35 passed**.

## 6. Chạy lại bộ kiểm thử Task 11
- `tests/test_task_11.py` + `tests/test_task11_quotation_order.py` (`.venv`): **73/73 passed** (bao gồm từ chối/hủy, vô hiệu báo giá cũ, kiểm tra tồn).

## 7. Đối chiếu kết quả chạy trực tiếp và chạy bằng Docker
| Hạng mục | Chạy trực tiếp (`.venv`) | Chạy bằng Docker | Đối chiếu / Ghi chú |
| :--- | :---: | :---: | :--- |
| Task 9 | 28/28 passed | N/A | Image runtime không đóng gói `tests/` và `pytest` |
| Task 10 | 35/35 passed | N/A | Xác minh qua smoke test API trên container |
| Task 11 | 73/73 passed | N/A | Xác minh luồng báo giá/đơn hàng qua API |
| `GET /docs` | — | 200 OK | Đạt sau khi service hoàn tất readiness |
| `POST /v1/ai/orchestrate` | — | 200 OK (`need_more_info`) | Khớp schema; ghi nhận mojibake ở client & `intent: size_advice` |

## 8. Kiểm tra các lỗi phát sinh sau khi đóng gói
- **`ENV-1210-01` (Môi trường):** Docker Desktop tắt ở lần đầu; gọi API ngay sau `up -d` đóng kết nối tạm thời do race condition.
- **`PKG-1210-01` (Đóng gói):** Image `python:3.12-slim` không chứa `tests/`/`pytest`; `docker-compose.yml` thiếu `HEALTHCHECK`.
- **`PKG-1210-02` (Encoding):** Phản hồi tiếng Việt bị mojibake (`Dáº¡...`, `Đá»`) khi đọc qua PowerShell `Invoke-RestMethod`; cần rà `Content-Type` `charset=utf-8` và cách decode client.
- **`PKG-1210-03` (Nghiệp vụ/Mock):** Câu `"Báo giá giúp chị 2 đầm D01 màu đỏ size M"` trả `intent: "size_advice"`.

## 9. Ghi nhận kết quả kiểm thử và mã phiên bản được kiểm tra
- **Tổng hồi quy local (`.venv`, Python 3.11.9, pytest 8.3.5):** **136 passed, 1 warning** (`64.41s`, cảnh báo deprecation `anyio.abc.BlockingPortal` từ `starlette/testclient.py`).
- **Mã phiên bản:** Nhánh `task11-quotation-order`, commit kiểm thử `d243a15`, commit bàn giao `fc26a28`, image `for-her-fashion-ai-ai:latest`.
- **Log & tài liệu:** Lưu tại `docs/task12/logs/`; tài liệu bàn giao `docs/task12/09_regression_test_cases.md` và `docs/task12/10_test_report.md`. Không merge toàn bộ `origin/task12-docker-integration-preparation` (`9b04142`) để tránh xung đột.

## 10. Danh sách lỗi mới và chuyển người phụ trách xử lý
| Mã lỗi | Mức độ | Môi trường | Mô tả ngắn | Người phụ trách xử lý | Trạng thái |
| :--- | :---: | :--- | :--- | :--- | :---: |
| `PKG-1210-01` | Low | Docker | Image runtime thiếu `tests/`/`pytest`; `docker-compose.yml` thiếu `HEALTHCHECK` | Trần Hữu Lợi | Open |
| `PKG-1210-02` | Medium | Docker / API | Mojibake tiếng Việt khi đọc qua PowerShell `Invoke-RestMethod`; rà `charset=utf-8` & client decode | Trần Hữu Lợi | Open |
| `PKG-1210-03` | Low | Docker (`mock`) | `"Báo giá giúp chị 2 đầm D01 màu đỏ size M"` trả `intent: size_advice` | Trần Hữu Lợi | Open |

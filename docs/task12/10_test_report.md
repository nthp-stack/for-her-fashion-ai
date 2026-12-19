# Báo cáo Kiểm thử Docker và Hồi quy Chức năng — Task 12.10

- **Người phụ trách chính:** Lê Nguyễn Ánh Nguyên
- **Người hỗ trợ:** Trần Hữu Lợi
- **Ngày kiểm thử:** 20/12/2026
- **Hạn hoàn thành:** 19/12/2026
- **Nhánh / Commit kiểm tra:** `task11-quotation-order` / `d243a15`
- **Image / Runtime:** `for-her-fashion-ai-ai:latest` (`python:3.12-slim`, `USER 10001`, `127.0.0.1:8000->8000/tcp`)

## 1. Tóm tắt kết quả
- **Hồi quy trực tiếp (`.venv`, Python 3.11.9, pytest 8.3.5):** **136 passed, 1 warning** (`64.41s`, cảnh báo deprecation `anyio.abc.BlockingPortal` trong `starlette/testclient.py`).
- **Docker build & startup:** **Đạt** (`for-her-fashion-ai-ai-1` `Up`, `Application startup complete`).
- **GET `/docs`:** **Đạt** (HTTP `200`).
- **POST `/v1/ai/orchestrate`:** **Đạt schema** — validate `INVALID_REQUEST` khi thiếu `request_id`/`conversation_id`; payload hợp lệ trả `200` (`status: need_more_info`, `meta.mode: mock`, `meta.prompt_version: p8.1`), có ghi nhận mojibake tiếng Việt khi parse ở client PowerShell và intent `size_advice`.

## 2. Đối chiếu Chạy trực tiếp vs. Docker
| Hạng mục | Trực tiếp (`.venv`) | Docker | Chênh lệch / Ghi chú |
| :--- | :---: | :---: | :--- |
| Task 9 (`tests/test_task9_sales_assistant.py`) | 28/28 passed | N/A | Image runtime không đóng gói `tests/` / `pytest` |
| Task 10 (`tests/test_task_10.py`) | 35/35 passed | N/A | Kiểm chứng API qua smoke test |
| Task 11 (`test_task_11.py` + `test_task11_quotation_order.py`) | 73/73 passed | N/A | Bao gồm từ chối/hủy, vô hiệu báo giá cũ, kiểm tra tồn |
| `GET /docs` | — | 200 OK | Lần gọi ngay sau `up -d` đóng kết nối do race condition |
| `POST /v1/ai/orchestrate` | — | 200 OK (`need_more_info`) | Ghi nhận mojibake tiếng Việt & `intent: size_advice` |

## 3. Danh sách lỗi mới phát sinh sau đóng gói & Môi trường
| Mã lỗi | Mức độ | Môi trường | Mô tả & Bước tái hiện | Người phụ trách xử lý | Trạng thái |
| :--- | :---: | :---: | :--- | :--- | :---: |
| `ENV-1210-01` | Low | Docker / Host | Docker Desktop chưa bật ở lần đầu; gọi API ngay sau `up -d` bị đóng kết nối tạm thời do chưa kịp sẵn sàng | Lê Nguyễn Ánh Nguyên | Closed |
| `PKG-1210-01` | Low | Docker | Image (`python:3.12-slim`) không chứa `tests/` và `docker-compose.yml` thiếu `HEALTHCHECK` | Trần Hữu Lợi | Open |
| `PKG-1210-02` | Medium | Docker / API | Phản hồi tiếng Việt bị mojibake (`Dáº¡...`, `Đá»`) khi đọc qua PowerShell `Invoke-RestMethod`; cần kiểm tra `Content-Type` `charset=utf-8` & client decode | Trần Hữu Lợi | Open |
| `PKG-1210-03` | Low | Docker (`mock`) | Câu `"Báo giá giúp chị 2 đầm D01 màu đỏ size M"` trả `intent: size_advice` thay vì quotation/order | Trần Hữu Lợi | Open |

## 4. Bằng chứng log & Đối chiếu nhánh
- Log local & Docker lưu tại `docs/task12/logs/` (kiểm tra `.gitignore` trước khi commit để tránh đẩy log thô không mong muốn).
- Đối chiếu tham khảo nhánh `origin/task12-docker-integration-preparation` (`9b04142`); không merge toàn bộ nhánh đó vào `task11-quotation-order` để tránh xung đột.

## 5. Kết luận
- Baseline hồi quy đạt `136/136` test; dịch vụ Docker chạy ổn định và đáp ứng contract API. Cần chuyển `PKG-1210-01`, `PKG-1210-02`, `PKG-1210-03` cho **Trần Hữu Lợi** rà soát trước khi chốt release.
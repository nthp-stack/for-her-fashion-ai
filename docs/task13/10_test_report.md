# Báo cáo kiểm thử Task 13.9 – Kiểm thử và đánh giá chất lượng

- **Dự án:** `for-her-fashion-ai`
- **Nhánh:** `qa/task13-9-regression` (tách từ `task13-sales-assistant-crm-mvp` @ `167fad0`)
- **Người phụ trách chính:** Lê Nguyễn Ánh Nguyên
- **Người hỗ trợ:** Nguyễn Trung Tiến
- **Người review kết quả:** Phúc
- **Ngày thực hiện:** 26/12/2026

## 1. Môi trường & Baseline
- **Môi trường:** Windows / PowerShell, `.venv` (Python 3.11.9, `pytest-8.3.5`, `anyio-4.16.0`).
- **Baseline toàn bộ test (`docs/task13/baseline_pytest.txt`):** **404 passed, 0 failed, 1 warning** (60.00s).
- **Kiểm thử E2E & hồi quy mới (`docs/task13/task13_9_regression.txt`):** **9 passed, 0 failed, 1 warning** (sau khi bổ sung kiểm tra `JsonStore` persistence).
- **Lưu ý repo:** Giữ nguyên thư mục untracked `docs/task12/logs/`.

## 2. Phạm vi kiểm thử & Đối chiếu luồng ưu tiên
- Auth & contract `/v1/ai/orchestrate`: Đạt (`401` sai key, `422` lệch `X-Request-ID`, `200` khớp `request_id`).
- E2E hội thoại nhiều lượt & đổi thông tin: Đạt (smoke HTTP qua `TestClient`).
- Câu tự nhiên, viết tắt, không dấu, OOS, injection: Đạt.
- Persistence CRM Lite sau restart: Xác nhận `app/modules/crm_lite/storage.py` dùng `JsonStore` (`DEFAULT_PATH = ~/.for_her_fashion_ai/task13/crm_lite.json`, atomic write qua `NamedTemporaryFile` + `os.replace`, chặn `crm_lite_samples.json`).
- Hồi quy cốt lõi Task 7–12: Đạt trong tập 404/404 baseline.

## 3. Danh sách lỗi và trạng thái xử lý

| Mã lỗi | Mức độ | Hạng mục / Luồng | Mô tả ngắn gọn | Người xử lý | Trạng thái |
|---|---|---|---|---|---|
| BUG-13.9-01 | P2 | Môi trường test | `starlette.testclient` phát sinh `DeprecationWarning` cho `anyio.abc.BlockingPortal`. | Nguyễn Trung Tiến / Nguyên | Open |
| BUG-13.9-02 | P1 | CRM Lite concurrency | `JsonStore` thiết kế cho 1 process ghi (chưa có khóa đa worker); cần Tiến đối chiếu khi triển khai nhiều worker/restart Docker. | Nguyễn Trung Tiến | Open (Scoped) |

## 4. Kết luận & Khuyến nghị
- **Đánh giá:** **Go with Note (Sẵn sàng gửi Phúc review).** Không có lỗi P0; cơ chế lưu CRM Lite đã rõ ràng, chỉ cần lưu ý cấu hình 1 worker/process khi deploy nếu chưa có lock ngoài.

# Task 11 — Báo giá và đơn nháp thử nghiệm

Chức năng dùng `POST /v1/ai/orchestrate` với fixture `ForHer_AI_Quotation_Order_Assistant_v2.11.1.json`. Luồng tư vấn Task 9–10 tiếp tục đọc v2.10. Bản chạy thử xử lý một dòng sản phẩm mỗi báo giá. Đơn giá lấy từ biến thể hoặc kế thừa giá sản phẩm khi giá biến thể là `null`. Khi chưa xác định được biến thể hoặc đơn giá hợp lệ, hệ thống yêu cầu kiểm tra lại lựa chọn.

`total_price` là tiền hàng dự kiến bằng đơn giá nhân số lượng, tính theo VND. Trạng thái tồn kho trong phản hồi lấy từ dữ liệu mẫu; biến thể được xác nhận hết hàng sẽ không được báo giá. Fixture không cung cấp số lượng tồn chính xác nên chưa kiểm tra được yêu cầu đặt vượt số lượng tồn. Luồng hiện xử lý một dòng sản phẩm mỗi báo giá; phí vận chuyển và khuyến mãi chưa tích hợp. Snapshot trong fixture dùng để đối chiếu dữ liệu. Mỗi báo giá chạy thử được tạo riêng từ lựa chọn của khách.

## Chạy thử

Trong PowerShell tại thư mục dự án, bật fixture và chế độ mock. Nếu dự án yêu cầu service key, truyền khóa đã cấu hình trong header `X-Service-Key` theo README của dự án.

```powershell
$env:SALES_FIXTURE_ENABLED = 'true'
$env:LLM_MODE = 'mock'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Trong PowerShell khác, giữ cùng `conversation_id` khi gửi các lượt. Đổi mã yêu cầu ở mỗi lượt. Chạy đoạn sau trên cùng một tiến trình AI Service.

```powershell
function Send-QuoteTurn($message) {
  $body = @{
    request_id = [guid]::NewGuid().ToString()
    conversation_id = 'task11-local-demo'
    message = $message
  } | ConvertTo-Json
  Invoke-RestMethod -Uri 'http://127.0.0.1:8000/v1/ai/orchestrate' -Method Post `
    -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
}
$old = (Send-QuoteTurn 'Báo giá AO0839 màu đen size M 2 cái').ui_components[0].data
$latest = (Send-QuoteTurn 'Số lượng 4').ui_components[0].data
Send-QuoteTurn $old.confirmation_message
Send-QuoteTurn $latest.confirmation_message
```

Báo giá đầu tiên là 700.000 đồng và báo giá cập nhật là 1.400.000 đồng. Xác nhận mã cũ trả yêu cầu kiểm tra lại báo giá mới. Xác nhận mã mới trả đơn nháp theo lựa chọn mới.

## Dữ liệu cho phía sử dụng API

- `quotation_card` có `quote_status = PENDING_CONFIRMATION`, `quote_id`, `quote_version`, thông tin biến thể, số lượng, đơn giá, `total_price` và `confirmation_message`. Ở bản chạy thử, phía gọi gửi đúng nội dung `confirmation_message` khi khách xác nhận. Mã cũ bị từ chối và hệ thống hiển thị lại báo giá hiện hành nếu còn hiệu lực. Khi lựa chọn làm thay đổi báo giá, phản hồi nêu rõ các trường đã cập nhật.
- Chatbot adapter nhận và kiểm tra `quotation_card`, hiển thị chi tiết báo giá và gửi nội dung xác nhận khi khách chủ động bấm nút. Báo giá hết hàng không được tạo từ fixture.
- `order_confirmation` với `status = DRAFT` có `order_id`, `quote_id`, `quote_version` và thông tin được chốt từ báo giá vừa xác nhận. `subtotal` và `total` cùng bằng tiền hàng dự kiến. Gửi lại xác nhận cùng mã trong cùng phiên trả lại mã đơn nháp đã cấp.
- Khi thiếu hoặc sai trường, `status` là `need_more_info`. `missing_fields` cho biết trường cần bổ sung hoặc sửa, còn `entities` giữ giá trị đã thu thập. Chỉ phiên có báo giá chờ xác nhận hiện tại mới tạo được đơn nháp.
- Khi Task 11 fixture được bật, yêu cầu báo giá/xác nhận được đưa qua quote state machine kể cả request có `context` sản phẩm. Yêu cầu xác nhận đơn khi chưa có quote không phát `propose_draft_order`.

Trạng thái lưu trong bộ nhớ của một tiến trình AI Service và giới hạn 1.024 hội thoại. Khi khởi động lại hoặc phiên bị loại khỏi bộ nhớ, cần phát hành báo giá mới trước khi xác nhận. Lịch sử hội thoại có thể giúp điền lại lựa chọn. Quy tắc hết hạn theo thời gian đang chờ nhóm chốt. Báo giá mẫu và đơn nháp phục vụ kiểm thử với fixture.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_task11_quotation_order.py
.\.venv\Scripts\python.exe -m pytest -q
```

Bản nền `2426839` có 10 lỗi có sẵn trong `tests/test_task_10.py`. Kiểm tra đối chiếu với bản nền để phân biệt lỗi hồi quy Task 11.

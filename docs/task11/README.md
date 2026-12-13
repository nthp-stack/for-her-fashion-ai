# Task 11 — Báo giá và đơn nháp thử nghiệm

Biên bản review luồng báo giá: [quotation-flow-review.md](./quotation-flow-review.md).

Thiết kế UI/UX của Nguyễn Đặng Xuân Phát: [05_ui_design.md](./05_ui_design.md), [bộ mockup PNG/SVG](./ui_mockup/) và [đối chiếu dữ liệu hiển thị](./PHOI_HOP_DU_LIEU_ANH_DUC.md). Bộ này chỉ gồm hình ảnh và tài liệu, kế thừa nhánh `giao-dien-mau-ai`; không bổ sung ứng dụng Frontend hoặc thay đổi pipeline AI.

Chức năng dùng `POST /v1/ai/orchestrate` với fixture `ForHer_AI_Quotation_Order_Assistant_v2.11.1.json`. Luồng tư vấn Task 9–10 tiếp tục đọc v2.10. Bản chạy thử xử lý một dòng sản phẩm mỗi báo giá. Đơn giá lấy từ biến thể hoặc kế thừa giá sản phẩm khi giá biến thể là `null`. Khi chưa xác định được biến thể hoặc đơn giá hợp lệ, hệ thống yêu cầu kiểm tra lại lựa chọn.

`total_price` là tiền hàng dự kiến bằng đơn giá nhân số lượng, tính theo VND. Các quy tắc về nhiều dòng hàng, phí vận chuyển mẫu và kiểm tra số lượng tồn cụ thể đang chờ nhóm chốt.

## Quy tắc xác nhận và tồn kho sau review

- Khi bật fixture, yêu cầu báo giá, thay đổi lựa chọn và xác nhận được xử lý trong cùng hội thoại, kể cả khi `context.product` chứa dữ liệu đã xác thực. Dữ liệu này không thay thế xác nhận của khách. Luồng đặt hàng thử nghiệm không gọi `propose_draft_order` của Task 8.
- Mọi thay đổi lựa chọn làm mất hiệu lực mã cũ ngay cả khi lựa chọn mới hết hàng. Chỉ gửi `confirmation_message` của báo giá mới nhất sau khi khách đồng ý.
- Dịch vụ kiểm tra biến thể trong catalog mẫu lúc báo giá và kiểm tra lại SKU ngay trước khi tạo đơn nháp. Khi `in_stock = false`, API trả `status = need_more_info`, `entities.quote_status = OUT_OF_STOCK`, `missing_fields = ["variant"]` và không trả thẻ báo giá hay đơn nháp. UI hiển thị `reply_text` và cho khách chọn lại màu hoặc size, giữ nguyên các thông tin còn phù hợp.
- Catalog được nạp vào bộ nhớ khi khởi động. Đây là kiểm tra trạng thái trong dữ liệu mẫu, chưa đồng bộ kho thực tế. Nếu trạng thái chưa xác định (`null`), dịch vụ vẫn cho phép báo giá thử nghiệm. Trạng thái còn hàng không bảo đảm đủ số lượng khách yêu cầu.

## Chạy thử

Trong PowerShell tại thư mục dự án, bật fixture và chế độ mock. Nếu dự án yêu cầu service key, truyền khóa đã cấu hình trong header `X-Service-Key` theo README của dự án.

```powershell
$env:SALES_FIXTURE_ENABLED = 'true'
$env:LLM_MODE = 'mock'
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Trong PowerShell khác, giữ cùng `conversation_id` khi gửi các lượt. Đổi mã yêu cầu ở mỗi lượt. Chạy đoạn sau trên cùng một tiến trình AI Service.

```powershell
$conversationId = [guid]::NewGuid().ToString()
function Send-QuoteTurn($message) {
  $body = @{
    request_id = [guid]::NewGuid().ToString()
    conversation_id = $conversationId
    message = $message
  } | ConvertTo-Json
  $response = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/v1/ai/orchestrate' -Method Post `
    -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
  [Text.Encoding]::UTF8.GetString($response.RawContentStream.ToArray()) | ConvertFrom-Json
}
$old = (Send-QuoteTurn 'Báo giá AO0839 màu trắng size M 2 cái').ui_components[0].data
$latest = (Send-QuoteTurn 'Đổi số lượng thành 4').ui_components[0].data
Send-QuoteTurn $old.confirmation_message
Send-QuoteTurn $latest.confirmation_message
```

Báo giá đầu tiên là 700.000 đồng và báo giá cập nhật là 1.400.000 đồng. Xác nhận mã cũ trả yêu cầu kiểm tra lại báo giá mới. Xác nhận mã mới trả đơn nháp theo lựa chọn mới.

**Tiếng Việt trên Windows.** API trả JSON dạng byte UTF-8. Windows PowerShell 5.1 có thể đọc sai dấu khi dùng `Invoke-RestMethod` với phản hồi `application/json` thiếu thông tin charset. Hàm trên gửi yêu cầu bằng UTF-8 và giải mã trực tiếp byte phản hồi trước khi đọc JSON. Dùng được trên PowerShell 5.1 và 7. Nếu lưu lệnh thành tệp `.ps1` để chạy bằng 5.1, chọn UTF-8 có BOM. Nếu chữ vẫn sai, đối chiếu `$latest.color` với `'trắng'` bằng `-eq` để phân biệt lỗi dữ liệu với lỗi hiển thị.

Để thử chuyển sang biến thể hết hàng, chạy tiếp trong cùng cửa sổ PowerShell.

```powershell
$valid = (Send-QuoteTurn 'Báo giá AO0839 màu trắng size M 2 cái').ui_components[0].data
Send-QuoteTurn 'Đổi sang màu đen size M'
Send-QuoteTurn $valid.confirmation_message
Send-QuoteTurn 'Màu trắng'
```

Màu đen size M trả `OUT_OF_STOCK`. Xác nhận lại mã cũ không tạo đơn. Khi chọn lại màu trắng, hệ thống cấp mã mới cho 2 áo size M.

## Dữ liệu cho phía sử dụng API

- `quotation_card` có `quote_status = PENDING_CONFIRMATION`, `quote_id`, `quote_version`, thông tin biến thể, số lượng, đơn giá, `total_price` và `confirmation_message`. Ở bản chạy thử, phía gọi gửi đúng nội dung `confirmation_message` khi khách xác nhận. Mã cũ bị từ chối và hệ thống hiển thị lại báo giá hiện hành nếu còn hiệu lực.
- `order_confirmation` với `status = DRAFT` có `order_id`, `quote_id`, `quote_version` và thông tin được chốt từ báo giá vừa xác nhận. `subtotal` và `total` cùng bằng tiền hàng dự kiến. Gửi lại xác nhận cùng mã trong cùng phiên trả lại mã đơn nháp đã cấp.
- Khi thiếu hoặc sai trường, `status` là `need_more_info`. `missing_fields` cho biết trường cần bổ sung hoặc sửa, còn `entities` giữ giá trị đã thu thập. Chỉ phiên có báo giá chờ xác nhận hiện tại mới tạo được đơn nháp.

Trạng thái lưu trong bộ nhớ của một tiến trình AI Service và giới hạn 1.024 hội thoại. Khi khởi động lại hoặc phiên bị loại khỏi bộ nhớ, cần phát hành báo giá mới trước khi xác nhận. Lịch sử hội thoại có thể giúp điền lại lựa chọn. Quy tắc hết hạn theo thời gian đang chờ nhóm chốt. Báo giá mẫu và đơn nháp phục vụ kiểm thử với fixture.

## Đổi số lượng, từ chối và trì hoãn

Thử từng dòng từ một báo giá riêng cho 2 áo AO0839 trắng size M, đơn giá 350.000 đồng. Giữ nguyên mã hội thoại trong mỗi tình huống.

| Tin nhắn | Kết quả cần kiểm tra |
|---|---|
| Đổi số lượng thành 4 / Doi so luong thanh 4 / Tăng lên 4 | 4 áo, 1.400.000 đồng |
| Thêm 2 cái nữa / Bớt 1 cái | Lần lượt 4 áo hoặc 1 áo nếu bắt đầu từ 2 áo |
| Đổi thành 0 / Bớt 3 cái / Đổi thành 2,5 | Hỏi lại số lượng, mã cũ mất hiệu lực |
| Tôi chưa muốn đặt hàng / Thôi không lấy nữa | Trả `entities.quote_status = CANCELLED`. Gửi lại mã cũ không tạo đơn nháp |
| Để tôi suy nghĩ thêm / Để mình xem lại | Giữ nguyên mã và phiên bản đang chờ. Chỉ tạo nháp khi khách xác nhận đúng mã sau đó |

Yêu cầu cộng hoặc trừ cần có số lượng gốc của cùng sản phẩm. Nếu chưa có số gốc, hãy nhập tổng số lượng mong muốn. Khi khôi phục từ lịch sử, dịch vụ tính lại lựa chọn từ lượt của khách. Lịch sử không cấp quyền xác nhận đơn.

## Hướng nghiên cứu tiếng Việt cho giai đoạn tiếp theo

Hàm `normalize()` đã chuyển chữ thường, bỏ dấu, đổi đ thành d và thu gọn khoảng trắng. Bản hiện tại xử lý được “doi so luong thanh 4”. Các ví dụ dưới đây dành cho đợt đánh giá tiếp theo, chưa được hỗ trợ đầy đủ.

| Câu thử | Diễn giải cần kiểm chứng | Rủi ro cần kiểm soát |
|---|---|---|
| doi sl thanh 4 | Đổi số lượng thành 4 | Chỉ mở rộng “sl” trong ngữ cảnh số lượng |
| thui k lay nua / ko dat nua | Từ chối | Không bỏ sót từ phủ định hoặc nhầm “k” trong giá 350k |
| de mik suy nghi them | Trì hoãn | Không cộng số lượng vì có chữ “thêm” |
| doi so luong thnah 4 | Đổi số lượng thành 4 | Chỉ sửa từ nối, giữ nguyên số |

Đánh giá trước trên tập câu có nhãn về ý định, số lượng sau cập nhật và hiệu lực mã cũ. So sánh lần lượt bộ luật hiện tại, từ điển viết tắt theo ngữ cảnh và đối sánh gần đúng trên từ thông thường. Tách riêng tập câu chưa dùng để chỉnh luật. Đo tỷ lệ đúng ý định, đúng số lượng, số lần hủy nhầm và tạo nháp nhầm. Bất kỳ ca tạo nháp sai nào cũng phải được xử lý trước khi áp dụng.

Giữ nguyên mã sản phẩm, SKU, mã báo giá, giá, số lượng và size. Khi có nhiều cách hiểu, hỏi lại khách. Nếu thử LLM, chỉ dùng để đề xuất ý định. Việc tính tiền và xác nhận mã mới nhất vẫn do dịch vụ kiểm tra.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_task11_quotation_order.py tests/test_task_11.py
.\.venv\Scripts\python.exe -m pytest -q
```

Bản nền `2426839` có 10 lỗi có sẵn trong `tests/test_task_10.py`. Kiểm tra đối chiếu với bản nền để phân biệt lỗi hồi quy Task 11.

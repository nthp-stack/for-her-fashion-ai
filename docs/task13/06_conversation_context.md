# Task 13.5 — Conversation Context

## Mục tiêu

Orchestrator duy trì các lựa chọn và thông tin cần thiết giữa những lượt gửi cùng
`conversation_id`, kể cả khi request tiếp theo không gửi lại `history`. Context
phục vụ luồng tư vấn sản phẩm, size và báo giá; không thay thế dữ liệu đã xác
nhận trong CRM Lite.

## Dữ liệu trong Context

Context chỉ giữ các trường nghiệp vụ tạm thời:

- Sản phẩm và lựa chọn: `product_code`, `color`, `size`, `quantity`.
- Số đo: `height`, `weight`, `chest`, `waist`, `hip`.
- Khoảng ngân sách: `budget_min`, `budget_max`.
- Trạng thái luồng: intent hiện tại, các trường còn thiếu, status và stage.

Không lưu nội dung hội thoại, thông tin liên hệ, `customer_id` hoặc hồ sơ khách
hàng. CRM Lite tiếp tục là module riêng, dùng cơ chế lưu trữ của chính CRM; không
đọc/ghi database Web và không dùng Context làm profile.

## Hợp nhất và thay đổi thông tin

1. NLU phân tích tin nhắn hiện tại và lịch sử do client cung cấp.
2. Với `conversation_id` đang có state, Context ưu tiên giá trị mới nhất do
   service giữ hơn các giá trị lịch sử cũ; dữ liệu nói rõ ở tin nhắn hiện tại
   luôn được áp dụng sau cùng.
3. Nếu khách đổi mã sản phẩm, màu, size và số lượng của sản phẩm trước đó bị
   loại bỏ; số đo cơ thể được giữ vì vẫn có thể dùng khi chuyển sang tư vấn size.
4. Trường bị NLU đánh dấu không hợp lệ sẽ bị xóa khỏi lựa chọn cũ để không âm
   thầm tái sử dụng. Nếu số lượng thay đổi theo phép cộng/trừ nhưng không có
   baseline hợp lệ, service hỏi lại thay vì tự đoán.
5. Hủy lựa chọn xóa product/color/size/quantity, nhưng giữ số đo có thể dùng
   cho một lần tư vấn sau. Các câu trì hoãn như “chưa muốn đặt” không được coi
   là xóa lựa chọn.
6. Giá, tồn kho, kết quả size, báo giá và đơn nháp không được suy ra từ Context;
   chúng vẫn cần dữ liệu xác thực hoặc state thuộc module nghiệp vụ tương ứng.

## Tích hợp và giới hạn

`Orchestrator` sở hữu `ConversationContextStore`, đọc Context trước bước điều
phối và ghi kết quả sau khi tạo response. Store dùng bộ nhớ của một process,
được giới hạn tối đa 1.024 hội thoại theo LRU. Snapshot trả ra là bản sao để
caller không thể sửa state nội bộ.

- Context mất khi AI Service restart; client có thể gửi `history` còn giữ được
  để NLU khôi phục một phần thông tin, nhưng API chỉ nhận số lượt history hữu
  hạn và đây không phải bảo đảm khôi phục đầy đủ.
- Nhiều worker hoặc nhiều instance có state riêng, không đồng bộ. MVP cần sticky
  routing nếu muốn tận dụng Context qua các request; triển khai phân tán cần
  storage/shared cache và cơ chế đồng bộ riêng.
- Các lượt của cùng một `conversation_id` cần được gửi tuần tự; nếu gửi đồng thời,
  request hoàn tất sau có thể ghi đè state của request trước.
- LRU eviction có thể xóa Context của hội thoại ít hoạt động khi vượt giới hạn.
- Context tạm không được ghi vào CRM Lite; dữ liệu đưa vào hồ sơ CRM cần tuân
  theo quy trình xác nhận và chính sách lưu của CRM.

## Kiểm thử

`tests/test_task13_context.py` bao phủ tiếp nối không gửi history, cô lập
conversation, chuyển module, thay sản phẩm, xóa giá trị xung đột, baseline số
lượng, hủy lựa chọn, giới hạn store và tích hợp qua API.

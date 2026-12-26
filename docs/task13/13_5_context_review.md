# Review Task 13.5 – Conversation Context

**Người rà soát** Đặng Ngọc Anh Đức, phụ trách Task 13.4.

**Phần được rà soát** Mã của Trần Hữu Lợi tại `167fad0` trên nhánh `task13-sales-assistant-crm-mvp`.

**Kết luận** Có thể dùng Context cho MVP chạy một tiến trình, các lượt gửi tuần tự, sau các điều chỉnh trong bản bàn giao 4B và 4C. Đây là đánh giá kỹ thuật của Đức trong phạm vi tích hợp NLU.

## 1. Căn cứ và điểm làm tốt

[Báo cáo cũ](10_review_report.md) đối chiếu `073c91c`, trước khi có commit Context. Nhận xét thiếu đầu ra 13.5 trong bản đó đã được giải quyết ở `167fad0`. Đã đối chiếu [thiết kế](06_conversation_context.md), [mã quản lý phiên](../../app/modules/conversation_context/service.py), [10 ca Context](../../tests/test_task13_context.py) và đường đi qua [Orchestrator](../../app/pipeline.py).

- Mỗi `conversation_id` có lựa chọn riêng. Store giới hạn 1.024 phiên theo LRU, dùng khóa khi đọc và ghi, trả bản sao để bên gọi không sửa trực tiếp dữ liệu đã lưu.
- Danh sách trường được lưu giới hạn ở lựa chọn, số đo và ngân sách. Mã xác nhận, giá bán, thông tin liên hệ và toàn bộ tin nhắn không nằm trong danh sách này.
- Tách lựa chọn sản phẩm khỏi số đo giúp đổi mẫu mà vẫn có thể tư vấn size. Giá và quyền tạo đơn nháp tiếp tục do module nghiệp vụ kiểm tra.

## 2. Phát hiện và điều chỉnh

### 2.1. Giá trị đã xóa có thể xuất hiện lại

Khi ghép lịch sử cũ với phiên, trường đã xóa khỏi phiên vẫn có thể còn trong lịch sử. Một trường vừa bị đánh dấu sai cũng có thể được đưa trở lại khi cập nhật dữ liệu lượt hiện tại. Ngoài ra, đổi khoảng giá thành một mức tối đa có thể giữ nhầm cận dưới.

Bản sửa dùng bản sao của phiên khi tiếp tục hội thoại, áp dụng dữ liệu mới rồi loại trường lỗi. Khi có ngân sách mới, hai cận cũ được bỏ trước khi nhận cận mới. Hủy rõ ràng đặt lại ý định đang theo dõi. Kiểm tra bằng ca `test_revised_budget_and_invalid_fields_override_replayed_history` và `test_cancel_blocks_history_replay`.

### 2.2. Quyết định của NLU và báo giá chưa thống nhất

Đây là lỗi ở ranh giới giữa nhiều module. Khi đang báo giá hai áo AO0839 trắng size M, bản trước trả câu trả lời chung cho “doi sl thanh 4”, chọn M cho “size M hoặc L”, nhận “không lấy áo AO0839 nữa, đổi sang áo AO0474” là hủy và bỏ mất size đích trong câu vừa đổi size vừa tăng số lượng.

Bản sửa chuyển lựa chọn hiện tại và tín hiệu NLU vào bộ báo giá. Đổi sản phẩm yêu cầu kiểm tra lại thuộc tính phụ thuộc. Khi thay đổi mơ hồ, báo giá cũ mất hiệu lực. Khi tăng giảm, kiểm tra số gốc trong phiên báo giá trước khi tính. Chỉ chấp nhận xác nhận đúng mã hiện hành. Ca thử và số tiền thực tế nằm trong [biên bản kiểm tra 13.4](05_nlu_improvements.md).

### 2.3. Số đo không hợp lệ khi chuyển module

Khi loại giá trị sai khỏi Context, bộ tư vấn size cũ bỏ qua tên trường lỗi nếu giá trị đã bị loại. Lần chạy hồi quy phát hiện 5 ca Task 10 liên quan. Đã sửa bộ kiểm tra số đo để tiếp nhận tên trường sai độc lập với giá trị. Hai bộ test Task 10 và 14 ca tích hợp mới đạt 73/73 trong lần chạy riêng.

## 3. Giới hạn và đề nghị nghiệm thu

- Gửi từng lượt theo thứ tự. Khóa của store không bao phủ toàn bộ thời gian xử lý một request. Cần quản lý phiên dùng chung và kiểm soát cập nhật đồng thời trước khi chạy nhiều worker.
- Khởi động lại hoặc vượt giới hạn LRU có thể mất phiên. Lịch sử chỉ hỗ trợ khôi phục một phần lựa chọn. Mã báo giá từ lịch sử không cấp quyền tạo đơn.
- CRM Lite vẫn có bộ lưu riêng. Các test gọi trực tiếp CRM chỉ chứng minh hành vi của module đó. Chưa xác nhận lưu hồ sơ qua API Web.
- Khi kiểm thử độc lập, ưu tiên hai hội thoại xen kẽ, hủy rồi gửi lại lịch sử cũ, đổi mẫu và xác nhận nhầm mã. Đề nghị Nguyên lưu request, response, thứ tự lượt và mã phiên nếu phát hiện sai lệch.

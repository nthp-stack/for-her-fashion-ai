# Review luồng báo giá Task 11

Ngày review: 12/12/2026  
Phạm vi: báo giá một sản phẩm, cập nhật báo giá khi thay đổi lựa chọn và tạo đơn nháp sau khi xác nhận báo giá mới nhất. Đây là review trên bản Task 11 trước phần sửa bổ sung; không bao gồm các thay đổi triển khai từ lần review.

## Luồng đã kiểm tra

1. Khách cung cấp mã sản phẩm, màu, size và số lượng; hệ thống dùng fixture để xác định biến thể, đơn giá và tổng tiền.
2. Khi khách đổi lựa chọn, báo giá trước đó mất hiệu lực. Nếu thông tin mới hợp lệ, hệ thống tạo báo giá mới với mã/phiên bản mới; nếu thiếu hoặc sai, hệ thống yêu cầu bổ sung.
3. Trong quote state machine, mã xác nhận cũ không tạo đơn nháp. Chỉ xác nhận đúng mã báo giá hiện hành trong cùng hội thoại mới tạo đơn nháp.
4. Gửi lại xác nhận của báo giá đã chốt trả về cùng đơn nháp, tránh tạo thêm đơn trong phiên đó.

Trong fixture, các trường hợp trên được kiểm tra tự động; bộ kiểm thử Task 11 đạt **13/13**.

## Phát hiện cần xử lý

- **Thẻ báo giá chưa được nối đầy đủ tới giao diện chatbot.** Backend trả `quotation_card`, nhưng adapter giao diện chưa xử lý loại thẻ này; khách có thể không thấy chi tiết báo giá và thao tác xác nhận trong UI.
- **Có đường đi bỏ qua quote gate khi request có verified context.** Pipeline có thể chuyển yêu cầu đặt hàng sang luồng legacy và phát `propose_draft_order` mà chưa xác nhận báo giá mới nhất.
- **Biến thể hết hàng vẫn có thể được báo giá và chốt đơn nháp.** Ví dụ trong fixture: AO0839 màu đen, size M có `in_stock = false`, nhưng luồng hiện tại chưa chặn trường hợp này.
- **Trạng thái báo giá chỉ lưu trong bộ nhớ của một tiến trình**, giới hạn 1.024 hội thoại. Khởi động lại, chuyển sang worker khác hoặc loại hội thoại khỏi bộ nhớ có thể khiến trạng thái quote không còn sẵn để xác nhận.

## Giới hạn và kết luận

Luồng cốt lõi hoạt động trong phạm vi fixture: báo giá được cập nhật theo lựa chọn, quote cũ bị vô hiệu hóa và đơn nháp chỉ được tạo sau khi xác nhận quote hiện hành trong state machine. Tuy nhiên, các phát hiện trên khiến phiên bản này **chưa sẵn sàng cho production**.

Task 11 hiện là luồng thử nghiệm dựa trên fixture, chưa tích hợp báo giá live từ backend. Giá và tồn kho cũng chưa được kiểm tra lại tại thời điểm xác nhận; fixture không cung cấp số lượng tồn cụ thể. Cần xử lý các đường đi bypass, trạng thái hết hàng, UI xác nhận và lưu trữ trạng thái bền vững trước khi triển khai thực tế.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_task11_quotation_order.py
```

Kết quả trên bản được review: `13 passed`.

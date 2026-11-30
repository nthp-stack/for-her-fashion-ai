# Luồng hội thoại AI Sales Assistant

Bản triển khai PoC dựa trên tình huống của Minh Tài, pipeline Task 8 và fixture
v2.10 trên nhánh `task9-sales-assistant`. Dùng tài liệu này để review và chạy thử.

## Trình tự xử lý

1. Backend hoặc người kiểm thử gửi tin mới, request ID và tối đa 6 mục lịch sử
   tới `POST /v1/ai/orchestrate`. Lịch sử theo thứ tự cũ đến mới, không lặp
   tin đang gửi. Phiên PoC dựa vào request và lịch sử caller cung cấp.
2. Pipeline kiểm tra an toàn và phân loại ý định. Nếu bật fixture và request
   chưa có dữ liệu nghiệp vụ trong context, Sales Assistant tra cứu v2.10.
3. Ưu tiên sản phẩm có mã hoặc tên khớp. Khi khách hỏi “mẫu này” hoặc bổ sung
   số đo, dùng mẫu cụ thể gần nhất nếu chưa có lượt tìm kiếm mới. Nếu câu
   trước chứa nhiều mã hoặc đã chuyển sang tìm nhóm sản phẩm, hỏi lại mã.
4. Nếu khách đưa loại sản phẩm, màu, size hoặc ngưỡng giá, lọc trên các biến
   thể hợp lệ. Với câu bổ sung ngân sách ngắn, giữ nhóm sản phẩm từ lượt
   tìm kiếm trước. Tối đa 3 thẻ đi kèm câu trả lời.
5. Khi hỏi chọn size, đối chiếu các số đo cần thiết theo giới hạn trong bảng
   của mẫu. Khi thiếu số đo thì hỏi đúng trường còn thiếu. Khi chỉ có số đo
   tham khảo, cung cấp bảng hoặc đề nghị liên hệ nhân viên.

## Các nhánh phản hồi

| Tình huống | Phản hồi mẫu và kết quả |
| --- | --- |
| “Tư vấn đồ cho mình với” | `need_more_info`. Hỏi khách cần đầm, áo hay quần và mời cung cấp tiêu chí. |
| “AO0474 giá bao nhiêu?” → “Mẫu này có size nào?” | Lượt đầu trả giá mẫu 345.000đ. Lượt sau, nếu mang theo history, trả size biến thể FREESIZE. |
| “Tìm áo giúp mình” → “Dưới 345.000đ” | Lượt sau giữ tiêu chí áo và chỉ trả ứng viên có biến thể giá thấp hơn 345.000đ. |
| “Mình 85 cm vòng ngực, DA0831 mặc size gì?” → “Eo 69 cm” | Hỏi eo ở lượt đầu. Lượt sau, khi có history, đưa gợi ý tham khảo size M. |
| Đã tra nhưng mã hoặc tổ hợp màu–size không có | Nêu đã tra dữ liệu mẫu và đề nghị kiểm tra mã hoặc đổi tiêu chí. Phản hồi không có product card. |
| Hỏi về máy giặt | Pipeline trả `out_of_scope` và hướng về mua sắm thời trang. |
| Hỏi chính sách hoặc yêu cầu thanh toán trong PoC | Nêu giới hạn và mời liên hệ cửa hàng. Trường hợp nhờ gặp nhân viên chỉ trả nút liên hệ. |

Hộp thoại và catalog sử dụng dữ liệu nội bộ mẫu. Khi dùng chế độ live, prompt
Task 9 chỉ xếp lại các thẻ ứng viên đã lọc. Mã, giá, size, màu, tồn kho và nội
dung hiển thị lấy từ ứng dụng.

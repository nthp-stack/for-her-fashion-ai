# Task 13.4 – Cải thiện nhận diện ngôn ngữ khách hàng

Đặng Ngọc Anh Đức phụ trách NLU. Bản này ghi nhận giai đoạn 1–3 trên nền `0cca51b`. Phần kết nối Context, điều phối và kiểm thử toàn luồng Task 13 còn chờ thống nhất.

## 1. Rà soát ban đầu

Dùng [luồng hội thoại](01_conversational_flow.md), [thiết kế prompt](02_prompt_design.md), [mapping](04_data_schema_mapping.md) và [mẫu hội thoại](../../data/task13/customer_conversation_samples.json) để xây dựng ca thử. Bảng sau so sánh kết quả trực tiếp của `analyze()`. Cùng một câu gửi qua API có thể được module nghiệp vụ xử lý tiếp.

| Câu khách nhập | Trước khi sửa | Kết quả NLU hiện tại |
|---|---|---|
| Báo giá giúp chị 2 đầm D01 màu đỏ size M | size_advice, thiếu số lượng | action=quote, D01, đỏ, M, 2 |
| ao nay bn tien | product_search | product_info |
| Tìm áo trắng sz M dưới 500k | size_advice | product_search, trắng, M, budget_max=500000 |
| doi sl thanh 4 | Không có thuộc tính | action=update, quantity=4. Hỏi rõ sản phẩm nếu chưa có mã |
| size M hoặc L | Chọn M | Bỏ giá trị size, đề nghị hỏi lại |
| thoi k lay nua | unknown, chưa phân biệt hành động | action=cancel |

D01 và FH-DEMO là ví dụ nhận diện mã. Việc tìm thấy mã trong câu không xác nhận sản phẩm tồn tại trong danh mục.

## 2. Chuẩn hóa và trích xuất

- [nlu_sales.py](../../app/nlu_sales.py) mở rộng một số từ viết tắt và lỗi chính tả thông dụng trên bản sao đã bỏ dấu. Ví dụ `mk`, `mik`, `sl`, `sz`, `szie`, `k`, `khum`, `bao gja`. Giữ hàm normalize dùng chung và câu gốc của khách.
- [nlu.py](../../app/nlu.py) trích xuất mã, màu, size, số lượng, số đo và giới hạn ngân sách tính theo đồng. Ngân sách là điều kiện tìm kiếm của khách. Giá bán và tình trạng hàng phải do nguồn nghiệp vụ kiểm tra.
- Khi khách nêu nhiều lựa chọn chưa rõ, không chọn tùy ý một giá trị hoặc lấy lại trường cũ bị thay thế. Số lượng âm, bằng 0, thập phân hoặc thay đổi tương đối chưa xác định số cuối cần được làm rõ.
- Các quy tắc chỉ bao phủ cách diễn đạt phổ biến. Việc từ chối, trì hoãn và yêu cầu xác nhận không tự thực hiện giao dịch.

## 3. Đầu ra nội bộ để phối hợp

Giữ nguyên enum Intent, request/response API và conversation_id. Không đổi trực tiếp size thành size_code trong module hiện tại. Hai trường bổ sung ở NLUResult là đề xuất nội bộ cho lần tích hợp tiếp theo.

| Thuộc tính | Ý nghĩa |
|---|---|
| intent | Nhóm xử lý hiện có. Yêu cầu chỉ báo giá dùng product_info kèm action=quote để tránh tự gọi propose_draft_order của Task 8. |
| action | new là giá trị mặc định cho câu thông thường. update, quote, cancel, defer, follow_up giúp phân biệt hành động. confirm_request chỉ nhận dạng cú pháp. clarify_confirmation cần hỏi lại mã. |
| entities | Thông tin rút ra từ câu và lịch sử người dùng truyền vào. Không lưu phiên mới trong NLU. |
| invalid, clarify | Các trường không hợp lệ hoặc mơ hồ và danh sách nội dung cần làm rõ, kể cả trường còn thiếu. |
| clarification | Câu hỏi gợi ý sinh từ clarify. Chưa nối vào reply_text. |

Ví dụ chạy trong Python từ thư mục gốc sau khi cài thư viện của dự án.

```python
from app.nlu import analyze

history = ["Báo giá AO0839 màu trắng size M 2 cái"]
result = analyze("doi sl thanh 4", history)
assert result.action == "update"
assert result.entities["quantity"] == 4
assert result.entities["product_code"] == "AO0839"
assert result.clarification is None
print(analyze("size M hoặc L", history).clarification)
```

## 4. Kiểm thử và phạm vi còn lại

Chạy bằng môi trường Python của dự án với các thư viện kiểm thử đã cài.

```powershell
python -m pytest -q tests/test_task13_nlu.py
python -m pytest -q
```

Bản gốc đạt 244 test. Sau thay đổi, 59 ca NLU đạt và toàn bộ bộ test đạt 303/303, 393 cảnh báo như trước. Đây là kết quả pytest cục bộ. Chưa kiểm thử LLM thật hoặc nghiệm thu tích hợp trên Swagger.

- Đối chiếu thêm kịch bản của Tài và Trung Tiến khi có bộ dữ liệu nghiệp vụ.
- Thống nhất với Lợi cách chuyển thuộc tính mới, giữ hoặc bỏ giá trị cũ và xử lý thay đổi tương đối khi đã có phiên.
- Thống nhất với Nhân cách sử dụng action, clarify và ánh xạ current_intent. Luồng báo giá hiện có đọc câu gốc và có thể trả kết quả trước khi các tín hiệu NLU được dùng. Chỉ module nghiệp vụ mới được đối chiếu mã báo giá mới nhất và tạo đơn nháp.
- Sau tích hợp, kiểm thử lại qua API và chuyển Nguyên review các ca nhận diện sai. Không coi số test đạt ở cấp NLU là kết quả nghiệm thu toàn luồng.

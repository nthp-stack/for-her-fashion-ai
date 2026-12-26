# Task 13.4 – Cải thiện nhận diện ngôn ngữ khách hàng

Đặng Ngọc Anh Đức phụ trách NLU. Giai đoạn 1–3 thực hiện trên nền `0cca51b`. Giai đoạn 4A đối chiếu 25 câu của [Minh Tài](03_business_scenarios.md) trên nền `db2d871`. Giai đoạn 4B–5 tích hợp và kiểm thử trên nền `167fad0`. Kết quả bàn giao nằm tại mục 6–8.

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

Giữ nguyên enum Intent, cấu trúc bao ngoài của request/response và conversation_id. Các trường mới ở NLUResult dùng nội bộ để phối hợp với Context và Orchestrator.

| Thuộc tính | Ý nghĩa |
|---|---|
| intent | Nhóm xử lý hiện có. Yêu cầu chỉ báo giá dùng product_info kèm action=quote để tránh tự gọi propose_draft_order của Task 8. |
| action | new là giá trị mặc định cho câu thông thường. update, quote, cancel, defer, follow_up giúp phân biệt hành động. confirm_request chỉ nhận dạng cú pháp. clarify_confirmation cần hỏi lại mã. |
| entities | Thông tin rút ra từ câu và lịch sử người dùng truyền vào. Không lưu phiên mới trong NLU. |
| invalid, clarify | Các trường không hợp lệ hoặc mơ hồ và danh sách nội dung cần làm rõ, kể cả trường còn thiếu. |
| clarification | Câu hỏi gợi ý cho reply_text sau khi loại những trường đã xác định được từ phiên. |
| items | Danh sách mã khi so sánh hoặc từng dòng lựa chọn. Không gộp nhiều dòng thành một bộ entities. |
| stated_quantity, history_quantity, quantity_delta | Số gốc khách nêu, lượng trong lịch sử trước khi ghép câu mới và mức tăng/giảm. Context ưu tiên lượng trong phiên. |
| requested_discount_percent | Phần trăm khách đề nghị. Đây chưa phải mức giảm được phê duyệt. |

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

## 5. Giai đoạn 4A – Kiểm tra theo 25 câu nghiệp vụ

[Bộ kiểm thử](../../tests/test_task13_nlu.py) giữ nguyên câu mẫu TH01–TH25. Các ca TH11–TH17 truyền vào lịch sử giả lập có 2 áo SM01 trắng size S. Mỗi ca độc lập, không đọc CRM. Mã SM01 và Q01 được dùng để kiểm tra ngôn ngữ, chưa có dữ liệu danh mục tương ứng để xác minh giá hay tồn kho.

| Ca | Kết quả cần kiểm tra ở NLU |
|---|---|
| TH01–TH04 | Phân biệt tra cứu, tìm kiếm, so sánh hai mã (compare) và hỏi danh sách size. |
| TH05–TH07 | Trích chiều cao, cân nặng, vòng ngực trong câu tự nhiên và nhận diện câu hỏi về màu. |
| TH08–TH10 | Tách hai biến thể cùng mã (select), hỏi đơn giá và tách hai sản phẩm khác mã khi báo giá (quote). TH10 còn thiếu màu và size. |
| TH11–TH12 | Khi chưa có mã báo giá, đề nghị xác định báo giá mới nhất. Khi khách chưa muốn đặt, dừng ý định mua và giữ thông tin tư vấn. |
| TH13–TH15 | Đọc màu đích, tách size mới và lượng tăng, phân biệt đổi SM01 sang Q01 với hủy toàn bộ. |
| TH16–TH17 | Nhận diện tiếp tục hội thoại và cập nhật màu xanh nhạt cùng số lượng 3 trong lịch sử được truyền vào. |
| TH18–TH23 | Phát hiện dữ liệu thiếu, số lượng âm và trích mã, màu, size để module nghiệp vụ kiểm tra. Không kết luận giá, tồn kho hoặc tính hợp lệ của mã từ văn bản. |
| TH24–TH25 | Ghi nhận yêu cầu giảm 20% (discount_request) và hỏi lại đối tượng, màu khi câu thay đổi thiếu thông tin. |

TH14 trả size M, stated_quantity=2 và quantity_delta=1 khi khách yêu cầu lấy thêm một áo. Không tự ghi quantity=3 vào phiên. Nếu số lượng gốc mâu thuẫn với lịch sử, NLU đề nghị làm rõ. TH08 chỉ kế thừa mã dòng trước khi dòng kế tiếp cùng loại sản phẩm, có mô tả biến thể và không nêu mã khác. Cần xác minh lại từng biến thể khi tích hợp.

Kết quả pytest cục bộ sau 4A đạt 89/89 ca NLU (59 cũ, 25 câu của Tài và 5 ca bổ sung). Toàn dự án đạt 333/333 test, 393 cảnh báo. Các con số này phản ánh kiểm thử mã nguồn, chưa xác nhận 25 giao dịch hoàn chỉnh qua API.

```powershell
python -m pytest tests/test_task13_nlu.py -k test_business_scenarios -v
```

## 6. Giai đoạn 4B – Kết nối NLU và Context

Xem [review Task 13.5](13_5_context_review.md). Sau khi làm sạch và che dữ liệu cá nhân, pipeline phân biệt thuộc tính trong câu mới với thông tin có trong lịch sử. Khi nối tiếp một phiên, ưu tiên trạng thái trên máy chủ và áp dụng thay đổi hợp lệ từ lượt hiện tại. Khi một trường bị loại, lịch sử cũ không được dùng để tự điền lại trường đó trong Context.

- TH13–TH15 và TH17 dùng màu, size hoặc mã đích. Đổi mã bỏ lựa chọn phụ thuộc của sản phẩm cũ. Khi khách vừa đổi size vừa tăng số lượng, số gốc phải khớp. Nếu phiên đang có hai chiếc nhưng khách nói đang có bốn chiếc rồi yêu cầu thêm một, phản hồi hỏi lại số lượng.
- TH12 phân biệt tạm dừng đặt hàng và hủy lựa chọn. Câu “chưa muốn đặt” dừng báo giá và giữ thông tin tư vấn. Câu “thoi k lay nua” xóa lựa chọn. Trì hoãn để suy nghĩ có thể giữ báo giá đang chờ.
- Thay ngân sách bỏ khoảng giá cũ. Số đo sai bị loại khỏi phiên, tên trường lỗi vẫn được chuyển cho bộ tư vấn size để yêu cầu nhập lại.

## 7. Giai đoạn 4C – Điều phối nghiệp vụ

Đối chiếu [tài liệu 13.7](08_ai_module_integration.md) và [bộ test của Nhân](../../tests/test_task13_module_integration.py). Tiếp tục dùng `POST /v1/ai/orchestrate` và các module hiện có.

| Trường hợp | Hành vi trong chế độ dữ liệu mẫu |
|---|---|
| So sánh khi có báo giá | Chuyển Sales Assistant, không thay báo giá bằng mã đang so sánh. |
| TH08, TH10 | Trả từng lựa chọn trong `entities.items`, hỏi chọn một dòng qua `missing_fields=["selection"]`. Không tính tổng nhiều dòng hoặc tạo đơn một phần. |
| TH11 | Khi thiếu xác nhận chính xác, yêu cầu kiểm tra báo giá. Chỉ module báo giá được xác nhận mã và tạo đơn nháp mẫu. |
| TH16, TH25 | Dựa vào phiên để hỏi đúng đối tượng hoặc thuộc tính còn thiếu. Khi đã biết sản phẩm, có thể hỏi khách có muốn báo giá qua `quote_request`. |
| TH24 | Mức khách đề nghị nằm ở `entities.requested_discount_percent` nếu hợp lệ. Trả `need_backend_data` và `handoff=true`, giữ nguyên đơn giá. |

## 8. Giai đoạn 5 – Kiểm tra và bàn giao

### 8.1. Cách chạy lại

Từ thư mục gốc, dùng Python trong môi trường đã cài các thư viện phát triển. Chạy Uvicorn một worker. Nếu cổng 8013 đang bận, chọn một cổng trống khác.

```powershell
python -m pytest -q tests/test_task13_nlu.py tests/test_task13_context.py tests/test_task13_nlu_integration.py tests/test_task13_module_integration.py
python -m pytest -q
$env:LLM_MODE = 'mock'
$env:SALES_FIXTURE_ENABLED = 'true'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8013
```

Tại [Swagger](http://127.0.0.1:8013/docs), chọn POST /v1/ai/orchestrate. Mỗi lần thử lại cả luồng cần một conversation_id mới. Giữ nguyên mã phiên giữa các lượt và đổi request_id cho từng lượt.

```json
{
  "request_id": "duc-13-01",
  "conversation_id": "duc-13-check-01",
  "message": "Báo giá AO0839 màu trắng size M 2 cái",
  "history": [],
  "context": {}
}
```

### 8.2. Kết quả qua HTTP cục bộ

Uvicorn chạy ở cổng trống do hệ điều hành cấp khi kiểm tra tự động. Các đường dẫn `/health`, `/docs` và `/openapi.json` trả HTTP 200. Gửi riêng 25 câu TH01–TH25, trong đó TH11–TH17 có lịch sử chọn 2 áo SM01 trắng size S. Cả 25 trả HTTP 200, đúng request_id, không có tool call hoặc thẻ đơn nháp ngoài ý muốn. Đây là kiểm tra giao tiếp và giới hạn tạo đơn. Các mã SM01, Q01 chưa có trong catalog nên cần dùng mã có thật trong fixture để kiểm tra phép tính.

| Lượt | Nội dung message | Kết quả quan sát với AO0839 |
|---|---|---|
| 1 | Câu trong JSON trên | 2 áo trắng M × 350.000 đ = 700.000 đ. |
| 2 | Mình đổi 2 áo size M thành size S và lấy thêm 1 cái nữa. | 3 áo trắng S, tổng 1.050.000 đ, mã báo giá mới. |
| 3 | Dùng giá trị `ui_components[0].data.confirmation_message` của lượt 1 | Trả `need_more_info`, hiển thị mã mới, chưa có đơn. |
| 4 | Dùng giá trị cùng trường của lượt 2 | Đơn nháp DRAFT, tổng 1.050.000 đ. |
| 5 | Lặp lại câu xác nhận ở lượt 4 | Trả cùng order_id. |

### 8.3. Phạm vi bàn giao

[14 ca hồi quy mới](../../tests/test_task13_nlu_integration.py) kiểm tra kết nối NLU, Context và báo giá. Lần chạy toàn bộ dự án bằng pytest trên bản làm việc từ `167fad0` đạt **418 passed, 0 failed, 435 warnings** trong 176,38 giây. Trong đó có 89 ca NLU, 10 ca Context, 14 ca tích hợp mới và 21 ca tích hợp module của Nhân. Cần theo dõi cảnh báo khi nâng cấp thư viện.

Phạm vi chạy thử dùng mock và fixture, một tiến trình, từng lượt tuần tự. Chưa kiểm tra LLM thật, CRM qua Web, giá và tồn kho trực tuyến hoặc đơn hàng thật. Khi cần hỗ trợ giỏ nhiều dòng, nhóm phải quy định cách định danh từng dòng, tính tổng và xác nhận lại toàn bộ giỏ sau mỗi sửa đổi.

# AI Sales Assistant PoC

Module `app/modules/sales_assistant/` tra cứu fixture v2.10 tại endpoint
`POST /v1/ai/orchestrate`. Route, schema HTTP, che PII, guard đầu vào và request ID
dùng lại Task 8. Mặc định `SALES_FIXTURE_ENABLED=false`. Khi bật PoC, request
có dữ liệu nghiệp vụ trong `context` vẫn đi theo luồng Task 8.

## Chạy thử

Mở PowerShell tại thư mục gốc của repo, nơi có `requirements-dev.txt` và thư mục `app/`.
Nếu mới clone repo hoặc chưa cài thư viện, chạy:

```powershell
if (-not (Test-Path .venv\Scripts\python.exe)) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Sau khi cài xong, bật dữ liệu mẫu và khởi động AI Service:

```powershell
$env:LLM_MODE = "mock"
$env:SALES_FIXTURE_ENABLED = "true"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Mở `http://127.0.0.1:8000/docs` và dùng hợp đồng của Task 8.
Ví dụ hội thoại tiếp nối:

```json
{
  "request_id": "task9-demo-1",
  "conversation_id": "catalog-demo",
  "message": "Mẫu này có size nào?",
  "history": [{"role": "user", "content": "Cho mình xem AO0474"}]
}
```

Kết quả dự kiến là mã AO0474 và biến thể FREESIZE. Thử thêm câu
“So sánh AO0474 và AO0839, mẫu nào rẻ hơn?” để kiểm tra hai mức giá mẫu và chênh lệch 5.000đ.
Yêu cầu mơ hồ trả `need_more_info`. Tra cứu xong nhưng không khớp trả
`success` với lời giải thích, danh sách thẻ sản phẩm và yêu cầu gọi tool đều trống.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q tests/test_task9_sales_assistant.py
```

## Nguồn dữ liệu và phạm vi

- Giá, biến thể và tồn kho lấy từ các bảng quan hệ của JSON v2.10. Giá biến thể
  rỗng dùng giá sản phẩm. Màu và size phải cùng khớp trên một biến thể. Tồn kho
  PENDING được biểu diễn là chưa xác nhận. Tất cả trạng thái tồn kho đều là dữ liệu mẫu.
- Dùng tên, danh mục và chất liệu để tìm kiếm. Chất liệu lấy từ mô tả sản phẩm
  và bỏ mô tả DA0837 đang chờ xác minh. Với câu hỏi theo dịp mặc, service giải
  thích rằng danh mục chưa có nhãn dịp mặc đã xác nhận.
- Phản hồi dùng câu mẫu từ fixture. Nếu bật live và có nhiều thẻ tìm kiếm,
  prompt `sales-rank-1` chỉ được xếp lại các mã đã lọc. Mã lạ, mã trùng,
  thay đổi ưu tiên tồn kho hoặc lỗi provider giữ nguyên thứ tự mẫu.
- Gợi ý size chỉ áp dụng cho bảng có quy tắc “dưới … cm” rõ trong mô tả
  v2.10. Dùng size nhỏ nhất thỏa mọi giới hạn và có biến thể khớp lựa chọn;
  số đo bằng giới hạn chuyển sang xem size lớn hơn nếu có. Các dòng XL
  ước tính được loại. Các bảng còn lại dùng để tham khảo. Tồn kho và độ vừa
  thực tế cần được cửa hàng xác nhận.
- Nguồn chính sách, tạo đơn thật, hàng đợi nhân viên và UI chính thức nằm ngoài
  luồng fixture. Cờ handoff chỉ đề nghị liên hệ nhân viên.

## Điểm còn chờ xác nhận

- Fixture có 15 sản phẩm. Tài liệu nghiệm thu dự thảo ghi 30. SHA-256 của
  fixture Git và mã trong báo cáo chất lượng khác nhau. Các ca kiểm thử phát
  triển bám theo fixture đang có trên nhánh.
- Phiên bản bàn giao áp dụng endpoint Task 8 và quy tắc giới hạn có căn cứ
  trong fixture. Xem [luồng hội thoại](02_conversation_flow.md) và [bộ ca
  kiểm thử](06_test_cases.md) để Lợi và Nhân review và đối chiếu nghiệm thu.

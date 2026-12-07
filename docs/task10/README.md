# Task 10 – AI Product & Size Consultant

Người phụ trách: Trần Hữu Lợi (AI Development) · Hỗ trợ: Đặng Ngọc Anh Đức · 30/11 – 06/12/2026

Chức năng tư vấn sản phẩm và kích cỡ chạy trên AI Service của Task 8 và Task 9, cùng endpoint `POST /v1/ai/orchestrate`. Kết luận về size do luật tất định trên bảng size mẫu v2.10 quyết định. LLM không tự chọn size, kể cả ở chế độ live.

## 1. Chạy thử

```powershell
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env          # đặt SALES_FIXTURE_ENABLED=true, LLM_MODE=mock
python -m uvicorn app.main:app --port 8000
```

Gọi thử bằng PowerShell:

```powershell
'{"request_id":"t10-1","conversation_id":"demo","message":"Tư vấn đầm cho mình, ngực 85 eo 69"}' |
  curl.exe -s -H "Content-Type: application/json" -H "X-Request-ID: t10-1" --data-binary '@-' http://127.0.0.1:8000/v1/ai/orchestrate
```

Kiểm thử:

```powershell
python -m pytest -q
python -m pytest -q tests/test_task10_size_consultant.py
python -m scripts.run_task10_demo                     # 14 hội thoại mẫu → docs/task10/demo_results.md
```

## 2. Phạm vi đã làm

| Yêu cầu Task 10 | Cách xử lý | File |
|---|---|---|
| Tiếp nhận nhu cầu: sản phẩm, kiểu dáng, màu, size | Nhận mã/tên sản phẩm, hoặc loại sản phẩm (đầm/váy, quần, áo, áo dài, áo bà ba), cùng màu và ngân sách ("dưới 420k") | `service.py`, `consultant.py` |
| Thu thập chiều cao, cân nặng, số đo | Trích từ tin hiện tại và gộp với lịch sử. Chiều cao/cân nặng chỉ được ghi nhận, không dùng để suy size | `nlu.py` (có sẵn), `consultant.py` |
| Kiểm tra hợp lệ, xác định thông tin thiếu | Kiểm tra miền giá trị (vd. ngực 60–150 cm). Chỉ hỏi đúng trường mà bảng size cần, giữ lại số đo đã có (`prefill`) | `MeasureCheck`, `measurement_form` |
| Tra cứu sản phẩm và bảng size | Ưu tiên bảng của sản phẩm, rồi đến bảng danh mục. Trả về `chart_source` = `product`/`category` | `catalog.py` |
| Đề xuất size kèm giải thích | Chọn size nhỏ nhất thỏa mọi giới hạn "dưới … cm", chỉ trong các size có biến thể đang bán. Có `explanation` và `size_chart` | `SizeConsultant.advise` |
| Tư vấn sản phẩm theo số đo | Lọc theo loại, ngân sách và biến thể khớp màu/size yêu cầu. Tính size gợi ý và tồn kho mẫu trên các biến thể khớp, ưu tiên còn hàng rồi giá thấp | `SizeConsultant.recommend_products` |
| Hỏi lại khi thiếu thông tin | `status=need_more_info`, `missing_fields`, `measurement_form` | |
| Không tìm thấy sản phẩm / bảng size | Báo mã không có. Nếu không có bảng thì chuyển nhân viên. Nếu bảng chỉ có số đo thành phẩm thì chỉ hiện bảng tham khảo | |
| Không tự suy đoán | Không chọn size gần nhất khi ngoài bảng. Không dùng dòng XL ước tính. Không biến FREESIZE thành cam kết vừa | |
| So sánh mẫu | Nhận các cách hỏi như “khác nhau thế nào”; so sánh tên, giá, màu, size và chất liệu khi dữ liệu có sẵn | `service.py` |
| Handoff khi không có mẫu vừa | Trả cờ `handoff` cùng nút `handoff_button` | `consultant.py` |

Quy tắc tính size dùng chung nằm trong `app/modules/size_consultant/sizing.py`. Các mã bảng size được xác nhận theo fixture v2.10 do `sales_assistant/catalog.py` quản lý cùng dữ liệu catalog.

## 3. Luồng xử lý

1. Pipeline Task 8 làm sạch đầu vào, che PII, rồi NLU phân loại ý định và trích số đo, mã, màu, size.
2. `SalesAssistant.respond`:
   - Có đúng 1 mã sản phẩm → `SizeConsultant.advise`.
   - Không có mã, nhưng có loại sản phẩm và số đo (ở tin này hoặc 3 lượt trước) → `SizeConsultant.recommend_products`.
   - Mã không có trong dữ liệu → báo không tìm thấy.
   - Không có gì để xác định sản phẩm → hỏi mã, tên hoặc loại sản phẩm.
3. `advise` đi theo nhánh sau:
   - Không có bảng size → `size_result{reason: no_size_chart}` và chuyển nhân viên.
   - Bảng không có quy tắc giới hạn → chỉ hiện bảng tham khảo (`reason: reference_only`), không tuyên bố độ vừa. Với bảng dùng chung của danh mục, thiếu số đo khách không được coi là có thể sửa được việc thiếu quy tắc size; bảng riêng của sản phẩm vẫn có thể yêu cầu số đo trước khi hiển thị thông tin tham khảo.
   - Số đo sai hoặc còn thiếu → `need_more_info` kèm `measurement_form`.
   - Đủ số đo → `smallest_match`. Không có size nào thỏa → `recommended_size: null` và chuyển nhân viên.

Chiều cao và cân nặng ngoài miền hợp lệ (lần lượt 130–200 cm và 30–150 kg) bị đánh dấu không hợp lệ, không được âm thầm bỏ qua khi hệ thống tính size từ các số đo khác.

## 4. Hợp đồng dữ liệu (bổ sung, không phá vỡ Task 8/9)

Các trường mới đều nằm trong `ui_components[].data`. Schema `OrchestrateResponse` không đổi.

`size_result`:

```json
{"product_code": "DA0837", "recommended_size": "M", "rule_applied": "fixture_strict_upper_bounds",
 "chart_id": 9, "chart_name": "Bảng size dùng chung - Đầm thiết kế (danh mục)", "chart_source": "category",
 "measurements_used": {"chest": 84, "waist": 68}, "required_fields": ["chest", "waist"],
 "explanation": "size M: vòng ngực dưới 86 cm, vòng eo dưới 70 cm; vòng ngực của chị 84 cm, vòng eo của chị 68 cm",
 "size_chart": {"S": {...}, "M": {...}, "L": {...}}, "in_stock": true, "stock_is_sample": true}
```

`reason` chỉ xuất hiện khi không đề xuất size, nhận một trong các giá trị `no_size_chart`, `reference_only`, `no_matching_row`.

`product_card` khi tư vấn sản phẩm theo số đo có thêm 3 trường: `suggested_size`, `size_rule`, `chart_source`. `entities.product_type` nhận một trong các giá trị `dam`, `quan`, `ao`, `ao_dai`, `ao_ba_ba`.

## 5. Kết quả kiểm thử

- Có 24 test Task 10 trong `tests/test_task10_size_consultant.py`, phủ đề xuất size, bảng tham khảo, số đo sai/thiếu, ngữ cảnh nhiều lượt, XL ước tính, mã không tồn tại, gợi ý sản phẩm, lọc ngân sách, không mẫu nào vừa, nút handoff và so sánh tự nhiên.
- 101 test hồi quy của Task 7, 8 và 9 vẫn pass nguyên trạng, không phải sửa test cũ nào.
- Kết quả hiện tại: **125/125 test pass** (24 Task 10 + 101 hồi quy); có một `DeprecationWarning` từ Starlette/AnyIO.
- Kết quả 14 hội thoại mẫu có trong [demo_results.md](demo_results.md).

## 6. Giới hạn và việc cần nhóm xác nhận

- **Quy tắc "dưới … cm"** chỉ áp cho các bảng 2, 4, 5, 6, 8, 9, giữ nguyên quyết định của Task 9. Bảng 7 (áo bà ba) và 15 (áo dài) cũng có cột "tối đa" nhưng chưa được xác nhận là quy tắc vừa, nên hiện chỉ hiển thị để tham khảo. Cần anh Thức hoặc anh Tài xác nhận để mở rộng.
- **Dòng XL ước tính** (id 15, 32, 33, 34) không được dùng để đề xuất. Hiện không mẫu nào trong dữ liệu đang bán XL thuộc các bảng này.
- **Tồn kho và giá** là dữ liệu mẫu (`stock_is_sample: true`), không phải số liệu kinh doanh thật.
- **Loại sản phẩm** nhận diện bằng từ khóa. Câu hỏi như "đồ đi tiệc" chưa được map sang loại cụ thể và sẽ được hỏi lại.
- **Nguồn catalog chỉ được dùng khi `SALES_FIXTURE_ENABLED=true`**. Khi tắt cờ, AI Service chạy pipeline Task 8 và không gọi `SizeConsultant`; tích hợp dữ liệu động từ NestJS cần một data provider/interface riêng, hiện chưa có.
- **Bộ lọc qua nhiều lượt**: mã/loại sản phẩm và một số số đo có thể lấy từ lịch sử, nhưng màu, size yêu cầu và ngân sách của luồng gợi ý hiện được đọc từ lượt hiện tại. Cần thống nhất với BA/Backend khi nào giữ hoặc thay các bộ lọc trước khi đổi hành vi.
- **Các điểm chất lượng dữ liệu cần AI Data/đầu mối sản phẩm xác nhận, không tự suy diễn trong code**:
  - Phạm vi bảng chart 7 dùng chung và size được bán riêng cho AO0998/AO1076.
  - Mô tả DA0837 đang cần đối chiếu với mã và tên sản phẩm; dữ liệu nguồn chưa được xác minh.
  - Ý nghĩa ngưỡng “dưới” so với “tối đa”, đặc biệt trường hợp số đo bằng đúng ngưỡng.
  - XL nội suy, xung đột số đo mô tả/biến thể của AD04687, và từ điển tên trường số đo.
- Việc nhận diện XL ước tính còn dựa trên row IDs của fixture v2.10; khi đổi dataset phải xác minh lại mapping trước khi dùng.
- Chưa tích hợp Website chính thức hay dữ liệu kinh doanh thực, đúng phạm vi mục 8 của Task 10.

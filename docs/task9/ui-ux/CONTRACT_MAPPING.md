# Đối chiếu dữ liệu và trạng thái Task 8 → thiết kế UI Task 9

Nguyễn Đặng Xuân Phát · 26/11/2026 · **thiết kế để review, chưa phải hợp đồng Task 9 đã được nhóm xác nhận**.

Nguồn chính đã đọc: `app/schemas.py`, `app/pipeline.py`, `app/main.py`, `docs/TASK8.md`, `tests/scenarios.json` tại `origin/main` commit **`35ed7075c1b83338ea31eb27801d205843de046b`**. Danh sách đầu vào và phụ thuộc: [INPUTS.md](INPUTS.md). Không sao chép source/snapshot Backend vào bộ thiết kế; đối chiếu trực tiếp các file tại commit nguồn đã nêu.

## 1. Biên hiện có và trách nhiệm UI

Task 7 giữ năm trường `reply_text`, `ui_components`, `handoff`, `intent`, `tools_used`. Task 8 bổ sung `request_id`, `status`, `entities`, `missing_fields`, `tool_calls`, `error`, `meta`.

- Request nội bộ hiện có: `request_id`, `conversation_id`, `message`, `history`, `context`. `message` không rỗng sau trim, tối đa 2.000 ký tự; `history` tối đa **6 lượt**, không phải 6 cặp, theo thời gian. Mỗi lượt chỉ có `role=user|assistant`, `content`; content cũng không rỗng và tối đa 2.000 ký tự.
- `POST /v1/ai/orchestrate` được ghi rõ là **Backend-to-AI**. Mockup không gọi endpoint này. Khi phát triển sau, UI gọi Backend của dự án qua adapter được Đức/Lợi xác nhận, không đặt `X-Service-Key`/khóa AI trong trình duyệt và không tự tạo `context` xác thực.
- Trong Task 8, `ui_components[].data` là dictionary, không có schema con chặt cho từng block. Cần kiểm tra dữ liệu ở biên adapter khi triển khai; không coi ví dụ trong tài liệu là mọi trường luôn có.
- `response_model_exclude_none=True` ở endpoint có thể làm trường null bị lược khỏi JSON. UI phải xử lý cả `null` lẫn không có trường, không suy thành số 0, hết hàng hoặc danh sách tùy chọn thật.
- Mã HTTP 401/422/499/500 khác với phản hồi hợp lệ HTTP 200 `fallback`. UI không được biến mọi response có `error` thành mất phản hồi.

## 2. Trạng thái: có trong source và đề xuất UI

Tên bắt đầu bằng `UI-` dưới đây là nhãn thiết kế trong bộ bàn giao, **không phải** mã API mới. Chuyển trạng thái cụ thể ở gateway chưa được Task 9 xác nhận; Đức/Lợi cần tiếp nhận các dòng “đề xuất”.

| Trạng thái UI | Điều kiện có căn cứ | Hiển thị / xử lý đề xuất | Mức xác minh và người cần xác nhận |
|---|---|---|---|
| UI-INITIAL | Chưa có hội thoại cục bộ; không có status Backend tương ứng | Lời chào, hướng dẫn ngắn, câu gợi ý được gắn nhãn nội dung UI đề xuất | Trạng thái cục bộ, không cần suy API; lời gợi ý chờ Tài/Nguyễn Trung Tiến |
| UI-DRAFT | Người dùng sửa composer | Giữ nội dung nháp, hiện focus/giới hạn nhập | Trạng thái cục bộ, hành vi đề xuất |
| UI-INVALID | Rỗng/toàn khoảng trắng hoặc vượt 2.000 ký tự; đang IME không được gửi bằng Enter | Không gửi, giải thích ngay cạnh input, không chỉ đổi màu | Giới hạn nội dung có trong schema; hành vi UI đề xuất |
| UI-SENDING | Đã nhận thao tác gửi hợp lệ nhưng chưa có response | Một tin người dùng, chỉ báo đang xử lý; chặn gửi yêu cầu lặp | Không có status `loading` trong schema; do client quản lý, Đức/Lợi xác nhận timeout/gateway |
| UI-BACKEND-WAIT | `status=need_backend_data` và `reply_text` tạm | Nếu gateway cung cấp được progress: cùng một vị trí phản hồi + chỉ báo chờ; kết quả cuối thay phần tạm. Không cho browser gọi `tool_calls` | Có status trong Task 8. Cách truyền progress là đề xuất; Task 8 chưa có SSE/streaming |
| UI-TEXT | Response cuối có `reply_text`, không có `product_card`; có thể là `success`, `need_more_info`, `out_of_scope`, `rejected` hoặc `fallback` | Hiển thị lời đáp thật; không tự gắn “không có sản phẩm” | Có trong schema/pipeline; không ánh xạ bằng cách nhìn mảng rỗng |
| UI-PRODUCTS | Có ≥1 `ui_components` hợp lệ `type=product_card` | Lời đáp + thẻ riêng dưới AI, đúng thứ tự dữ liệu | Có trong Task 8; data mapping Task 9 chờ Đức/Lợi và nhóm dữ liệu |
| UI-NEED-INFO | `status=need_more_info`; đọc `missing_fields`, `entities`, có thể có `measurement_form` | Hiện câu hỏi lại; chỉ xin trường còn thiếu. Không coi thiếu màu/ngân sách là luôn chặn tìm kiếm | Có status trong Task 8; lời đáp Task 9 chờ Tài/Nguyễn Trung Tiến |
| UI-NO-RESULTS | **Chưa có tín hiệu riêng được xác minh trong Task 8** | Mockup có màn trạng thái riêng, ghi rõ “minh họa trạng thái — chờ ánh xạ dữ liệu”. Sau này chỉ dùng khi Backend xác nhận tìm kiếm đã hoàn tất và không có kết quả | **Đề xuất cần Đức/Lợi xác nhận**; không suy từ `ui_components=[]` hoặc `context.products=[]` |
| UI-TRANSPORT-ERROR | Mạng/timeout phía UI hoặc gateway không trả response hợp lệ | Thông báo an toàn, giữ câu cần gửi lại; nút thử lại dùng cùng một lượt hiển thị | Đây là trạng thái client/gateway, không phải status Task 8 riêng; Đức/Lợi chốt timeout và retry |
| UI-HTTP-ERROR | Body `status=error` từ API hoặc lỗi HTTP 401/422/499/500 | Không đưa `error.details`, stack trace, khóa hay raw tool vào chat. Phân biệt lỗi có thể thử lại với lỗi cần chỉnh dữ liệu/hệ thống | Shape error có trong source; thông báo UI và routing qua gateway chờ Đức/Lợi |
| UI-FALLBACK | HTTP 200, `status=fallback`; `reply_text` vẫn dùng được, có thể có block và `error` | Giữ câu trả lời có căn cứ; không thay bằng màn mất kết nối hoặc tự gửi lại toàn bộ | Hành vi Task 8 đã xác minh trong `_fallback`; thông điệp phụ đề xuất chờ nghiệp vụ |
| UI-RETRY | Người dùng chủ động thử lại sau lỗi phù hợp | Dùng lại nội dung thất bại, không nhân đôi bubble người dùng; chặn nhấn lặp khi pending | Hành vi UI đề xuất. Cùng request ID không tự bảo đảm Backend idempotent; cần Đức/Lợi xác nhận |
| UI-PARTIAL-PRODUCT | Thẻ có dữ liệu hợp lệ nhưng thiếu ảnh, giá, tên, mô tả hoặc thuộc tính | Placeholder và nhãn chưa có dữ liệu; không dựng thuộc tính thay thế | Nullable/default trong schema; tên và định dạng dataset Task 9 cần nhóm dữ liệu xác nhận |
| UI-LONG-READING | Tin dài/nhiều tin; người dùng đã cuộn khỏi cuối transcript | Wrap từ/URL dài; vùng hội thoại cuộn riêng; chỉ tự cuộn khi đang ở gần cuối, hiện nút xem phản hồi mới nếu đang đọc cũ | Trạng thái cục bộ, đề xuất UX; không đổi nội dung AI |

### Khoảng trống quan trọng: không có kết quả

`_plan_search` hiện kiểm tra `if not ctx.products` rồi trả `need_backend_data` với `search_products`. Vì vậy `context.products=[]` có thể có nghĩa dữ liệu chưa được cung cấp, không chứng minh tìm kiếm đã xong và không có kết quả. `ui_components=[]` cũng xuất hiện với câu chào/giải thích/hỏi lại.

Nhóm kỹ thuật cần thống nhất tín hiệu kết thúc tìm kiếm rỗng, chẳng hạn metadata kết quả hoặc một field adapter riêng. Bộ UI không tự thêm trường đó vào contract đã xác nhận. `ProductResult` hoặc các nhãn `found/empty/error/not_requested` trong source UI cũ là domain của prototype, **không có trong response Task 8** và không được coi là chuẩn Backend.

## 3. Đối chiếu 7 UI block và giới hạn Task 9

| `ui_components[].type` thực tế | Dữ liệu do pipeline tạo | Dùng trong thiết kế Task 9 hiện tại | Giới hạn / cần phối hợp |
|---|---|---|---|
| `product_card` | `code`, `name?`, `price?`, `in_stock?`, `colors[]`, `sizes[]`, `url?` từ `VerifiedProduct` | Thẻ sản phẩm tách khỏi bubble, giá VND, chỉ thuộc tính thật trong bản ghi | Chưa có trường ảnh/mô tả chuẩn; liên kết `url` không được giả định route website chạy được trong bản thử |
| `size_result` | `product_code`, `recommended_size?`, `rule_applied?`, `in_stock?`, `show_size_chart=true` | Thiết kế có thể tiếp nhận kết quả tư vấn do Backend xác nhận; không tính size bằng UI | `show_size_chart` chỉ là boolean, không có bảng/URL. Không bịa bảng hoặc gợi size nếu thiếu dữ liệu |
| `measurement_form` | `missing_fields[]`, `invalid_fields[]`, `prefill{product_code,height,weight,chest,waist,hip}` | Tham chiếu luồng hỏi thêm; không ép dựng form khi chỉ cần mockup hội thoại cơ bản | Với size Task 8 cần mã + chiều cao + cân nặng + ít nhất **một** vòng; `body_measurement` là nhóm, không phải một ô API. Đức/Lợi và nghiệp vụ xác nhận trước triển khai Task 9 |
| `quick_replies` | `options[]` như “Tư vấn size”, “Xem mẫu mới”… | Có thể dùng mẫu nút gợi ý để bắt đầu/tiếp tục, ghi nội dung UI đề xuất nếu sửa copy | Không suy câu trên nút là chức năng Task 9 đã chạy; Tài/Nguyễn Trung Tiến xác nhận câu chữ |
| `policy_source` | Chỉ `title`, `source` trong block; `context.policies[].content` nằm trong dữ liệu đầu vào và được lời đáp sử dụng | Chỉ hiển thị khi có nguồn trong dữ liệu đã cung cấp; không đưa chính sách mẫu Task 8 thành cam kết cửa hàng | Block không bảo đảm `content`. Không tự trích điều khoản, phí hoặc số ngày; link ngoài cần kiểm tra an toàn |
| `handoff_button` | `label`; top-level `handoff` không luôn đồng nhất với block | **Không kết nối nhân viên thật** trong bộ mockup độc lập. Nếu cần minh họa hỗ trợ, ghi chưa tích hợp và không tạo số điện thoại/Zalo | `_fallback` có thể thêm button nhưng flag vẫn false. Cơ chế takeover/contacts chưa có trong hợp đồng này; không ghi đã chuyển phiên |
| `order_confirmation` | Đơn nháp `order_id`, `status`, mã/màu/size/số lượng/tổng phí/`hold_minutes`; pipeline thêm `confirm_action='/api/orders/confirm'` | **Ngoài phạm vi yêu cầu UI/UX Task 9 hiện tại**; không đưa nút đặt hàng/giữ hàng/thanh toán vào mockup mới | Chuỗi endpoint không xác nhận method/body/auth/ACK; `hold_minutes` không phải thời điểm hết hạn. Mẫu v0.2 cũ không được coi là khả năng của Task 9 |

Hành động sản phẩm trong mockup chỉ mở khu vực chi tiết **bản ghi mẫu trong màn thử nghiệm**, không nối giỏ hàng, đặt hàng hoặc thanh toán. Chỉ mở khi có payload hiện có; không tạo link chết hoặc suy đường dẫn từ mã.

## 4. Dữ liệu sản phẩm: biên Task 8 và nguồn Task 9

`VerifiedProduct` là dữ liệu do Backend xác thực, không phải schema nguyên bản của file nhóm dữ liệu. UI cần adapter đặt tên rõ, giữ lại nguồn bản ghi để review; không sửa file dữ liệu gốc để khớp mockup.

| Trường trên thẻ | Biên Task 8 đã có | Quy tắc hiển thị / khi thiếu |
|---|---|---|
| Mã | `code:string` | Giữ nguyên mã. Nếu thiếu mã hợp lệ, không gắn thẻ đó với một sản phẩm khác |
| Tên | `name:string|null` | Wrap nhiều dòng; thiếu thì “Chưa có tên sản phẩm” và giữ mã, không tự đặt tên |
| Giá | `price:integer|null`, VND, `>=0` | Format VND; null/thiếu → “Chưa có giá”. Số 0 chỉ được hiển thị nếu **nguồn thực sự cung cấp 0 hợp lệ**, không dùng 0 làm mặc định |
| Tình trạng hàng | `in_stock:boolean|null` | true/false chỉ theo dữ liệu; null/thiếu → chưa xác nhận, không đổi thành hết hàng |
| Màu | `colors:string[]`, mặc định `[]` | Chỉ hiển thị các giá trị có nguồn. Mảng rỗng không có nghĩa “không có màu” hoặc mọi màu đều hết hàng |
| Size | `sizes:string[]`, mặc định `[]` | Chỉ hiển thị size có trong bản ghi; không dùng bảng size chung để suy size đang bán/tồn kho |
| Ảnh và alt | Chưa có tên field chuẩn ở `VerifiedProduct`; model cho phép extra nhưng pipeline/schema không quy định ảnh | Dùng field ảnh thật sau khi truy vết dataset/adapter. Thiếu/hỏng ảnh → “Chưa có ảnh”, không lấy ảnh của SKU khác. Alt mô tả tối thiểu từ tên/mã đã có |
| Mô tả / thông tin cơ bản | Chưa có tên field chuẩn trong biên Task 8 | Chỉ dùng mô tả nguồn; không rút từ tên thành chất liệu/đặc tính mới. Thiếu → ẩn phần hoặc “Chưa có mô tả” theo đặc tả |
| Chi tiết sản phẩm | `url:string|null` có thể là relative route chưa hoạt động trong host độc lập | Mockup mở panel/modal bản ghi mẫu trong cùng màn. Không gọi URL thật hoặc gán link suy đoán |

Đối chiếu từng field trong dataset cụ thể nằm ở tài liệu truy vết dữ liệu của bộ bàn giao. Không sao chép giá/màu/size từ fixture Task 8 sang bản ghi cùng mã ở nhánh dữ liệu.

## 5. Tương tác và điểm tích hợp để kỹ thuật tiếp nhận

1. Enter gửi khi hợp lệ, Shift+Enter xuống dòng; `isComposing`/sự kiện IME phải được kiểm tra để tránh gửi nhầm. Gửi rỗng bị chặn trước adapter; trạng thái pending có khóa đồng bộ để tránh hai thao tác liên tiếp.
2. Một thao tác gửi ứng với một tin người dùng. Khi lỗi, giữ nội dung và vị trí lỗi; thử lại thay trạng thái cùng lượt, không append thêm bản sao. Không tự bật retry nghiệp vụ nền.
3. `need_backend_data` không phải lỗi: Task 8 trả `tool_calls` để NestJS xử lý, tối đa vòng gọi đề xuất 3 theo tài liệu. UI không thực thi tool. Task 8 chưa có SSE; nếu gateway chỉ trả response cuối thì chỉ hiện loading cục bộ, không giả vờ đã nhận progress.
4. Chỉ đưa phản hồi cuối vào history. AI Service stateless chưa lưu lịch sử theo `conversation_id`; cách giữ cùng phiên và gửi ≤6 lượt thuộc phía client/gateway khi triển khai. Thiết kế không tự thêm lưu dài hạn/đồng bộ tài khoản.
5. Phân biệt có câu trả lời `fallback` dùng được với timeout vận chuyển không có câu trả lời. `error.code` có thể phục vụ phân loại nội bộ; không đưa message/details kỹ thuật, `meta`, khóa, tools hoặc PII vào giao diện.
6. Trạng thái sản phẩm thiếu dữ liệu không tự biến thành lỗi mạng toàn cuộc chat. Một thẻ thiếu ảnh/giá vẫn có thể xem các trường còn lại có nguồn.
7. Giữ người đọc tin cũ; không cuộn xuống chỉ vì nhận block mới. Chỉ auto-scroll khi người dùng ở gần cuối hoặc vừa gửi. Chi tiết ngưỡng, focus và thông báo trình đọc màn hình nằm trong UI_SPEC.

## 6. Cần xác nhận trước phát triển thực tế

- **Đức/Lợi:** contract gateway Task 9, kết quả tìm kiếm rỗng, mapping ảnh/mô tả/chi tiết, cách truyền progress/timeout/error, giới hạn UI và quy tắc retry.
- **Tài/Nguyễn Trung Tiến:** câu gợi ý, lời chào, câu hỏi lại, không có kết quả/ngoài phạm vi; đâu là reply đã được nghiệp vụ xác nhận.
- **Thức/Đỗ Thanh Tiến:** dataset và commit được chọn, bảng đối chiếu bản ghi, ảnh, size/màu/stock, giá thiếu hoặc không hợp lệ; các tên field chuẩn.
- **Quốc:** phạm vi UI Task 9, tiêu chí kiểm tra, việc loại bỏ mọi giao dịch khỏi mockup mới.
- **Ánh Nguyên/Thiện Nhân:** nhận bộ trạng thái, bước kiểm tra, đối chiếu với test case Task 9 và ghi phản hồi thật.
- **Phúc:** nhận danh sách bàn giao và phụ thuộc mở, tổ chức review/chốt theo lịch; chưa có kết luận nghiệm thu trong bộ tài liệu này.

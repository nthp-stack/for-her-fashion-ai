# Hồ sơ xác nhận kỹ thuật dữ liệu hiển thị Task 11

**Ngày tiếp nhận:** 12/12/2026, UTC+7.

**Người phụ trách đối chiếu UI/UX:** Nguyễn Đặng Xuân Phát.

**Căn cứ:** hồ sơ xác nhận kỹ thuật do Đặng Ngọc Anh Đức cung cấp trong bộ đầu vào, kèm `Task11-Response-Swagger.zip`.

**Phương pháp:** tổng hợp quy tắc hiển thị, phân tích response và đối chiếu thiết kế tĩnh. Tài liệu không phải biên bản ký duyệt hoặc nghiệm thu toàn hệ thống.

## 1. Phạm vi xác nhận kỹ thuật

Theo xác nhận của phía AI Service, bản thử nghiệm Task 11 và kịch bản đã được kiểm tra trên Swagger. Phạm vi hiện tại xử lý **một sản phẩm mỗi báo giá**. Các trường và quy tắc dưới đây là căn cứ cập nhật mockup; phạm vi UI/UX chưa thực hiện kiểm thử HTTP độc lập.

### Thông tin sản phẩm và tiền

- Tìm thẻ type=quotation_card trong ui_components, đọc data.
- Tên: product_name; mã biến thể: sku; màu: color; size: size; số lượng: quantity; đơn giá: unit_price; tiền tệ: currency, hiện VND.
- Chỉ một dòng hàng: total_price là thành tiền dòng và **tiền hàng dự kiến**.
- Trên đơn nháp, subtotal và total hiện cùng bằng tiền hàng dự kiến.
- API chưa trả phí vận chuyển hoặc giảm giá: ẩn dòng hoặc Chưa xác định; chỉ hiển thị 0 khi API thực sự trả 0.
- Ví dụ trong hồ sơ xác nhận: AO0474 trắng/FREESIZE, 2 × 345.000đ thì response hiện trả tiền hàng 690.000đ. Số 720.000đ trên fixture cũ có 30.000đ phí mẫu, không dùng cho response hiện tại.

### Báo giá mới và xác nhận lại

- quote_id nhận biết báo giá mới; quote_version tăng khi phát hành báo giá tiếp theo trong cùng luồng.
- Khách đổi sản phẩm, màu, size hoặc số lượng: UI khóa nút xác nhận thẻ cũ.
- Chỉ bật trên thẻ mới có quote_status=PENDING_CONFIRMATION và requires_confirmation=true.
- Khi bấm, gửi nguyên confirmation_message của thẻ mới vào message với cùng conversation_id.
- Đổi màu dù tiền giữ nguyên vẫn phải xác nhận lại lựa chọn mới.

### Đơn nháp, khách hàng và dữ liệu mẫu

- Nhận type=order_confirmation và data.status=DRAFT: hiển thị order_id, nhãn **Đơn nháp thử nghiệm**, sản phẩm, số lượng và tiền hàng.
- Dùng quote_id để đối chiếu báo giá tương ứng.
- Response không có tên khách, điện thoại, email, địa chỉ: **ẩn phần thông tin khách hàng**.
- is_sample_data=true dùng gắn nhãn mẫu.
- Response chưa có trường ảnh: giữ ô **Chưa có ảnh**.

### Thiếu dữ liệu, lỗi và thử lại

- HTTP200 với status=need_more_info: hiển thị reply_text, dùng missing_fields hướng dẫn sửa đúng trường; giữ phần đã nhập.
- Có quotation_card kèm theo thì hiển thị báo giá hiện hành để khách xác nhận lại.
- Thiếu giá có thể có missing_fields rỗng, vẫn phải hiển thị reply_text.
- error.retryable=true: UI có thể có Thử lại.
- 401: bên tích hợp kiểm tra cấu hình xác thực. 422: sửa request trước khi gửi lại.
- Đây là trạng thái AI Service hiện tại; hợp đồng lỗi Backend NestJS được đối chiếu ở bước tích hợp sau, chưa được xác nhận.

## 2. Kịch bản kiểm tra do phía AI Service xác nhận

Hồ sơ xác nhận kỹ thuật ghi nhận kịch bản **Áo cổ V đắp chéo AO0839, trắng, size M** trên Swagger:

1. Báo giá 2 áo: tiền hàng 700.000đ.
2. Đổi thành 3 áo: tiền hàng 1.050.000đ, có mã báo giá mới.
3. Dùng mã 2 áo: API yêu cầu xác nhận lại.
4. Dùng mã mới: nhận thẻ đơn nháp 3 áo, tiền hàng 1.050.000đ.

Các kết quả trên được ghi nhận theo hồ sơ kỹ thuật của AI Service, chưa được tái hiện bằng HTTP độc lập trong phạm vi UI/UX. ZIP có response báo giá ban đầu, báo giá cập nhật và đơn nháp; **không có response riêng của bước sử dụng mã báo giá cũ**.

## 3. Tệp minh chứng được cung cấp

ZIP đầu vào: `Task11-Response-Swagger.zip`.
SHA256: `04095484939e2faece6f99054500f713155c9065e6f6786092bc1afc126c59c0`.

| Tệp | Nội dung đọc trực tiếp |
|---|---|
| [01-bao-gia-2-ao.json](sources/swagger/01-bao-gia-2-ao.json) | quotation_card: AO0839C063M, trắng/M, qty2, unit_price350000, total_price700000 VND; BG-995137CF2A9043A7, version1 |
| [02-bao-gia-cap-nhat-3-ao.json](sources/swagger/02-bao-gia-cap-nhat-3-ao.json) | Cùng SKU, qty3, total_price1050000 VND; BG-B3219FB78B9A4DB1, version2 |
| [03-don-nhap-3-ao.json](sources/swagger/03-don-nhap-3-ao.json) | order_confirmation: DRAFT-017144A43E634A15, status DRAFT, qty3, subtotal=total=1050000 VND; tham chiếu quote mới/version2 |

Cả ba có meta.mode=mock, meta.llm_called=false, is_sample_data=true. Chỉ là dữ liệu thử nghiệm, không xác nhận giá/tồn kho thật hoặc giao dịch kinh doanh. Không có request, endpoint, HTTP method hoặc conversation_id trong ZIP.

## 4. Quyết định UI tiếp nhận

- Cập nhật hình về cùng luồng AO0839 2→3 áo; không trộn AO0474 có phí mẫu.
- Dùng **Tiền hàng dự kiến**; bỏ phí/giảm giá không có trong response hiện tại.
- Báo giá cũ bị khóa, xác nhận cũ đặt lại khi đổi lựa chọn; bản mới cần xác nhận.
- Màn hình kiểm tra thông tin chỉ tóm tắt sản phẩm/tiền trước xác nhận; **không thêm form khách hoặc nút Tạo đơn nháp riêng** ngoài chuỗi xác nhận đã cung cấp.
- Khối nháp có nhãn thử nghiệm/mẫu, mã và quote đúng nguồn; không thông báo đặt hàng/thanh toán hoàn tất.
- Thiếu dữ liệu/lỗi theo quy tắc đã được AI Service xác nhận; thông báo minh họa chưa có JSON cụ thể được ghi là nội dung UI đề xuất.

## 5. Giới hạn xác nhận

Không mở rộng xác nhận này thành contract API đầy đủ, nghiệm thu UI, nghiệm thu AI/Backend hoặc tích hợp Website. Bộ ba response không chứa request schema, endpoint/method, conversation_id, JSON lỗi hay mô tả xử lý sau timeout. Khi đối chiếu nhánh nhận `task11-quotation-order` tại commit `6b0f8c3fa0e3dc7463d46c48aef0e35a9d0abe6c`, [README Task 11](README.md) và source đã cung cấp endpoint/request phía AI Service, quản lý phiên trong bộ nhớ và quy tắc xác nhận lặp cùng mã trả lại cùng nháp. Đây là căn cứ đọc source; kiểm thử runtime, hợp đồng NestJS và tra kết quả sau timeout vẫn cần bước tích hợp.

Chưa có kiểm thử HTTP độc lập trong phạm vi UI/UX, kết quả review bộ hình cập nhật hoặc xác nhận hợp đồng lỗi NestJS. Những điểm này không cản việc hoàn thiện mockup theo dữ liệu được cung cấp, nhưng cần đối chiếu khi triển khai. Chi tiết tại [05_ui_design.md](05_ui_design.md) và [PHOI_HOP_DU_LIEU_ANH_DUC.md](PHOI_HOP_DU_LIEU_ANH_DUC.md).

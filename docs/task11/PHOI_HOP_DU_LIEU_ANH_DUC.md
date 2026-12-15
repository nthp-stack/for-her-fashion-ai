# Đối chiếu và xác nhận dữ liệu hiển thị Task 11

**Người phụ trách UI/UX:** Nguyễn Đặng Xuân Phát.

**Nguồn xác nhận kỹ thuật:** hồ sơ do Đặng Ngọc Anh Đức cung cấp trong bộ đầu vào, ngày **12/12/2026** (UTC+7).

**Trạng thái:** đã đối chiếu dữ liệu và quy tắc của bản AI Service thử nghiệm, cập nhật mockup từ nhánh `giao-dien-mau-ai` và bàn giao riêng tài liệu/hình tại `docs/task11/` trên nhánh `task11-quotation-order`. Chưa có kết quả nghiệm thu bộ hình cập nhật.

**Căn cứ bổ sung trên nhánh nhận:** [README Task 11](README.md) và source tại commit `6b0f8c3fa0e3dc7463d46c48aef0e35a9d0abe6c` đã mô tả `POST /v1/ai/orchestrate`, request, phiên trong bộ nhớ và việc xác nhận lặp cùng mã trả lại cùng đơn nháp. Phần này được đọc từ source/tài liệu, chưa kiểm thử HTTP độc lập; không thay thế xác nhận hợp đồng NestJS.

## 1. Căn cứ và phạm vi

Theo hồ sơ xác nhận kỹ thuật của phía AI Service, bản thử xử lý **một sản phẩm mỗi báo giá** và kịch bản AO0839 trắng/M đã được kiểm tra trên Swagger. Phạm vi UI/UX là phân tích ba response và cập nhật thiết kế tĩnh, chưa kiểm thử HTTP độc lập. Ghi nhận chi tiết tại [DUC_CONFIRMATION_2026-12-12.md](DUC_CONFIRMATION_2026-12-12.md).

| Response | Dữ liệu chính |
|---|---|
| [01 — Báo giá 2 áo](sources/swagger/01-bao-gia-2-ao.json) | AO0839C063M, trắng/M, 2 × 350.000đ; total_price=700000; quote BG-995137CF2A9043A7, version 1 |
| [02 — Báo giá 3 áo](sources/swagger/02-bao-gia-cap-nhat-3-ao.json) | Cùng SKU, 3 áo; total_price=1050000; quote BG-B3219FB78B9A4DB1, version 2 |
| [03 — Nháp 3 áo](sources/swagger/03-don-nhap-3-ao.json) | DRAFT-017144A43E634A15; DRAFT, tham chiếu quote/version 2; subtotal=total=1.050.000đ |

Các mẫu có mode=mock, llm_called=false, is_sample_data=true. Không coi là giao dịch thật hoặc bằng chứng gọi AI thật. ZIP không có request/endpoint/method/conversation_id/lỗi hoặc response xác nhận mã cũ. Phép thử mã báo giá cũ yêu cầu xác nhận lại được ghi nhận theo hồ sơ kỹ thuật của AI Service; chưa có kết quả tái hiện HTTP độc lập trong phạm vi UI/UX.

## 2. Kết quả thống nhất dữ liệu D01–D08

| Mã | Nội dung được phía AI Service xác nhận | Điều chỉnh UI / khi thiếu | Trạng thái và phần còn mở |
|---|---|---|---|
| D01 — Sản phẩm | quotation_card.data: product_name, sku, color, size, quantity; một sản phẩm/báo giá | Một dòng sản phẩm/biến thể; không giỏ nhiều dòng; giữ phần đã nhập khi thiếu | **Đã xác nhận phạm vi hiện tại**. Chưa mẫu đổi sản phẩm/màu/size |
| D02 — Giá | unit_price; total_price vừa thành tiền dòng vừa tiền hàng dự kiến; currency hiện VND | Định dạng VND, lấy tiền từ response; không tự tính bù trường thiếu | **Đã xác nhận**; AO0839 700.000đ → 1.050.000đ |
| D03 — Tổng/phí | Quote total_price; nháp subtotal/total cùng tiền hàng; chưa ship/discount | Nhãn **Tiền hàng dự kiến**; ẩn phí hoặc Chưa xác định; 0 chỉ khi API trả 0; bỏ 720.000đ/30.000đ cũ | **Đã xác nhận hiện tại**. Phí/discount tương lai chưa có contract |
| D04 — Xác nhận | quote_id nhận diện mới; quote_version tăng; chỉ thẻ mới PENDING_CONFIRMATION và requires_confirmation=true; gửi nguyên confirmation_message vào message cùng conversation_id | Khóa thẻ cũ khi đổi lựa chọn; không lấy request_id thay quote_id, không tự ghép chuỗi | **Đã xác nhận quy tắc**. Request/endpoint/method và quản lý conversation_id chưa có trong ZIP |
| D05 — Cập nhật | Đổi sản phẩm/màu/size/qty phải xác nhận lại, dù giá không đổi; mã cũ yêu cầu xác nhận lại, mã mới tạo DRAFT theo kết quả kiểm tra trong hồ sơ AI Service | Nhãn trước/mới, trạng thái chờ, không tiền cũ cho lựa chọn mới; 2→3 đúng JSON | **Đã có cặp trước–sau số lượng**. Chưa JSON mã cũ hoặc đổi màu/size/sản phẩm |
| D06 — Nháp/khách | order_confirmation.status=DRAFT; order_id, sản phẩm/qty/tiền, quote_id; không trường khách; is_sample_data=true | **Đơn nháp thử nghiệm**, nhãn mẫu; **ẩn cả khối khách**; không thêm nút tạo nháp riêng hoặc form thu thập | **Đã xác nhận cho mẫu hiện tại**. Không coi là đặt hàng/thanh toán hoàn tất |
| D07 — Thiếu/lỗi | HTTP200 need_more_info: reply_text+missing_fields, giữ input; missing_fields rỗng vẫn reply_text; có card thì hiện bản hiện hành. retryable=true có thể Thử lại; 401 kiểm tra xác thực; 422 sửa request | Tách thiếu/lỗi; không thêm đăng nhập; không lộ lỗi nhạy cảm; không gửi lặp request sai | **Đã xác nhận hướng xử lý AI Service**. JSON lỗi, NestJS, chống trùng/timeout còn cần bước tích hợp |
| D08 — Ảnh/mẫu | Response chưa có ảnh; is_sample_data gắn nhãn mẫu | Chưa có ảnh; không lấy ảnh khác, không cam kết tồn kho thật | **Đã xác nhận**. Chưa có asset hoặc dữ liệu vận hành thật |

Mapping và quy tắc hiển thị của bản thử hiện tại đã có hồ sơ xác nhận, đủ căn cứ hoàn thiện mockup. Request phía AI Service đã được mô tả trên nhánh nhận; đối chiếu request thực tế, lỗi NestJS và kiểm thử runtime thuộc bước tích hợp, không chặn hoàn thiện thiết kế.

## 3. Bộ hình phục vụ đối chiếu kỹ thuật

| Mục đích | Desktop PNG / SVG | Mobile PNG / SVG |
|---|---|---|
| Q1 — 2 áo/700.000đ, chờ xác nhận | [PNG](ui_mockup/09-quote-fixture-desktop.png) / [SVG](ui_mockup/09-quote-fixture-desktop.svg) | [PNG](ui_mockup/09-quote-fixture-mobile.png) / [SVG](ui_mockup/09-quote-fixture-mobile.svg) |
| Đổi 2→3, khóa bản cũ | [PNG](ui_mockup/04-change-selection-desktop.png) / [SVG](ui_mockup/04-change-selection-desktop.svg) | [PNG](ui_mockup/04-change-selection-mobile.png) / [SVG](ui_mockup/04-change-selection-mobile.svg) |
| Đang cập nhật | [PNG](ui_mockup/05-updating-quote-desktop.png) / [SVG](ui_mockup/05-updating-quote-desktop.svg) | [PNG](ui_mockup/05-updating-quote-mobile.png) / [SVG](ui_mockup/05-updating-quote-mobile.svg) |
| Q2 — 3 áo/1.050.000đ | [PNG](ui_mockup/06-updated-quote-desktop.png) / [SVG](ui_mockup/06-updated-quote-desktop.svg) | [PNG](ui_mockup/06-updated-quote-mobile.png) / [SVG](ui_mockup/06-updated-quote-mobile.svg) |
| Kiểm tra Q2 trước xác nhận | [PNG](ui_mockup/10-check-information-fixture-desktop.png) / [SVG](ui_mockup/10-check-information-fixture-desktop.svg) | [PNG](ui_mockup/10-check-information-fixture-mobile.png) / [SVG](ui_mockup/10-check-information-fixture-mobile.svg) |
| D — Đơn nháp 3 áo | [PNG](ui_mockup/11-draft-order-fixture-desktop.png) / [SVG](ui_mockup/11-draft-order-fixture-desktop.svg) | [PNG](ui_mockup/11-draft-order-fixture-mobile.png) / [SVG](ui_mockup/11-draft-order-fixture-mobile.svg) |
| Thiếu/sai dữ liệu, nội dung UI đề xuất | [PNG](ui_mockup/07-data-states-desktop.png) / [SVG](ui_mockup/07-data-states-desktop.svg) | [PNG](ui_mockup/07-data-states-mobile.png) / [SVG](ui_mockup/07-data-states-mobile.svg) |
| Lỗi/retry, nội dung UI đề xuất | [PNG](ui_mockup/08-process-states-desktop.png) / [SVG](ui_mockup/08-process-states-desktop.svg) | [PNG](ui_mockup/08-process-states-mobile.png) / [SVG](ui_mockup/08-process-states-mobile.svg) |

Danh sách đủ 23 cặp tại [05_ui_design.md](05_ui_design.md). Tên file 09–11 được giữ, nội dung thay bằng response mới. Mở PNG trực tiếp hoặc SVG bằng trình duyệt/công cụ vector; nút trên hình không chạy API. Phiên bản trước được bảo toàn trong hồ sơ lưu trữ, không dùng làm báo giá hiện hành.

## 4. Phạm vi đối chiếu thiết kế

Trình tự đối chiếu: nhóm 09 → 04–06 → 10 → 11. Kiểm tra biến thể, số lượng, tiền hàng dự kiến, định danh và phiên bản báo giá, mã đơn nháp, trạng thái khóa báo giá cũ và yêu cầu xác nhận lại.

Nhóm 10 tóm tắt báo giá hiện hành trước xác nhận, không bổ sung biểu mẫu khách hàng hoặc hành động tạo đơn nháp riêng. Nhóm trạng thái lỗi và thiếu thông tin là nội dung UI đề xuất theo quy tắc đã xác nhận; chưa có JSON lỗi để đối chiếu từng thông báo. Request, conversation_id, hợp đồng lỗi NestJS và cơ chế chống trùng sau timeout thuộc bước tích hợp.

Chưa có kết quả review hoặc nghiệm thu bộ hình cập nhật.

## 5. Điểm tiếp nhận ở bước tích hợp

- Đối chiếu request thực tế, conversation_id và xác thực theo README/schema phía AI Service; bộ ba response không chứa các phần request. Không suy từ tên ZIP rằng có hợp đồng NestJS đầy đủ.
- JSON need_more_info, thiếu giá với missing_fields rỗng, 401/422/retryable; contract lỗi NestJS.
- Kiểm tra kết quả/chống trùng sau timeout xác nhận. AI Service đã mô tả trả lại cùng mã nháp khi xác nhận lặp cùng báo giá trong cùng phiên; chưa kiểm thử runtime, không khẳng định retry luôn an toàn sau khởi động lại hoặc mất phiên.
- Bổ sung response mẫu cho đổi màu/size/sản phẩm/hủy và OUT_OF_STOCK. README/source nhánh nhận đã nêu hết hàng trả need_more_info, entities.quote_status=OUT_OF_STOCK và missing_fields=["variant"], không thẻ báo giá/nháp; UI hiển thị reply_text để chọn lại. Đây là đối chiếu source, chưa kiểm thử HTTP; nhiều sản phẩm chưa thuộc bản thử hiện tại.
- Review trực tiếp bộ hình cập nhật và kiểm thử thao tác khi có Frontend. Phần hiện tại chỉ thiết kế/tài liệu, không tích hợp Website.

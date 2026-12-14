# Task 11 — Thiết kế báo giá và đơn nháp trong hội thoại

**Thành viên:** Nguyễn Đặng Xuân Phát — Phụ trách UI/UX.

**Dự án:** For Her Fashion — AI Sales Assistant.

**Ngày cập nhật:** 12/12/2026, giờ Việt Nam UTC+7. Thời hạn phần việc: **11/12/2026**.

**Phạm vi:** mockup SVG chỉnh sửa được, PNG và tài liệu mô tả; không lập trình Frontend, Backend hoặc tích hợp Website chính thức.

**Phiên bản bàn giao:** bộ thiết kế từ nhánh `giao-dien-mau-ai`, commit `8a691e93a668e7c24e65befbd0b86eff51ce056e`, được bổ sung riêng vào `docs/task11/` trên nhánh `task11-quotation-order`. Phiên bản kế thừa trước cập nhật: `78d598bbb30f692076d8e966c88b2e9b279e3903`. Không hợp nhất lịch sử nhánh giao diện hoặc đưa mã ứng dụng Frontend vào AI Service. Chưa có kết quả nghiệm thu bộ hình cập nhật.

**Đối chiếu nguồn nhánh nhận:** đọc tài liệu và source tại commit `6b0f8c3fa0e3dc7463d46c48aef0e35a9d0abe6c`. [README Task 11](README.md) đã mô tả `POST /v1/ai/orchestrate`, các trường request, phiên hội thoại trong bộ nhớ và việc xác nhận lại cùng báo giá trả mã nháp đã cấp. [Schema tại phiên bản đối chiếu](https://github.com/nthp-stack/for-her-fashion-ai/blob/6b0f8c3fa0e3dc7463d46c48aef0e35a9d0abe6c/app/schemas.py) là nguồn request phía AI Service. Đây là kiểm tra source/tài liệu, chưa chạy HTTP độc lập; giới hạn dữ liệu của bộ ba response và hợp đồng tích hợp NestJS được phân biệt ở mục 9.

## 1. Nội dung hoàn thiện và mức xác nhận

Giữ bộ **23 SVG + 23 PNG**, cập nhật về cùng luồng **AO0839 trắng/M: 2 áo → 3 áo → đơn nháp 3 áo**. Hậu tố `fixture` trong tên file 09–11 được giữ để bảo toàn liên kết; nội dung hiện dùng response Swagger mới, không dùng lại snapshot AO0474 có phí mẫu.

Căn cứ hồ sơ xác nhận kỹ thuật do Đặng Ngọc Anh Đức cung cấp trong bộ đầu vào, bản AI Service Task 11 xử lý **một sản phẩm mỗi báo giá**. Theo xác nhận của phía AI Service, kịch bản đã được kiểm tra trên Swagger; phạm vi đối chiếu UI/UX là phân tích ba response và thiết kế tĩnh, chưa kiểm thử HTTP độc lập. Dữ liệu có `meta.mode=mock`, `meta.llm_called=false`, `is_sample_data=true`, chưa phải giá/tồn kho kinh doanh hoặc AI thật.

| Nhiệm vụ | Cách hoàn thiện thiết kế | Minh chứng |
|---|---|---|
| Kế thừa chatbot Task trước | Giữ header, tác giả tin nhắn, transcript, composer, màu/font và bố cục | Toàn bộ hình; căn cứ mục 2 |
| Báo giá trong hội thoại | Khối có cấu trúc dưới phần giải thích; sản phẩm và tiền tách rõ | 09; 01 là thiếu thông tin |
| Tên, màu, size, số lượng, đơn giá | Đọc đúng quotation_card.data; SKU làm ngữ cảnh biến thể | 09, 06, 10; mapping mục 3 |
| Tổng tiền dự kiến | Nhãn **Tiền hàng dự kiến** cho total_price; không hiểu là tổng đã gồm phí | 09: 700.000đ; 06/10/11: 1.050.000đ |
| Chờ khách xác nhận | Nhắc kiểm tra lựa chọn, nút xác nhận/thay đổi; khóa bản cũ | 09, 04–06, 10 |
| Đơn hàng nháp | Đơn nháp thử nghiệm, mã/quote tham chiếu, sản phẩm, qty/tiền; không giao dịch thật | 11; 03 là đang ghi nhận |
| Thay đổi/cập nhật | 2 → 3 áo, bản cũ khóa, đang cập nhật, bản mới xác nhận lại | 04–06; mục 6 |
| Phối hợp dữ liệu AI Service | Tiếp nhận mapping/quy tắc đã xác nhận; tách phụ thuộc tích hợp còn mở | [Tài liệu phối hợp](PHOI_HOP_DU_LIEU_ANH_DUC.md), [ghi nhận xác nhận](DUC_CONFIRMATION_2026-12-12.md) |

Xác nhận dữ liệu không đồng nghĩa bộ hình cập nhật đã được review hoặc nghiệm thu. Hành vi nút/request và Backend chặn báo giá cũ không được suy ra từ mockup.

## 2. Căn cứ kế thừa và nguồn hiện hành

| Đầu vào | Vị trí | Nội dung sử dụng / giới hạn |
|---|---|---|
| Chatbot Task 8.2 | [CSS chatbot tại commit kế thừa](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/chatbot-source/src/styles.css) | Kế thừa khung, header/composer, màu đỏ/trắng; không chép app sang AI Service |
| Mockup Task 9 | [CSS mockup](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/docs/task9/ui-ux/mockups/mockup.css), [UI_SPEC Task 9](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/docs/task9/ui-ux/UI_SPEC.md) | Phân biệt tin nhắn, bố cục/responsive, quy tắc nhập; không coi prompt cũ là bằng chứng API chạy |
| Hồ sơ xác nhận kỹ thuật của AI Service | [DUC_CONFIRMATION_2026-12-12.md](DUC_CONFIRMATION_2026-12-12.md) | Quy tắc hiển thị/xác nhận lại/nháp/lỗi của bản thử hiện tại |
| Response 01 | [01-bao-gia-2-ao.json](sources/swagger/01-bao-gia-2-ao.json) | 2 áo, 700.000 VND, version 1 |
| Response 02 | [02-bao-gia-cap-nhat-3-ao.json](sources/swagger/02-bao-gia-cap-nhat-3-ao.json) | 3 áo, 1.050.000 VND, version 2 |
| Response 03 | [03-don-nhap-3-ao.json](sources/swagger/03-don-nhap-3-ao.json) | DRAFT 3 áo, tham chiếu quote/version 2 |
| Khảo sát GitHub 11/12 | [GITHUB_DATA_SYNC.md](GITHUB_DATA_SYNC.md) | Hồ sơ lịch sử về commit/fixture cũ; không thay xác nhận hiện hành |

ZIP gốc SHA256: `04095484939e2faece6f99054500f713155c9065e6f6786092bc1afc126c59c0`. ZIP chỉ có response, không có OpenAPI đầy đủ, request, endpoint, HTTP method hoặc conversation_id. Không tự tạo các phần thiếu.

### Hướng thị giác kế thừa

| Vai trò | Quy ước |
|---|---|
| Hành động/focus | Đỏ #aa1e1e, focus/chữ nhấn #951d1d |
| Nội dung | Chính #252020, phụ #6d6169, đường chia #e6dfe3 |
| Bề mặt | Trắng; nền #f6f4f1; vùng nhạt #fcf5f5; tin khách #f9eeee |
| Font | Segoe UI cục bộ; thương hiệu Georgia theo bộ mẫu cũ; không tải font ngoài |
| Chữ/nhịp | Nội dung khoảng 16px, phụ 12–15px, tiêu đề 18–27px; nhịp 4/8px |
| Điều khiển | CTA khoảng 48px, nút gửi 44×44px; khóa có lý do bằng chữ, không chỉ đổi màu |

Đây là hướng kế thừa để review, chưa gọi là brandbook Web đã phê duyệt.

## 3. Ánh xạ dữ liệu được AI Service xác nhận

`Q1` là response 01, `Q2` là response 02, `D` là response 03. Trong ba mẫu, dữ liệu ở `/ui_components/0/data`; khi triển khai phải tìm **theo type**, không mặc định vị trí 0.

### 3.1. Báo giá

| Trường UI | Trường nguồn trong quotation_card.data | Giá trị mẫu / quy tắc | Xử lý thiếu |
|---|---|---|---|
| Loại khối | ui_components[].type=quotation_card | Thẻ riêng dưới phản hồi AI | Không suy thẻ từ văn bản |
| Tên | product_name | Áo cổ V đắp chéo AO0839 | Chưa có tên; không dùng tên sản phẩm khác |
| Mã / SKU | product_code, sku | AO0839 / AO0839C063M | Không tự tạo mã |
| Màu / size | color, size | trắng / M | Hướng dẫn bổ sung theo phản hồi |
| Số lượng | quantity | Q1=2; Q2=3 | Không mặc định 1 |
| Đơn giá | unit_price, currency | 350000 VND → 350.000đ | Chưa có đơn giá; vẫn hiện reply_text |
| Thành tiền / tiền hàng dự kiến | total_price, currency | Q1=700.000đ; Q2=1.050.000đ | Chưa xác định; không tự tính bù |
| Phí/giảm giá | Chưa có | Ẩn dòng hoặc Chưa xác định | Không dùng 0 thay giá trị không có |
| Định danh/phiên bản | quote_id, quote_version | Q1=BG-995137CF2A9043A7 / 1; Q2=BG-B3219FB78B9A4DB1 / 2 | Không lấy request_id thay hoặc tự sinh |
| Trạng thái | quote_status | PENDING_CONFIRMATION → Chờ xác nhận báo giá | Không suy từ success ngoài cùng |
| Quyền xác nhận | requires_confirmation + quote_status | Chỉ bản hiện hành có true và PENDING_CONFIRMATION; khóa khi gửi/cập nhật | Không tự bật khi thiếu căn cứ |
| Chuỗi xác nhận | confirmation_message | Gửi nguyên chuỗi của bản mới vào message, cùng conversation_id | Không tự ghép lại chuỗi |
| Nhãn mẫu | is_sample_data | true → Dữ liệu mẫu | Không coi là dữ liệu kinh doanh thật |
| Ảnh | Không có | Chưa có ảnh | Không dùng ảnh sản phẩm khác |

Vì bản thử chỉ một sản phẩm mỗi báo giá, `total_price` vừa là thành tiền dòng vừa là **tiền hàng dự kiến**. Không cộng lặp khi cùng số tiền xuất hiện ở dòng hàng và tổng hợp; không gọi đó là tổng thanh toán đã gồm phí.

`data.status` và `data.quote_status` đang cùng giá trị; theo hồ sơ xác nhận kỹ thuật, UI dùng **quote_status** cho điều kiện xác nhận. Hiển thị màu từ `data.color="trắng"`, không lấy `entities.color="trang"` làm nhãn khách đọc. `in_stock=true` trong dữ liệu mẫu không được biến thành cam kết tồn kho thật.

Không đưa phí 30.000đ hoặc tổng 720.000đ của fixture cũ vào bộ hình hiện hành. Theo hồ sơ xác nhận kỹ thuật, ví dụ AO0474 2 × 345.000đ tương ứng 690.000đ tiền hàng; bộ hình chính dùng AO0839 đúng ba response, không trộn hai sản phẩm.

### 3.2. Đơn nháp

| Trường UI | Trường nguồn trong order_confirmation.data | Giá trị / quy tắc |
|---|---|---|
| Trạng thái | status=DRAFT | **Đơn nháp thử nghiệm**; chưa phải đặt hàng/thanh toán hoàn tất |
| Mã nháp | order_id | DRAFT-017144A43E634A15 |
| Báo giá tham chiếu | quote_id, quote_version | BG-B3219FB78B9A4DB1, version 2, khớp Q2 |
| Sản phẩm/biến thể | product_name, product_code, sku, color, size | AO0839 trắng/M, cùng Q2 |
| Số lượng/đơn giá | quantity, unit_price, currency | 3 / 350.000đ / VND |
| Tiền hàng | subtotal, total | Cùng 1.050.000đ; hiện chưa có phí/giảm giá |
| Nhãn dữ liệu mẫu | is_sample_data | true |
| Thông tin khách | Không có tên/điện thoại/email/địa chỉ | **Ẩn cả khối**, không thêm form trống |
| Ảnh/phí/thời hạn | Không có | Chưa có ảnh; không tự thêm phí, giữ hàng hoặc countdown |

`status=success` ngoài cùng chỉ nghĩa là xử lý response thành công, không đổi thành “Đặt hàng thành công”. Không hiển thị request_id hoặc nội dung kỹ thuật không giúp khách quyết định.

## 4. Danh sách mockup và cách xem

Mở PNG bằng trình xem ảnh; SVG bằng trình duyệt/công cụ vector. Không cần app, server hay dịch vụ thật. Board dài trình bày toàn transcript, không phải viewport vận hành.

| Nhóm | Nội dung cập nhật | Desktop | Mobile |
|---|---|---|---|
| 01 | Thiếu thông tin; chưa có tiền để xác nhận | [SVG](ui_mockup/01-quote-desktop.svg) / [PNG](ui_mockup/01-quote-desktop.png) | [SVG](ui_mockup/01-quote-mobile.svg) / [PNG](ui_mockup/01-quote-mobile.png) |
| 02 | Cần xác nhận lại bản mới; need_more_info minh họa | [SVG](ui_mockup/02-check-information-desktop.svg) / [PNG](ui_mockup/02-check-information-desktop.png) | [SVG](ui_mockup/02-check-information-mobile.svg) / [PNG](ui_mockup/02-check-information-mobile.png) |
| 03 | Đang ghi nhận nháp, chưa có order_id | [SVG](ui_mockup/03-draft-order-desktop.svg) / [PNG](ui_mockup/03-draft-order-desktop.png) | [SVG](ui_mockup/03-draft-order-mobile.svg) / [PNG](ui_mockup/03-draft-order-mobile.png) |
| 04 | Đổi 2 → 3 áo; khóa báo giá cũ | [SVG](ui_mockup/04-change-selection-desktop.svg) / [PNG](ui_mockup/04-change-selection-desktop.png) | [SVG](ui_mockup/04-change-selection-mobile.svg) / [PNG](ui_mockup/04-change-selection-mobile.png) |
| 05 | Đang cập nhật cho 3 áo; chưa dùng tiền cũ | [SVG](ui_mockup/05-updating-quote-desktop.svg) / [PNG](ui_mockup/05-updating-quote-desktop.png) | [SVG](ui_mockup/05-updating-quote-mobile.svg) / [PNG](ui_mockup/05-updating-quote-mobile.png) |
| 06 | Q2, version 2, 3 áo/1.050.000đ; xác nhận lại | [SVG](ui_mockup/06-updated-quote-desktop.svg) / [PNG](ui_mockup/06-updated-quote-desktop.png) | [SVG](ui_mockup/06-updated-quote-mobile.svg) / [PNG](ui_mockup/06-updated-quote-mobile.png) |
| 07 | Thiếu trường, thiếu giá dù missing_fields rỗng, số lượng sai, nội dung rỗng | [SVG](ui_mockup/07-data-states-desktop.svg) / [PNG](ui_mockup/07-data-states-desktop.png) | [SVG](ui_mockup/07-data-states-mobile.svg) / [PNG](ui_mockup/07-data-states-mobile.png) |
| 08 | Retryable, 401, 422, chưa rõ kết quả nháp | [SVG](ui_mockup/08-process-states-desktop.svg) / [PNG](ui_mockup/08-process-states-desktop.png) | [SVG](ui_mockup/08-process-states-mobile.svg) / [PNG](ui_mockup/08-process-states-mobile.png) |
| 09 | Q1, 2 áo/700.000đ, chờ xác nhận | [SVG](ui_mockup/09-quote-fixture-desktop.svg) / [PNG](ui_mockup/09-quote-fixture-desktop.png) | [SVG](ui_mockup/09-quote-fixture-mobile.svg) / [PNG](ui_mockup/09-quote-fixture-mobile.png) |
| 10 | Kiểm tra Q2 mới nhất trước xác nhận; không thêm form hoặc bước tạo nháp riêng | [SVG](ui_mockup/10-check-information-fixture-desktop.svg) / [PNG](ui_mockup/10-check-information-fixture-desktop.png) | [SVG](ui_mockup/10-check-information-fixture-mobile.svg) / [PNG](ui_mockup/10-check-information-fixture-mobile.png) |
| 11 | DRAFT 3 áo, mã/quote/tiền đúng response 03 | [SVG](ui_mockup/11-draft-order-fixture-desktop.svg) / [PNG](ui_mockup/11-draft-order-fixture-desktop.png) | [SVG](ui_mockup/11-draft-order-fixture-mobile.svg) / [PNG](ui_mockup/11-draft-order-fixture-mobile.png) |
| Tablet 768px | Nhóm 01 ở chiều rộng trung gian | [SVG](ui_mockup/01-quote-tablet.svg) / [PNG](ui_mockup/01-quote-tablet.png) | — |

**Thứ tự review:** 09 → 04 → 05 → 06 → 10 → 03 → 11. Chỉ 09, 06/10, 11 có JSON tương ứng. Nhóm chờ/lỗi/thiếu thông tin là nội dung UI đề xuất theo quy tắc AI Service xác nhận, không phải ảnh chụp response lỗi chưa được cung cấp.

## 5. Thành phần và hành vi thiết kế

Tên nhóm là trách nhiệm thiết kế, không tuyên bố đã lập trình React.

| Thành phần | Trách nhiệm / dữ liệu | Hành vi dự kiến | Trạng thái |
|---|---|---|---|
| Khung chat/header/composer | Trợ lý, nhãn mẫu, tin nhắn/input | Gửi, đóng/thu gọn nếu có; transcript cuộn riêng | Rỗng, nhập, chờ, lỗi |
| Khối báo giá | quotation_card.data, sản phẩm/biến thể/qty/giá | Xem lại, yêu cầu thay đổi | Thiếu trường, cập nhật, hiện hành, bản cũ |
| Khu vực tiền | total_price/currency; nháp subtotal/total | Tiền hàng dự kiến; không tự thêm phí | Có tiền, thiếu giá |
| Hành động xác nhận | quote_id/version/status/requires_confirmation/confirmation_message | Chỉ gửi chuỗi bản hiện hành; khóa gửi lặp | Khả dụng, khóa, đang gửi |
| Tóm tắt trước xác nhận | Lựa chọn/tiền của bản mới nhất | Kiểm tra rồi xác nhận hoặc sửa | Chờ xác nhận, cần xác nhận lại |
| Khối nháp | order_confirmation có status DRAFT | Mã/quote/tiền; xem lại/yêu cầu sửa | Đang ghi nhận, có nháp, chưa rõ kết quả |
| Thông báo/thử lại | reply_text, missing_fields, error.retryable, HTTP status nếu được cung cấp | Bổ sung đúng phần thiếu; giữ nội dung; retry khi cho phép | need_more_info, retryable, 401, 422 |

### Quy tắc xác nhận của AI Service

1. Tìm quotation_card **hiện hành**, không chọn bản đầu trong lịch sử vì còn nút.
2. Đổi sản phẩm/màu/size/qty: khóa nút thẻ cũ ngay, kể cả giá không đổi; nhãn “Bản trước không còn dùng để xác nhận”.
3. Chỉ bật bản mới có quote_status=PENDING_CONFIRMATION và requires_confirmation=true, không đang cập nhật/gửi, tương ứng lựa chọn hiện tại.
4. Gửi nguyên confirmation_message của bản mới vào message, **cùng conversation_id** của luồng. Không tự ghép chuỗi hoặc tạo hội thoại mới.
5. ZIP không có conversation_id/request/endpoint/method. Tầng tích hợp phải lấy context thật và đối chiếu request; tài liệu không tự đặt ID.
6. Khi response trả DRAFT thì hiển thị nháp. **Không thêm bước thu thập khách hàng hoặc nút “Tạo đơn nháp” riêng sau xác nhận**; chuỗi xác nhận là thao tác dẫn tới DRAFT theo luồng đã được phía AI Service xác nhận.

Nút PNG/SVG chỉ minh họa, không gửi message, gọi endpoint đơn hàng hoặc giữ hàng.

## 6. Luồng chính và thay đổi lựa chọn

1. Yêu cầu AO0839 trắng/M, 2 áo → Q1: 350.000đ/áo, tiền hàng dự kiến 700.000đ, quote BG-995137CF2A9043A7/version 1.
2. Khách đổi thành 3 áo → khóa Q1, đặt lại xác nhận; không dùng 700.000đ cho lựa chọn mới.
3. Đang cập nhật → giữ lựa chọn mới, không gửi lặp hoặc xác nhận Q1.
4. Q2: BG-B3219FB78B9A4DB1/version 2, 3 áo, 1.050.000đ → kiểm tra và xác nhận lại.
5. Bấm xác nhận → gửi nguyên **Xác nhận báo giá BG-B3219FB78B9A4DB1** với cùng conversation_id.
6. Chờ → “Đang ghi nhận đơn nháp”, chưa dựng order_id/thông báo thành công.
7. D: DRAFT-017144A43E634A15, 3 áo, subtotal=total=1.050.000đ, quote/version trỏ Q2 → “Đơn nháp thử nghiệm”.

Theo hồ sơ xác nhận kỹ thuật của AI Service, phép thử xác nhận Q1 sau Q2 yêu cầu xác nhận lại; xác nhận Q2 trả về DRAFT. Bộ response chưa có bản ghi riêng cho mã báo giá cũ. Nhóm 02 minh họa quy tắc đã xác nhận; chưa có phép thử HTTP độc lập trong phạm vi UI/UX.

Khi đổi sản phẩm, màu, size hoặc tăng/giảm số lượng đều phải có báo giá mới và xác nhận lại, dù giá giữ nguyên. Chỉ hiển thị tiền từ response mới, không tự phát hành ID/version/tính tổng. Ba JSON chỉ có ví dụ đổi qty 2→3, chưa có mẫu đổi màu/size/sản phẩm. Dùng nhãn bản trước/bản hiện hành/cần xác nhận lại, không chỉ màu.

Không mở rộng thành giỏ nhiều dòng. Không để response cũ đến muộn ghi đè lựa chọn mới là **đề xuất bảo vệ UI khi triển khai**; cơ chế request correlation/idempotency còn cần đối chiếu.

## 7. Ma trận trạng thái

“Đã xác nhận” chỉ quy tắc có căn cứ trong hồ sơ kỹ thuật của AI Service, không phải kết quả nghiệm thu giao diện; tên trạng thái UX không tự trở thành enum API.

| Trạng thái / điều kiện | Nội dung hiển thị | Thao tác tiếp theo | Căn cứ / hình |
|---|---|---|---|
| Ban đầu chưa yêu cầu | Hướng dẫn bắt đầu, không tiền/nháp tự tạo | Nhập yêu cầu | Nội dung UI đề xuất |
| Đang nhập | Nội dung khách đang soạn | Gửi khi hợp lệ | Kế thừa, chưa chạy runtime |
| Nội dung rỗng/whitespace | Không gửi, nút không khả dụng có label | Nhập nội dung | UX đề xuất; 07 |
| Thiếu màu/size/qty | reply_text + missing_fields, giữ phần đã có | Bổ sung đúng trường | AI Service xác nhận; 01/07 minh họa |
| Số lượng sai | Thông báo cần sửa, không tự đặt giới hạn tối đa | Sửa | UX minh họa, chưa JSON cụ thể; 07 |
| Không tìm thấy sản phẩm/biến thể | Không có lựa chọn phù hợp, không dựng sản phẩm giả | Chọn/nhập lại | UX dự kiến, chưa JSON cụ thể |
| Biến thể hết hàng theo dữ liệu mẫu | status=need_more_info, entities.quote_status=OUT_OF_STOCK, missing_fields=["variant"]; không thẻ báo giá/nháp; bản cũ khóa xác nhận | Hiển thị reply_text, chọn lại màu/size và giữ thông tin còn phù hợp | README/source nhánh nhận tại 6b0f8c3; quy tắc đọc source, chưa có JSON/kiểm thử HTTP hoặc hình riêng |
| Thiếu giá | Hiện reply_text dù missing_fields rỗng; chưa xác nhận tiền | Theo hướng dẫn/kiểm tra nguồn | AI Service xác nhận; 07 |
| Đang lấy báo giá | Chờ xử lý, giữ lựa chọn | Chờ, ngăn gửi trùng | Trạng thái chuyển tiếp UI |
| Q1 chờ xác nhận | 2 áo, 700.000đ, version 1 | Xác nhận hoặc sửa | Response 01; 09 |
| Khách đổi lựa chọn | Q1 có nhãn bản trước, khóa nút; qty mới 3 | Cập nhật | AI Service xác nhận; 04 |
| Đang cập nhật | Lựa chọn mới, không dùng tổng Q1 | Chờ Q2 | Trạng thái chuyển tiếp UI; 05 |
| Q2 cần xác nhận lại | 3 áo/1.050.000đ, mã mới/version 2 | Kiểm tra/xác nhận hoặc sửa | Response 02; 06/10 |
| Xác nhận mã cũ | reply_text hướng xác nhận lại; có card thì hiện bản hiện hành | Xác nhận bản mới | Phía AI Service xác nhận đã kiểm tra; chưa có JSON riêng; 02 |
| HTTP 200 need_more_info | Không coi đã tạo nháp; reply_text + missing_fields; giữ input/card hiện hành nếu có | Bổ sung/xác nhận lại | AI Service xác nhận; 02/07 |
| Đang ghi nhận nháp | Chờ, chưa có order_id/khẳng định giao dịch | Khóa gửi lặp, chờ | Trạng thái chuyển tiếp UI; 03 |
| DRAFT hợp lệ | Mã/quote/tiền, nhãn thử nghiệm; không khối khách | Xem lại/yêu cầu sửa | Response 03; 11 |
| Lỗi retryable | Thông báo an toàn, Thử lại, giữ nội dung | Retry đúng bước khi cho phép | AI Service xác nhận retryable=true; 08; chưa JSON lỗi |
| HTTP 401 | Chưa thể xử lý, không thêm đăng nhập | Bên tích hợp sửa xác thực | AI Service xác nhận; 08 |
| HTTP 422 | Không gửi lại cùng request sai | Sửa request rồi kiểm tra lại | AI Service xác nhận; 08 |
| Timeout sau xác nhận, chưa rõ nháp | Chưa rõ kết quả, không tự nói thất bại/thành công | Kiểm tra kết quả trước gửi lại | UX bảo vệ đề xuất; idempotency còn mở; 08 |
| Phản hồi thiếu/sai/đến muộn | Không tự bổ sung giá/size hoặc ghi đè bản đúng | Đối chiếu/lấy lại | UX bảo vệ đề xuất, chưa thử API |
| Thiếu ảnh/tên dài | Chưa có ảnh; tên/SKU wrap | Đọc/cuộn | Thiếu ảnh được xác nhận; 01–11 |

Không lộ stack trace, API key hoặc lỗi kỹ thuật nhạy cảm. Nội dung thông báo lỗi đề xuất không được gọi là nguyên văn response; hợp đồng lỗi NestJS chưa được xác nhận.

## 8. Responsive và khả năng sử dụng

- **1440px:** panel chat khoảng 560px; header/transcript/composer riêng, chiều cao vận hành giới hạn theo viewport. Board dài chỉ để trình bày.
- **768px:** panel một cột căn giữa, không bảng vượt ngang.
- **375px:** thẻ dọc, padding 16–20px; tên/mã wrap. Thứ tự sản phẩm → màu/size/qty → đơn giá → tiền hàng → trạng thái/hành động. Không ép thẻ nhỏ cạnh nhau.
- Nhãn bản cũ/đang cập nhật/lỗi/mẫu đi cùng màu. Label/focus/vùng bấm rõ; live region, đóng trả focus, safe area và bàn phím cần kiểm khi triển khai.
- Quy tắc kế thừa: Enter gửi, Shift+Enter xuống dòng, không gửi khi IME hoàn tất ký tự, không gửi rỗng/lặp, giữ input khi lỗi, không tự kéo xuống khi đọc tin cũ. SVG/PNG không chạy chúng.
- Không chứng nhận WCAG/responsive app chỉ bằng hình. Không tạo giỏ hàng, đăng nhập, thanh toán hoặc nút đặt hàng thật.

## 9. Phối hợp và phụ thuộc còn mở

Đã tiếp nhận xác nhận về mapping, single-product, ý nghĩa tiền hàng, ID/version, chuỗi xác nhận, ẩn khách/ảnh, nhãn mẫu, thiếu dữ liệu và nhóm lỗi. Chi tiết D01–D08 tại [tài liệu phối hợp](PHOI_HOP_DU_LIEU_ANH_DUC.md).

Còn cần bước tích hợp/review:

1. Đối chiếu request thực tế, cách cấp/giữ conversation_id và xác thực khi tích hợp. Bộ ba response không chứa request; phía AI Service đã có endpoint/method/request schema trong README và source của nhánh nhận, chưa được kiểm thử HTTP độc lập ở nhiệm vụ UI/UX.
2. Bổ sung JSON need_more_info/lỗi thực tế và contract NestJS; kiểm thử retry, tra kết quả sau timeout xác nhận. README/source AI Service đã mô tả xác nhận lặp cùng mã trong cùng phiên trả lại mã đơn nháp đã cấp; chưa kiểm chứng runtime và không suy rộng thành bảo đảm chống trùng giữa tiến trình hoặc sau khi mất phiên.
3. Bổ sung response mẫu cho đổi sản phẩm/màu/size/hủy và biến thể hết hàng. README/source nhánh nhận đã mô tả OUT_OF_STOCK, khóa báo giá cũ ngay khi đổi lựa chọn và kiểm tra lại SKU trước tạo nháp; đây là dữ liệu đọc source, chưa kiểm thử HTTP trong phạm vi UI/UX. Nhiều sản phẩm chưa thuộc bản thử hiện tại.
4. Ảnh, phí/giảm giá/thời hạn thật nếu sau này có; không lấy fixture cũ lấp thiếu.
5. Review bộ hình cập nhật, nghiệm thu UI và kiểm thử runtime theo phân công. Xác nhận dữ liệu chưa đồng nghĩa nghiệm thu.

## 10. Tự kiểm tra và giới hạn

Rà soát văn phong: chuẩn hóa chú thích và kịch bản UI theo thuật ngữ chuyên ngành; các phản hồi dịch vụ trong ba JSON nguồn được giữ nguyên để đối chiếu.

Đã xuất lại và kiểm tra bộ hình mới ngày **12/12/2026**. Vòng đầu đã mở quan sát đủ 23 PNG: 6 hình chính 09–11 và 17 hình 01–08/tablet. Sau một đợt sửa gộp, đã mở lại 4 hình 08/11 desktop/mobile để xác nhận. **Không dùng kết quả quan sát PNG cũ ngày 11/12 làm bằng chứng cho hình mới.**

| Tiêu chí | Cách kiểm tra | Kết quả thực tế | Minh chứng / giới hạn |
|---|---|---|---|
| Ba JSON cùng luồng | Đọc SKU/màu/size/qty/quote/version/tiền | **ĐÃ ĐẠT ở mức đọc dữ liệu** | Q1=2/700000; Q2=D=3/1050000; D tham chiếu Q2; không gọi API |
| Xác nhận có nguồn | Đối chiếu hồ sơ xác nhận kỹ thuật và response | **ĐÃ ĐẠT về ghi nhận xác nhận** | DUC_CONFIRMATION_2026-12-12.md; không thay nghiệm thu |
| 23 cặp theo dữ liệu/quy tắc mới | Parse SVG, giải mã PNG; đối chiếu tên/SKU/ID/version/tiền với Q1/Q2/D | **ĐÃ ĐẠT ở mức thiết kế** | 23 SVG +23 PNG; 09/06/10/11 đúng số liệu. Nhóm thiếu/lỗi vẫn là copy UX đề xuất, không giả response JSON |
| Không phí/khách/tổng cũ | Tìm toàn bộ text SVG và quan sát hình | **ĐÃ ĐẠT** | Không 720.000đ/30.000đ, form khách hoặc đếm ngược trong hình hiện hành; phí chỉ “Chưa xác định” |
| Chữ/ảnh/bố cục | Mở đủ 23 PNG desktop/mobile/tablet; kiểm tọa độ text/bề rộng; xác nhận lại 4 hình đã sửa | **ĐÃ ĐẠT qua quan sát/render tĩnh** | Không phát hiện chữ chồng/cắt/tràn; ảnh là placeholder đúng nhãn. Không phải kiểm chứng trên ứng dụng/thiết bị thật |
| Bản cũ khóa/bản mới xác nhận | Đối chiếu 02/04–06/09–10 và nhãn, tiền từng giai đoạn | **ĐÃ ĐẠT ở thiết kế** | Bản cũ có nhãn khóa; 04–05 không hiển thị 1.050.000đ trước phản hồi. Chưa kiểm hành vi Backend |
| File/link | Đếm, parse SVG/PNG, đối chiếu kích thước và liên kết trong tài liệu | **ĐÃ ĐẠT** | Đủ 23 cặp, ba JSON nguồn giữ nguyên; liên kết nội bộ đã kiểm tra khi đóng gói |
| Lỗi xác thực không đổ lỗi câu hỏi | Quan sát và sửa nhóm 08 | **ĐÃ SỬA VÀ KIỂM TRA LẠI** | Đổi CTA sang “Quay lại hội thoại”; 401 xử lý cấu hình ở bên tích hợp, không bắt khách sửa câu hỏi |
| Thuật ngữ tiền hàng/nháp | Quan sát và sửa nhóm 11 | **ĐÃ SỬA VÀ KIỂM TRA LẠI** | “Tổng tiền hàng”, “Tiền hàng dự kiến”, “Đơn nháp thử nghiệm”; không gọi tổng đã gồm phí hoặc giao dịch thành công |
| Gửi confirmation/API/retry/IME/cuộn/focus | Cần mã triển khai/môi trường | **KHÔNG THỰC HIỆN trong nhiệm vụ thiết kế** | Không coi thiếu môi trường là lỗi ứng dụng |
| Review bộ hình cập nhật | Cần phản hồi thực tế | **CHƯA CÓ PHẢN HỒI về bộ hình cập nhật** | Không ghi đã nghiệm thu |

Kiểm tra phụ trợ đã thực hiện: chữ nằm trong canvas và không giao nhau trên cùng hàng theo số đo font cục bộ; SVG không tải tài nguyên ngoài. Tỷ lệ tương phản mẫu đo được: chữ chính/trắng **16,08:1**, chữ phụ/trắng **5,89:1**, trắng/đỏ hành động **7,21:1**. Đây là kiểm tra một số cặp màu, không phải chứng nhận accessibility hoặc kiểm thử trình đọc màn hình.

**Chưa đạt còn mở trong sản phẩm thiết kế:** chưa ghi nhận sai lệch bắt buộc chưa sửa sau vòng xác nhận. Các phần runtime, request và nghiệm thu ở bảng trên không được chuyển thành ĐÃ ĐẠT.

**Kết luận phần UI/UX của Phát:** đã hoàn thiện mockup và đặc tả cho các nhiệm vụ được giao, đã tiếp nhận và áp dụng xác nhận dữ liệu từ Đức. Bộ hình sẵn sàng review; chưa có kết quả phê duyệt hình cập nhật hoặc nghiệm thu toàn Task 11. Không tuyên bố đã lập trình Frontend, chạy lại Swagger, tích hợp Website hoặc hoàn thành AI/Backend. Bản bàn giao trên nhánh `task11-quotation-order` chỉ bổ sung tài liệu thiết kế, bản nguồn hình và dữ liệu response đối chiếu từ nhánh `giao-dien-mau-ai`; giữ nguyên code AI Service và các tài liệu nghiệp vụ hiện có. Báo cáo Word, nội dung bàn giao cá nhân và gói ZIP không thuộc phạm vi phát hành này.

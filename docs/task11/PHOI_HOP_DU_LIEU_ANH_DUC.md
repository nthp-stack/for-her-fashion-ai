# Phối hợp dữ liệu hiển thị Task 11 — Phát / Anh Đức

**Người chuẩn bị:** Nguyễn Đặng Xuân Phát — UI/UX.\
**Người đề nghị đối chiếu:** Đặng Ngọc Anh Đức; các nội dung nghiệp vụ hoặc pipeline cần phối hợp thêm với người phụ trách tương ứng.\
**Ngày chuẩn bị:** 11/12/2026, giờ Việt Nam UTC+7.\
**Trạng thái:** sẵn sàng gửi đối chiếu; chưa ghi nhận phản hồi hoặc thống nhất dữ liệu với Anh Đức.

**Lưu ý bản trên nhánh (12/12/2026):** tài liệu này mô tả nhóm tuyển chọn 11 cặp hình trong gói phối hợp rút gọn. Toàn bộ thư mục `docs/task11/ui_mockup/` trên nhánh chứa 23 cặp PNG/SVG; danh sách đầy đủ tại [05_ui_design.md](05_ui_design.md). Các hướng dẫn giải nén và số lượng gói bên dưới áp dụng cho gói rút gọn, không phải toàn bộ thư mục trên nhánh.

## 1. Mục đích và phạm vi gói

Gói rút gọn dùng để thống nhất thông tin được hiển thị trong báo giá, xác nhận thông tin và đơn hàng nháp của chatbot. Kế thừa giao diện mẫu từ các Task trước. Chỉ bàn giao thiết kế tĩnh và mô tả dữ liệu, không phải source Frontend, response API đã chạy hay bằng chứng tạo đơn thành công.

Gói có **11 PNG để review, 11 SVG chỉnh sửa được và tài liệu này**. Không cần cài thư viện hoặc khởi chạy dự án. Không kèm dataset JSON, dữ liệu khách hàng, bản sao repository, source ứng dụng, công cụ xuất hình hoặc tài liệu nghiên cứu trùng lặp. Các số liệu cần đối chiếu được ghi ngay trong mục 3 cùng đường dẫn nguồn cố định.

Giải nén, mở các PNG nhóm **09–11 trước**, sau đó xem nhóm **04–08** về tương tác và thông báo. SVG cùng tên là bản chỉnh sửa được. Giữ nguyên thư mục `ui_mockup/` để liên kết hoạt động.

## 2. Danh sách hình gửi đối chiếu

### 2.1. Các màn hình chính — fixture v2.11.1

| Hình | PNG để xem | SVG chỉnh sửa | Nội dung cần đối chiếu |
|---|---|---|---|
| Báo giá desktop | [09 desktop](ui_mockup/09-quote-fixture-desktop.png) | [SVG](ui_mockup/09-quote-fixture-desktop.svg) | Thông tin biến thể, các khoản tiền và chờ xác nhận |
| Báo giá mobile | [09 mobile](ui_mockup/09-quote-fixture-mobile.png) | [SVG](ui_mockup/09-quote-fixture-mobile.svg) | Khả năng đọc tên dài, số tiền và hành động xác nhận |
| Kiểm tra thông tin desktop | [10 desktop](ui_mockup/10-check-information-fixture-desktop.png) | [SVG](ui_mockup/10-check-information-fixture-desktop.svg) | Lựa chọn đã cung cấp, tổng dự kiến, thông tin khách đã ẩn |
| Kiểm tra thông tin mobile | [10 mobile](ui_mockup/10-check-information-fixture-mobile.png) | [SVG](ui_mockup/10-check-information-fixture-mobile.svg) | Quay lại chỉnh sửa và tạo nháp mô phỏng |
| Đơn nháp desktop | [11 desktop](ui_mockup/11-draft-order-fixture-desktop.png) | [SVG](ui_mockup/11-draft-order-fixture-desktop.svg) | Mã nháp mẫu, trạng thái, dòng hàng và tổng |
| Đơn nháp mobile | [11 mobile](ui_mockup/11-draft-order-fixture-mobile.png) | [SVG](ui_mockup/11-draft-order-fixture-mobile.svg) | Phân biệt nháp/chưa xác nhận với đơn giao dịch thật |

### 2.2. Luồng và trạng thái bổ sung — khung thiết kế v2.10

| Hình | PNG để xem | SVG chỉnh sửa | Nội dung cần đối chiếu |
|---|---|---|---|
| Thay đổi lựa chọn | [04 mobile](ui_mockup/04-change-selection-mobile.png) | [SVG](ui_mockup/04-change-selection-mobile.svg) | Đổi sản phẩm/màu/size, tăng/giảm số lượng; bỏ hiệu lực xác nhận cũ |
| Đang cập nhật báo giá | [05 mobile](ui_mockup/05-updating-quote-mobile.png) | [SVG](ui_mockup/05-updating-quote-mobile.svg) | Chờ dữ liệu mới, không xác nhận báo giá cũ |
| Báo giá cập nhật | [06 mobile](ui_mockup/06-updated-quote-mobile.png) | [SVG](ui_mockup/06-updated-quote-mobile.svg) | Vị trí dữ liệu mới và yêu cầu xác nhận lại; số tiền còn chờ nguồn |
| Thiếu hoặc sai dữ liệu | [07 mobile](ui_mockup/07-data-states-mobile.png) | [SVG](ui_mockup/07-data-states-mobile.svg) | Thiếu lựa chọn/đơn giá, số lượng không hợp lệ, không có biến thể |
| Đang xử lý và lỗi | [08 mobile](ui_mockup/08-process-states-mobile.png) | [SVG](ui_mockup/08-process-states-mobile.svg) | Lấy báo giá, tạo nháp, thất bại và thử lại |

**Lưu ý phiên bản:** nhóm 04–08 kế thừa dữ liệu/kịch bản thiết kế v2.10, có khung chờ và lựa chọn minh họa; nhóm 09–11 dùng snapshot Task 11 v2.11.1. Không ghép hai nhóm thành chuỗi trước–sau của cùng một báo giá hoặc cùng phiên khách hàng. Nhóm 06 không phải response báo giá cập nhật đã chạy thật. Chưa có snapshot báo giá mới để điền các số tiền sau thay đổi lựa chọn.

Ảnh là bản trải rộng hội thoại để đọc toàn nội dung. Chúng không chứng minh nút, cuộn, bàn phím hoặc API đã hoạt động. Bản desktop rộng 1440px, mobile rộng 375px; bảng/trường được xếp dọc trên mobile. Gói rút gọn không kèm bản tablet hoặc các bản 01–03 trùng mục đích với nhóm hình chính.

## 3. Dữ liệu mẫu đã dùng trên hình 09–11

Nguồn đã đối chiếu trước khi đóng gói: nhánh `task11-quotation-order`, commit **`16d2f7198b8c9184a8a0620a4686bfff5398508d`**, file [ForHer_AI_Quotation_Order_Assistant_v2.11.1.json](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json). Tên file có `v2.11.1`, trường `/version` bên trong là `2.11`. Gói được tạo từ bản thiết kế và lần đối chiếu đã lưu, không thực hiện lượt kiểm tra GitHub mới khi đóng gói.

Đặt `Q = /data/checkoutQuotes/0`, `I = /data/checkoutQuotes/0/itemsSnapshot/0`, `O = /data/orders/0`, `OI = /data/orderItems/0` trong bảng sau. Đây là đường dẫn trong fixture, **không phải tên trường response cuối đã được Anh Đức xác nhận**.

| Thông tin trên hình | Giá trị trong mẫu | Đường dẫn nguồn |
|---|---|---|
| Tên sản phẩm | Áo tay ngắn giấu nút AO0474 - AO0404 - AO0589 | `I/productName` |
| Biến thể | AO0474C063FS; variantId 1 | `I/sku`, `I/variantId` |
| Màu / size | trắng / FREESIZE | `I/colorName`, `I/sizeCode` |
| Số lượng | 2 | `I/quantity` |
| Đơn giá | 345.000đ | `I/unitPrice = 345000` |
| Thành tiền dòng | 690.000đ | `I/lineTotal = 690000` |
| Tạm tính | 690.000đ | `Q/subtotal = 690000` |
| Giảm giá mẫu | 0đ, không áp dụng trong fixture | `Q/discountAmount = 0`, `Q/promotionSnapshot/applied = false` |
| Phí vận chuyển mẫu | 30.000đ | `Q/shippingFee = 30000` |
| Tổng tiền dự kiến | 720.000đ | `Q/totalAmount = 720000`, `O/total = 720000` |
| Mã nháp mẫu | POC-20261210-001 | `O/code` |
| Trạng thái nháp | DRAFT, UNPAID, NOT_SHIPPED | `O/status`, `O/paymentStatus`, `O/deliveryStatus` |
| Dòng hàng trong nháp | Cùng biến thể, số lượng và tiền của snapshot | `OI`; liên kết `OI/orderId` với `O/id` |
| Thông tin khách hàng | Đã ẩn giá trị khi review | Nhóm trường `ship*` của `O`; không kèm giá trị vào gói |
| Hạn ghi trong mẫu | 11/12/2026 23:59:59 UTC+7 | `Q/expiresAt`; chỉ là thông tin snapshot |

### Quy tắc không được hiểu nhầm

- `/dataQuality/task11Fixture/isSynthetic = true`: đây là dữ liệu mẫu tổng hợp, không phải báo giá, phí vận chuyển hoặc tồn kho hiện tại của cửa hàng.
- Giá trị giảm giá 0 có sẵn trong nguồn. Không dùng 0 để thay cho giá/phí chưa xác định.
- Không tự tính hoặc điền tổng báo giá mới khi khách đổi lựa chọn; cần snapshot/response mới từ nhóm.
- Không tạo đồng hồ giữ hàng 15 phút, không khẳng định snapshot còn hiệu lực hoặc có thể xác nhận để giao dịch.
- Thiếu ảnh được thể hiện “Chưa có ảnh”. Chưa có ảnh biến thể đã xác minh; không gán ảnh sản phẩm khác hoặc khẳng định ảnh đúng màu.
- VND là cách hiển thị theo tài liệu/kịch bản hiện có; fixture quote chưa có trường `currency`, cần xác nhận ở payload.
- Đơn nháp được ghi rõ “chưa xác nhận”; không dùng thông báo đặt hàng/thanh toán thành công. Các nút trong hình chỉ mô tả tương tác dự kiến.

## 4. Bảng cần Anh Đức thống nhất

Các tên trường hiện có chỉ phục vụ đối chiếu. Phần mới hoặc cách ánh xạ UI là **đề xuất cần xác nhận**, không tự chốt contract.

| Mã | Thành phần UI / dữ liệu cần | Trường hoặc căn cứ đang có | Khi thiếu dữ liệu | Cần Anh Đức xác nhận |
|---|---|---|---|---|
| D01 | Danh sách dòng hàng: tên, biến thể, màu, size, số lượng | `itemsSnapshot[]`: productName/sku/variantId/colorName/sizeCode/quantity | Hỏi đúng phần còn thiếu; không tự chọn biến thể | Payload chính thức, một hay nhiều dòng; camelCase hay snake_case; loại `ui_component` |
| D02 | Đơn giá và thành tiền từng dòng | `unitPrice`, `lineTotal`; fixture cho phép giá biến thể null dùng giá sản phẩm theo schemaNotes | “Chưa có đơn giá/thành tiền”; chưa xác nhận báo giá | UI nhận snapshot giá hoàn chỉnh hay phải đọc catalog; không tự xây quy tắc giá |
| D03 | Tạm tính, điều chỉnh, phí, tổng, tiền tệ | `subtotal`, `discountAmount`, `shippingFee`, `totalAmount`; ví dụ tài liệu có `total_price` | “Chưa xác định” hoặc “Chờ báo giá”; không thay bằng 0 | `total_price` là tiền hàng hay tổng gồm phí? Null/thiếu có ý nghĩa gì? Có `currency` không? |
| D04 | Báo giá hiện tại, đang cập nhật, chờ xác nhận | Luồng Task 11; quote fixture có id/expiresAt, chưa có status/revision/confirmation | Không cho xác nhận snapshot cũ; thông báo đang cập nhật | ID/phiên bản/trạng thái báo giá, xác nhận gắn với snapshot nào, xử lý hết hạn |
| D05 | Thay đổi lựa chọn và xác nhận lại | Luồng yêu cầu vô hiệu báo giá cũ; TS23 chưa có quote thứ hai | Đánh dấu cũ không còn dùng; giữ lựa chọn mới, chờ dữ liệu | Xin cặp request/response trước–sau thay màu/size/số lượng; cách đặt lại xác nhận |
| D06 | Kiểm tra thông tin và đơn nháp | Fixture Order + OrderItem; schema DraftOrder hiện có cấu trúc khác | Không giả báo tạo nháp thành công; giữ thông tin để thử lại | Mã nháp, danh sách dòng hàng, trạng thái, liên kết quote; trường khách nào được hiển thị/che |
| D07 | Thiếu dữ liệu, không có kết quả, lỗi/thử lại | Kịch bản có thiếu sản phẩm/màu/size/giá, số lượng sai, lỗi lấy báo giá/tạo nháp | Thông báo rõ bước tiếp theo, không lộ lỗi kỹ thuật; không mất lựa chọn | Mã lỗi, nội dung an toàn cho UI, retryable, cách tránh request/đơn nháp trùng |
| D08 | Ảnh và phạm vi bản thử | Metadata ảnh chưa xác minh theo màu; fixture tổng hợp | Ô “Chưa có ảnh”; nhãn dữ liệu mẫu | Nguồn ảnh được phép dùng; trường đánh dấu fixture; giới hạn hiển thị của bản thử |

### Các điểm khác nhau giữa nguồn cần chốt

1. [Thiết kế hệ thống Task 11](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md) có **đề xuất** `quotation_card`, `quote_version`, `requires_confirmation`; [schema tại cùng commit](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/app/schemas.py) chưa liệt kê `quotation_card` trong 7 loại UI cũ. Chưa gọi đây là contract đang hoạt động.
2. `CheckoutContext.version` hoặc `Order.version` không phải `quote_version`. Fixture quote chưa có phiên bản/xác nhận để dùng thay thế.
3. Ví dụ tài liệu ghi tên AO0474 khác tên trong dataset; hình 09–11 dùng tên từ snapshot. Ví dụ `total_price = 690000` cũng cần phân biệt với tổng fixture 720000 đã gồm phí mẫu 30000.
4. Schema `DraftOrder` cũ có dạng một sản phẩm, còn fixture có Order/OrderItem. Cần mẫu response chính thức cho UI; không tự ép hai cấu trúc thành một.

Căn cứ luồng: [02_conversation_flow.md tại commit cố định](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/02_conversation_flow.md). Các chênh lệch nêu trên là điểm cần đối chiếu, không phải kết luận lỗi runtime vì chưa chạy pipeline.

## 5. Mẫu để Đức phản hồi

Có thể phản hồi trực tiếp theo mã D01–D08, kèm ví dụ JSON đã loại thông tin nhạy cảm. Không cần gửi dữ liệu khách hàng thật.

| Mã | Trường/giá trị hoặc hướng xử lý được xác nhận | Nội dung UI cần sửa | Link/response mẫu làm căn cứ | Người xác nhận và ngày |
|---|---|---|---|---|
| D01 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D02 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D03 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D04 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D05 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D06 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D07 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |
| D08 | Chờ phản hồi | Chưa xác định | Chưa có | Chưa ghi nhận |

Chỉ cập nhật “đã thống nhất” cho phần có phản hồi và căn cứ thực tế. Phát tiếp nhận nội dung thuộc UI để sửa hình/tài liệu; điểm thuộc nghiệp vụ/dữ liệu/pipeline do bên phụ trách xác nhận trước. Sau khi sửa, đối chiếu lại đúng hình/trường bị ảnh hưởng; không tự ghi nhóm đã nghiệm thu.

## 6. Nội dung để Phát tự gửi

> Đức ơi, tui gửi gói mockup Task 11 để mình thống nhất dữ liệu hiển thị nha. Ông xem hình 09–11 trước: báo giá, kiểm tra thông tin và đơn nháp. Nhóm 04–08 là các khung thay đổi lựa chọn, đang cập nhật, thiếu dữ liệu và lỗi; nhóm này khác phiên dữ liệu, chưa phải báo giá mới của hình 09.
>
> Tui dùng snapshot mẫu của nhóm, có ghi nhãn fixture và ẩn thông tin khách. Trong file PHOI_HOP_DU_LIEU_ANH_DUC.md, mục 4 có các câu hỏi D01–D08; ông xác nhận giúp tui trường dữ liệu chính thức, tổng đã gồm phí hay chưa, cách nhận biết báo giá mới/xác nhận lại và response đơn nháp/lỗi nha. Nếu có cặp response trước–sau đổi lựa chọn thì gửi tui cập nhật tiếp, hiện tui chưa tự tính tổng mới.
>
> Ông phản hồi theo mã D01–D08 hoặc đánh dấu trực tiếp trên hình đều được. Đây là bộ thiết kế để đối chiếu, chưa tích hợp AI/Website nha.

Nội dung trên là bản soạn sẵn, chưa được gửi tự động cho thành viên nào.

## 7. Giới hạn và kết quả chuẩn bị

- Hình được chọn từ bộ Task 11 local; không sửa nội dung/giá trị trong ảnh khi rút gọn gói. Có PNG để xem và SVG tương ứng để chỉnh sửa sau phản hồi.
- Không kèm các bản 01–03 cũ, bản tablet, bản desktop 04–08 trùng mục đích đối chiếu trạng thái, báo cáo liệt kê nhánh dài hoặc tài liệu bàn giao đầy đủ trùng nội dung. Các bản gốc vẫn được bảo toàn ngoài gói rút gọn.
- Việc kiểm tra đường dẫn, đọc PNG/SVG và tính toàn vẹn ZIP chỉ xác nhận gói mở được và giữ nguyên tệp. Không thay cho kiểm thử ứng dụng, phản hồi API hoặc xác nhận nghiệp vụ.
- Chưa có phản hồi thực tế của Anh Đức, chưa có response báo giá sau chỉnh lựa chọn và chưa kiểm chứng pipeline Task 11 chạy thật.
- Gói dành cho Phát tự gửi review. Chưa tự gửi thành viên, chưa triển khai Website và không tuyên bố hoàn thành phần AI/Backend. Việc lưu trên nhánh giao-dien-mau-ai thực hiện riêng theo yêu cầu của người dùng.

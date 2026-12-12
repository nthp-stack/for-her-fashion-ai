# Task 11 — Thiết kế báo giá và đơn hàng nháp trong hội thoại

**Thành viên:** Nguyễn Đặng Xuân Phát — Phụ trách UI/UX.\
**Dự án:** For Her Fashion — AI Sales Assistant.\
**Ngày hoàn thiện thiết kế và deadline phần việc của Phát:** 11/12/2026, múi giờ Việt Nam UTC+7; không tự bổ sung giờ bàn giao.\
**Ngày chuẩn bị bản lưu trên nhánh:** 12/12/2026.\
**Nhánh lưu thiết kế:** `giao-dien-mau-ai`; hình ảnh tại `docs/task11/ui_mockup/`, tài liệu chính tại `docs/task11/05_ui_design.md`.\
**Phạm vi:** hình SVG chỉnh sửa được, PNG và tài liệu mô tả; không lập trình Frontend, Backend hoặc tích hợp Website chính thức.\
**Cách cập nhật nguồn:** chỉ kiểm tra khi người dùng yêu cầu; không có lịch tự chạy. Chỉ commit/push khi được người dùng yêu cầu; lần lưu này thực hiện theo yêu cầu ngày 12/12/2026. Không tự liên hệ thành viên hoặc ghi nhóm đã thống nhất/nghiệm thu.

Nguồn dữ liệu và kết quả quan sát dưới đây được ghi nhận tại lượt thiết kế ngày 11/12/2026, theo commit cố định trong tài liệu. Lần lưu nhánh này không cập nhật mockup theo các thay đổi mới trên nhánh AI Service và không phải một lượt chạy lại pipeline.

## 1. Kết quả bàn giao và thay đổi so với bản đầu

Bộ thiết kế hiện có **23 SVG + 23 PNG**: 11 nhóm desktop/mobile và một bản tablet. Giữ nguyên 17 mockup ban đầu, thêm 6 hình có số liệu từ fixture Task 11 trên GitHub. Không chép cấu trúc ứng dụng hoặc merge toàn bộ nhánh giao diện vào AI Service.

**Dùng bộ 09–11 để review báo giá/kiểm tra thông tin/đơn nháp có số tiền mẫu.** Bộ 01–08 được giữ để review bố cục nhiều dòng, trường hợp thiếu dữ liệu, đổi lựa chọn, cập nhật và lỗi. Chú thích “chờ dữ liệu” trong các hình cũ mô tả chính tình huống thiếu đầu vào của chúng, không còn có nghĩa toàn dự án chưa có fixture báo giá.

Đã tìm thấy một CheckoutQuote và một Order DRAFT trong nguồn mới, nhưng đây là **synthetic fixture** do nhóm chuẩn bị, không phải kết quả một phiên gọi Backend/AI thực tế. Giá, phí, số lượng và mã nháp trong bộ 09–11 được đọc nguyên từ snapshot; không tự nhân/cộng hoặc thay đổi quy tắc tính giá.

- Có dữ liệu mẫu: đơn giá 345.000 ₫; số lượng 2; thành tiền/tạm tính 690.000 ₫; giảm giá 0 ₫; phí mẫu 30.000 ₫; tổng dự kiến 720.000 ₫; mã nháp mẫu `POC-20261210-001`.
- Chưa có snapshot báo giá sau chỉnh lựa chọn; bộ cập nhật vẫn để chờ số tiền mới, không suy ra từ snapshot cũ.
- Thông tin khách trong fixture được ẩn trên hình. Không thêm form thu thập hoặc dùng dữ liệu cá nhân thật.
- Nút trong SVG/PNG chỉ là ký hiệu thiết kế, không thực thi xác nhận hay tạo nháp. Các nút có nhãn “mẫu/mô phỏng” khi thể hiện bước tiếp theo bằng fixture.

## 2. Căn cứ kế thừa và khảo sát nguồn

| Đầu vào | Nguồn | Nội dung sử dụng và mức xác minh |
|---|---|---|
| Khung chatbot Task8.2–9 | [CSS chatbot kế thừa](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/chatbot-source/src/styles.css); [CSS mockup Task 9](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/docs/task9/ui-ux/mockups/mockup.css); [Đặc tả Task 9](https://github.com/nthp-stack/for-her-fashion-ai/blob/7b3c73ba73868218b4676e67f903bbe78c7cd3b1/docs/task9/ui-ux/UI_SPEC.md); [Hình Task 9](../task9/ui_mockup/) | Kế thừa header, tác giả tin nhắn, transcript, composer, màu đỏ/trắng, font và nhịp khoảng cách. Đã đọc source và xem mockup trước; không tạo lại ứng dụng |
| Mẫu và dữ liệu Task10 dùng cho bộ 01–08 | [Sản phẩm mẫu Task 10](../ui-product-size-consultation/sources/products.json) và dataset v2.10 đã có | Tên/màu/size/giá catalog mẫu của QUA0109, DA0831, AO0474; không phải snapshot báo giá mới |
| Toàn bộ nhánh GitHub tại lần kiểm tra | [GITHUB_DATA_SYNC.md](GITHUB_DATA_SYNC.md), mục 1 | Đã lập danh mục9 nhánh, SHA và cây file. Đọc nội dung liên quan Task11, không tuyên bố đã đọc từng dòng hoặc kiểm thử mọi chức năng trên cả9 nhánh |
| Dataset Task11 | [ForHer_AI_Quotation_Order_Assistant_v2.11.1.json](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json) tại commit `16d2f7198b8c9184a8a0620a4686bfff5398508d` | 15 sản phẩm,169 biến thể,1 context,1 quote,1 draft,1 orderItem. Filename v2.11.1 nhưng `/version=2.11`; ghi nguyên cả hai, không tự sửa |
| Luồng hội thoại | [02_conversation_flow.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/02_conversation_flow.md) | Thu thập/chỉnh lựa chọn → báo giá → chờ khách đồng ý rõ ràng → bước tạo nháp; không hiểu hỏi giá là xác nhận |
| Thiết kế hệ thống/tiêu chí | [06_system_design_and_acceptance_criteria.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md) | Xác nhận đúng báo giá hiện tại, vô hiệu báo giá cũ, trạng thái chờ/lỗi; `quotation_card` và module mới vẫn là thiết kế đề xuất |
| Schema hiện có | [app/schemas.py](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/app/schemas.py) | Vẫn7 UI types cũ, chưa có typed `quotation_card`; DraftOrder một sản phẩm. Không tự chốt contract Task11 |
| Phối hợp Anh Đức | Chưa có phản hồi thực tế trong lần làm việc này | Bảng mapping/câu hỏi và nội dung tự gửi tại mục8–9; dữ liệu nằm trên GitHub không thay cho xác nhận của Đức |

Không sử dụng các ví dụ SP001/200.000đ trong tài liệu luồng, D01/550.000đ/ship30.000đ của mock cũ để thay nguồn báo giá. Phí30.000đ trong **snapshot Task11 mới** có pointer riêng, không lấy từ mock cũ. Không thực thi mã vừa tải, seed dữ liệu hoặc gọi dịch vụ thật để tạo mockup.

### 2.1. Hướng thị giác

| Vai trò | Giá trị kế thừa/đề xuất |
|---|---|
| Hành động | `#aa1e1e`, chữ/focus `#951d1d`, hover dự kiến `#851717` |
| Nội dung | Chính `#252020`, phụ `#6d6169`, đường `#e6dfe3` |
| Bề mặt | Trắng; nền ngoài `#f6f4f1`; wash `#fcf5f5`; tin khách `#f9eeee` |
| Font | Mẫu cũ dùng Open Sans/Segoe UI/Arial. SVG dùng Segoe UI cục bộ; tên For Her Fashion dùng Georgia theo chữ serif của màn hình review cũ; không tải font ngoài |
| Cỡ chữ/nhịp | Nội dung khoảng16px, phụ12–15px, tiêu đề18–27px; line-height1,5; nhịp4/8px |
| Điều khiển | CTA 48px, nút gửi44×44px trong hình. Hit area đóng/focus runtime cần kiểm tra khi triển khai |

Đây là hướng thiết kế kế thừa để review, chưa gọi là brandbook được nhóm Web phê duyệt.

## 3. Truy vết dữ liệu lên giao diện

Các pointer bên dưới thuộc [dataset tại commit cố định](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json). “Fixture” có nghĩa dữ liệu giả lập, không phải giá/phí/tồn kho kinh doanh hiện tại.

| Trường trên UI | Pointer nguồn | Giá trị dùng/cách xử lý |
|---|---|---|
| Tên | `#/data/checkoutQuotes/0/itemsSnapshot/0/productName` | Áo tay ngắn giấu nút AO0474 - AO0404 - AO0589; giữ nguyên, xuống dòng nếu dài |
| SKU/mã | `.../itemsSnapshot/0/sku`; Product.baseCode | `AO0474C063FS`; mã sản phẩm AO0474 |
| Màu/size | `.../itemsSnapshot/0/colorName`, `sizeCode` | trắng / FREESIZE; không diễn giải FREESIZE thành cam kết vừa mọi người |
| Số lượng | `.../itemsSnapshot/0/quantity` | 2, nhãn “fixture”; không lấy từ tồn kho |
| Đơn giá | `.../itemsSnapshot/0/unitPrice` | 345000 →345.000 ₫; chỉ đổi định dạng hiển thị |
| Thành tiền | `.../itemsSnapshot/0/lineTotal` | 690000 →690.000 ₫; đọc sẵn, không tự tính |
| Tạm tính | `#/data/checkoutQuotes/0/subtotal` | 690000 →690.000 ₫ |
| Giảm giá | `#/data/checkoutQuotes/0/discountAmount` | 0 →0 ₫; đây là giá trị0 nguồn cung cấp, không phải thay null |
| Phí vận chuyển | `#/data/checkoutQuotes/0/shippingFee` | 30000 →30.000 ₫, nhãn **“Phí vận chuyển mẫu”**; không thêm thuế/phí khác |
| Tổng tiền dự kiến | `#/data/checkoutQuotes/0/totalAmount` | 720000 →720.000 ₫; không gọi là tổng đã chốt thanh toán |
| Mã/trạng thái nháp | `#/data/orders/0/code`, `status` | `POC-20261210-001`, `DRAFT`; nhãn mẫu, “Đơn hàng nháp – chưa xác nhận” |
| Thanh toán/giao hàng | `#/data/orders/0/paymentStatus`, `deliveryStatus` | `UNPAID`, `NOT_SHIPPED`; chỉ tóm tắt trạng thái fixture, không giao dịch thật |
| Hạn snapshot | `#/data/checkoutQuotes/0/expiresAt` | 11/12/2026 23:59:59 UTC+7; ghi là hạn trong snapshot, không xác nhận còn hiệu lực, không tạo countdown |
| Thông tin khách đã có | `#/data/orders/0/shipName`, `shipPhone`, `shipAddress` | Chỉ ghi “đã ẩn dữ liệu mẫu”; không in giá trị hoặc biến thành form thu thập mới |
| Ảnh/alt | ProductImage/File chỉ có metadata | “Chưa có ảnh”; không dùng ảnh sản phẩm khác, không tải URL chưa xác minh |
| Cảnh báo tổng hợp | `#/dataQuality/task11Fixture/isSynthetic`, `warning` | `true`; nhãn mockup/fixture rõ ở header và khối thông tin |

Đã đối chiếu tĩnh các khóa: context.id1=quote.contextId1; quote.id1=order.checkoutQuoteId1; order.id1=orderItem.orderId1; SKU/variant/quantity và tổng quote/order khớp. Đây là đọc dữ liệu, không chạy phép tạo đơn hay đối chiếu database thật.

**Không trộn hai ví dụ:** tài liệu06 có tên ví dụ “Áo kiểu cổ nơ lụa AO0474” và `total_price=690000`; fixture có tên dài như bảng và `totalAmount=720000` gồm phí mẫu30000. Hình09–11 dùng nhất quán snapshot fixture. `context.version=1`/`order.version=1` không được gọi là `quote_version`; quote không có trường revision/status/confirmedVersion trong JSON này.

### 3.1. Trường thiếu và dữ liệu cũ

- Không có giá/phí/tổng: hiển thị “Chờ dữ liệu” hoặc “Chưa xác định”; không điền0 đồng.
- Trên bộ 01–08, giá435.000/495.000/345.000₫ là **giá catalog mẫu**, tách khỏi đơn giá báo giá. Các trường chờ trong những hình này vẫn được giữ để review trường hợp thiếu dữ liệu.
- QUA0109 Đen/M, trắng/M, Đen/L; DA0831 đỏ/M; AO0474 hồng/FREESIZE của bộ cũ có căn cứ v2.10, không tự lấy index cũ áp sang v2.11.1 đã khử trùng biến thể.
- Quy tắc `Variant.price=null → Product.price` được schemaNotes[6] của dataset mới nêu rõ. Điều này không tự làm API báo giá hỗ trợ payload mới; hình09–11 ưu tiên unitPrice đã ghi trong snapshot.
- Chưa có snapshot sau thay đổi lựa chọn ởTS23: không tự tạo tổng mới, phí mới, giảm giá hay mã nháp mới.

## 4. Danh sách mockup và cách xem

Mở PNG trực tiếp bằng trình xem ảnh, mở SVG bằng trình duyệt/công cụ vector; không cần server, React hoặc AI Service. Mỗi hàng desktop/mobile có cả SVG và PNG. Board dài cho thấy trọn transcript; không có nghĩa cửa sổ vận hành phải cao hơn màn hình.

### 4.1. Bản có dữ liệu fixture mới — ưu tiên review

| Mục đích | Desktop | Mobile |
|---|---|---|
|09 — Báo giá, tổng dự kiến, chờ xác nhận |[SVG](ui_mockup/09-quote-fixture-desktop.svg) / [PNG](ui_mockup/09-quote-fixture-desktop.png)|[SVG](ui_mockup/09-quote-fixture-mobile.svg) / [PNG](ui_mockup/09-quote-fixture-mobile.png)|
|10 — Kiểm tra thông tin trước tạo nháp |[SVG](ui_mockup/10-check-information-fixture-desktop.svg) / [PNG](ui_mockup/10-check-information-fixture-desktop.png)|[SVG](ui_mockup/10-check-information-fixture-mobile.svg) / [PNG](ui_mockup/10-check-information-fixture-mobile.png)|
|11 — Đơn nháp có mã/giá trị mẫu |[SVG](ui_mockup/11-draft-order-fixture-desktop.svg) / [PNG](ui_mockup/11-draft-order-fixture-desktop.png)|[SVG](ui_mockup/11-draft-order-fixture-mobile.svg) / [PNG](ui_mockup/11-draft-order-fixture-mobile.png)|

### 4.2. Bản thiết kế ban đầu — giữ nguyên để review biến thể/thiếu dữ liệu

|Mục đích|Desktop|Mobile|
|---|---|---|
|01 — Khung báo giá nhiều dòng, tiền còn thiếu|[SVG](ui_mockup/01-quote-desktop.svg) / [PNG](ui_mockup/01-quote-desktop.png)|[SVG](ui_mockup/01-quote-mobile.svg) / [PNG](ui_mockup/01-quote-mobile.png)|
|02 — Kiểm tra thông tin còn thiếu|[SVG](ui_mockup/02-check-information-desktop.svg) / [PNG](ui_mockup/02-check-information-desktop.png)|[SVG](ui_mockup/02-check-information-mobile.svg) / [PNG](ui_mockup/02-check-information-mobile.png)|
|03 — Khung nháp chưa có mã/tiền|[SVG](ui_mockup/03-draft-order-desktop.svg) / [PNG](ui_mockup/03-draft-order-desktop.png)|[SVG](ui_mockup/03-draft-order-mobile.svg) / [PNG](ui_mockup/03-draft-order-mobile.png)|
|04 — Đổi sản phẩm/màu/size, tăng/giảm số lượng|[SVG](ui_mockup/04-change-selection-desktop.svg) / [PNG](ui_mockup/04-change-selection-desktop.png)|[SVG](ui_mockup/04-change-selection-mobile.svg) / [PNG](ui_mockup/04-change-selection-mobile.png)|
|05 — Đang cập nhật báo giá|[SVG](ui_mockup/05-updating-quote-desktop.svg) / [PNG](ui_mockup/05-updating-quote-desktop.png)|[SVG](ui_mockup/05-updating-quote-mobile.svg) / [PNG](ui_mockup/05-updating-quote-mobile.png)|
|06 — Cần xác nhận lại; tiền mới chờ nguồn|[SVG](ui_mockup/06-updated-quote-desktop.svg) / [PNG](ui_mockup/06-updated-quote-desktop.png)|[SVG](ui_mockup/06-updated-quote-mobile.svg) / [PNG](ui_mockup/06-updated-quote-mobile.png)|
|07 — Thiếu/sai dữ liệu|[SVG](ui_mockup/07-data-states-desktop.svg) / [PNG](ui_mockup/07-data-states-desktop.png)|[SVG](ui_mockup/07-data-states-mobile.svg) / [PNG](ui_mockup/07-data-states-mobile.png)|
|08 — Đang xử lý, lỗi và thử lại|[SVG](ui_mockup/08-process-states-desktop.svg) / [PNG](ui_mockup/08-process-states-desktop.png)|[SVG](ui_mockup/08-process-states-mobile.svg) / [PNG](ui_mockup/08-process-states-mobile.png)|
|Tablet 768px|[SVG](ui_mockup/01-quote-tablet.svg) / [PNG](ui_mockup/01-quote-tablet.png)|—|

## 5. Thành phần giao diện và hành vi thiết kế

Tên nhóm dưới đây là trách nhiệm thiết kế, không tuyên bố đã lập trình component React.

|Thành phần|Nội dung/mục đích|Dữ liệu cần|Hành vi/trạng thái|
|---|---|---|---|
|Khung chat/header/composer|Tên AI Sales Assistant, vai trò, nhãn mockup, tác giả tin khách/trợ lý, ô nhập/đóng|Nhãn và hội thoại đề xuất|Khách căn phải, trợ lý căn trái; transcript cuộn riêng, không đưa danh sách tiền dài vào bong bóng chữ|
|Dòng báo giá|Ảnh/placeholder, tên, SKU, màu, size, số lượng, đơn giá, thành tiền|Quote item đúng biến thể|Tên dài wrap, số tiền cùng đơn vị; thiếu trường có nhãn; không suy các tổ hợp màu×size|
|Tổng dự kiến|Tạm tính, khoản điều chỉnh/phí được cung cấp, tổngVND|Các trường nguyên từ nguồn|Bộ 09–11 dùng số liệu fixture. Bộ thiếu dữ liệu không điền0; không gọi là tiền chốt thanh toán|
|Chờ xác nhận|Nhắc kiểm tra sản phẩm/màu/size/số lượng/tổng; xác nhận hoặc thay lựa chọn|Báo giá hiện tại đủ dữ liệu, điều kiện được phép xác nhận|Bộ 09 thể hiện nút xác nhận mẫu; bộ 01 thiếu dữ liệu để nút khóa có lý do. Không coi “hỏi giá” là đồng ý|
|Kiểm tra thông tin|Tóm tắt lựa chọn, tổng và thông tin đã có theo kịch bản|Quote đã xác nhận và dữ liệu khách đã được cung cấp|Có quay lại chỉnh sửa; bản 10 ẩn dữ liệu khách, nút “Tạo đơn nháp (mô phỏng)” không đặt hàng thật|
|Khối đơn nháp|“Đơn hàng nháp – chưa xác nhận”, mã mẫu nếu có, các dòng và tổng|Order/OrderItem source|Bộ 11 hiển thịPOC/DRAFT có nguồn; bộ03 thiếu mã để chờ. Không dùng thông báo đặt hàng/thanh toán thành công|
|So sánh thay đổi|Nhãn trước/mới, phần đổi và xác nhận đã đặt lại|Lựa chọn trước/sau|Bộ 04: đổi màu/sản phẩm, sizeM→L, tăng1→2 và giảm2→1; là thao tác mô phỏng có nhãn, không tính giá mới|
|Thông báo/thử lại|Thiếu dữ liệu, sai số lượng, chờ, lỗi báo giá/lỗi nháp|Tình huống và thông báo an toàn|Giữ lựa chọn, hướng xử lý cụ thể; lỗi sau gửi nháp nhưng chưa rõ kết quả phải kiểm tra trạng thái trước khi gửi lại|

**Điều kiện xác nhận theo thiết kế:** đúng lựa chọn hiện tại, số lượng hợp lệ, dữ liệu tiền bắt buộc đủ, không đang cập nhật/đã hủy/bị thay thế/hết hạn; có tín hiệu từ hệ thống cho phép. Nút ở fixture không chứng minh các điều kiện này đã được Backend kiểm tra.

**Điều kiện tạo nháp:** khách đã đồng ý rõ ràng với đúng báo giá mới nhất; dữ liệu cần theo quy trình đã đủ; chưa có thay đổi hoặc yêu cầu đang xử lý. Chỉ tạo nháp thử nghiệm sau phản hồi hợp lệ, không chuyển thành đơn kinh doanh/thanh toán.

## 6. Luồng chính và cập nhật lựa chọn

Yêu cầu báo giá → thu thập/chỉnh sản phẩm, màu, size, số lượng → lấy báo giá → kiểm tra tiền/lựa chọn → **chờ xác nhận** → khách đồng ý đúng báo giá → kiểm tra thông tin cần theo quy trình → tạo nháp thử nghiệm → hiển thị **đơn nháp chưa xác nhận**.

Mỗi bước trên là thiết kế; đổi từ PNG 09 sangPNG 10/11 không phải minh chứng đã thực hiện xác nhận hoặc tạo đơn. Mã trong hình11 là bản ghi fixture sẵn có.

Khi đổi lựa chọn hoặc khoản tiền:

1. Gắn “Bản trước không còn dùng để xác nhận”; giữ để đọc lịch sử, không để hai khối đều có vẻ hiện hành.
2. Đặt lại xác nhận cũ. Nếu đổi sản phẩm thì reset màu/size cũ, trừ khi khách nêu lại lựa chọn hợp lệ cho sản phẩm mới.
3. Chỉ giữ các thông tin hợp lệ; hỏi đúng phần thiếu, không tự chọn màu/size/số lượng.
4. Lấy snapshot mới, có nhãn đang cập nhật; không dùng tổng cũ cho lựa chọn mới hoặc cho tạo nháp.
5. Khi có số tiền mới đủ căn cứ, ghi rõ phần thay đổi và yêu cầu khách xác nhận lại. Chưa có snapshot mới thì tiếp tục nhãn chờ.
6. Hủy báo giá thì không được tạo nháp từ bản đó. Phản hồi cũ đến muộn không được ghi đè bản hiện tại; định danh/phiên bản còn cần Đức xác nhận.

TS23 trong dataset mới nói “Đổi sang màu khác và lấy3cái” nhưng không chỉ màu/variant mới và không có quote mới: cần hỏi màu cụ thể, không tự chọn “đen”, không tính tổng3cái. Các ví dụ tăng/giảm trong bộ 04 là trường hợp thiết kế riêng có nhãn mô phỏng; không ghép thành response củaTS23.

## 7. Ma trận trạng thái

Các tên sau là trạng thái UX; chưa tự coi là enum API đã triển khai.

|Trạng thái|Điều kiện|Hiển thị|Thao tác và chuyển tiếp|Minh họa|
|---|---|---|---|---|
|Ban đầu|Chưa có yêu cầu|Gợi ý bắt đầu, không có đơn nháp tự tạo|Nhập yêu cầu → thu thập|Mô tả tại mục 6|
|Thiếu lựa chọn|Thiếu màu/size/số lượng|Nêu đúng trường thiếu, giữ trường hợp lệ|Bổ sung → kiểm tra lại|07|
|Số lượng sai|Không nguyên dương|Thông báo cụ thể, không đặt số tối đa khi thiếu quy tắc|Sửa số → kiểm tra|07|
|Không có sản phẩm|Mã/tên không khớp|Không tìm thấy sản phẩm, hướng chọn lại|Đổi sản phẩm|07|
|Không có biến thể|Màu/size không khớp|Chưa tìm thấy lựa chọn, không suy biến thể|Chọn lại|07|
|Thiếu giá/phí bắt buộc|Nguồn chưa trả đủ|Chờ dữ liệu, tổng chưa xác định|Cập nhật/kiểm tra nguồn, khóa xác nhận|01–03,07|
|Đang lấy báo giá|Đang chờ dữ liệu|Trạng thái chờ; giữ lựa chọn|Không gửi lặp → có dữ liệu hoặc lỗi|08|
|Chờ xác nhận|Báo giá đủ căn cứ trong luồng dự kiến|Dòng, tổng, nhắc kiểm tra|Xác nhận rõ ràng hoặc sửa|09;01 là bản thiếu dữ liệu|
|Kiểm tra thông tin|Đã có xác nhận phù hợp trong luồng dự kiến|Tóm tắt dữ liệu đã có, không tự bắt buộc form mới|Sửa hoặc tạo nháp mô phỏng|10;02 là khung thiếu|
|Đang tạo nháp|Đã gửi yêu cầu|Chờ, chưa thông báo đã có đơn|Khóa gửi lặp → phản hồi hoặc lỗi|08|
|Đơn nháp|Có snapshot/response nháp|DRAFT, chưa thanh toán/giao; mã nếu nguồn có|Xem lại/chỉnh sửa|11 là fixture;03 là khung chờ|
|Thay lựa chọn|Sản phẩm/màu/size/số lượng đổi|Trước/mới và xác nhận đặt lại|Yêu cầu báo giá mới|04|
|Đang cập nhật|Đang lấy giá mới|Bản trước vô hiệu, lựa chọn mới|Không xác nhận bản cũ → chờ phản hồi|05|
|Cần xác nhận lại|Có dữ liệu mới thay bản trước|Nhắc kiểm tra và xác nhận lại|Xác nhận đúng bản hoặc sửa tiếp|06 có khung, chưa có tiền mới|
|Hủy báo giá|Khách hủy|Báo giá đã hủy, không tạo nháp|Bắt đầu yêu cầu mới|Mô tả; chưa có snapshot hủy|
|Lỗi lấy giá|Không nhận được báo giá|Thông báo dễ hiểu, giữ lựa chọn|Thử lại hoặc sửa|08|
|Lỗi tạo nháp|Lỗi xác định|Chưa tạo nháp, hướng xử lý|Thử lại khi được phép|08|
|Chưa rõ kết quả nháp|Timeout sau gửi|Chưa xác định kết quả, không nói thành công/thất bại chắc chắn|Kiểm tra trạng thái trước retry|08 và bảngmapping|
|Phản hồi sai/đến muộn|Thiếu trường, lệch lựa chọn/phiên bản|Chưa đủ căn cứ, không tự sửa tiền|Lấy lại/đối chiếu bản hiện tại|Mô tả; chưa có response thực tế|
|Thử lại|Lỗi cho phép retry|Chờ đúng bước; không nhân đôi lựa chọn/nháp|Một yêu cầu → kết quả/lỗi|08|
|Tên dài/nhiều dòng/thiếu ảnh|Nội dung dài, không asset|Wrap, thẻ dọc, placeholder|Cuộn để đọc|01–11|

## 8. Bảng phối hợp dữ liệu với Anh Đức

Bảng câu hỏi D01–D08, danh sách hình tuyển chọn và mẫu phản hồi: [PHOI_HOP_DU_LIEU_ANH_DUC.md](PHOI_HOP_DU_LIEU_ANH_DUC.md). Chưa ghi nhận phản hồi xác nhận thực tế của Anh Đức.

|Thành phần UI|Dữ liệu cần|Trường đã có|Xử lý thiếu|Điểm cần xác nhận|
|---|---|---|---|---|
|Dòng báo giá|Tên,SKU,màu,size,qty,đơn giá,thành tiền|Fixture `itemsSnapshot[].productName/sku/colorName/sizeCode/quantity/unitPrice/lineTotal`|Nhãn chờ, không tính bù|Response thực tế dùng camelCase/snake_case? Ánh xạ `quotation_card` ra sao?|
|Tổng/phí|Tạm tính,discount,ship,tổng dự kiến|Fixture `subtotal,discountAmount,shippingFee,totalAmount`; schema cũ `subtotal,shipping_fee,total`|Không thay null bằng0|`total_price` trong tài liệu là thành tiền hay tổng? Phí nào chỉfixture, khoản nào bắt buộc?|
|Màu/size/giá|Quan hệvariant/Product,override|Dataset `variant.price=null` fallbackProduct theo schemaNotes; snapshot cóunitPrice|Không tự suy/tự tạo|Xác nhận nguồn giá chuẩn v2.10/v2.11.1 và thời điểm chốt snapshot|
|Báo giá hiện tại|ID,version,status,expiry,confirmed version|Fixture cóquote.id/contextId/expiresAt, khôngquote revision/status; tài liệu đề xuấtquote_version|Bản trước/mới chỉ là nhãn UX|Không dùngcontext.version hoặcorder.version thayquote_version; xác nhận trường nhận diện mới|
|Xác nhận/cập nhật/hủy|Gate hợp lệ,reset,ack|Tài liệu02/06 mô tả; code chưa cómoduleTask11|Không giả đã cóack hoặc tự gửi|Payload lúcchờ/xác nhận/cập nhật/hủy? Response cũ đến muộn xử lý thế nào?|
|Thông tin khách|Chỉ các trường đã cung cấp theo quy trình|Fixture Order cóshipName/shipPhone/shipAddress; hìnhẩn|Không tự thu thập thêm|Trường bắt buộc/tùy chọn, quyền hiển thị và cách che dữ liệu trong bản thử|
|Đơn nháp|Mã,status,items,total|Fixture `orders[]`, `orderItems[]`; DraftOrder typed cũ chỉmộtproduct|Có mãmẫu thìghi nhãn; null thìchờ|Shape response mới; `CANCELLED` trong tài liệu chưa có trong enumDraftOrder code|
|Lỗi/thử lại|Thông báo an toàn,quyềnretry,ACK|Schemaerror.code/message/retryable; chưa có mã lỗiTask11chốt|Giữ dữ liệu, không lộ lỗi kỹ thuật|Cách kiểm tra nháp sau timeout/chốngtrùng; không coi gửi lại luôn antoàn|
|Ảnh/tồn kho|Asset đúngmã/biến thể|Chỉmetadataảnh; inventorysample|Chưa có ảnh; không camkết còn hàng/giữ hàng|Asset được phép dùng, hạn/nguồn tồn kho nếu sau này cần|

**Giới hạn contract hiện tại:** `quotation_card` và `quote_version` trong tài liệu06 là đề xuất, chưa có trong7type UI schema. `app/` ở main/task10/task11 tại các SHA đã đọc không có module `quotation_order`; fixture service vẫn chặn intentorder. Không biến dữ liệu JSON thành bằng chứng tính năng đã vận hành. Nguồn và mâu thuẫn chi tiết tại [GITHUB_DATA_SYNC.md](GITHUB_DATA_SYNC.md).

## 9. Responsive, khả năng sử dụng và phối hợp review

- Desktop 1440px: panel560px; header/composer riêng; chiều cao vận hành dự kiến tối đa820px theo viewport còn lại, transcript cuộn. Board trải dài chỉ phục vụ đọc toàn bộ nội dung.
- Tablet 768px: một panel560px căn giữa; bản tablet01 giữ khả năng đọc ở chiều rộng trung gian.
- Mobile 375px: toàn chiều ngang, padding16–20px, thẻ dọc, tên đầy đủ xuống dòng; không ép bảng wide hoặc nhiều thẻ nhỏ cùng hàng. Viewport tham chiếu375×812; safe area/bàn phím cần kiểm tra ở giai đoạn triển khai.
- CTA 48px, hình nút gửi44×44px; chữ, focus, label và thông báo không chỉ dùng màu. Thứ tự đọc sản phẩm → biến thể/qty → đơn giá/thành tiền → tổng → hành động.
- Enter gửi/Shift+Enter xuống dòng, tránh IME gửi nhầm, giữ thông tin khi lỗi, không tự cuộn khi đang đọc tin cũ là quy tắc kế thừa cần kiểm chứng khi có mã triển khai; SVG không chạy chúng.
- Chưa chứng nhận WCAG, hitarea iconđóng, screen reader, thiết bị thật hoặc responsive bằng ứng dụng.

**Nội dung để Phát tự gửi — chưa gửi tự động:**

> Đức ơi, tui đã đối chiếu9 nhánh và cập nhật mockup Task11 theo dataset v2.11.1 ở nhánh task11-quotation-order, commit16d2f71. Bộ 09–11 có báo giá AO0474 trắng/FREESIZE số lượng2, đơn giá 345.000đ, tổng mẫu720.000đ; phí30.000đ được ghi rõ là fixture và thông tin khách đã ẩn. Hình/tài liệu ở docs/task11/ui_mockup/ và docs/task11/05_ui_design.md.
>
> Ông xem giúp tui mapping quote/draft thực tế, ý nghĩa total_price so với totalAmount/phí, trạng thái/phiên bản xác nhận, thông tin khách được phép hiển thị và lỗi/retry nha. Tui thấy quotation_card vẫn ở tài liệu đề xuất, chưa có trongschema; TS23 cũng chưa cósnapshot báo giá mới nên tui không tự tính tổng sau sửa. Nhờ ông gửi payload báo giá, cập nhật và nháp đã xác nhận để tui đối chiếu tiếp. Đây là bộ thiết kế tĩnh để review, chưa tích hợp Website hoặc vận hành AI/Backend.

Review được từng phần sẵn có: bố cục, khả năng đọc tiền, thuật ngữ dự kiến/nháp, gate xácnhận/reset vàmapping. Không chờ toàn bộ AI xong mới review hình; không ghi nhận đã thống nhất với Đức khi chưa có phản hồi.

## 10. Kết quả tự kiểm tra và giới hạn

Ngày kiểm tra11/12/2026. Phân biệt kiểm tra dữ liệu nguồn, kiểm tra hình tĩnh và hành vi/runtime chưa thực hiện.

|Tiêu chí|Cách kiểm tra|Kết quả thực tế|Minh chứng/giới hạn|
|---|---|---|---|
|Đủ nguồn GitHub|Đọc remoteheads/câyfile9 nhánh, file liên quan theo SHA|**Đã đạt về khảo sát**|GITHUB_DATA_SYNC mục 1; không phải đọc/thử mọi chức năng|
|Dữ liệu báo giá/nháp có nguồn|Đọc quote/context/order/item, đối chiếu khóa và tiền sẵn có|**Đã đạt ởmức fixture**|Mục3; không seed/callAPI|
|Bộ mockup mới đúngsnapshot|So textSVG 09–11với snapshot|**Đã đạt**: SKU,trắng/FREESIZE,2,345k/690k/0/30k/720k,mãPOC|Không tự tính snapshot sau sửa; chưa phải giáshop|
|Giá/phí/tổng/mã không bịa|Kiểm nhãn nguồn, tổng dự kiến, khối mẫu|**Đã đạt trong hình09–11**|0đ làdiscountnguồn có0, khôngthay null; cácbộthiếuvẫnghichờ|
|Chữ/ảnh/nút|Mởđọc từng6 PNG mới và2 mặt desktop/mobile mỗi bộ|**Đã đạt về quan sát**: khôngphát hiện cắt/chồng, tên dàiwrap, placeholderkhôngméo|SVG/PNGtĩnh;không chứng minhinteractions|
|Bộ trước được bảo toàn|Đối chiếu34 fileSVG/PNGvới bảntrướcđồng bộ|**Đã đạt**: khôngghiđè17 cặpbanđầu|Hình cũ là biến thể/thiếudữ liệu, không phảiquotehiệntại|
|Đủfile/đườngdẫn|Kiểm đếm,parseSVG,giải mãPNG,đối chiếukích thước vàlink|**Đã đạt**:23 SVG+23 PNG;đườngdẫnđúng|Tấtcảởui_mockup; kết quảhìnhcũđãquan sátởlượt trước|
|Xác nhận lại sau đổi|Đối chiếu04→05→06 vàquytắctàiliệunguồn|**Đã đạt ở thiết kế**|Không tính tiền mới;TS23chỉcókịchbản|
|Luồngxácnhận/tạo nháp/erroretrychạyđúng|Cần API/contractruntime|**Chưa đủ dữ liệu kiểm chứng**|Không chạy code/pipeline hoặc ứngdụng trongnhiệm vụ UI|
|Dữ liệubáogiásau chỉnh|Cần snapshotcậpnhật được nhómcung cấp|**Chưa đủ dữ liệu kiểm chứng**|Khôngtự chốt màu,phí,tổng mới|
|Phối hợpĐức/duyệt nhóm|Cần phản hồithực tế|**Chưa đủ dữ liệu kiểm chứng**|Đã soạncâu hỏi/chưa gửithayuser|

**Chưa đạt:** chưa ghi nhận sai lệch visual bắt buộc sửa trong6 hình mới và 17 hìnhđã review trước. Những mục chưa có dữ liệu/runtime được ghi riêng, không coi là ứng dụng lỗi và không chuyển thành đã đạt.

PNG mớiđược raster hóa offline từSVG bằng thư viện cósẵn và font Segoe UI/Georgia cục bộ; đã mởtừngảnhđể đọc. Không tạo ảnh/log/response giả; hình này làthiết kếtĩnh chứkhôngphảiảnh chụp ứng dụng đãtíchhợp. Tên file/kích thước từng PNGởbảngdưới.

|PNG|Kích thước(px)|Mức kiểm tra|
|---|---:|---|
|[01-quote-desktop.png](ui_mockup/01-quote-desktop.png)|1440×1764|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[01-quote-mobile.png](ui_mockup/01-quote-mobile.png)|375×1666|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[01-quote-tablet.png](ui_mockup/01-quote-tablet.png)|768×1720|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[02-check-information-desktop.png](ui_mockup/02-check-information-desktop.png)|1440×1866|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[02-check-information-mobile.png](ui_mockup/02-check-information-mobile.png)|375×1814|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[03-draft-order-desktop.png](ui_mockup/03-draft-order-desktop.png)|1440×1870|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[03-draft-order-mobile.png](ui_mockup/03-draft-order-mobile.png)|375×1793|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[04-change-selection-desktop.png](ui_mockup/04-change-selection-desktop.png)|1440×1529|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[04-change-selection-mobile.png](ui_mockup/04-change-selection-mobile.png)|375×1391|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[05-updating-quote-desktop.png](ui_mockup/05-updating-quote-desktop.png)|1440×1846|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[05-updating-quote-mobile.png](ui_mockup/05-updating-quote-mobile.png)|375×1770|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[06-updated-quote-desktop.png](ui_mockup/06-updated-quote-desktop.png)|1440×1892|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[06-updated-quote-mobile.png](ui_mockup/06-updated-quote-mobile.png)|375×1791|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[07-data-states-desktop.png](ui_mockup/07-data-states-desktop.png)|1440×1424|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[07-data-states-mobile.png](ui_mockup/07-data-states-mobile.png)|375×1374|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[08-process-states-desktop.png](ui_mockup/08-process-states-desktop.png)|1440×1445|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[08-process-states-mobile.png](ui_mockup/08-process-states-mobile.png)|375×1374|Đã xem trong lượt thiết kế trước; giữ nguyên|
|[09-quote-fixture-desktop.png](ui_mockup/09-quote-fixture-desktop.png)|1440×1595|Đã xem trong lượt đồng bộ này|
|[09-quote-fixture-mobile.png](ui_mockup/09-quote-fixture-mobile.png)|375×1477|Đã xem trong lượt đồng bộ này|
|[10-check-information-fixture-desktop.png](ui_mockup/10-check-information-fixture-desktop.png)|1440×1683|Đã xem trong lượt đồng bộ này|
|[10-check-information-fixture-mobile.png](ui_mockup/10-check-information-fixture-mobile.png)|375×1592|Đã xem trong lượt đồng bộ này|
|[11-draft-order-fixture-desktop.png](ui_mockup/11-draft-order-fixture-desktop.png)|1440×1757|Đã xem trong lượt đồng bộ này|
|[11-draft-order-fixture-mobile.png](ui_mockup/11-draft-order-fixture-mobile.png)|375×1637|Đã xem trong lượt đồng bộ này|

## 11. Cách cập nhật nguồn ở các lần sau

Theo lựa chọn của người dùng: **chỉ kiểm tra khi được yêu cầu**, không giám sát liên tục hoặc tạo lịch. Mỗi lần đọc đủ remote heads, so SHA với báo cáo trước, đọc riêng dữ liệu/quy tắc/mockup liênquan và chỉ sửa hình/tài liệu `docs/task11/` có căn cứ. Nguồn mâu thuẫn ghi thành câu hỏi; không tự gộp nhánh, sửa AI Service hoặc gửi tin; chỉ commit/push GitHub khi được người dùng yêu cầu. Chi tiết tại [GITHUB_DATA_SYNC.md](GITHUB_DATA_SYNC.md), mục8.2.

**Kết luận phần UI/UX:** đủ mockup báo giá, xác nhận thông tin, đơn nháp, cập nhật lựa chọn và mô tả để review. Nay có thêm snapshot tiền/mã từfixture GitHub; contract và số tiền sau chỉnh sửa vẫn chờ nhóm xác nhận. Không tuyên bố đã lập trình Frontend, vận hành AI/Backend, tích hợp Website hoặc hoàn tất giao dịch. **Phần bàn giao được lưu riêng tại `docs/task11/` trên nhánh `giao-dien-mau-ai`; không merge toàn bộ nhánh giao diện vào AI Service.**

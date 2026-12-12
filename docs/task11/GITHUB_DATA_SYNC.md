# Đối chiếu nguồn GitHub phục vụ UI/UX Task 11

> **Tài liệu lịch sử ngày 11/12/2026.** Báo cáo này giữ nguyên căn cứ khảo sát và fixture cũ, không phải mapping hiển thị hiện hành. Theo hồ sơ xác nhận kỹ thuật AI Service ngày 12/12/2026, xem [05_ui_design.md](05_ui_design.md), [bản ghi xác nhận](DUC_CONFIRMATION_2026-12-12.md) và ba response trong `sources/swagger/`. Không dùng khoản phí mẫu hoặc tổng fixture cũ để hiển thị cho luồng AO0839 hiện tại. Các tên hình mô tả ở báo cáo lịch sử thuộc [bộ hình trước tại commit 78d598b](https://github.com/nthp-stack/for-her-fashion-ai/tree/78d598bbb30f692076d8e966c88b2e9b279e3903/docs/task11), không đại diện nội dung PNG/SVG cập nhật ngày 12/12/2026.

- Người phụ trách thiết kế: Nguyễn Đặng Xuân Phát – UI/UX.
- Ngày đối chiếu: 11/12/2026, múi giờ Việt Nam UTC+7. Không bổ sung giờ bàn giao.
- Kho tham chiếu: [nthp-stack/for-her-fashion-ai](https://github.com/nthp-stack/for-her-fashion-ai).
- Mục đích: lấy đúng dữ liệu và quy tắc đã có để hoàn thiện hình ảnh báo giá, chờ xác nhận, kiểm tra thông tin, đơn nháp và cập nhật lựa chọn; không triển khai Frontend hay Backend.
- Phương pháp: đọc danh sách nhánh/commit và cây tệp từ bản tham chiếu bare tách riêng; đọc nội dung bằng `git show`/`git ls-tree`, không chạy mã trong kho. Bảng nhánh dưới đây là ảnh chụp nguồn tại lần đọc này, không phải theo dõi nền liên tục.
- Phương thức khảo sát: kiểm tra theo từng yêu cầu cụ thể, không giám sát nền hoặc lập lịch tự động.
- Giới hạn tại ngày khảo sát 11/12/2026: chưa chạy pipeline, chưa gọi API báo giá/tạo đơn, chưa có hồ sơ xác nhận kỹ thuật AI Service trong bộ đầu vào. Nội dung GitHub tại các commit đã đọc không tự động được xem là contract đã được xác nhận. Hồ sơ xác nhận ngày 12/12/2026 được mô tả riêng tại các tài liệu hiện hành đã liên kết ở đầu báo cáo.

## 1. Các nhánh đã lập danh mục

Nguồn: các cây tệp ở commit cố định trong bảng. Cột phạm vi chỉ ghi tệp liên quan được tìm thấy, không tuyên bố đã kiểm thử mọi chức năng trên nhánh.

| Nhánh | Commit cố định | Số tệp trong cây | Tài liệu/dữ liệu liên quan đến thiết kế |
|---|---|---:|---|
| backup-danqduc | [c6a1dcefdf1b7606a393864a39e408c570b61b4b](https://github.com/nthp-stack/for-her-fashion-ai/tree/c6a1dcefdf1b7606a393864a39e408c570b61b4b) | 34 | Schema Task 8 tại `app/schemas.py`; không tìm thấy `docs/task11/` trong cây đã liệt kê. |
| danqduc | [c6a1dcefdf1b7606a393864a39e408c570b61b4b](https://github.com/nthp-stack/for-her-fashion-ai/tree/c6a1dcefdf1b7606a393864a39e408c570b61b4b) | 34 | Cùng commit với backup-danqduc tại lần đọc; không coi đây là phiên bản Task 11 mới hơn. |
| giao-dien-mau-ai | [7b3c73ba73868218b4676e67f903bbe78c7cd3b1](https://github.com/nthp-stack/for-her-fashion-ai/tree/7b3c73ba73868218b4676e67f903bbe78c7cd3b1) | 179 | `chatbot-source/`, thiết kế Task 9 và demo Task 10; đây là nguồn kế thừa giao diện. Chưa có bộ thiết kế Task 11 trong commit này. |
| hoangthuc | [3ff8ddbe89321caa75b8b955ae5ffa4830c95651](https://github.com/nthp-stack/for-her-fashion-ai/tree/3ff8ddbe89321caa75b8b955ae5ffa4830c95651) | 31 | `data/forher_dataset_v2.10.json`; không tìm thấy dataset v2.11.1 trong cây đã liệt kê. |
| main | [2426839cd9fffcbed5184e9ddeb52f36c9366b47](https://github.com/nthp-stack/for-her-fashion-ai/tree/2426839cd9fffcbed5184e9ddeb52f36c9366b47) | 180 | Có `docs/task11/02_conversation_flow.md`; dữ liệu đang có trong cây là `data/forher_dataset_v2.10.json`. |
| task10-tran-huu-loi | [fca63f3c1b4f10b4bb3e75c81c6ac8e178c7597d](https://github.com/nthp-stack/for-her-fashion-ai/tree/fca63f3c1b4f10b4bb3e75c81c6ac8e178c7597d) | 179 | Module tư vấn kích cỡ, catalog và dữ liệu v2.10 để tham chiếu kế thừa. |
| task11-quotation-order | [16d2f7198b8c9184a8a0620a4686bfff5398508d](https://github.com/nthp-stack/for-her-fashion-ai/tree/16d2f7198b8c9184a8a0620a4686bfff5398508d) | 182 | Có dataset v2.11.1, luồng hội thoại Task 11 và thiết kế hệ thống/tiêu chí nghiệm thu. Là nguồn fixture báo giá/đơn nháp được chọn cho hình mẫu. |
| task9-sales-assistant | [5daefd89176d93e72ab3c2df14ff27e5177e510a](https://github.com/nthp-stack/for-her-fashion-ai/tree/5daefd89176d93e72ab3c2df14ff27e5177e510a) | 172 | Catalog v2.10, kịch bản/luồng hội thoại và thiết kế chatbot Task 9. |
| tien | [ab5e0666322bc3cf13208111cf85bbe1cf94d2b0](https://github.com/nthp-stack/for-her-fashion-ai/tree/ab5e0666322bc3cf13208111cf85bbe1cf94d2b0) | 35 | Có `ai_sales_assistant_flow.md` và schema Task 8; không tìm thấy dataset Task 11 trong cây đã liệt kê. |

Không merge các nhánh này với nhau. Không lấy thứ tự tên nhánh hoặc số commit làm bằng chứng nội dung đã được nhóm duyệt. Phạm vi phát hành thiết kế giới hạn tại `docs/task11/` trên nhánh `giao-dien-mau-ai`, không hợp nhất nhánh giao diện vào AI Service.

## 2. Nguồn dữ liệu mới dùng được và điều kiện sử dụng

Nguồn chính là [dataset v2.11.1 tại commit 16d2f719](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json). Trong nội dung JSON, `/version` vẫn là `2.11`, `/generatedAt` là `2026-12-10T16:00:00+07:00`. Tên tệp `v2.11.1` và trường version không được tự sửa thành khớp nhau; ghi cả tên tệp và commit để truy vết.

Dataset có 15 sản phẩm, 169 biến thể sau ràng buộc duy nhất, 1 CheckoutContext, 1 CheckoutQuote, 1 Order và 1 OrderItem. Các số lượng này được đọc từ các mảng `/data/products`, `/data/productVariants`, `/data/checkoutContexts`, `/data/checkoutQuotes`, `/data/orders`, `/data/orderItems`; `/selection` cũng ghi `productCount=15`, `variantCount=169`. Đây là kiểm tra cấu trúc tệp, không phải kiểm thử database. [Nguồn dataset](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json).

**Giới hạn bắt buộc:** `/dataQuality/task11Fixture/isSynthetic=true`; phần warning ghi dữ liệu báo giá, đơn hàng và khách hàng đều giả lập, không tạo đơn thật hay thanh toán. `/dataQuality/inventoryFixture/isSynthetic=true` và `/dataQuality/task11Fixture/inventoryWarning` nêu tồn kho không phải tồn kho thực tế. Vì vậy mọi hình lấy dữ liệu này phải ghi rõ **“Dữ liệu fixture mẫu – không phải báo giá, phí hay tồn kho hiện tại của cửa hàng”**. [Nguồn và cảnh báo fixture](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), JSON Pointer `/dataQuality/task11Fixture`, `/dataQuality/inventoryFixture`.

## 3. Báo giá mẫu có thể đưa vào mockup

Tất cả giá trị sau đã tồn tại trong `/data/checkoutQuotes/0` và `/data/checkoutQuotes/0/itemsSnapshot/0`. Chỉ định dạng dấu phân cách và đơn vị để dễ đọc; **không tự tính ra số tiền mới**. Đơn vị VND được định hướng trong các tiêu chí kịch bản và dữ liệu sản phẩm của bộ mẫu; riêng bản ghi CheckoutQuote chưa có trường `currency`, payload hiển thị chưa được xác nhận tại thời điểm khảo sát 11/12/2026. [Nguồn snapshot báo giá](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutQuotes/0`; [kịch bản tiền VND](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/testScenarios/0/pass_criteria/2`.

| Thành phần trên hình | Giá trị nguyên trong nguồn | Hiển thị đề xuất | JSON Pointer |
|---|---|---|---|
| Mã báo giá fixture | `id: 1` | “Snapshot báo giá mẫu #1” | `/data/checkoutQuotes/0/id` |
| Tên sản phẩm | Áo tay ngắn giấu nút AO0474 - AO0404 - AO0589 | Giữ đúng tên, cho xuống dòng | `/data/checkoutQuotes/0/itemsSnapshot/0/productName` |
| SKU/biến thể | `AO0474C063FS`, `variantId: 1` | SKU làm thông tin phụ, không thay tên | `/data/checkoutQuotes/0/itemsSnapshot/0/sku`, `/variantId` cùng đối tượng |
| Màu | `trắng`, `colorId: 63` | Trắng | `/data/checkoutQuotes/0/itemsSnapshot/0/colorName` |
| Kích thước | `FREESIZE` | FREESIZE; không đổi thành S/M/L | `/data/checkoutQuotes/0/itemsSnapshot/0/sizeCode` |
| Số lượng | `2` | 2 | `/data/checkoutQuotes/0/itemsSnapshot/0/quantity` |
| Đơn giá fixture | `345000` | 345.000 VND | `/data/checkoutQuotes/0/itemsSnapshot/0/unitPrice` |
| Thành tiền dòng | `690000` | 690.000 VND | `/data/checkoutQuotes/0/itemsSnapshot/0/lineTotal` |
| Tạm tính | `690000` | 690.000 VND | `/data/checkoutQuotes/0/subtotal` |
| Điều chỉnh/giảm giá | `0`; `promotionSnapshot.applied=false` | “Không áp dụng giảm giá trong fixture”; có thể ghi 0 VND vì nguồn có số 0 thật | `/data/checkoutQuotes/0/discountAmount`, `/promotionSnapshot` cùng đối tượng |
| Phí giao hàng fixture | `30000` | 30.000 VND · phí trong dữ liệu mẫu | `/data/checkoutQuotes/0/shippingFee` |
| Tổng tiền dự kiến fixture | `720000` | 720.000 VND · dự kiến theo snapshot mẫu | `/data/checkoutQuotes/0/totalAmount` |
| Hạn trong snapshot | `2026-12-11T23:59:59+07:00` | “Hạn ghi trong mẫu: 11/12/2026 23:59:59 UTC+7” | `/data/checkoutQuotes/0/expiresAt` |

Không dùng 0 VND để lấp thông tin chưa biết. Ở hàng giảm giá trên, 0 là **giá trị thật trong fixture**, khác với phí/giá chưa xác định. Phí 30.000 VND không được diễn giải thành phí vận chuyển áp dụng cho khách hoặc mọi đơn của shop. Không thêm thuế, ưu đãi, tỷ lệ giảm hay cam kết tồn kho vì bản ghi này không cung cấp những dữ liệu đó. [Nguồn giá trị và giới hạn mẫu](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutQuotes/0`, `/dataQuality/task11Fixture`.

### 3.1. Thời hạn và phiên bản

- Context và quote đều có `expiresAt=2026-12-11T23:59:59+07:00`; đây là mốc cố định của fixture. Không tự đổi sang hạn khác, không tự thêm đồng hồ giữ hàng 15 phút, không tuyên bố snapshot là “báo giá hiện tại”. Chỉ ngày 11/12 không đủ để kết luận còn hạn hay hết hạn theo giờ. Mọi hình luôn ghi **snapshot mẫu**, không phải báo giá có thể xác nhận để giao dịch; không cần dùng đồng hồ hiện tại hoặc nguồn thời gian live để khẳng định hiệu lực của hình tĩnh. [Nguồn](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutContexts/0/expiresAt`, `/data/checkoutQuotes/0/expiresAt`.
- `CheckoutContext.version=1` và `Order.version=1` có trong tệp, nhưng `CheckoutQuote` không có `version`, `status`, `confirmedAt`, `confirmedVersion`, `validFrom` hay `currency`. Không tự lấy context/order version làm `quote_version`. Các nhãn chờ xác nhận, đã thay thế, cần xác nhận lại là cách trình bày thiết kế theo luồng nghiệp vụ, **chưa phải các trường contract được xác nhận bởi Anh Đức**. [Đối tượng nguồn](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutContexts/0`, `/data/checkoutQuotes/0`, `/data/orders/0`.

### 3.2. Truy vết sản phẩm và ảnh

`/data/products/0` là productId 1, baseCode AO0474, giá 345000; `/data/productVariants/0` là variantId 1, productId 1, colorId 63, FREESIZE, SKU AO0474C063FS, `price=null`. `/data/colors` có màu id 63 tên “trắng”. `/data/aiCatalog/0` thể hiện cùng product/variant/SKU, giá 345000 và `variantPriceOverride=null`. Quy tắc `ProductVariant.price=null` dùng `Product.price` được ghi tại `/dataQuality/schemaNotes/6`; 169/169 biến thể trong tệp có `price=null`. Đây là đối chiếu dữ liệu và tài liệu, không phải tự viết thuật toán giá cho UI. [Nguồn sản phẩm/biến thể](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json).

Ảnh sản phẩm có quan hệ `/data/productImages/0`: `productId=1`, `fileId=1`, **`colorId=null`**. URL nguồn ảnh nằm ở `/dataQuality/sourceImageReferences/0/sourceUrl`; file metadata ở `/data/files/0`. Do ảnh không được gắn màu trắng cụ thể, không khẳng định đây là ảnh đúng màu trắng của biến thể báo giá. Thiết kế có thể dùng ô “Ảnh sản phẩm mẫu; màu ảnh chưa được xác minh” hoặc “Chưa có ảnh biến thể”, không tự gán ảnh của sản phẩm khác. Chưa tải/xác minh ảnh từ URL tại lần đọc dataset này. [Nguồn quan hệ ảnh](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/productImages/0`, `/data/files/0`, `/dataQuality/sourceImageReferences/0`.

## 4. Đơn nháp mẫu và đối chiếu liên kết

Nguồn [Order fixture](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/orders/0`, `/data/orderItems/0`:

| Nội dung | Có trong nguồn | Cách đưa vào mockup |
|---|---|---|
| Mã nháp | `POC-20261210-001` | “Mã nháp mẫu: POC-20261210-001” |
| Trạng thái đơn | `DRAFT` | “Đơn hàng nháp – chưa xác nhận”; không dùng “Đặt hàng thành công” |
| Thanh toán | `UNPAID` | Chỉ ghi “Chưa thanh toán · dữ liệu mẫu” nếu cần phân biệt; không thêm thao tác thanh toán |
| Giao hàng | `NOT_SHIPPED` | Không diễn giải là đã giao/đang giao; không cần mở rộng giao diện vận chuyển |
| Tổng | `subtotal=690000`, `shippingFee=30000`, `discountAmount=0`, `total=720000` | Giữ cùng số snapshot báo giá, ghi rõ dự kiến và fixture |
| Các dòng đơn | Một OrderItem cùng SKU, trắng, FREESIZE, số lượng 2, đơn giá 345000, thành tiền 690000 | Dùng đúng snapshot, không tạo sản phẩm thứ hai |
| Thông tin nhận hàng | Có các trường `shipName`, `shipPhone`, `shipEmail`, `shipAddress`, `shipWard`, `shipDistrict`, `shipProvince`, `shipPostalCode` trong fixture | Không chép giá trị khách hàng lên mockup; dùng “Thông tin khách hàng mẫu đã có – đã ẩn khi review”. Không suy ra phải thêm form bắt buộc thu thập toàn bộ trường. |

Kiểm tra liên kết tĩnh thực tế đã đọc: `CheckoutContext.id=1` khớp `CheckoutQuote.contextId=1`; `CheckoutQuote.id=1` khớp `Order.checkoutQuoteId=1`; `Order.id=1` khớp `OrderItem.orderId=1`; variantId 1 và quantity 2 khớp giữa context, quote snapshot và order item; `CheckoutQuote.totalAmount=720000` khớp `Order.total=720000`. Không tính ra báo giá mới, không seed database, không gọi tạo đơn. [Nguồn các đối tượng liên kết](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutContexts/0`, `/data/checkoutQuotes/0`, `/data/orders/0`, `/data/orderItems/0`.

Đây là bản ghi fixture đã có sẵn trong JSON. Một hình mô tả “đơn nháp” không chứng minh người dùng đã xác nhận hay Backend đã tạo thành công đơn mới. Kịch bản TS25 yêu cầu khớp báo giá được xác nhận, nhưng lần đọc này không có execution log cho hành vi đó. [Nguồn kịch bản TS25](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/testScenarios/23`.

## 5. Thay đổi lựa chọn và các trạng thái đã có căn cứ

| Nội dung cần thiết kế | Căn cứ có thật | Có thể minh họa | Còn thiếu |
|---|---|---|---|
| Thiếu sản phẩm | TS19 | Hỏi tên/mã mẫu; giữ báo giá ở trạng thái chưa đủ thông tin | Payload runtime tương ứng |
| Thiếu màu/size | TS20 | Chỉ hỏi phần thiếu, không tự chọn biến thể | Payload danh sách thiếu thực tế |
| Số lượng không hợp lệ | TS21 | Yêu cầu số nguyên dương; không hiển thị tổng mới | Mã lỗi runtime |
| Hiển thị báo giá | TS22 và CheckoutQuote #1 | Snapshot AO0474 trắng FREESIZE, qty 2, tổng fixture 720.000 VND | Contract response đã thống nhất |
| Đổi lựa chọn | TS23: “Đổi sang màu khác và lấy 3 cái nhé.” | Nhãn “Yêu cầu mới: số lượng 3; màu cần chọn rõ”; vô hiệu thao tác xác nhận báo giá cũ; trạng thái đang cập nhật | Không có CheckoutQuote thứ hai, không có tổng tiền sau thay đổi; không tự tính số mới |
| Xác nhận mới nhất | TS24 | Yêu cầu xác nhận lại; không kế thừa xác nhận cũ | ID/version xác nhận và xử lý hết hạn trong API |
| Đơn nháp | TS25 và Order fixture | Trạng thái DRAFT, mã mẫu và snapshot đúng nguồn | Phản hồi tạo đơn nháp chạy thật |
| Tồn kho mẫu | TS26, dataQuality.inventoryFixture | Nhãn dữ liệu mẫu/chưa xác nhận live | Không có tồn kho live để cam kết |

Nguồn từng kịch bản: [dataset, các phần TS19–TS26](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), JSON Pointer lần lượt `/testScenarios/17` đến `/testScenarios/24`.

Luồng nghiệp vụ còn ghi `COLLECTING_INFO`, `QUOTING`, `PENDING_CONFIRMATION`, `ORDER_PROCESSING`, `CANCELLED`, `HANDOFF`; §3.6–3.7 yêu cầu bỏ hiệu lực báo giá cũ và xác nhận lại sau thay đổi. Dùng làm căn cứ bố cục/trạng thái, không tự tuyên bố các chuỗi này đã được response API trả ra. [Luồng hội thoại Task 11 tại commit cố định](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/02_conversation_flow.md), §2.2, §3.6, §3.7.

Dataset chỉ có **một dòng trong một báo giá và một đơn nháp**. Bố cục nhiều sản phẩm có thể dùng khung chờ có nhãn, nhưng chưa có báo giá nhiều dòng để điền giá trị đã truy vết. Các trường hợp thiếu giá/không tìm thấy/lỗi mạng/tạo nháp lỗi có thể mô tả theo nghiệp vụ; chưa có log runtime chứng minh đã xảy ra hoặc đã xử lý đúng. [Nguồn số bản ghi](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutQuotes`, `/data/orderItems`; [quy tắc thiếu dữ liệu/lỗi](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/02_conversation_flow.md), §3.4 và §4.

## 6. Phân biệt fixture, thiết kế contract và source tại ngày khảo sát

| Loại nguồn | Điều đã đọc được | Không được suy diễn |
|---|---|---|
| JSON fixture | Có CheckoutContext → CheckoutQuote → Order → OrderItem với số tiền rõ, tất cả thuộc mẫu tổng hợp | Không phải một response API đang chạy; không phải giá/phí/tồn kho live |
| Tài liệu luồng | Quy tắc thu thập lựa chọn, báo giá, chờ xác nhận, sửa/hủy, không dùng báo giá cũ | Không phải bằng chứng logic đã triển khai |
| Tài liệu thiết kế hệ thống | Có ví dụ đề xuất `quotation_card`, `quote_version`, `requires_confirmation`, `is_sample_data` | Không coi các trường ví dụ là contract đã được nhóm AI Service xác nhận |
| Schema Python tại commit đã đọc | `UIComponent.type` tại commit khảo sát liệt kê 7 loại cũ, có `order_confirmation` nhưng chưa có `quotation_card`; `DraftOrder` có order_id/status/product_code/color/size/quantity/subtotal/shipping_fee/total/hold_minutes | Không gọi `quotation_card` là type schema thực thi đã hỗ trợ; không ép CheckoutQuote camelCase và DraftOrder snake_case thành một cấu trúc |
| Cây tệp `app/modules/quotation_order/` | Không có tệp ở đường dẫn module được đề xuất trong cây commit đã đọc | Không kết luận toàn bộ nhánh lỗi; chỉ ghi điểm tích hợp chưa được kiểm chứng và cần chủ phần việc xác nhận |

Nguồn: [schema code](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/app/schemas.py), các lớp `UIComponent`, `DraftOrder`; [thiết kế hệ thống](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md), §2–§4; [cây module ở commit](https://github.com/nthp-stack/for-her-fashion-ai/tree/16d2f7198b8c9184a8a0620a4686bfff5398508d/app/modules).

### 6.1. Các chỗ không được trộn dữ liệu

1. Ví dụ `quotation_card` trong tài liệu hệ thống ghi tên “Áo kiểu cổ nơ lụa AO0474”, trong khi product và snapshot trong JSON ghi “Áo tay ngắn giấu nút AO0474 - AO0404 - AO0589”. Mockup lấy tên từ snapshot/catalog đã truy vết, không lấy tên ví dụ làm tên thật. [Tài liệu ví dụ §3.3](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md); [JSON pointer `/data/checkoutQuotes/0/itemsSnapshot/0/productName`](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json).
2. Ví dụ contract có `total_price=690000`; snapshot JSON có `subtotal=690000`, `shippingFee=30000`, `totalAmount=720000`. Không gọi 690.000 VND là tổng đã gồm phí của snapshot này. Chưa được xác nhận ý nghĩa `total_price` trong response cuối, cần Anh Đức làm rõ. [Hai nguồn như trên](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md), §3.3; [quote source](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutQuotes/0`.
3. Ví dụ SP001/200.000 VNĐ trong luồng hội thoại được tác giả ghi rõ chỉ minh họa, không phải giá bán thực tế. Không trộn vào catalog AO0474. [Nguồn luồng §3.5](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/02_conversation_flow.md).
4. Tài liệu hệ thống §1.1 ghi phí vận chuyển/khuyến mãi/tồn kho thực tế và đồng bộ đơn thật ngoài phạm vi thử nghiệm. Fixture có phí 30.000 VND không thay đổi giới hạn này: đó vẫn là phí mẫu, không phải tích hợp vận chuyển. [Nguồn giới hạn](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md), §1.1–§1.2; [fixture warning](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/dataQuality/task11Fixture`.

## 7. Các điểm cần xác nhận tại thời điểm khảo sát 11/12/2026

Bảng dưới ghi nhận phụ thuộc lịch sử trước khi tiếp nhận hồ sơ xác nhận ngày 12/12/2026. Trạng thái hiện hành được cập nhật tại [PHOI_HOP_DU_LIEU_ANH_DUC.md](PHOI_HOP_DU_LIEU_ANH_DUC.md); không diễn giải toàn bộ các điểm dưới đây là vấn đề còn mở:

| Thành phần UI | Trường hiện có để tham chiếu | Cần xác nhận |
|---|---|---|
| Danh sách báo giá | `checkoutQuotes[].itemsSnapshot[]`: productId/variantId/productName/sku/colorName/sizeCode/quantity/unitPrice/lineTotal | Payload API thực tế dùng camelCase snapshot này hay snake_case; tên loại UI component chính thức; có nhiều dòng hay không |
| Tổng tiền | Fixture: subtotal/discountAmount/shippingFee/totalAmount; ví dụ contract: total_price | Trường nào là thành tiền hàng, trường nào là tổng đã gồm phí; currency; số nguyên VND; null/không có phí hiển thị thế nào |
| Chờ xác nhận | Quy tắc trong tài liệu; chưa có status/confirmation trong quote fixture | quote_id, revision, expiresAt, status, requires_confirmation, snapshot khách đang xác nhận và cách vô hiệu báo giá cũ |
| Báo giá cập nhật | TS23, chưa có snapshot quote thứ hai | Xin một cặp request/response trước–sau đã đổi lựa chọn để điền hình cập nhật mà không tự tính |
| Tạo đơn nháp | Fixture Order.id/code/status/checkoutQuoteId + OrderItem; schema DraftOrder dạng khác | Mã nháp hiển thị, dữ liệu dòng đơn, mẫu phản hồi thành công/lỗi; dữ liệu khách cần hiển thị hoặc che; không tự thêm form khách ngoài nghiệp vụ |
| Lỗi/thử lại | Tài liệu mô tả thiếu sản phẩm/biến thể/giá, lỗi tạo đơn; schema ErrorInfo | Mã lỗi hiển thị, retryable, dữ liệu nào giữ lại, cách tránh tạo trùng; không lộ thông tin kỹ thuật |

Căn cứ trường dữ liệu: [JSON fixture](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json), pointer `/data/checkoutQuotes/0`, `/data/orders/0`, `/data/orderItems/0`; [schema code](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/app/schemas.py); [đề xuất payload §3.3](https://github.com/nthp-stack/for-her-fashion-ai/blob/16d2f7198b8c9184a8a0620a4686bfff5398508d/docs/task11/06_system_design_and_acceptance_criteria.md).

## 8. Kết quả đối chiếu và cách cập nhật tiếp

| Nội dung | Kết quả của lần đọc này | Loại minh chứng |
|---|---|---|
| Lập danh mục toàn bộ nhánh tại thời điểm đọc | Đã lập danh mục 9 nhánh và commit cố định ở mục 1 | Danh mục ref và cây tệp; không phải thực thi ứng dụng |
| Tìm báo giá/đơn nháp có số liệu truy vết | Đã tìm 1 quote, 1 draft và 1 dòng hàng trong fixture v2.11.1 | Giá trị JSON và các pointer ở mục 3–4 |
| Quan hệ context → quote → order → item | Đã đối chiếu ID, variant, quantity, số tổng có sẵn khớp nhau | Đối chiếu tĩnh, không seed/call API |
| Số tiền sau khi đổi lựa chọn | Chưa đủ dữ liệu: chưa có quote snapshot cập nhật | TS23 chỉ là kịch bản, không phải response mới |
| Contract/runtime Task 11 | Chưa đủ căn cứ xác nhận; có khoảng cách giữa thiết kế và schema đọc được | Mục 6; chưa chạy pipeline |
| Giá/phí/tồn kho hiện tại của shop | Chưa kiểm chứng; fixture tự ghi là dữ liệu tổng hợp | Cảnh báo dataQuality |
| Hồ sơ xác nhận kỹ thuật AI Service | Chưa có trong bộ đầu vào ngày 11/12/2026 | Trạng thái lịch sử; hồ sơ ngày 12/12/2026 được tổng hợp riêng |

### 8.1. Các bản thiết kế bổ sung theo fixture tại thời điểm 11/12/2026

Bộ 17 mockup ban đầu được bảo toàn. Có thêm 6 bản nguồn SVG để thể hiện snapshot có số liệu, tách riêng khỏi các hình dùng nhãn chờ dữ liệu:

| Nhóm bổ sung | Bản nguồn desktop/mobile | Nội dung |
|---|---|---|
| Báo giá fixture | `ui_mockup/09-quote-fixture-desktop.svg`, `ui_mockup/09-quote-fixture-mobile.svg` | Báo giá AO0474 đúng snapshot tại mục 3; nhãn dữ liệu mẫu và khoản phí mẫu |
| Kiểm tra thông tin fixture | `ui_mockup/10-check-information-fixture-desktop.svg`, `ui_mockup/10-check-information-fixture-mobile.svg` | Xem lại lựa chọn và tổng mẫu, thông tin khách hàng đã ẩn; không thực hiện giao dịch |
| Đơn nháp fixture | `ui_mockup/11-draft-order-fixture-desktop.svg`, `ui_mockup/11-draft-order-fixture-mobile.svg` | Mã POC mẫu, trạng thái DRAFT, các dòng đơn đúng nguồn; không phải bằng chứng tạo đơn mới |

Mục này ghi nhận bản nguồn bổ sung ở thời điểm khảo sát 11/12/2026. Nội dung hình tại các tên tệp này đã được cập nhật theo response mới ngày 12/12/2026; trạng thái kiểm tra hiện hành nằm trong [05_ui_design.md](05_ui_design.md). Không dùng mô tả fixture lịch sử làm mapping cho hình hiện hành.

### 8.2. Quy trình khảo sát theo yêu cầu

1. Đọc toàn bộ nhánh remote bằng `git ls-remote --heads` ở chế độ chỉ đọc; ghi ngày kiểm tra và SHA.
2. So SHA với bảng lần trước; nhận diện nhánh mới, nhánh đổi commit hoặc không còn xuất hiện. Không checkout/merge các nhánh vào source hiện hữu.
3. Chỉ đọc nguồn sơ cấp liên quan: mockup chatbot cũ, dữ liệu sản phẩm/biến thể/báo giá/đơn nháp, luồng hội thoại, schema và tài liệu contract. Giữ URL commit cố định cùng JSON Pointer hoặc vị trí nguồn. Không chạy code của kho chỉ để đọc dữ liệu.
4. Đối chiếu tên trường, giá trị snapshot, trạng thái và cảnh báo; phân biệt dữ liệu fixture, contract đề xuất, code thực thi và phản hồi đã chạy thật. Khi có xung đột, ghi rõ cả hai nguồn; không tự chọn giả định để làm hình trông đầy đủ.
5. Nếu cần chỉnh theo yêu cầu, chỉ cập nhật hình và tài liệu thuộc `docs/task11/` trong bản làm việc, bảo toàn các bản đang có. Không phát triển Frontend/Backend, không đưa toàn bộ nhánh giao diện vào AI Service.
6. Báo cáo nguồn vừa đổi, phần thiết kế đã cập nhật, kết quả tự kiểm tra thực tế và câu hỏi còn chờ Anh Đức/nhóm xác nhận. Phát hành tài liệu theo yêu cầu được phê duyệt, giữ phạm vi nhánh giao diện và các đường dẫn đã chỉ định.

Giữ nguồn cũ theo commit để biết mỗi hình dùng phiên bản nào. Không lập lịch tự động hoặc giám sát nền; mỗi đợt khảo sát cần có yêu cầu và phạm vi cụ thể.

# Task 13 – Rà soát và chuẩn hóa dữ liệu dùng chung giữa các module AI

**Dự án:** For Her Fashion AI  
**Vai trò:** AI Data  
**Phạm vi:** Product, Size Consultant, Quotation & Order Assistant, Customer Profile và CRM Lite  
**Trạng thái:** Hoàn thiện mapping đề xuất và dữ liệu mẫu kiểm thử; các API/field chưa được Backend xác nhận vẫn được đánh dấu rõ.

## 1. Mục tiêu và phạm vi

Tài liệu chuẩn hóa dữ liệu trao đổi giữa các module AI, đối chiếu với Prisma Schema được cung cấp và tách bạch:
- Field đã có trong AI Service hoặc Prisma.
- Field chỉ tồn tại trong PoC/in-memory.
- Field đề xuất cho CRM Lite, chưa được xác nhận là model/field Prisma.

Nguồn rà soát gồm `app/schemas.py`, `app/pipeline.py`, `app/nlu.py`, các module Sales Assistant, Size Consultant, Quotation & Order Assistant, dữ liệu mẫu Task 8–11 và Prisma Schema Backend cung cấp.

**Lưu ý:** Prisma Schema là căn cứ thiết kế, không tự chứng minh migration đã chạy hoặc API thực tế đã trả field đó. Backend cần xác nhận API contract, migration và enum trước khi tích hợp production.

## 2. Hiện trạng theo module

### 2.1 Product / Sales Assistant
Các trường AI đang dùng gồm `code`, `name`, `price`, `currency`, `colors`, `sizes`, `in_stock`, `data_source`, `stock_is_sample` và `material`.
- `Product.baseCode` là mã sản phẩm; `ProductVariant.sku` là mã biến thể.
- Giá biến thể được ưu tiên nếu có; nếu không, catalog có thể fallback sang giá Product theo logic hiện tại.
- Tồn kho chỉ được xác nhận khi dữ liệu đồng bộ đạt điều kiện xác nhận và có số lượng nguồn.
- Nếu không đủ căn cứ xác nhận tồn kho, trả `in_stock: null`, không tự đổi thành `false`.

### 2.2 Size Consultant
Module sử dụng sản phẩm, size chart, các dòng số đo và số đo do khách cung cấp. Kết quả có thể gồm `chart_id`, `chart_name`, `chart_source`, `measurements_used`, `recommended_size`, `rule_applied`, `required_fields`, `in_stock`, `show_size_chart`, `explanation`, `size_chart`.
- Không suy diễn size chỉ từ chiều cao/cân nặng nếu không có quy tắc được xác nhận.
- Size AI đề xuất không đồng nghĩa với size khách đã xác nhận.
- `confirmed` không được dùng chung để chỉ cả “bảng size đã xác minh” và “khách đã xác nhận lựa chọn”.

### 2.3 Quotation & Order Assistant
Luồng PoC thu thập sản phẩm/biến thể, màu, size, số lượng; kiểm tra giá; tạo báo giá; chờ khách xác nhận; sau đó mới tạo đơn nháp cục bộ.
- PoC có `quote_id`, `quote_status`, `product_code`, `sku`, `color`, `size`, `quantity`, `unit_price`, `total_price`, `currency`, `requires_confirmation`.
- Trạng thái phiên hiện được giữ trong `Conversation`/`OrderedDict`, khóa theo `conversation_id`; đây không phải bằng chứng lưu bền vững vào MySQL.
- Prisma `CheckoutQuote` trong schema được rà soát không có field `status`; `quote_status` là field DTO/PoC, không được ghi nhận như Prisma field.

### 2.4 Customer Profile / CRM Lite
Prisma có các model liên quan như `User`, `MemberProfile`, `WishlistItem`, nhưng chưa có cấu trúc CRM đầy đủ cho interests, confirmed preferences, purchase needs và lịch sử/tóm tắt hội thoại dài hạn. Các field CRM dưới đây là đề xuất, chờ Backend thống nhất nơi lưu và chính sách dữ liệu.

## 3. Nguyên tắc chuẩn hóa

1. Dùng `product_code`, `product_name`, `sku`, `size_code`, `size_chart_id`, `customer_id`, `conversation_id` trong DTO dùng chung.
2. Phân biệt Product với ProductVariant; `product_code` không thay thế `sku`.
3. DTO AI không phải Prisma model.
4. Không tự xác nhận dữ liệu thiếu nguồn; giá và tồn kho phải có nguồn rõ.
5. Payload AI biểu diễn tiền VND bằng số nguyên; Backend kiểm tra và chuyển đổi theo kiểu lưu trữ thực tế.
6. Field không bắt buộc cho phép `null` hoặc vắng mặt; không điền dữ liệu giả.
7. Backend là nguồn quyết định cuối cùng về giá, tồn kho, phí ship, khuyến mãi, quyền sở hữu và tạo đơn.
8. `conversation_id` là định danh một luồng hội thoại; không đồng nhất với `CheckoutContext.id`.
9. Không mặc định lưu toàn bộ lịch sử hội thoại dài hạn khi chưa có mục đích, thời hạn lưu, quyền truy cập và chính sách bảo vệ dữ liệu.

## 4. Schema tối thiểu đề xuất

Các bảng dưới đây mô tả DTO/payload trao đổi, không phải yêu cầu tạo Prisma model mới.

### 4.1 Product và ProductVariant

| Field chuẩn | Kiểu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `product_code` | string | Có khi xác định sản phẩm | `Product.baseCode` | Mã gốc |
| `product_name` | string | Có trong kết quả | `Product.name` | Tên sản phẩm |
| `product_id` | integer/null | Không | `Product.id` | Backend cấp |
| `sku` | string/null | Có trước khi chốt biến thể | `ProductVariant.sku` | Mã biến thể |
| `variant_id` | integer/null | Không | `ProductVariant.id` | Backend cấp |
| `color` | string/null | Tùy sản phẩm | Qua `ProductVariant.colorId` và model màu | Tên màu đã resolve |
| `size_code` | string/null | Tùy sản phẩm | `ProductVariant.sizeCode` | Mã size chuẩn |
| `price` | integer/null | Khi báo giá | `ProductVariant.price` hoặc `Product.price` | VND; Backend xác nhận |
| `currency` | string | Có | DTO | Mặc định `VND` |
| `in_stock` | boolean/null | Không | Suy ra từ `Inventory` đã xác nhận | `null` nếu chưa rõ |
| `stock_quantity` | integer/null | Không | `Inventory.quantity`/`sourceQuantity` | Theo contract Backend |
| `stock_confirmed` | boolean | Có trong DTO | Suy ra từ trạng thái đồng bộ | Không nhất thiết là Prisma field |

Quy tắc:
- `Product.baseCode` và `ProductVariant.sku` có ý nghĩa khác nhau.
- Một Product có thể có nhiều Variant theo màu/size.
- Chỉ trả `in_stock: false` khi nguồn tồn kho đã xác nhận đủ căn cứ; nếu không, dùng `null`.

### 4.2 Size và Size Chart

| Field chuẩn | Kiểu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `size_code` | string/null | Khi chọn size | `ProductVariant.sizeCode`, `Size.code`, `SizeChartRow.sizeCode` | Mã size |
| `size_chart_id` | integer/null | Không | `Product.sizeChartId` hoặc `Category.sizeChartId` | ID bảng size |
| `size_chart_name` | string/null | Không | `SizeChart.name` | Tên chart |
| `size_chart_unit` | string/null | Không | `SizeChart.unit` | Ví dụ cm |
| `measurements` | object/null | Khi có dòng bảng size | `SizeChartRow.measurements` | Số đo theo size |
| `recommended_size` | string/null | Không | Kết quả AI | Không phải field gốc |
| `rule_applied` | string/null | Không | Kết quả AI | Quy tắc đã áp dụng |
| `customer_size_confirmed` | boolean/null | Không | Chưa có field tương ứng | Chỉ true sau xác nhận rõ |

### 4.3 Quote và Order

| Field chuẩn | Kiểu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `quote_id` | string | Sau khi tạo quote | `CheckoutQuote.id` | ID báo giá |
| `context_id` | string | Khi gắn checkout | `CheckoutQuote.contextId` | Theo kiểu ID API thực tế |
| `items` | array | Có | `itemsSnapshot`/`CheckoutContext.items` | Danh sách mặt hàng |
| `subtotal` | integer | Có | `CheckoutQuote.subtotal` | VND |
| `discount_amount` | integer | Có | `CheckoutQuote.discountAmount` | Mặc định 0 |
| `shipping_fee` | integer | Có | `CheckoutQuote.shippingFee` | VND |
| `total` | integer | Có | `CheckoutQuote.totalAmount` | Backend kiểm tra |
| `expires_at` | datetime/null | Không | `CheckoutQuote.expiresAt` | Thời hạn |
| `quote_status` | string | DTO/PoC | Chưa có trong `CheckoutQuote` | Cần Backend thống nhất |
| `order_id` | integer/string/null | Không | `Order.id` hoặc ID draft PoC | Phân biệt ID thật/mẫu |
| `order_status` | string/null | Không | `Order.status` | Theo enum/quy ước Backend |
| `order_items` | array | Khi có đơn | `OrderItem` | Snapshot dòng hàng |
| `customer_id` | integer/string/null | Không | `Order.userId`/`CheckoutContext.userId` | Xem quy tắc Guest bên dưới |

Mỗi item tối thiểu gồm `product_code`, `sku`, `product_name`, `color`, `size_code`, `quantity`, `unit_price`, `line_total`. `quantity` là số nguyên lớn hơn 0. Backend phải tính/kiểm tra lại tổng tiền và tồn kho. Khi giá/điều kiện thay đổi, cần báo giá lại và xin khách xác nhận lại trước khi tạo đơn.

### 4.4 Customer Profile và CRM Lite

| Field | Kiểu | Bắt buộc | Mapping hiện có | Trạng thái |
|---|---|---:|---|---|
| `customer_id` | `integer \| string \| null` | Không | `User.id` nếu đăng nhập | Guest dùng khóa CRM tạm |
| `customer_name` | string/null | Không | `User.fullName` | Có thể thiếu |
| `phone` | string/null | Không | `User.phone`/`MemberProfile.verifiedPhone` | Không tự tạo |
| `email` | string/null | Không | `User.email` | Có thể thiếu |
| `interests` | array | Không | Chưa có CRM field tương ứng | Đề xuất |
| `confirmed_preferences` | object/array | Không | Chưa có CRM field tương ứng | Đề xuất |
| `purchase_needs` | array | Không | Có thể tổng hợp từ tương tác/đơn | Đề xuất |
| `last_interaction_at` | datetime/null | Không | Chưa có CRM field tương ứng | Đề xuất |
| `conversation_id` | string | Có trong phiên AI | AI request contract | Đã có |
| `current_intent` | string/null | Không | NLU/response | Runtime |
| `conversation_summary` | string/null | Không | Chưa có CRM field tương ứng | Đề xuất |
| `conversation_history` | array | Không | Request `history` | Không mặc định lưu dài hạn |

**Quy tắc Customer ID:**
- Khách đã đăng nhập: dùng `User.id` do Backend cấp (số nguyên theo schema hiện tại).
- Khách vãng lai trong CRM Lite JSON Store: cho phép khóa chuỗi, ví dụ `guest_<conversation_id>`.
- Khóa `guest_<conversation_id>` chỉ là định danh Guest tạm theo phiên; không chứng minh cùng một người khi mở tab khác hoặc quay lại lần sau. Mỗi tab/luồng hội thoại có thể có `conversation_id` riêng.
- Nếu sản phẩm cần gom nhiều tab/lần truy cập vào cùng một hồ sơ Guest, Frontend/Backend phải cung cấp một anonymous visitor ID ổn định riêng và có quy tắc bảo vệ dữ liệu. Không tự suy ra hai phiên là cùng người chỉ vì cùng thiết bị.
- Vì vậy, kiểu tổng quát của `customer_id` trong DTO/JSON Store là `integer | string | null`; Prisma `User.id` vẫn giữ kiểu thực tế của Backend.

**Ví dụ CRM Lite:** lưu sở thích/nhu cầu có căn cứ và nguồn ghi nhận; chỉ đánh dấu `confirmed: true` khi khách đã xác nhận. Không đưa dữ liệu cá nhân thật vào fixture.

### 4.5 Conversation Context

| Field | Kiểu | Bắt buộc | Nguồn | Ghi chú |
|---|---|---:|---|---|
| `conversation_id` | string | Có | `OrchestrateRequest` | Một luồng hội thoại |
| `message` | string | Có | Request | Tin nhắn hiện tại |
| `history` | array | Không | Request | Theo giới hạn schema hiện tại |
| `current_intent` | string/null | Không | NLU/response | Ý định hiện tại |
| `context` | object | Không | Request/module | Dữ liệu bổ sung |
| `customer_id` | integer/string/null | Không | Backend/CRM Lite | User ID hoặc Guest key |

## 5. Mapping với Prisma Schema

| Nhóm | Model | Field quan trọng |
|---|---|---|
| Sản phẩm | `Product` | `id`, `name`, `baseCode`, `price`, `categoryId`, `sizeChartId` |
| Biến thể | `ProductVariant` | `id`, `productId`, `colorId`, `sizeCode`, `sku`, `price`, `isActive` |
| Tồn kho | `Inventory` | `variantId`, `quantity`, `sourceQuantity`, `lastConfirmedAt`, `syncStatus` |
| Danh mục size | `Size` | `code`, `name`, `skuSuffix`, `sortOrder`, `isActive` |
| Bảng size | `SizeChart` | `id`, `name`, `unit`, `version`, `isActive` |
| Dòng bảng size | `SizeChartRow` | `id`, `chartId`, `sizeCode`, `measurements` |
| Khách hàng | `User` | `id`, `email`, `fullName`, `phone`, `role`, `status` |
| Thành viên | `MemberProfile` | `id`, `verifiedPhone`, `sourceCustomerId`, `userId`, `totalSpent`, `points` |
| Wishlist | `WishlistItem` | `userId`, `productId`, `createdAt` |
| Checkout | `CheckoutContext` | `id`, `userId`, `source`, `items`, `expiresAt`, `version` |
| Báo giá | `CheckoutQuote` | `id`, `contextId`, `subtotal`, `discountAmount`, `shippingFee`, `totalAmount`, `promotionSnapshot`, `itemsSnapshot`, `expiresAt` |
| Đơn hàng | `Order` | `id`, `code`, `userId`, `status`, `subtotal`, `shippingFee`, `discountAmount`, `total`, `checkoutQuoteId` |
| Chi tiết đơn | `OrderItem` | `orderId`, `variantId`, `productName`, `sku`, `colorName`, `sizeCode`, `unitPrice`, `quantity`, `lineTotal`, `netAmount` |

### 5.1 Cần Backend xác nhận
1. `ProductVariant.colorId` liên kết model màu nào và API trả tên màu theo cấu trúc nào.
2. API tồn kho trả `quantity`, `sourceQuantity`, `syncStatus`, thời điểm xác nhận ra sao.
3. Kiểu ID thực tế của CheckoutContext/CheckoutQuote và API payload.
4. Nơi quản lý trạng thái quote vì `CheckoutQuote` chưa có `status`.
5. Quy tắc hết hạn quote và xác nhận lại khi tổng tiền thay đổi.
6. Giá trị hợp lệ của `Order.status`, `paymentStatus`, `deliveryStatus`.
7. Nơi lưu CRM Lite: model riêng, JSON field hay dịch vụ khác.
8. Chính sách lưu hội thoại, thời hạn lưu và quyền truy cập.
9. Có hay không anonymous visitor ID ổn định để liên kết Guest qua nhiều phiên.

## 6. Required / Optional và quy tắc null

| Field | Quy tắc |
|---|---|
| `product_code` | Bắt buộc khi thao tác sản phẩm cụ thể |
| `product_name` | Bắt buộc trong kết quả hiển thị |
| `sku` | Cần có trước khi chốt biến thể để báo giá/đặt hàng |
| `size_code` | Bắt buộc nếu sản phẩm cần chọn size |
| `color` | Cần chọn nếu có nhiều màu |
| `quantity` | Bắt buộc khi báo giá; integer > 0 |
| `price` | Không đoán; cần nguồn xác nhận |
| `in_stock` | `null` nếu chưa xác nhận |
| `size_chart_id` | `null` nếu chưa liên kết chart |
| `measurements` | Chỉ dùng khi có dòng bảng size hợp lệ |
| `customer_id` | Integer cho User; string cho Guest key; null nếu chưa có định danh |
| `phone`, `email` | Optional; không tự tạo |
| `interests` | Có thể rỗng; phải có căn cứ |
| `confirmed_preferences` | Chỉ lưu điều khách đã xác nhận |
| `conversation_id` | Bắt buộc cho phiên AI |
| `quote_status` | DTO/PoC; không xem là Prisma field |
| `order_id` | Null trước khi Backend tạo đơn |

## 7. Tương thích tên field giữa module hiện tại và schema chuẩn

Không đổi trực tiếp tên field trong contract đang được Task 8–11 sử dụng để tránh ảnh hưởng regression và UI mockup. Dùng adapter/DTO tại ranh giới tích hợp.

| Field trong module AI hiện tại | Field chuẩn CRM/Backend DTO | Quy tắc |
|---|---|---|
| `size` | `size_code` | Map `size` → `size_code` khi gửi sang DTO chuẩn; map ngược khi gọi module cũ |
| `chart_id` | `size_chart_id` | Map `chart_id` → `size_chart_id` tại adapter; giữ nguyên `chart_id` trong contract cũ |
| `code` | `product_code` | Adapter đổi tên; nguồn là `Product.baseCode` |
| `name` | `product_name` | Adapter đổi tên; nguồn là `Product.name` |
| `sku` | `sku` | Giữ nguyên; nguồn là `ProductVariant.sku` |
| `conversation_id` | `conversation_id` | Giữ nguyên, không đổi thành `session_id` |

**Nguyên tắc:** Không sửa `schemas.py`, `DraftOrder`, `consultant.py` hoặc UI chỉ để đổi tên field nếu chưa có thay đổi API contract được thống nhất. Mapping được thực hiện ở adapter/DTO để không phá vỡ regression Task 8–11.

## 8. Dữ liệu mẫu và kịch bản kiểm thử

Hai file bàn giao:
- `data/task13/customer_profile_samples.json`
- `data/task13/customer_conversation_samples.json`

Các kịch bản cần kiểm tra:
1. Khách đăng nhập có `customer_id` dạng integer.
2. Guest có `customer_id` dạng string tạm thời.
3. Một khách đăng nhập có nhiều `conversation_id` nhưng cùng `customer_id`.
4. Guest mở luồng/tab khác có Guest key theo phiên khác; không tự gộp hồ sơ.
5. Sở thích chưa xác nhận không được đánh dấu confirmed.
6. Thiếu số đo thì yêu cầu bổ sung, không đoán size.
7. Tồn kho chưa xác nhận trả `null`.
8. Báo giá cần đủ biến thể, số lượng và giá; Backend xác thực lại.
9. Quote hết hạn/giá thay đổi phải báo giá lại và yêu cầu xác nhận lại.
10. Chỉ tạo đơn sau khi khách xác nhận và Backend chấp nhận.

Tất cả bản ghi JSON là dữ liệu giả lập phục vụ kiểm thử, không phải khách hàng thật.

## 9. Kết luận

Schema tối thiểu dùng chung cần thống nhất các khái niệm `product_code`, `product_name`, `sku`, `size_code`, `size_chart_id`, `quote_id`, `items`, `total`, `customer_id` và `conversation_id`. Cần phân biệt dữ liệu Product, Variant, kết quả tư vấn, snapshot báo giá và hồ sơ CRM.

Ba điểm review đã được xử lý trong bản cập nhật:
1. `customer_id` hỗ trợ `integer | string | null`; Guest key `guest_<conversation_id>` được ghi rõ là tạm theo phiên, không phải định danh ổn định xuyên tab/phiên.
2. Bổ sung mapping tương thích `size` ↔ `size_code` và `chart_id` ↔ `size_chart_id` qua adapter, giữ nguyên contract Task 8–11.
3. Bổ sung hai file JSON mẫu Customer Profile và Customer Conversation.

Các API/field chưa có bằng chứng từ Backend tiếp tục được ghi là cần xác nhận, không xem như đã triển khai.

## 10. Tài liệu tham chiếu nội bộ

- `app/schemas.py`
- `app/pipeline.py`
- `app/nlu.py`
- `app/modules/sales_assistant/service.py`
- `app/modules/sales_assistant/catalog.py`
- `app/modules/size_consultant/consultant.py`
- `app/modules/size_consultant/sizing.py`
- `app/modules/quotation_order/service.py`
- Prisma Schema do Backend cung cấp

# Task 13 – Rà soát và chuẩn hóa dữ liệu dùng chung giữa các module AI

**Tài liệu:** `docs/task13/04_data_schema_mapping.md`  
**Dự án:** For Her Fashion AI  
**Phạm vi:** Product, Size Consultant, Quotation & Order Assistant, Customer Profile và CRM Lite  
**Vai trò:** AI Data  
**Trạng thái:** Đề xuất schema tối thiểu và mapping dựa trên source hiện có

---

## 1. Mục tiêu

Tài liệu này rà soát dữ liệu đang được sử dụng trong các module AI, đối chiếu với Prisma Schema do Backend cung cấp và đề xuất một cấu trúc dữ liệu tối thiểu để các module có thể trao đổi dữ liệu thống nhất.

Các mục tiêu chính:

1. Xác định những trường dữ liệu sản phẩm, biến thể, size, báo giá và đơn hàng đang được sử dụng.
2. Ánh xạ dữ liệu AI sang các model và field tương ứng trong Prisma Schema.
3. Phân biệt dữ liệu đã có, dữ liệu chỉ tồn tại trong PoC/in-memory và dữ liệu CRM cần đề xuất bổ sung.
4. Thống nhất tên field, kiểu dữ liệu, tính bắt buộc và quy tắc xử lý giá trị chưa xác nhận.
5. Làm cơ sở tạo dữ liệu mẫu để kiểm thử liên thông giữa các module.

### 1.1. Phạm vi nguồn rà soát

- AI Service: `app/schemas.py`, `app/pipeline.py`, `app/nlu.py`.
- Module bán hàng: `app/modules/sales_assistant/service.py`, `app/modules/sales_assistant/catalog.py`.
- Module tư vấn size: `app/modules/size_consultant/consultant.py`, `app/modules/size_consultant/sizing.py`.
- Module báo giá và đơn hàng: `app/modules/quotation_order/service.py`.
- Dữ liệu mẫu hiện có: `data/forher_dataset_v2.10.json`, `data/ForHer_AI_Quotation_Order_Assistant_v2.11.1.json`.
- Prisma Schema do Backend cung cấp.

**Lưu ý:** Prisma Schema là tài liệu thiết kế cấu trúc Backend được dùng làm căn cứ mapping. Việc một model/field có trong Prisma Schema không tự động chứng minh rằng migration đã chạy hoặc dữ liệu đã tồn tại trong môi trường đang triển khai. Cần Backend xác nhận trạng thái migration và API thực tế trước khi tích hợp production.

---

## 2. Hiện trạng dữ liệu theo module

### 2.1. Product / Sales Assistant

Module Sales Assistant đọc dữ liệu catalog mẫu và hỗ trợ tìm kiếm, lọc sản phẩm theo thông tin như mã sản phẩm, tên, màu sắc, size và ngân sách.

Các trường đầu ra đang được sử dụng gồm:

- `code`: mã sản phẩm.
- `name`: tên sản phẩm.
- `price`: giá.
- `currency`: đơn vị tiền tệ.
- `colors`: danh sách màu.
- `sizes`: danh sách size.
- `in_stock`: trạng thái tồn kho có thể xác nhận hoặc chưa xác định.
- `data_source`: nguồn dữ liệu.
- `stock_is_sample`: đánh dấu dữ liệu tồn kho mẫu.
- `material`: chất liệu nếu có.

Trong catalog, mã sản phẩm được lấy từ `Product.baseCode`; SKU biến thể được lấy từ `ProductVariant.sku`. Giá ưu tiên giá của biến thể nếu có, nếu không thì sử dụng giá sản phẩm. Tồn kho chỉ được xem là đã xác nhận khi trạng thái đồng bộ là `CONFIRMED` và có `sourceQuantity`.

**Quy tắc quan trọng:** Nếu tồn kho chưa được xác nhận hoặc không có số lượng nguồn, AI không được tự kết luận sản phẩm còn hàng hay hết hàng. Giá trị phù hợp là `null`/chưa xác định, không chuyển thành `false`.

### 2.2. Size Consultant

Module tư vấn size sử dụng:

- Mã sản phẩm.
- Size chart được liên kết với sản phẩm hoặc danh mục.
- Các dòng size trong bảng size.
- Số đo cơ thể được người dùng cung cấp.
- Các biến thể có size tương ứng.

Các trường kết quả tư vấn có thể gồm:

- `product_code`.
- `chart_id`, `chart_name`, `chart_source`.
- `measurements_used`.
- `recommended_size`.
- `rule_applied`.
- `required_fields`.
- `in_stock`.
- `show_size_chart`.
- `explanation`.
- `size_chart`.

Module hiện chỉ áp dụng quy tắc dựa trên số đo có trong bảng size. Chiều cao và cân nặng không được tự suy diễn thành size nếu không có quy tắc được xác nhận. Các dòng size ước lượng không được dùng làm căn cứ kết luận size phù hợp.

**Lưu ý về `confirmed`:** Trong các model `SizeChart` và `SizeChartRow` của Prisma Schema không có field `confirmed`. Không nên tự thêm field này vào mapping hiện tại nếu chưa thống nhất rõ nó biểu thị điều gì. Cần phân biệt:
- Bảng size đã được xác minh bởi nguồn dữ liệu.
- Khách hàng đã xác nhận lựa chọn size.
Hai ý nghĩa này khác nhau và không nên dùng chung một field `confirmed`.

### 2.3. Quotation & Order Assistant

Module báo giá hiện tại là PoC sử dụng dữ liệu mẫu và trạng thái phiên làm việc trong bộ nhớ.

Luồng xử lý hiện có:
1. Thu thập mã sản phẩm, màu, size và số lượng.
2. Kiểm tra biến thể và giá.
3. Tạo báo giá mẫu.
4. Chờ khách hàng xác nhận.
5. Sau khi xác nhận, tạo đối tượng đơn hàng nháp cục bộ.

Báo giá PoC hiện có các thông tin như `quote_id`, `quote_status`, `product_code`, `sku`, `color`, `size`, `quantity`, `unit_price`, `total_price`, `currency`, `requires_confirmation` và `data_source`.

Đơn hàng nháp PoC có các thông tin như `order_id`, `status`, `quote_id`, sản phẩm/biến thể, số lượng, đơn giá và tổng tiền.

Trạng thái phiên của module được giữ trong `Conversation`/`OrderedDict`, khóa theo `conversation_id`. Đây là dữ liệu trong bộ nhớ của tiến trình AI Service, không phải bằng chứng cho thấy báo giá hoặc đơn hàng đã được lưu bền vững vào MySQL.

**Đối chiếu Backend:** Prisma có `CheckoutContext`, `CheckoutQuote`, `Order` và `OrderItem`. Tuy nhiên, `CheckoutQuote` không có field `status`. Các trạng thái như `PENDING_CONFIRMATION` đang xuất hiện trong PoC không được coi là field Prisma đã tồn tại.

### 2.4. Customer Profile và CRM Lite

Trong các file AI Service đã rà soát và Prisma Schema được cung cấp, chưa thấy cấu trúc lưu trữ đầy đủ cho:

- Sở thích mua sắm của khách hàng.
- Nhu cầu mua sắm đã được khách hàng xác nhận.
- Lịch sử hội thoại AI được lưu bền vững.
- Tóm tắt tương tác hoặc ghi chú CRM.

Prisma hiện có `User`, `MemberProfile` và `WishlistItem`, có thể cung cấp một phần dữ liệu nhận diện khách hàng và hành vi quan tâm sản phẩm. Tuy nhiên, các model này chưa thay thế đầy đủ cho CRM Lite.

Vì vậy, các trường CRM trong tài liệu này được đánh dấu là **đề xuất**, không phải field đã xác nhận có sẵn trong Prisma.

---

## 3. Nguyên tắc chuẩn hóa schema dùng chung

1. **Dùng một tên field thống nhất:** Ưu tiên `product_code`, `product_name`, `sku`, `size_code`, `customer_id`, `conversation_id`.
2. **Phân biệt sản phẩm và biến thể:** `product_code` định danh sản phẩm; `sku` định danh biến thể cụ thể.
3. **Không nhầm dữ liệu AI với dữ liệu Backend:** Payload AI là cấu trúc trao đổi; Prisma model là cấu trúc lưu trữ.
4. **Không tự xác nhận dữ liệu chưa rõ nguồn:** Giá/tồn kho phải có nguồn và trạng thái xác nhận phù hợp.
5. **Giá tiền dùng số nguyên VND trong payload AI:** Tránh truyền giá tiền dưới dạng chuỗi có dấu phân cách. Khi lưu Prisma, Backend sử dụng kiểu `Decimal`.
6. **Field không bắt buộc phải cho phép `null` hoặc vắng mặt:** Không điền giá trị giả để làm dữ liệu có vẻ đầy đủ.
7. **Backend là nguồn quyết định cuối cùng:** Backend phải kiểm tra lại giá, tồn kho, quyền sở hữu, khuyến mãi và tổng tiền trước khi tạo đơn.
8. **Lịch sử hội thoại không đồng nhất với CheckoutContext:** `CheckoutContext` lưu ngữ cảnh checkout và snapshot items, không mặc định là kho lưu toàn bộ hội thoại AI.
9. **Không tạo field trùng:** Dùng `conversation_id` thống nhất thay vì tạo thêm `session_id` nếu không có yêu cầu tương thích cụ thể.

---

## 4. Schema tối thiểu đề xuất cho dữ liệu trao đổi giữa module

Các cấu trúc dưới đây là DTO/payload đề xuất cho AI Service. Đây không phải khai báo Prisma mới.

### 4.1. Product và Product Variant

| Field chuẩn | Kiểu dữ liệu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `product_code` | string | Có | `Product.baseCode` | Mã gốc của sản phẩm |
| `product_name` | string | Có | `Product.name` | Tên sản phẩm |
| `product_id` | integer/null | Không | `Product.id` | Dùng khi Backend cung cấp ID |
| `sku` | string/null | Không | `ProductVariant.sku` | Mã của biến thể cụ thể |
| `variant_id` | integer/null | Không | `ProductVariant.id` | ID biến thể do Backend cấp |
| `color` | string/null | Không | Qua `ProductVariant.colorId` và model màu tương ứng | AI có thể nhận tên màu đã được Backend resolve |
| `size_code` | string/null | Không | `ProductVariant.sizeCode` | Mã size của biến thể |
| `price` | integer/null | Không | `ProductVariant.price` hoặc `Product.price` | Payload AI dùng VND; chỉ dùng khi có nguồn giá |
| `currency` | string | Có | Không nhất thiết là field riêng trong Product | Mặc định `VND` trong payload |
| `in_stock` | boolean/null | Không | Suy ra từ `Inventory` đã xác nhận | `null` nếu chưa đủ căn cứ |
| `stock_quantity` | integer/null | Không | `Inventory.quantity`/`sourceQuantity` theo quy tắc Backend | Không tự suy ra số lượng thực tế |
| `stock_confirmed` | boolean | Có | Suy ra từ `Inventory.syncStatus` và dữ liệu nguồn | Cờ trong DTO, không phải field Prisma đã xác nhận |

**Quy tắc mapping:**
- `Product.baseCode` không thay thế cho `ProductVariant.sku`.
- Một sản phẩm có thể có nhiều biến thể theo màu và size.
- Giá của biến thể (`ProductVariant.price`) có thể không có; khi đó cần quy tắc fallback sang `Product.price` như catalog hiện tại.
- `in_stock = false` chỉ được trả về khi có dữ liệu tồn kho xác nhận đủ căn cứ. Nếu chưa xác nhận, dùng `null`.

### 4.2. Size và Size Chart

| Field chuẩn | Kiểu dữ liệu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `size_code` | string | Có khi chọn size | `ProductVariant.sizeCode`, `Size.code`, `SizeChartRow.sizeCode` | Mã size |
| `size_chart_id` | integer/null | Không | `Product.sizeChartId` hoặc `Category.sizeChartId` | Chart áp dụng |
| `size_chart_name` | string/null | Không | `SizeChart.name` | Tên bảng size |
| `size_chart_unit` | string/null | Không | `SizeChart.unit` | Ví dụ cm |
| `measurements` | object | Có khi trả dòng bảng size | `SizeChartRow.measurements` | Các số đo của size |
| `recommended_size` | string/null | Không | Không có field tương ứng trực tiếp | Kết quả tính toán của AI |
| `rule_applied` | string/null | Không | Không có field tương ứng trực tiếp | Mô tả quy tắc AI đã áp dụng |
| `customer_size_confirmed` | boolean/null | Không | Chưa có field tương ứng | Chỉ dùng nếu có bước khách hàng xác nhận rõ ràng |

**Quy tắc:**
- `Product.sizeChartId` được ưu tiên khi xác định chart của sản phẩm; có thể xét `Category.sizeChartId` theo logic hiện tại khi sản phẩm chưa gắn chart.
- `recommended_size` là kết quả tư vấn, không phải dữ liệu gốc trong Prisma.
- Không dùng chiều cao/cân nặng để suy ra size nếu không có quy tắc đã được xác nhận.
- Không coi size được AI đề xuất là size khách hàng đã xác nhận.

### 4.3. Quote và Order

| Field chuẩn | Kiểu dữ liệu | Bắt buộc | Mapping Prisma | Ghi chú |
|---|---|---:|---|---|
| `quote_id` | string | Có sau khi tạo quote | `CheckoutQuote.id` | ID báo giá |
| `context_id` | string | Có khi gắn quote | `CheckoutQuote.contextId` | Liên kết CheckoutContext |
| `items` | array | Có | `CheckoutQuote.itemsSnapshot` / `CheckoutContext.items` | Danh sách mặt hàng |
| `subtotal` | integer | Có | `CheckoutQuote.subtotal` | Tạm tính |
| `discount_amount` | integer | Có | `CheckoutQuote.discountAmount` | Mặc định 0 nếu không giảm giá |
| `shipping_fee` | integer | Có | `CheckoutQuote.shippingFee` | Phí vận chuyển |
| `total` | integer | Có | `CheckoutQuote.totalAmount` | Tổng báo giá |
| `expires_at` | string datetime/null | Không | `CheckoutQuote.expiresAt` | Thời hạn báo giá |
| `quote_status` | string | Không | Chưa có field trong `CheckoutQuote` | Trạng thái PoC/DTO, cần Backend thống nhất |
| `order_id` | integer/string/null | Không | `Order.id` hoặc ID đơn nháp PoC | Phân biệt ID Backend và ID mẫu |
| `order_status` | string/null | Không | `Order.status` | Prisma khai báo String |
| `order_items` | array | Có khi có đơn hàng | `OrderItem` | Chi tiết mặt hàng của đơn |
| `customer_id` | integer/null | Không | `Order.userId` / `CheckoutContext.userId` | ID User của Backend |

Mỗi phần tử trong `items` nên thống nhất các trường:

| Field | Kiểu dữ liệu | Bắt buộc | Ý nghĩa |
|---|---|---:|---|
| `product_code` | string | Có | Mã sản phẩm |
| `sku` | string | Có khi đã xác định biến thể | SKU biến thể |
| `product_name` | string | Có | Tên sản phẩm tại thời điểm báo giá |
| `color` | string/null | Không | Màu đã chọn |
| `size_code` | string/null | Không | Size đã chọn |
| `quantity` | integer | Có | Số lượng, phải lớn hơn 0 |
| `unit_price` | integer | Có | Đơn giá tại thời điểm báo giá |
| `line_total` | integer | Có | Thành tiền dòng hàng |

**Quy tắc quan trọng:**
- Tổng tiền cần được Backend tính/kiểm tra lại, không tin tuyệt đối vào giá trị do AI gửi.
- Khi giá hoặc điều kiện báo giá thay đổi, cần tạo/cập nhật quote theo quy trình Backend và yêu cầu khách hàng xác nhận lại trước khi tạo đơn.
- `CheckoutQuote` trong Prisma không có field `status`. `quote_status` chỉ là field DTO/PoC nếu Backend chưa bổ sung nơi lưu trạng thái.
- `Order.status` là kiểu `String` trong schema được cung cấp; giá trị hợp lệ phải theo quy ước Backend.
- `OrderItem` lưu snapshot tên sản phẩm, SKU, màu, size, đơn giá và số lượng tại thời điểm đặt hàng.

### 4.4. Customer Profile và CRM Lite

| Field đề xuất | Kiểu dữ liệu | Bắt buộc | Mapping hiện có | Trạng thái |
|---|---|---:|---|---|
| `customer_id` | integer/null | Không trong hội thoại khách vãng lai | `User.id` | Đã có trong Prisma |
| `customer_name` | string/null | Không | `User.fullName` | Đã có trong Prisma |
| `phone` | string/null | Không | `User.phone` / `MemberProfile.verifiedPhone` | Đã có; cần thống nhất số đã xác minh |
| `email` | string/null | Không | `User.email` | Đã có trong Prisma |
| `interests` | array of string/object | Không | Chưa có field CRM tương ứng | Đề xuất |
| `confirmed_preferences` | array/object | Không | Chưa có field CRM tương ứng | Đề xuất |
| `purchase_needs` | array/object | Không | Có thể tổng hợp từ tương tác/đơn hàng | Đề xuất |
| `last_interaction_at` | datetime/null | Không | Chưa có field CRM tương ứng | Đề xuất |
| `conversation_id` | string | Có trong phiên AI | Request AI `conversation_id` | Đã có ở contract AI |
| `current_intent` | string/null | Không | Response AI `intent` | Dữ liệu runtime; chưa có field Prisma tương ứng |
| `conversation_summary` | string/null | Không | Chưa có field CRM tương ứng | Đề xuất |
| `conversation_history` | array | Không | `OrchestrateRequest.history` là dữ liệu request, không phải lưu trữ bền vững | Chưa có nơi lưu CRM xác nhận |

**Đề xuất tối thiểu:** Trong giai đoạn CRM Lite, ưu tiên lưu hồ sơ khách hàng và các sở thích/nhu cầu đã được xác nhận. Không nên mặc định lưu toàn bộ nội dung hội thoại dài hạn nếu chưa có yêu cầu về mục đích sử dụng, thời hạn lưu, quyền truy cập và chính sách bảo vệ dữ liệu cá nhân.

Có thể bắt đầu với cấu trúc logic sau (cần Backend thống nhất nơi lưu và cách triển khai):

```json
{
  "customer_id": 101,
  "customer_name": "Nguyen Van A",
  "phone": null,
  "interests": [
    {
      "value": "dam cong so",
      "source": "customer_confirmed",
      "confirmed": true
    }
  ],
  "confirmed_preferences": {
    "preferred_colors": ["den"],
    "preferred_sizes": ["M"]
  },
  "purchase_needs": [
    {
      "category": "dam",
      "occasion": "cong so",
      "status": "active"
    }
  ],
  "last_interaction_at": null
}
```

Đây là ví dụ minh họa schema đề xuất, không phải bản ghi khách hàng thật và không phải model Prisma hiện có.

### 4.5. Conversation Context

| Field chuẩn | Kiểu dữ liệu | Bắt buộc | Nguồn hiện tại | Ghi chú |
|---|---|---:|---|---|
| `conversation_id` | string | Có | `OrchestrateRequest.conversation_id` | Khóa phiên hội thoại AI |
| `message` | string | Có | `OrchestrateRequest.message` | Tin nhắn hiện tại |
| `history` | array of Turn | Không | `OrchestrateRequest.history` | Tối đa 6 lượt theo schema hiện tại |
| `current_intent` | string/null | Không | Kết quả NLU/response `intent` | Ý định hiện tại |
| `context` | object | Không | `OrchestrateRequest.context` | Dữ liệu Backend hoặc module cung cấp |
| `customer_id` | integer/null | Không | Có thể được Backend cung cấp | Liên kết khách hàng nếu đã đăng nhập |

Không tạo `session_id` song song với `conversation_id` nếu không có yêu cầu từ Backend hoặc Frontend. `CheckoutContext.id` là ID của ngữ cảnh checkout trong Prisma, không đồng nghĩa với `conversation_id` của AI.

---

## 5. Mapping với Prisma Schema

| Nhóm nghiệp vụ | Model Prisma | Field quan trọng | Vai trò |
|---|---|---|---|
| Sản phẩm | `Product` | `id`, `name`, `baseCode`, `price`, `categoryId`, `sizeChartId` | Thông tin sản phẩm gốc |
| Biến thể | `ProductVariant` | `id`, `productId`, `colorId`, `sizeCode`, `sku`, `price`, `isActive` | Màu/size/SKU cụ thể |
| Tồn kho | `Inventory` | `variantId`, `quantity`, `sourceQuantity`, `lastConfirmedAt`, `syncStatus` | Tồn kho theo biến thể |
| Size | `Size` | `code`, `name`, `skuSuffix`, `sortOrder`, `isActive` | Danh mục size |
| Bảng size | `SizeChart` | `id`, `name`, `unit`, `version`, `isActive` | Thông tin bảng size |
| Dòng bảng size | `SizeChartRow` | `id`, `chartId`, `sizeCode`, `measurements` | Số đo theo size |
| Khách hàng | `User` | `id`, `email`, `fullName`, `phone`, `role`, `status` | Tài khoản khách hàng |
| Hồ sơ thành viên | `MemberProfile` | `id`, `verifiedPhone`, `sourceCustomerId`, `userId`, `totalSpent`, `points` | Thông tin thành viên |
| Sản phẩm quan tâm | `WishlistItem` | `userId`, `productId`, `createdAt` | Dữ liệu wishlist |
| Ngữ cảnh checkout | `CheckoutContext` | `id`, `userId`, `source`, `items`, `expiresAt`, `version` | Ngữ cảnh checkout |
| Báo giá | `CheckoutQuote` | `id`, `contextId`, `subtotal`, `discountAmount`, `shippingFee`, `totalAmount`, `promotionSnapshot`, `itemsSnapshot`, `expiresAt` | Snapshot báo giá |
| Đơn hàng | `Order` | `id`, `code`, `userId`, `status`, `subtotal`, `shippingFee`, `discountAmount`, `total`, `checkoutQuoteId` | Đơn hàng |
| Chi tiết đơn | `OrderItem` | `orderId`, `variantId`, `productName`, `sku`, `colorName`, `sizeCode`, `unitPrice`, `quantity`, `lineTotal`, `netAmount` | Snapshot dòng hàng |

### 5.1. Những điểm cần Backend xác nhận

1. `ProductVariant.colorId` liên kết với model màu nào và API trả về tên màu theo cấu trúc nào.
2. API cung cấp tồn kho trả về `quantity`, `sourceQuantity`, `syncStatus` và thời điểm xác nhận ra sao.
3. ID `CheckoutContext` và `CheckoutQuote` là kiểu ID nào trong API/payload thực tế; AI cần dùng đúng kiểu, không tự giả định.
4. Backend quản lý trạng thái quote ở đâu vì `CheckoutQuote` hiện không có field `status`.
5. Quy tắc hết hạn quote và cách yêu cầu khách hàng xác nhận lại khi tổng tiền thay đổi.
6. Giá trị hợp lệ của `Order.status`, `paymentStatus` và `deliveryStatus`.
7. Cơ chế lưu CRM Lite: bổ sung model riêng, JSON field ở model phù hợp hay một dịch vụ lưu trữ khác.
8. Chính sách lưu lịch sử hội thoại, thời hạn lưu và quyền truy cập.

---

## 6. Quy tắc dữ liệu bắt buộc và không bắt buộc

| Dữ liệu | Quy tắc |
|---|---|
| `product_code` | Bắt buộc khi truy vấn hoặc thao tác với một sản phẩm cụ thể |
| `product_name` | Bắt buộc trong dữ liệu sản phẩm trả về cho giao diện; có thể thiếu ở đầu vào nếu đã có `product_code` |
| `sku` | Bắt buộc trước khi xác định chính xác biến thể để báo giá/đặt hàng |
| `size_code` | Bắt buộc nếu sản phẩm có phân loại size và luồng cần chọn size |
| `color` | Bắt buộc nếu sản phẩm có nhiều màu và khách chưa chọn |
| `quantity` | Bắt buộc khi tạo báo giá; số nguyên lớn hơn 0 |
| `price` | Không được tự đoán; cần dữ liệu giá từ nguồn được Backend xác nhận |
| `in_stock` | Có thể `null` nếu tồn kho chưa được xác nhận |
| `size_chart_id` | Có thể `null` nếu chưa có bảng size được liên kết |
| `measurements` | Chỉ dùng khi có dữ liệu bảng size hợp lệ |
| `customer_id` | Có thể `null` với khách vãng lai; cần ID Backend khi gắn dữ liệu vào tài khoản |
| `phone` | Có thể `null`; không tự tạo số điện thoại |
| `interests` | Có thể rỗng; chỉ ghi nhận sở thích có căn cứ |
| `confirmed_preferences` | Chỉ lưu khi khách đã xác nhận |
| `conversation_id` | Bắt buộc để liên kết các lượt trong một phiên AI |
| `current_intent` | Có thể `null` nếu NLU chưa xác định được |
| `quote_status` | Chưa phải field Prisma; chỉ dùng theo quy ước DTO/PoC đã được thống nhất |
| `order_id` | Có thể `null` trước khi Backend tạo đơn |

---

## 7. Những khác biệt cần tránh khi tích hợp

| Nội dung | Hiện trạng | Cách chuẩn hóa |
|---|---|---|
| Mã sản phẩm và SKU | Catalog có `code` và `sku` | Dùng `product_code` cho `Product.baseCode`; dùng `sku` cho `ProductVariant.sku` |
| Tên sản phẩm | AI dùng `name` | DTO dùng `product_name`; mapping tới `Product.name` |
| Size | Một số nơi dùng `size` | Dùng `size_code` trong payload liên module; mapping tới `ProductVariant.sizeCode` |
| Giá | AI dùng số nguyên; Prisma dùng Decimal | Payload AI dùng số nguyên VND; Backend chuyển đổi/kiểm tra khi lưu |
| Tồn kho | Có thể chưa xác nhận | Dùng `in_stock: null` khi không đủ dữ liệu; không biến `null` thành `false` |
| Size được tư vấn | Có `recommended_size` | Không xem là size khách đã xác nhận |
| Quote status | PoC có `quote_status` | Không map thành Prisma field `CheckoutQuote.status` vì schema không có field này |
| Order draft ID | PoC có thể dùng chuỗi `DRAFT-...` | Phân biệt ID mẫu với `Order.id` thật của Backend |
| Session | AI dùng `conversation_id` | Thống nhất `conversation_id`; không tạo `session_id` trùng nghĩa |
| Conversation history | AI nhận `history` trong request | Không coi request history là dữ liệu đã lưu bền vững |
| CRM preferences | Chưa có model/field đầy đủ | Đánh dấu đề xuất, chờ Backend thống nhất cách lưu |

---

## 8. Đề xuất dữ liệu mẫu kiểm thử

Dữ liệu mẫu cần phục vụ các tình huống sau:

1. Khách hàng mới chưa có hồ sơ CRM.
2. Khách hàng đã có `customer_id`, tên và số điện thoại.
3. Khách hàng quan tâm một danh mục nhưng chưa xác nhận màu/size.
4. Khách hàng đã xác nhận màu hoặc size yêu thích.
5. Khách hỏi sản phẩm nhưng tồn kho chưa được xác nhận.
6. Khách cần tư vấn size nhưng thiếu số đo cần thiết.
7. Khách chọn sản phẩm/biến thể và yêu cầu báo giá.
8. Quote hết hạn hoặc giá thay đổi, cần báo giá lại và xác nhận lại.
9. Khách xác nhận báo giá và yêu cầu tạo đơn nháp.
10. Khách tiếp tục hội thoại bằng `conversation_id` cũ để kiểm tra việc giữ ngữ cảnh.

Các file dữ liệu mẫu bàn giao:
- `data/task13/customer_profile_samples.json`
- `data/task13/customer_conversation_samples.json`

Dữ liệu trong hai file này phải được đánh dấu là dữ liệu kiểm thử, không phải hồ sơ khách hàng thật. Không đưa thông tin cá nhân thật vào dữ liệu mẫu.

---

## 9. Kết luận và hướng triển khai

### 9.1. Có thể tái sử dụng ngay

- Product: `Product.baseCode`, `Product.name`, `Product.price`.
- Variant: `ProductVariant.sku`, `ProductVariant.sizeCode`, `ProductVariant.price`.
- Size chart: `Product.sizeChartId`, `Category.sizeChartId`, `SizeChart`, `SizeChartRow`.
- Inventory: `Inventory` với điều kiện kiểm tra trạng thái đồng bộ và dữ liệu nguồn.
- Customer identity: `User.id`, `User.fullName`, `User.phone`, `User.email`.
- Checkout/Order: `CheckoutContext`, `CheckoutQuote`, `Order`, `OrderItem`.
- Conversation request: `conversation_id`, `message`, `history`, `context` trong AI Service contract.

### 9.2. Cần đề xuất hoặc Backend xác nhận

- Nơi lưu `interests`, `confirmed_preferences` và `purchase_needs`.
- Nơi lưu `conversation_summary` hoặc lịch sử hội thoại dài hạn.
- Quy ước trạng thái quote do Prisma `CheckoutQuote` chưa có field `status`.
- Kiểu ID và payload API thực tế cho CheckoutContext/CheckoutQuote/Order.
- Quy tắc xác nhận giá, tồn kho và thời hạn báo giá.

### 9.3. Kết luận

Schema tối thiểu nên dùng chung các khái niệm `product_code`, `product_name`, `sku`, `size_code`, `size_chart_id`, `quote_id`, `items`, `total`, `customer_id` và `conversation_id`. Các module cần phân biệt rõ dữ liệu sản phẩm gốc, biến thể, kết quả tư vấn, snapshot báo giá và dữ liệu CRM.

Không nên xem các field PoC hoặc field đề xuất CRM là field Prisma đã tồn tại. Trước khi tích hợp thật, AI Data và Backend cần thống nhất DTO/API, trạng thái dữ liệu, quy tắc nullability và nơi lưu CRM Lite.

---

## 10. Tài liệu tham chiếu nội bộ

- `app/schemas.py` – Request/response contract của AI Service.
- `app/pipeline.py` – Luồng điều phối request, NLU, context và quotation service.
- `app/nlu.py` – Phân loại intent và trích xuất entities.
- `app/modules/sales_assistant/service.py` – Xử lý tư vấn/tìm kiếm sản phẩm.
- `app/modules/sales_assistant/catalog.py` – Đọc catalog và ánh xạ Product/Variant/Inventory/Size Chart.
- `app/modules/size_consultant/consultant.py` – Logic tư vấn size.
- `app/modules/size_consultant/sizing.py` – Quy tắc đối chiếu số đo.
- `app/modules/quotation_order/service.py` – Logic báo giá và đơn hàng nháp PoC.
- Prisma Schema do Backend cung cấp – Căn cứ đối chiếu model và field lưu trữ.

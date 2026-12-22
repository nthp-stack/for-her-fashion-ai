# TASK 12 – Rà soát và ánh xạ dữ liệu AI Service với Backend

**Phụ trách triển khai:** Ngô Hoàng Thức
**Hỗ trợ:** Dương Minh Tài
**Nguồn rà soát:** `ForHer_AI_Quotation_Order_Assistant_v2.11.1.json`  
**Phạm vi:** Đối chiếu cấu trúc dữ liệu mẫu đang dùng trong AI Service với nhóm dữ liệu dự kiến nhận từ Backend. Đây là tài liệu mapping phục vụ trao đổi và tích hợp.

---

## 1. Kết quả rà soát dữ liệu mẫu hiện tại

JSON hiện có các nhóm dữ liệu sau:

| Nhóm trong JSON | Số bản ghi | Mục đích / nhận xét |
|---|---:|---|
| `categories` | 11 | Danh mục và quan hệ danh mục cha/con. |
| `colorGroups` | 1 | Nhóm màu sắc. |
| `colors` | 61 | Danh mục màu; có `id`, `groupId`, `name`, `hex`, `skuSuffix`. |
| `sizes` | 5 | Danh mục size: FREESIZE, S, M, L, XL. |
| `products` | 15 | Thông tin sản phẩm, giá, mã gốc, mô tả, danh mục, bảng size. |
| `productVariants` | 169 | Tổ hợp sản phẩm – màu – size, SKU và giá ghi đè. |
| `inventories` | 169 | Tồn kho mẫu liên kết theo `variantId`. |
| `files` / `productImages` | 110 / 110 | File và liên kết ảnh sản phẩm. |
| `aiCatalog` | 169 | View dữ liệu phẳng cho AI, không phải model Prisma độc lập theo ghi chú trong JSON. |
| `sizeCharts` / `sizeChartRows` | 14 / 37 | Bảng size và các dòng số đo. |
| `checkoutContexts` | 1 | Ngữ cảnh giỏ hàng mẫu. |
| `checkoutQuotes` | 1 | Báo giá mẫu và snapshot mặt hàng. |
| `orders` / `orderItems` | 1 / 1 | Một đơn nháp và một dòng sản phẩm mẫu. |
| `testScenarios` | 25 | Kịch bản kiểm thử, không phải dữ liệu nghiệp vụ Backend. |

### 1.1. Các điểm quan trọng trong dữ liệu hiện tại

- Có 15 sản phẩm và 169 biến thể trong fixture. JSON ghi nhận 211 biến thể nguồn, còn 169 sau xử lý ràng buộc unique.
- `ProductVariant.price` đang `null` ở cả 169 biến thể; ghi chú trong JSON quy định dùng `Product.price` khi giá biến thể không có.
- Tồn kho có 169 bản ghi: 160 `CONFIRMED`, 9 `PENDING`; 9 bản ghi `PENDING` có `sourceQuantity = null`. Toàn bộ inventory hiện là dữ liệu giả lập, không phải tồn kho live từ Backend.
- `colors.hex` hiện null ở 61/61 màu.
- `aiCatalog` là dữ liệu phẳng được tổng hợp từ sản phẩm, biến thể và tồn kho để AI tra cứu; không nên xem đây là nguồn dữ liệu gốc thay thế các bảng quan hệ.
- Các nhóm `checkoutContexts`, `checkoutQuotes`, `orders`, `orderItems` chỉ có dữ liệu giả lập để thử luồng Task 11. `userId = 1` là tham chiếu mẫu, cần ánh xạ sang User hợp lệ nếu tích hợp/seed.
- JSON không có danh sách/master data `users` hoặc `customers`. Thông tin người nhận hàng hiện chỉ xuất hiện dưới dạng snapshot `shipName`, `shipPhone`, `shipEmail`, địa chỉ giao hàng trong `orders`.
- Không dùng `testScenarios` làm dữ liệu sản phẩm/khách hàng/đơn hàng thật.

## 2. Bảng ánh xạ dữ liệu mẫu và Backend dự kiến

> Cột “Backend dự kiến” mô tả dữ liệu cần Backend cung cấp về mặt nghiệp vụ. Tên model/tên trường bên dưới chỉ được xem là tên đã xác nhận khi trùng với Prisma schema hoặc API thực tế. Các trường chưa có schema/API để đối chiếu được đánh dấu **Cần xác nhận**.

| Nhóm nghiệp vụ | JSON AI Service hiện tại | Backend dự kiến cần cung cấp | Quan hệ / cách ánh xạ | Tình trạng |
|---|---|---|---|---|
| Sản phẩm | `products.id` | ID sản phẩm ổn định từ Backend | Dùng làm khóa liên kết tới biến thể và danh mục | Đã có trong fixture; cần đối chiếu ID khi đồng bộ |
| Sản phẩm | `name`, `slug`, `baseCode`, `description`, `status` | Tên, slug, mã sản phẩm, mô tả, trạng thái | `baseCode` dùng nhận diện mã gốc; không thay cho SKU biến thể | Đã có; cần xác nhận tên trường API |
| Danh mục | `categoryId`; bảng `categories` có `id`, `parentId`, `name`, `slug`, `isActive` | Danh mục và quan hệ cha/con | `products.categoryId` → `categories.id` | Đã có trong fixture |
| Giá sản phẩm | `products.price` | Giá bán hiện hành của sản phẩm | Dùng làm giá cơ sở khi biến thể không có giá riêng, theo quy tắc fixture | Đã có trong fixture; cần xác nhận quy tắc giá chính thức |
| Biến thể | `productVariants.id`, `productId`, `colorId`, `sizeCode`, `sku`, `price`, `isActive` | ID biến thể, ID sản phẩm, màu, size, SKU, giá riêng, trạng thái | `productVariants.productId` → `products.id`; `colorId` → `colors.id`; `sizeCode` → `sizes.code` | Đã có trong fixture |
| Màu sắc | `colors.id`, `groupId`, `name`, `hex`, `skuSuffix` | ID màu, tên màu, mã màu/giá trị màu nếu Backend quản lý | `productVariants.colorId` → `colors.id` | Tên màu có; `hex` chưa có dữ liệu |
| Kích cỡ | `sizes.code`, `name`, `skuSuffix`, `sortOrder`, `isActive` | Danh mục size và mã size chuẩn | `productVariants.sizeCode` → `sizes.code` | Đã có trong fixture; cần xác nhận quy ước size thực tế |
| SKU | `productVariants.sku`; đồng thời được snapshot trong `checkoutContexts.items`, `checkoutQuotes.itemsSnapshot`, `orderItems` | SKU duy nhất của từng biến thể | Dùng SKU để đối chiếu/tra cứu biến thể; không tự ghép SKU nếu Backend đã cấp SKU chính thức | Đã có trong fixture; cần kiểm tra tính duy nhất và quy tắc SKU với Backend |
| Tồn kho | `inventories.variantId`, `quantity`, `sourceQuantity`, `lastConfirmedAt`, `sourceVersion`, `syncStatus` | Số lượng tồn theo từng biến thể, thời điểm và trạng thái đồng bộ/xác nhận nếu có | `inventories.variantId` → `productVariants.id` | Fixture đang giả lập; cấu trúc nguồn Backend và API tồn kho cần xác nhận |
| Ảnh sản phẩm | `productImages.productId`, `colorId`, `fileId`, `sortOrder`; bảng `files` | URL/ID ảnh và quan hệ ảnh với sản phẩm/màu | Ảnh gắn với sản phẩm; `colorId` có thể null | Có liên kết file trong fixture; nguồn URL được ghi riêng ở `dataQuality.sourceImageReferences` |
| Bảng size | `products.sizeChartId`; `sizeCharts`; `sizeChartRows.chartId`, `sizeCode`, `measurements` | Bảng size và số đo được duyệt theo sản phẩm/danh mục | Ưu tiên bảng size gắn trực tiếp sản phẩm; không tự kế thừa chart nếu chưa xác nhận | Có trong fixture; một số số đo/size được đánh dấu ước tính hoặc chưa xác minh |
| Khách hàng | Chưa có bảng `users`/`customers`; chỉ có `userId` trong checkout/order và snapshot người nhận trong Order | ID khách hàng; thông tin định danh/liên hệ và hồ sơ cần thiết cho luồng đặt hàng | `userId` cần tham chiếu tới User hợp lệ; không dùng `userId = 1` mẫu như ID khách thật | Thiếu dữ liệu master; tên model/trường và API cần xác nhận |
| Địa chỉ nhận hàng | `orders.shipName`, `shipPhone`, `shipEmail`, `shipAddress`, `shipWard`, `shipDistrict`, `shipProvince`, `shipPostalCode` | Địa chỉ giao hàng khách chọn tại thời điểm checkout | Lưu snapshot vào đơn để giữ đúng thông tin tại thời điểm đặt hàng | Có snapshot giả lập; cấu trúc địa chỉ chuẩn từ Backend cần xác nhận |
| Ngữ cảnh checkout | `checkoutContexts.userId`, `source`, `items`, `expiresAt`, `version` | Giỏ hàng/ngữ cảnh checkout và danh sách biến thể – số lượng | Mỗi item cần xác định đúng `variantId`; có thể lưu thêm SKU để đối chiếu | Có 1 bản ghi giả lập; cần xác nhận API/luồng sở hữu |
| Báo giá | `checkoutQuotes.contextId`, `subtotal`, `discountAmount`, `shippingFee`, `totalAmount`, `promotionSnapshot`, `itemsSnapshot`, `expiresAt` | Kết quả tính giá, phí vận chuyển, ưu đãi và snapshot báo giá | `contextId` → `checkoutContexts.id`; Backend nên là nơi xác thực/tính giá cuối cùng | Có 1 bản ghi giả lập; công thức và nguồn phí/khuyến mãi cần Backend xác nhận |
| Đơn hàng | `orders.code`, `userId`, `status`, `paymentMethod`, `paymentStatus`, tổng tiền, địa chỉ giao, `checkoutQuoteId`, `deliveryStatus`, `promotionType`, `version` | ID/mã đơn, khách hàng, trạng thái, thanh toán, giao hàng, tổng tiền, địa chỉ và tham chiếu báo giá | `checkoutQuoteId` → `checkoutQuotes.id`; `userId` → User | Có 1 đơn nháp giả lập; cần xác nhận enum và trường bắt buộc theo schema/API |
| Chi tiết đơn hàng | `orderItems.orderId`, `variantId`, `productName`, `sku`, `colorName`, `sizeCode`, `unitPrice`, `quantity`, `lineTotal`, `discountAmount`, `netAmount` | Dòng sản phẩm trong đơn, biến thể, số lượng, giá tại thời điểm đặt | `orderId` → Order; `variantId` → ProductVariant; tên/SKU/màu/size/giá là snapshot | Có 1 dòng giả lập; cần xác nhận trường snapshot bắt buộc |

## 3. Các trường cần lấy từ Backend theo từng nhóm

### 3.1. Sản phẩm và biến thể

**Sản phẩm cần có:**
- ID sản phẩm.
- Tên sản phẩm, slug (nếu có).
- Mã sản phẩm/mã gốc (`baseCode` hoặc trường tương đương).
- Mô tả.
- Danh mục và trạng thái kinh doanh.
- Giá bán hiện hành.
- ID bảng size hoặc liên kết bảng size nếu có.

**Biến thể cần có:**
- ID biến thể (`variantId`).
- ID sản phẩm (`productId`).
- SKU.
- ID màu và tên màu hiển thị.
- Mã size.
- Giá riêng của biến thể (nếu có).
- Trạng thái hoạt động/được phép bán.

### 3.2. Giá

Cần Backend làm rõ:
- `Product.price` là giá niêm yết hay giá bán hiện tại.
- `ProductVariant.price = null` có nghĩa là dùng giá sản phẩm hay còn có trường giá khác.
- Có giá khuyến mãi/giá theo thời điểm hay không; nếu có, cần giá áp dụng và thời gian hiệu lực.
- Đơn vị tiền tệ và cách làm tròn.
- Backend nào chịu trách nhiệm tính `subtotal`, giảm giá, phí vận chuyển và `total`.

Trong fixture hiện tại, ghi chú quy định `ProductVariant.price` null thì dùng `Product.price`. Đây là quy tắc của dữ liệu mẫu; cần xác nhận lại với Backend trước khi coi là quy tắc vận hành.

### 3.3. Tồn kho

Tối thiểu cần:
- `variantId` hoặc SKU để xác định chính xác biến thể.
- Số lượng tồn khả dụng.
- Thời điểm cập nhật/xác nhận tồn.
- Trạng thái dữ liệu tồn kho hoặc thông tin cho biết số lượng đã đồng bộ/chưa xác nhận, nếu hệ thống có hỗ trợ.

Không được coi `quantity = 0` và chưa xác nhận tồn là cùng một trạng thái. Trong fixture, `PENDING` đi kèm `sourceQuantity = null`; đây là dữ liệu chưa xác nhận, không đủ cơ sở để kết luận hết hàng. AI Service không nên cam kết còn/hết hàng nếu Backend không trả dữ liệu tồn kho hợp lệ và mới nhất.

### 3.4. Màu sắc và size

- Màu cần có ID ổn định và tên hiển thị chuẩn. `hex` là trường bổ sung nếu Backend quản lý mã màu.
- Size cần có mã chuẩn như `S`, `M`, `L`, `XL`, `FREESIZE`; tránh để một biến thể dùng mã size không nằm trong danh mục size được công bố.
- Biến thể phải liên kết đúng `colorId` và `sizeCode`.
- Danh sách màu/size khách được chọn phải được lọc theo các biến thể thực sự tồn tại của sản phẩm, không lấy toàn bộ danh mục màu/size làm lựa chọn có sẵn.

### 3.5. Liên kết sản phẩm – SKU – variantId

Quy tắc mapping đề xuất:
1. Tìm sản phẩm bằng ID Backend hoặc mã sản phẩm (`baseCode`) đã được xác nhận.
2. Lấy các biến thể thuộc sản phẩm bằng `productId`.
3. Với từng biến thể, giữ nguyên `variantId` Backend và `sku` Backend.
4. Dùng `colorId` + `sizeCode` để hiển thị/đối chiếu thuộc tính biến thể.
5. Khi tạo checkout/order, ưu tiên gửi `variantId` Backend; có thể gửi SKU để đối chiếu nhưng không tự tạo `variantId` từ SKU.
6. Nếu AI Service đang giữ ID fixture khác với ID Backend, cần bước mapping theo SKU đã được xác nhận hoặc tải lại dữ liệu biến thể từ Backend. Không mặc định ID trong JSON mẫu trùng ID database thật.

Ví dụ ngay trong fixture: `productId = 1` có biến thể `variantId = 1`, SKU `AO0474C063FS`, `colorId = 63` (trắng), `sizeCode = FREESIZE`. Đây chỉ là ví dụ ID trong fixture, không phải xác nhận ID trên môi trường Backend.

### 3.6. Khách hàng và đơn hàng

**Dữ liệu khách hàng cần thiết cho luồng báo giá/đặt đơn:**
- ID khách hàng/User hợp lệ.
- Họ tên người nhận.
- Số điện thoại.
- Email nếu có/được yêu cầu.
- Địa chỉ giao hàng: địa chỉ chi tiết, phường/xã, quận/huyện, tỉnh/thành, mã bưu chính nếu hệ thống dùng.
- Địa chỉ mặc định hoặc địa chỉ được khách chọn tại checkout, nếu Backend hỗ trợ.

**Dữ liệu đơn hàng cần thiết:**
- ID và mã đơn hàng.
- ID khách hàng/User.
- Trạng thái đơn, trạng thái thanh toán, phương thức thanh toán, trạng thái giao hàng.
- Các tổng tiền: tạm tính, giảm giá, phí vận chuyển, tổng thanh toán.
- Thông tin khuyến mãi nếu có.
- Địa chỉ nhận hàng dạng snapshot.
- Tham chiếu báo giá/checkout nếu luồng Backend có hỗ trợ.
- Thời gian tạo/cập nhật và phiên bản nếu schema có.

**Dữ liệu chi tiết đơn hàng cần thiết:**
- ID đơn hàng.
- `variantId` Backend.
- SKU và snapshot tên sản phẩm, màu, size.
- Đơn giá tại thời điểm đặt.
- Số lượng.
- Thành tiền, giảm giá và thành tiền sau giảm.

Lưu ý: file JSON hiện chỉ có một `userId` giả lập và một Order mẫu. Không có dữ liệu hồ sơ khách hàng thật để đối chiếu; tên trường của model User/Customer và API khách hàng chưa được xác nhận trong nguồn hiện có.

## 4. Đối chiếu các liên kết khóa hiện tại

| Liên kết | Cách thể hiện trong JSON | Ý nghĩa |
|---|---|---|
| Product → Category | `products.categoryId` → `categories.id` | Sản phẩm thuộc danh mục |
| ProductVariant → Product | `productVariants.productId` → `products.id` | Biến thể thuộc sản phẩm |
| ProductVariant → Color | `productVariants.colorId` → `colors.id` | Biến thể có màu |
| ProductVariant → Size | `productVariants.sizeCode` → `sizes.code` | Biến thể có size |
| Inventory → ProductVariant | `inventories.variantId` → `productVariants.id` | Tồn kho theo biến thể |
| ProductImage → Product/File | `productImages.productId`, `fileId` | Ảnh thuộc sản phẩm và tham chiếu File |
| SizeChartRow → SizeChart | `sizeChartRows.chartId` → `sizeCharts.id` | Dòng số đo thuộc bảng size |
| CheckoutQuote → CheckoutContext | `checkoutQuotes.contextId` → `checkoutContexts.id` | Báo giá được tạo từ checkout context |
| Order → User | `orders.userId` | Khách hàng sở hữu đơn; cần User hợp lệ |
| Order → CheckoutQuote | `orders.checkoutQuoteId` → `checkoutQuotes.id` | Đơn tham chiếu báo giá |
| OrderItem → Order | `orderItems.orderId` → `orders.id` | Dòng hàng thuộc đơn |
| OrderItem → ProductVariant | `orderItems.variantId` → `productVariants.id` | Dòng hàng tham chiếu biến thể |

Các ID ở trên là ID trong fixture. Khi kết nối Backend, cần xác nhận khóa ngoại và ID thật được trả về từ API/database.

## 5. Trường chưa có hoặc chưa thống nhất

| Vấn đề | Hiện trạng trong fixture | Việc cần xác nhận / xử lý |
|---|---|---|
| Hồ sơ khách hàng | Không có `users`/`customers`; chỉ có `userId` và thông tin ship snapshot | Backend cung cấp model/API khách hàng nào? Trường định danh và liên hệ chính xác là gì? |
| ID khách hàng | `userId = 1` là giả lập | Không dùng ID này trên môi trường thật; lấy ID User hợp lệ từ Backend |
| ID sản phẩm/biến thể | Có ID số trong fixture | Xác nhận ID fixture có được giữ nguyên khi seed hay phải map sang ID Backend |
| SKU | Có SKU ở 169 biến thể | Xác nhận SKU có duy nhất, ổn định và là mã chính thức từ Backend |
| Giá biến thể | `price = null` ở 169/169 biến thể | Xác nhận Backend có giá riêng hay luôn kế thừa Product.price |
| Giá khuyến mãi | Chưa có cấu trúc giá khuyến mãi độc lập trong nhóm product/variant | Xác nhận nguồn giá sau khuyến mãi, thời gian hiệu lực và quy tắc ưu tiên |
| Tồn kho | 169 bản ghi giả lập; 9 bản ghi PENDING và `sourceQuantity = null` | Xác nhận API tồn kho, trường số lượng khả dụng, thời điểm cập nhật và trạng thái đồng bộ |
| Màu sắc | 61 màu; `hex` null toàn bộ | Xác nhận Backend có mã màu/hex hay chỉ quản lý tên màu |
| Size | Có 5 mã size; một số bảng size có số đo ước tính/chưa xác minh | Xác nhận danh mục size và số đo chính thức theo từng sản phẩm |
| Tên mã sản phẩm | `baseCode` được dùng trong fixture | Xác nhận trường tương ứng trong Backend và cách xử lý sản phẩm có nhiều mã trong tên |
| Khách nhận hàng và chủ tài khoản | `userId` riêng, `shipName`/`shipPhone` là snapshot | Xác nhận đây là hai nhóm thông tin khác nhau và quy tắc đồng bộ |
| Địa chỉ | Đang tách thành `shipAddress`, `shipWard`, `shipDistrict`, `shipProvince`, `shipPostalCode` | Xác nhận cấu trúc địa chỉ/API địa giới hành chính hiện hành |
| Trạng thái đơn | Fixture có `DRAFT`, `UNPAID`, `NOT_SHIPPED`, `NONE` | Xác nhận enum thực tế và các chuyển trạng thái được Backend chấp nhận |
| Phí vận chuyển/khuyến mãi | Fixture có phí và snapshot giả lập | Backend cần trả kết quả tính chính thức; AI không tự đặt phí/giảm giá |
| API và payload | Chưa có tài liệu endpoint/payload Backend trong file JSON | Cần Backend cung cấp API contract hoặc ví dụ response thực tế để chốt mapping |
| Thời điểm đồng bộ | Inventory fixture có `lastConfirmedAt`, `sourceVersion`, `syncStatus` | Xác nhận Backend có các trường tương đương hay AI Service phải nhận metadata từ dịch vụ đồng bộ |

## 6. Đề xuất payload dữ liệu tối thiểu AI Service cần nhận

Đây là cấu trúc khái niệm để trao đổi với Backend, **không phải JSON API đã được xác nhận**:

### Product
- `id`
- `name`
- `baseCode` (hoặc tên trường mã sản phẩm chính thức)
- `description`
- `categoryId`
- `price`
- `status`
- `sizeChartId` (nếu có)

### ProductVariant
- `id` (variantId)
- `productId`
- `sku`
- `colorId`, `colorName`
- `sizeCode`
- `price` (nullable nếu Backend xác nhận được phép kế thừa giá Product)
- `isActive`

### Inventory
- `variantId` hoặc SKU
- `availableQuantity`
- `updatedAt`/thời điểm xác nhận
- trạng thái xác nhận/đồng bộ nếu có

### Customer / User và Shipping Address
- ID User/Customer hợp lệ
- Họ tên, số điện thoại, email
- Địa chỉ giao hàng khách chọn

### Order / OrderItem
- ID/mã đơn, User ID, trạng thái
- Các khoản tiền do Backend tính
- Địa chỉ giao hàng snapshot
- OrderItem gồm `variantId`, SKU snapshot, tên/màu/size snapshot, đơn giá, số lượng và thành tiền

Tên trường và cấu trúc response thực tế phải theo API/Prisma schema Backend, không yêu cầu Backend đổi schema chỉ để khớp tên JSON fixture.

## 7. Kết luận và việc cần phối hợp

1. Dataset v2.11.1 hiện đủ nhóm dữ liệu mẫu để thử luồng tra cứu sản phẩm/biến thể, đọc giá, kiểm tra tồn kho mẫu, tạo checkout context, báo giá và đơn nháp.
2. Các nhóm sản phẩm, biến thể, màu, size và tồn kho đã có cấu trúc liên kết trong fixture. Tuy nhiên tồn kho, checkout, báo giá, khách nhận hàng và đơn hàng đang ở mức dữ liệu thử nghiệm; không đại diện dữ liệu vận hành thật.
3. Thiếu dữ liệu master khách hàng/User và chưa có API contract để xác nhận tên trường/payload khách hàng, tồn kho, giá, checkout và đơn hàng.
4. Cần Backend cung cấp Prisma schema phiên bản đang chạy hoặc API response mẫu cho Product, ProductVariant, Inventory, User/Customer, Order và OrderItem. Sau khi nhận được, đối chiếu từng trường, kiểu dữ liệu, nullable, enum và khóa ngoại để chốt bảng mapping.
5. Khi tích hợp, Backend nên là nguồn xác thực cuối cùng cho giá, tồn kho, phí vận chuyển, khuyến mãi và việc tạo đơn. AI Service chỉ gửi lựa chọn/nhu cầu và trình bày kết quả được Backend trả về; không dùng dữ liệu fixture để xác nhận giao dịch thật.

**Trạng thái tài liệu:** Mapping sơ bộ dựa trên JSON v2.11.1 và thông tin schema đã được trao đổi trước đó. Các trường API chưa có bằng chứng từ Backend được giữ ở trạng thái cần xác nhận, không tự xem là đã tồn tại.

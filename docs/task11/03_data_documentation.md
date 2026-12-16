# Task 11 -- Data Documentation

## AI Quotation & Order Assistant

### 1. Mục đích

Tài liệu mô tả các nhóm dữ liệu cần thiết để thử nghiệm chức năng **AI
Quotation & Order Assistant**: tiếp nhận lựa chọn sản phẩm, kiểm tra
thông tin, tra cứu giá, tính tổng tiền, lập báo giá và tạo đơn hàng nháp
sau khi khách hàng xác nhận.

Phạm vi tài liệu chỉ tập trung vào dữ liệu phục vụ trực tiếp Task 11. Dữ
liệu trong bộ JSON là dữ liệu mẫu phục vụ PoC, không đại diện cho dữ
liệu vận hành trực tiếp của website.

### 2. Các nhóm dữ liệu sử dụng

#### 2.1. `products` -- Thông tin sản phẩm

**Số lượng:** 15 bản ghi.

Các trường sử dụng: - `id`: mã định danh sản phẩm. - `categoryId`: mã
danh mục sản phẩm. - `name`: tên sản phẩm. - `baseCode`: mã sản phẩm
gốc. - `description`: mô tả và thông tin sản phẩm. - `price`: giá cơ bản
của sản phẩm. - `status`: trạng thái sản phẩm. - `sizeChartId`: liên kết
đến bảng size nếu có.

**Vai trò:** nhận diện sản phẩm và tra cứu tên, mã, mô tả, giá cơ bản
khi lập báo giá.

#### 2.2. `productVariants` -- Biến thể sản phẩm

**Số lượng:** 169 bản ghi.

Các trường sử dụng: - `id`: mã định danh biến thể. - `productId`: sản
phẩm tương ứng. - `colorId`: màu sắc của biến thể. - `sizeCode`: mã kích
cỡ. - `sku`: mã SKU của biến thể. - `price`: giá riêng của biến thể nếu
có. - `isActive`: trạng thái hoạt động.

**Vai trò:** xác định chính xác lựa chọn sản phẩm theo màu sắc, kích cỡ
và SKU trước khi tính báo giá.

**Lưu ý về giá:** trong bộ dữ liệu hiện tại, `productVariants.price`
đang là `null` ở các biến thể. Khi đó sử dụng `products.price` làm giá
cơ bản. Chỉ sử dụng giá biến thể khi trường giá riêng có dữ liệu hợp lệ.

#### 2.3. `colors` -- Danh sách màu sắc

**Số lượng:** 61 bản ghi.

Các trường sử dụng: - `id`: mã màu. - `groupId`: nhóm màu. - `name`: tên
màu. - `hex`: mã màu hiển thị. - `skuSuffix`: hậu tố dùng trong quy ước
SKU.

**Vai trò:** đối chiếu màu khách yêu cầu với màu có trong biến thể sản
phẩm. AI không tự tạo thêm màu nếu dữ liệu không có.

#### 2.4. `sizes` -- Danh sách kích cỡ

**Số lượng:** 5 bản ghi.

Các trường sử dụng: - `code`: mã kích cỡ. - `name`: tên kích cỡ. -
`sortOrder`: thứ tự sắp xếp. - `isActive`: trạng thái sử dụng. -
`skuSuffix`: hậu tố kích cỡ trong quy ước SKU.

**Vai trò:** chuẩn hóa và đối chiếu kích cỡ khách chọn với biến thể sản
phẩm hiện có.

#### 2.5. `inventories` -- Thông tin tồn kho mẫu

**Số lượng:** 169 bản ghi.

Các trường sử dụng: - `variantId`: biến thể được ghi nhận tồn kho. -
`quantity`: số lượng mẫu trong fixture. - `sourceQuantity`: số lượng từ
nguồn dữ liệu được mô phỏng. - `lastConfirmedAt`: thời điểm xác nhận
trong dữ liệu mẫu. - `sourceVersion`: phiên bản nguồn của fixture. -
`syncStatus`: trạng thái đồng bộ/xác nhận.

**Vai trò:** hỗ trợ kiểm thử cách AI phản hồi khi có thông tin tồn kho,
tồn thấp, hết hàng mẫu hoặc chưa xác nhận.

**Lưu ý:** toàn bộ dữ liệu tồn kho trong bộ JSON được tạo giả lập để
kiểm thử, không phải tồn kho thực tế từ WooCommerce. Nếu trạng thái là
chưa xác nhận hoặc dữ liệu nguồn không có, AI không được khẳng định chắc
chắn sản phẩm còn hay hết hàng.

#### 2.6. `aiCatalog` -- Dữ liệu tra cứu tổng hợp cho AI

**Số lượng:** 169 bản ghi.

Các trường sử dụng: - `productId`, `productName`, `category`,
`baseCode`: thông tin nhận diện sản phẩm. - `variantId`, `sku`: thông
tin biến thể. - `color`, `size`: màu sắc và kích cỡ. - `price`,
`productPrice`, `variantPriceOverride`: thông tin giá đã tổng hợp. -
`quantitySample`, `inventorySyncStatus`, `stockLevel`: thông tin tồn kho
mẫu. - `description`: mô tả sản phẩm.

**Vai trò:** cung cấp một cấu trúc tra cứu phẳng để AI tìm sản phẩm và
biến thể nhanh hơn, thay vì phải ghép nhiều nhóm dữ liệu trong từng bước
xử lý.

**Lưu ý:** `aiCatalog` là dữ liệu/view phục vụ AI được tổng hợp từ các
nhóm dữ liệu khác, không phải model Prisma độc lập và không thay thế dữ
liệu gốc.

#### 2.7. `checkoutContexts` -- Ngữ cảnh lựa chọn khi thanh toán

**Số lượng:** 1 bản ghi mẫu.

Các trường sử dụng: - `id`: mã ngữ cảnh. - `userId`: người dùng gắn với
ngữ cảnh mẫu. - `source`: nguồn tạo ngữ cảnh. - `items`: danh sách biến
thể và số lượng khách đã chọn. - `expiresAt`: thời điểm hết hạn. -
`version`: phiên bản ngữ cảnh. - `createdAt`: thời điểm tạo.

**Vai trò:** lưu lựa chọn hiện tại của khách hàng, gồm biến thể sản phẩm
và số lượng, làm đầu vào để lập hoặc cập nhật báo giá.

**Lưu ý:** khi khách thay đổi sản phẩm, màu, size hoặc số lượng, cần cập
nhật ngữ cảnh và tính lại báo giá. Không dùng báo giá cũ để tạo đơn nếu
lựa chọn đã thay đổi.

#### 2.8. `checkoutQuotes` -- Báo giá

**Số lượng:** 1 bản ghi mẫu.

Các trường sử dụng: - `id`: mã báo giá. - `contextId`: ngữ cảnh lựa chọn
liên quan. - `subtotal`: tạm tính tiền hàng. - `discountAmount`: số tiền
giảm giá. - `shippingFee`: phí vận chuyển. - `totalAmount`: tổng tiền dự
kiến. - `promotionSnapshot`: thông tin khuyến mãi được lưu tại thời điểm
báo giá. - `itemsSnapshot`: bản chụp danh sách sản phẩm, SKU, màu, size,
đơn giá và số lượng. - `expiresAt`: thời điểm hết hạn báo giá. -
`createdAt`: thời điểm tạo báo giá.

**Vai trò:** lưu kết quả tính tiền để hiển thị cho khách kiểm tra và xác
nhận trước khi tạo đơn nháp.

**Lưu ý:** `itemsSnapshot` giúp giữ lại thông tin lựa chọn và đơn giá
tại thời điểm lập báo giá. Model hiện tại không có trường trạng thái xác
nhận riêng; việc kiểm soát khách đã xác nhận hay chưa cần được xử lý ở
luồng nghiệp vụ của AI Service/backend.

#### 2.9. `orders` -- Đơn hàng nháp

**Số lượng:** 1 bản ghi mẫu.

Các trường sử dụng: - `id`, `code`: mã định danh và mã đơn hàng. -
`userId`: người dùng liên quan. - `status`: trạng thái đơn hàng. -
`paymentMethod`, `paymentStatus`: phương thức và trạng thái thanh
toán. - `subtotal`, `shippingFee`, `discountAmount`, `total`: các khoản
tiền của đơn. - `shipName`, `shipPhone`, `shipEmail`: thông tin người
nhận. - `shipAddress`, `shipWard`, `shipDistrict`, `shipProvince`,
`shipPostalCode`: địa chỉ giao hàng. - `note`: ghi chú. -
`checkoutQuoteId`: báo giá dùng để tạo đơn. - `createdAt`, `updatedAt`:
thời điểm tạo và cập nhật. - `deliveryStatus`, `promotionType`,
`version`: thông tin trạng thái giao hàng, khuyến mãi và phiên bản.

**Vai trò:** lưu đơn hàng ở trạng thái nháp sau khi khách xác nhận báo
giá và thông tin đặt hàng.

**Lưu ý:** dữ liệu đơn hàng trong fixture là giả lập. Không tạo đơn hàng
thật, không thực hiện thanh toán. `userId = 1` chỉ là tham chiếu mẫu và
cần được ánh xạ sang User hợp lệ nếu seed vào database.

#### 2.10. `orderItems` -- Chi tiết sản phẩm trong đơn hàng

**Số lượng:** 1 bản ghi mẫu.

Các trường sử dụng: - `id`: mã chi tiết đơn hàng. - `orderId`: đơn hàng
liên quan. - `variantId`: biến thể sản phẩm. - `productName`, `sku`: tên
và SKU tại thời điểm tạo đơn. - `colorName`, `sizeCode`: màu và kích
cỡ. - `unitPrice`: đơn giá. - `quantity`: số lượng. - `lineTotal`: thành
tiền trước giảm giá. - `discountAmount`: số tiền giảm. - `netAmount`:
thành tiền sau giảm giá.

**Vai trò:** lưu từng sản phẩm/biến thể trong đơn nháp, giúp đối chiếu
nội dung đơn với báo giá đã xác nhận.

### 3. Luồng sử dụng dữ liệu trong Task 11

1.  Tiếp nhận yêu cầu đặt hàng và xác định sản phẩm từ `products` hoặc
    `aiCatalog`.
2.  Đối chiếu màu, kích cỡ và SKU thông qua `colors`, `sizes` và
    `productVariants`.
3.  Kiểm tra thông tin tồn kho mẫu từ `inventories`; không khẳng định
    tồn kho nếu dữ liệu chưa được xác nhận.
4.  Ghi nhận lựa chọn và số lượng vào `checkoutContexts`.
5.  Tra cứu giá, tính tạm tính, phí vận chuyển, giảm giá và tổng tiền;
    lưu kết quả vào `checkoutQuotes`.
6.  Hiển thị báo giá để khách kiểm tra. Nếu khách thay đổi lựa chọn, cập
    nhật ngữ cảnh và lập lại báo giá.
7.  Chỉ sau khi khách xác nhận báo giá và thông tin đặt hàng mới tạo đơn
    nháp trong `orders` và các dòng chi tiết trong `orderItems`.

### 4. Nguồn dữ liệu và giới hạn sử dụng

-   Thông tin sản phẩm, biến thể, màu sắc, kích cỡ và mô tả được kế
    thừa/chuẩn hóa từ bộ dữ liệu sản phẩm mẫu đã chuẩn bị ở các Task
    trước.
-   Giá cơ bản được lấy từ `products.price`; giá riêng của biến thể hiện
    chưa có dữ liệu nên không được tự suy đoán.
-   Tồn kho được tạo giả lập phục vụ kiểm thử, không phải số lượng tồn
    thực tế.
-   `checkoutContexts`, `checkoutQuotes`, `orders` và `orderItems` là dữ
    liệu fixture giả lập để kiểm thử luồng báo giá và tạo đơn nháp.
-   Bộ dữ liệu hiện tại phục vụ thử nghiệm chức năng AI, chưa phải dữ
    liệu kết nối vận hành với website hoặc hệ thống thanh toán.

### 5. Kết luận

Các nhóm dữ liệu trên đáp ứng phạm vi dữ liệu chính cho thử nghiệm Task
11: nhận diện sản phẩm/biến thể, tra cứu giá, ghi nhận lựa chọn, lập báo
giá và tạo đơn hàng nháp. Khi triển khai nghiệp vụ, cần bảo đảm báo giá
được tính lại khi lựa chọn thay đổi và chỉ tạo đơn nháp sau khi khách
xác nhận.

# TASK 11 – KIỂM TRA DỮ LIỆU BÁO GIÁ VÀ PHƯƠNG ÁN TÍCH HỢP BACKEND – AI SERVICE

Người thực hiện: Trần Đình Thiện Nhân

## 1. Mục tiêu

Kiểm tra khả năng trao đổi dữ liệu phục vụ chức năng báo giá giữa Backend và AI Service, tập trung vào các nội dung:

- Rà soát API liên quan đến sản phẩm và giá.
- Xác định các trường dữ liệu cần thiết cho chức năng báo giá.
- Kiểm tra cấu trúc Request/Response của AI Service.
- Đối chiếu dữ liệu AI Service cần sử dụng với dữ liệu Backend cần cung cấp.
- Ghi nhận các API và trường dữ liệu cần xác minh hoặc bổ sung.
- Đề xuất nội dung phối hợp với nhóm Web trong giai đoạn tích hợp tiếp theo.

## 2. Kiểm tra API liên quan đến sản phẩm và giá

### 2.1. Phạm vi kiểm tra

Tiến hành kiểm tra API trên Swagger của AI Service:

`POST /v1/ai/orchestrate`

Đây là API tiếp nhận yêu cầu từ người dùng và xử lý các chức năng của AI Assistant.

**Lưu ý:** API trên thuộc AI Service, không phải API Backend NestJS. Vì vậy, việc kiểm tra API này chỉ giúp xác định khả năng tiếp nhận và xử lý dữ liệu của AI Service, chưa đủ căn cứ để xác nhận các API sản phẩm và giá của Backend.

### 2.2. Nội dung kiểm thử

Sử dụng dữ liệu sản phẩm mẫu để kiểm tra khả năng truy xuất và phản hồi thông tin sản phẩm.

**Request:**

```json
{
  "request_id": "task11-check-product-price-001",
  "conversation_id": "task11-quotation-test-001",
  "message": "Cho tôi biết giá sản phẩm D01, sản phẩm còn hàng không và có những màu sắc, kích thước nào?",
  "history": [],
  "context": {
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    }
  }
}
```

**Kết quả Response:**

| Trường dữ liệu | Giá trị trả về |
|---|---|
| `code` | D01 |
| `name` | Đầm dự tiệc D01 |
| `price` | 550000 |
| `in_stock` | true |
| `colors` | Đỏ, Đen, Xanh, Tím |
| `sizes` | S, M, L |
| `intent` | product_info |
| `status` | success |
| `tools_used` | get_product_info |

**Nhận xét:**

- AI Service tiếp nhận được dữ liệu sản phẩm trong Request.
- Response trả về đầy đủ thông tin mã sản phẩm, tên, giá, trạng thái tồn kho, màu sắc và kích thước.
- AI Service tạo được thành phần `product_card` để hiển thị thông tin sản phẩm.

**Kết quả:** Đạt trong phạm vi kiểm thử dữ liệu mẫu trên AI Service.

**Giới hạn:** Response có `meta.mode = mock`, `llm_called = false`. Dữ liệu được truyền trực tiếp trong `context.product`, chưa chứng minh được AI Service đang lấy dữ liệu từ Backend NestJS.

### 2.3. Kết quả rà soát API Backend

Trong phạm vi mã nguồn và tài liệu hiện có, chưa có đủ thông tin để xác nhận danh sách API sản phẩm và giá thực tế của Backend NestJS.

Do đó, cần tiếp tục đối chiếu với Swagger hoặc mã nguồn Backend để xác định:

- API lấy thông tin chi tiết sản phẩm.
- API tìm kiếm sản phẩm.
- API lấy giá và thông tin biến thể.
- API kiểm tra tình trạng tồn kho.
- API cung cấp thông tin khuyến mãi.

**Đánh giá:** Chưa xác minh được các API Backend thực tế. Không sử dụng API `POST /v1/ai/orchestrate` để thay thế kết luận về API Backend.

## 3. Xác định các trường dữ liệu cần thiết cho chức năng báo giá

Dựa trên yêu cầu báo giá và kết quả kiểm thử, xác định các nhóm dữ liệu cần thiết như sau:

| Nhóm | Trường dữ liệu | Ý nghĩa |
|---|---|---|
| Sản phẩm | `product_code` | Mã sản phẩm |
| Sản phẩm | `product_name` | Tên sản phẩm |
| Sản phẩm | `product_id` | ID sản phẩm |
| Biến thể | `variant_id` | ID biến thể |
| Biến thể | `color` | Màu sắc |
| Biến thể | `size` | Kích thước |
| Giá | `unit_price` | Đơn giá |
| Tồn kho | `in_stock` | Trạng thái còn hàng |
| Số lượng | `quantity` | Số lượng đặt mua |
| Thành tiền | `subtotal` | Tổng tiền hàng |
| Khuyến mãi | `promotion_id` | Mã chương trình khuyến mãi |
| Khuyến mãi | `discount` | Giá trị giảm giá |
| Vận chuyển | `shipping_fee` | Phí vận chuyển |
| Thanh toán | `total` | Tổng số tiền thanh toán |
| Đơn hàng | `order_id` | Mã đơn hàng |
| Đơn hàng | `status` | Trạng thái đơn hàng |

### 3.1. Các trường đã kiểm tra trên AI Service

Thông qua Request/Response của bài kiểm thử sản phẩm, xác nhận AI Service có thể tiếp nhận và xử lý:

- `code`
- `name`
- `price`
- `in_stock`
- `colors`
- `sizes`

Thông qua bài kiểm thử báo giá và tạo đơn hàng nháp, xác nhận AI Service có thể xử lý:

- `product_code`
- `color`
- `size`
- `quantity`
- `subtotal`
- `shipping_fee`
- `total`

### 3.2. Các trường cần kiểm tra thêm

- `product_id` và `variant_id`: Cần xác định ID sản phẩm và biến thể trong Backend.
- `discount` và `promotion_id`: Cần xác định cách Backend cung cấp thông tin khuyến mãi.
- `order_id`: Cần xác định cách Backend trả về mã đơn hàng.
- `hold_minutes` và `expires_at`: Cần xác định có hỗ trợ thời gian giữ đơn hay không.

**Kết quả:** Đã xác định được các trường dữ liệu cơ bản phục vụ chức năng báo giá. Việc đối chiếu với cấu trúc dữ liệu Backend cần được thực hiện tiếp.

## 4. Kiểm tra cấu trúc Request/Response khi kết nối AI Service với Backend

### 4.1. Kiểm thử Request báo giá

Sử dụng API `POST /v1/ai/orchestrate` để gửi yêu cầu báo giá cho 2 sản phẩm D01.

**Request:**

```json
{
  "request_id": "task11-request-response-003",
  "conversation_id": "task11-conversation-003",
  "message": "Tôi muốn mua 2 sản phẩm D01 màu Đỏ size M. Hãy cung cấp thông tin báo giá và tổng thanh toán.",
  "history": [],
  "context": {
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "draft_order": {
      "product_code": "D01",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000
    }
  }
}
```

### 4.2. Kết quả Response

| Trường dữ liệu | Giá trị |
|---|---|
| `intent` | order |
| `status` | success |
| `product_code` | D01 |
| `color` | Đỏ |
| `size` | M |
| `quantity` | 2 |
| `subtotal` | 1100000 |
| `shipping_fee` | 30000 |
| `total` | 1130000 |
| `order_id` | null |
| `hold_minutes` | null |
| `confirm_action` | /api/orders/confirm |

Response có thành phần `order_confirmation` với trạng thái `DRAFT`.

### 4.3. Đánh giá cấu trúc dữ liệu

**Nội dung đạt:**

- Request có các trường `request_id`, `conversation_id`, `message`, `history` và `context`.
- AI Service tiếp nhận được thông tin sản phẩm và đơn hàng nháp.
- Response trả về các trường thông tin cần thiết như sản phẩm, màu sắc, kích thước, số lượng, thành tiền, phí vận chuyển và tổng thanh toán.
- Có cấu trúc `order_confirmation` để hỗ trợ hiển thị thông tin đơn hàng nháp trên giao diện.

**Nội dung cần kiểm tra thêm:**

- `order_id` hiện trả về `null`, chưa có mã đơn hàng thực tế.
- `hold_minutes` hiện trả về `null`.
- `confirm_action` chỉ thể hiện đường dẫn `/api/orders/confirm`, chưa xác minh API xác nhận đơn hàng có tồn tại và hoạt động hay không.
- `conversation_id` được gửi trong Request nhưng không xuất hiện trong Response.

**Kết quả:** Đạt về khả năng tiếp nhận Request và trả về Response trong môi trường Mock AI Service. Chưa xác nhận khả năng trao đổi dữ liệu thực tế giữa AI Service và Backend.

## 5. Đối chiếu dữ liệu AI Service cần với dữ liệu Backend

| Trường dữ liệu | AI Service cần | Kết quả kiểm tra | Trạng thái |
|---|---|---|---|
| Mã sản phẩm | `product_code` / `code` | Đã kiểm tra trên AI Service | Đã xác nhận phía AI |
| Tên sản phẩm | `product_name` / `name` | Đã kiểm tra trên AI Service | Đã xác nhận phía AI |
| Giá sản phẩm | `unit_price` / `price` | Đã kiểm tra bằng dữ liệu mẫu | Chưa xác minh nguồn Backend |
| Tồn kho | `in_stock` | Đã kiểm tra bằng dữ liệu mẫu | Chưa xác minh nguồn Backend |
| Màu sắc | `color` / `colors` | Đã kiểm tra trên AI Service | Chưa xác minh nguồn Backend |
| Kích thước | `size` / `sizes` | Đã kiểm tra trên AI Service | Chưa xác minh nguồn Backend |
| Số lượng | `quantity` | Đã kiểm tra | Đã xác nhận phía AI |
| Thành tiền | `subtotal` | Đã kiểm tra | Đã xác nhận phía AI |
| Khuyến mãi | `discount` | Chưa kiểm tra được nguồn Backend | Chưa xác minh |
| Mã khuyến mãi | `promotion_id` | Chưa kiểm tra được nguồn Backend | Chưa xác minh |
| Phí vận chuyển | `shipping_fee` | Đã kiểm tra bằng dữ liệu mẫu | Chưa xác minh nguồn Backend |
| Tổng thanh toán | `total` | Đã kiểm tra bằng dữ liệu mẫu | Chưa xác minh nguồn Backend |
| Mã đơn hàng | `order_id` | Response trả về null | Cần kiểm tra |
| Trạng thái đơn hàng | `status` | Có giá trị DRAFT trong Mock | Chưa xác minh Backend |

### Nhận xét

AI Service đã có khả năng tiếp nhận và xử lý các trường dữ liệu cơ bản phục vụ báo giá. Tuy nhiên, phần lớn dữ liệu trong các bài kiểm thử được truyền trực tiếp từ Request dưới dạng dữ liệu mẫu.

Chưa có đủ bằng chứng để xác định Backend NestJS hiện đã cung cấp đầy đủ các trường dữ liệu tương ứng hay chưa.

Cần kiểm tra trực tiếp API và cấu trúc dữ liệu của Backend trước khi kết luận về mức độ tương thích giữa hai hệ thống.

## 6. Ghi nhận API và trường dữ liệu cần xác minh hoặc bổ sung

### 6.1. API cần kiểm tra

Các API dưới đây là danh sách chức năng cần rà soát. Đường dẫn chỉ mang tính đề xuất, không khẳng định Backend hiện chưa có các API này.

| Chức năng | Phương thức đề xuất | API tham khảo |
|---|---|---|
| Lấy thông tin sản phẩm | GET | `/api/products/:code` |
| Tìm kiếm sản phẩm | GET | `/api/products/search` |
| Lấy biến thể sản phẩm | GET | `/api/products/:code/variants` |
| Tạo báo giá | POST | `/api/quotations` |
| Tạo đơn hàng nháp | POST | `/api/orders/draft` |
| Xác nhận đơn hàng | POST | `/api/orders/confirm` |

### 6.2. Trường dữ liệu cần xác minh

| Trường | Nội dung cần xác minh |
|---|---|
| `product_id` | ID sản phẩm trong Backend |
| `variant_id` | ID biến thể sản phẩm |
| `unit_price` | Đơn giá chính thức |
| `discount` | Giá trị giảm giá |
| `promotion_id` | Mã chương trình khuyến mãi |
| `order_id` | Mã đơn hàng được Backend tạo |
| `hold_minutes` | Thời gian giữ đơn |
| `expires_at` | Thời điểm đơn hàng hết hạn |
| `shipping_fee` | Cách xác định phí vận chuyển |
| `total` | Tổng tiền sau khi áp dụng các khoản phí và giảm giá |

### 6.3. Hướng xử lý đề xuất

- Kiểm tra Swagger Backend để xác định API hiện có.
- Đối chiếu tên trường và kiểu dữ liệu giữa Backend và AI Service.
- Bổ sung hoặc điều chỉnh các trường còn thiếu nếu Backend chưa hỗ trợ.
- Thống nhất nguồn dữ liệu giá, tồn kho và khuyến mãi.
- Đảm bảo Backend chịu trách nhiệm tính toán giá trị thanh toán chính thức.

**Kết quả:** Đã lập danh sách API và trường dữ liệu cần xác minh để phục vụ quá trình tích hợp. Chưa kết luận API nào thực sự bị thiếu khi chưa đối chiếu mã nguồn hoặc Swagger Backend.

## 7. Đề xuất nội dung phối hợp với nhóm Web trong nhiệm vụ tích hợp tiếp theo

Để hoàn thiện luồng báo giá và đặt hàng, đề xuất nhóm Web phối hợp thực hiện các nội dung:

1. **API sản phẩm:** Thống nhất API lấy thông tin sản phẩm, giá và trạng thái tồn kho.
2. **Dữ liệu biến thể:** Thống nhất cách truyền mã sản phẩm, màu sắc, kích thước và ID biến thể.
3. **Dữ liệu báo giá:** Thống nhất cấu trúc dữ liệu đơn giá, số lượng, thành tiền, khuyến mãi, phí vận chuyển và tổng thanh toán.
4. **Request/Response:** Thống nhất cấu trúc dữ liệu trao đổi giữa Frontend, Backend và AI Service.
5. **Tạo đơn hàng nháp:** Kiểm tra khả năng tạo đơn hàng nháp và nhận mã đơn hàng từ Backend.
6. **Xác nhận đơn hàng:** Xây dựng luồng xác nhận đơn hàng khi khách hàng chủ động thao tác trên Website.
7. **Kiểm thử tích hợp:** Kiểm tra toàn bộ luồng trao đổi dữ liệu giữa Website, Backend và AI Service.

### Phân chia trách nhiệm đề xuất

| Thành phần | Trách nhiệm |
|---|---|
| Backend NestJS | Cung cấp dữ liệu sản phẩm, giá, tồn kho, khuyến mãi; tính toán báo giá và xử lý đơn hàng |
| AI Service | Tiếp nhận yêu cầu, xử lý ý định người dùng, yêu cầu dữ liệu và diễn đạt kết quả |
| Frontend/Web | Gửi yêu cầu, hiển thị sản phẩm và báo giá, tiếp nhận thao tác xác nhận của khách hàng |

## 8. Kết luận chung

Qua quá trình kiểm tra AI Service trên Swagger, xác nhận hệ thống có thể tiếp nhận dữ liệu sản phẩm, xử lý yêu cầu báo giá và trả về cấu trúc thông tin đơn hàng nháp trong môi trường Mock.

Các trường dữ liệu cơ bản phục vụ chức năng báo giá đã được xác định. Cấu trúc Request/Response hiện tại có thể sử dụng làm cơ sở tham khảo để xây dựng phương án trao đổi dữ liệu giữa AI Service và Backend.

Tuy nhiên, chưa xác nhận được khả năng kết nối thực tế với Backend NestJS, cũng như chưa có đủ căn cứ để kết luận về các API và trường dữ liệu Backend đang cung cấp.

**Các nội dung cần tiếp tục thực hiện:**

- Rà soát Swagger và mã nguồn Backend NestJS.
- Xác nhận API sản phẩm, giá, tồn kho và khuyến mãi.
- Thống nhất cấu trúc Request/Response giữa hai hệ thống.
- Kiểm tra luồng tạo báo giá và đơn hàng nháp.
- Thực hiện kiểm thử tích hợp Website – Backend – AI Service.

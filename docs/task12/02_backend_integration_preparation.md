# 02 – BACKEND INTEGRATION PREPARATION

## TASK 12.4 – CHUẨN BỊ TÍCH HỢP WEB BACKEND

Người phụ trách: Trần Đình Thiện Nhân

## 1. Liệt kê các API AI Service cần sử dụng từ Web Backend

### 1.1. Mục tiêu

Xác định các API mà AI Service cần Web Backend (NestJS) cung cấp để phục vụ các chức năng:

- Tìm kiếm và tra cứu thông tin sản phẩm.
- Tư vấn kích cỡ theo số đo khách hàng.
- Tra cứu giá và tình trạng tồn kho.
- Báo giá và tạo đơn hàng nháp.
- Tra cứu chính sách bán hàng và chăm sóc khách hàng.

### 1.2. Danh sách API cần sử dụng

| STT | Tên chức năng | Mục đích sử dụng | Module Backend dự kiến |
|---|---|---|---|
| 1 | `get_product_info` | Tra cứu thông tin chi tiết sản phẩm theo mã sản phẩm. | ProductModule |
| 2 | `search_products` | Tìm kiếm sản phẩm theo từ khóa, tên, loại, màu sắc và tiêu chí khách hàng. | ProductModule |
| 3 | `get_size_recommendation` | Tính toán và đề xuất size dựa trên số đo khách hàng và bảng size. | SizeRuleService |
| 4 | `propose_draft_order` | Kiểm tra thông tin sản phẩm, giá, tồn kho và tạo đơn hàng nháp. | OrderModule |
| 5 | `search_policy` | Tra cứu chính sách đổi trả, vận chuyển, thanh toán và các câu hỏi thường gặp. | RAG / Knowledge Base |

### 1.3. Chi tiết dữ liệu từng API

#### 1.3.1. API tra cứu thông tin sản phẩm – `get_product_info`

**Mục đích:**

Cho phép AI Service yêu cầu Backend cung cấp thông tin chi tiết của một sản phẩm khi khách hàng hỏi về giá, màu sắc, kích thước hoặc tình trạng còn hàng.

**Request dự kiến:**

```json
{
  "product_code": "D01"
}
```

**Dữ liệu Backend cần trả về:**

- Mã sản phẩm.
- Tên sản phẩm.
- Giá bán.
- Màu sắc.
- Kích thước.
- Tình trạng tồn kho.
- Có thể bổ sung hình ảnh, mô tả, chất liệu và thông tin biến thể nếu Backend có cung cấp.

#### 1.3.2. API tìm kiếm sản phẩm – `search_products`

**Mục đích:**

Cho phép AI Service tìm kiếm và đề xuất sản phẩm phù hợp với nhu cầu khách hàng.

**Request dự kiến:**

```json
{
  "query": "đầm dự tiệc màu đen",
  "color": "Đen"
}
```

**Dữ liệu Backend cần trả về:**

- Mã sản phẩm.
- Tên sản phẩm.
- Giá bán.
- Màu sắc.
- Kích thước.
- Tình trạng tồn kho.
- Hình ảnh và đường dẫn sản phẩm (nếu có).

**Giới hạn dữ liệu:** Tối đa 10 sản phẩm được trả về theo hợp đồng dự kiến; AI Service sử dụng tối đa 3 sản phẩm để hiển thị kết quả tìm kiếm.

#### 1.3.3. API tư vấn kích cỡ – `get_size_recommendation`

**Mục đích:**

Yêu cầu Backend sử dụng SizeRuleService để đối chiếu số đo khách hàng với bảng kích thước và đưa ra kết quả tư vấn.

**Request dự kiến:**

```json
{
  "product_code": "D01",
  "measurements": {
    "height": 160,
    "weight": 52,
    "chest": 84,
    "waist": 68,
    "hip": 90
  }
}
```

**Dữ liệu Backend cần trả về:**

- Size được đề xuất.
- Quy tắc tính size được áp dụng.
- Các số đo đã sử dụng.
- Bảng size được áp dụng.
- Nguồn bảng size.
- Tình trạng tồn kho của lựa chọn tương ứng.

Có thể bổ sung bảng size, giới hạn số đo từng size và thông tin nguồn bảng size.

**Yêu cầu:** Backend chịu trách nhiệm tính toán và xác định size. AI Service chỉ tiếp nhận kết quả để giải thích cho khách hàng.

Nếu số đo nằm ngoài phạm vi bảng size, kết quả `recommended_size` phải là `null`, không tự chọn size gần nhất.

#### 1.3.4. API tạo đơn hàng nháp – `propose_draft_order`

**Mục đích:**

Cho phép AI Service yêu cầu Backend kiểm tra thông tin đặt hàng và tạo đơn hàng nháp.

**Request dự kiến:**

```json
{
  "product_code": "D01",
  "color": "Đỏ",
  "size": "M",
  "quantity": 2
}
```

**Dữ liệu Backend cần trả về:**

- Thông tin sản phẩm và biến thể được chọn.
- Đơn giá.
- Số lượng.
- Tổng tiền hàng.
- Giá trị giảm giá nếu có.
- Phí vận chuyển.
- Tổng thanh toán.
- Mã đơn hàng nháp và trạng thái đơn hàng.

Backend phải chịu trách nhiệm kiểm tra tồn kho, tính giá và tạo đơn nháp.

Việc tạo đơn chính thức hoặc xác nhận đơn phải được thực hiện theo quy trình xác nhận của khách hàng, không để AI tự động xác nhận.

#### 1.3.5. API tra cứu chính sách – `search_policy`

**Mục đích:**

Cho phép AI Service tra cứu thông tin chính sách của cửa hàng để trả lời khách hàng chính xác.

**Request dự kiến:**

```json
{
  "query": "Chính sách đổi trả khi không vừa size"
}
```

**Dữ liệu Backend cần trả về:**

- Tiêu đề chính sách.
- Nội dung chính sách.
- Nguồn dữ liệu (nếu có).

Có thể trả về tối đa 5 đoạn nội dung chính sách theo giới hạn của RequestContext hiện tại.

### 1.4. Tổng hợp API theo chức năng nghiệp vụ

Đặc biệt, đối với Task 11, cần đảm bảo Backend cung cấp giá bán và tồn kho chính xác theo sản phẩm/biến thể, đồng thời tính toán tổng tiền và phí vận chuyển khi tạo đơn nháp.

Lưu ý: Các tên chức năng trên là tên nghiệp vụ/tool dự kiến. Endpoint HTTP, phương thức HTTP và cách triển khai thực tế cần được nhóm Web xác nhận.

---

## 2. Xác định dữ liệu cần lấy để phục vụ Task 9, Task 10 và Task 11

### 2.1. Mục tiêu

Xác định các nhóm dữ liệu mà AI Service cần nhận từ Web Backend (NestJS) để triển khai các chức năng:

- **Task 9 – AI Sales Assistant:** Tư vấn và hỗ trợ bán hàng.
- **Task 10 – AI Product & Size Consultant:** Tìm kiếm sản phẩm và tư vấn kích cỡ.
- **Task 11 – AI Quotation & Order Assistant:** Báo giá và hỗ trợ tạo đơn hàng nháp.

### 2.2. Dữ liệu cần thiết cho Task 9 – AI Sales Assistant

| STT | Nhóm dữ liệu | Các trường dữ liệu cần thiết | Mục đích |
|---|---|---|---|
| 1 | Thông tin sản phẩm | `code`, `name`, `description`, `category` | Nhận diện và giới thiệu sản phẩm. |
| 2 | Giá sản phẩm | `price`, `currency` | Cung cấp giá chính xác. |
| 3 | Màu sắc | `colors` | Trả lời khách hàng về màu sản phẩm. |
| 4 | Kích thước | `sizes` | Cung cấp danh sách size. |
| 5 | Tồn kho | `in_stock`, `stock_quantity` | Kiểm tra tình trạng còn hàng. |
| 6 | Biến thể sản phẩm | `variant_id`, `sku`, `color`, `size` | Xác định đúng tổ hợp màu và size. |
| 7 | Hình ảnh sản phẩm | `image_url`, `product_url` | Hiển thị sản phẩm trên giao diện. |
| 8 | Chính sách bán hàng | `title`, `content`, `source` | Trả lời câu hỏi về đổi trả, vận chuyển và thanh toán. |

### 2.3. Dữ liệu cần thiết cho Task 10 – AI Product & Size Consultant

#### a. Dữ liệu sản phẩm

| Trường dữ liệu | Ý nghĩa |
|---|---|
| `product_code` | Mã sản phẩm. |
| `product_name` | Tên sản phẩm. |
| `category` | Danh mục sản phẩm. |
| `price` | Giá bán. |
| `colors` | Danh sách màu sắc. |
| `sizes` | Các kích thước được phép bán. |
| `variants` | Danh sách biến thể sản phẩm. |
| `in_stock` | Tình trạng tồn kho. |

#### b. Dữ liệu bảng size

| Trường dữ liệu | Ý nghĩa |
|---|---|
| `chart_id` | ID bảng size. |
| `chart_name` | Tên bảng size. |
| `product_code` | Mã sản phẩm áp dụng bảng size. |
| `chart_source` | Nguồn bảng size: sản phẩm hoặc danh mục. |
| `size` | Tên kích thước S, M, L, XL. |
| `chest` | Giới hạn vòng ngực. |
| `waist` | Giới hạn vòng eo. |
| `hip` | Giới hạn vòng mông. |
| `required_fields` | Các số đo bắt buộc để tính size. |

#### c. Dữ liệu số đo khách hàng

| Trường dữ liệu | Ý nghĩa |
|---|---|
| `height` | Chiều cao. |
| `weight` | Cân nặng. |
| `chest` | Vòng ngực. |
| `waist` | Vòng eo. |
| `hip` | Vòng mông. |

#### d. Kết quả tư vấn size

Backend cần cung cấp kết quả từ Size Rule Engine hoặc bảng size đã chuẩn hóa để xác định:

- `recommended_size`: Size đề xuất.
- `rule_applied`: Quy tắc tính size.
- `measurements_used`: Các số đo đã sử dụng.
- `size_chart`: Bảng size được áp dụng.
- `chart_source`: Nguồn bảng size.
- `in_stock`: Tình trạng tồn kho của lựa chọn tương ứng.

Nếu số đo nằm ngoài bảng size, kết quả `recommended_size` phải là `null`, không tự chọn size gần nhất.

### 2.4. Dữ liệu cần thiết cho Task 11 – AI Quotation & Order Assistant

#### a. Dữ liệu sản phẩm và báo giá

| Trường dữ liệu | Ý nghĩa |
|---|---|
| `product_id` | ID sản phẩm trong Backend. |
| `product_code` | Mã sản phẩm. |
| `product_name` | Tên sản phẩm. |
| `variant_id` | ID biến thể. |
| `sku` | Mã SKU biến thể. |
| `color` | Màu sắc được chọn. |
| `size` | Kích thước được chọn. |
| `quantity` | Số lượng đặt mua. |
| `unit_price` | Đơn giá. |
| `discount` | Giá trị giảm giá nếu có. |
| `promotion_id` | Mã chương trình khuyến mãi nếu có. |
| `in_stock` | Tình trạng tồn kho. |

#### b. Dữ liệu tính toán đơn hàng

| Trường dữ liệu | Ý nghĩa |
|---|---|
| `subtotal` | Tổng tiền hàng. |
| `discount_amount` | Số tiền được giảm. |
| `shipping_fee` | Phí vận chuyển. |
| `total` | Tổng thanh toán. |
| `currency` | Đơn vị tiền tệ. |
| `order_id` | Mã đơn hàng. |
| `status` | Trạng thái đơn hàng. |
| `hold_minutes` | Thời gian giữ đơn nếu có. |
| `expires_at` | Thời điểm hết hạn đơn nháp nếu có. |

#### c. Dữ liệu khách hàng và giao hàng

Các thông tin cần xem xét bổ sung:

- `customer_id`: Mã khách hàng.
- `customer_name`: Tên người nhận.
- `phone`: Số điện thoại.
- `address`: Địa chỉ giao hàng.
- `payment_method`: Phương thức thanh toán.
- `shipping_method`: Phương thức vận chuyển.

Các trường này chỉ cần cung cấp khi quy trình tạo đơn hàng thực tế yêu cầu. Thông tin cá nhân cần được bảo vệ và không truyền dư thừa sang AI Service.

### 2.5. Tổng hợp dữ liệu theo từng Task

| Nhóm dữ liệu | Task 9 | Task 10 | Task 11 |
|---|---|---|---|
| Thông tin sản phẩm | Cần | Cần | Cần |
| Giá sản phẩm | Cần | Cần | Cần |
| Màu sắc và size | Cần | Cần | Cần |
| Tồn kho | Cần | Cần | Cần |
| Biến thể sản phẩm | Cần | Cần | Cần |
| Bảng size | Không bắt buộc | Cần | Không bắt buộc |
| Số đo khách hàng | Không bắt buộc | Cần | Không bắt buộc |
| Chính sách khách hàng | Cần | Không bắt buộc | Có thể cần |
| Khuyến mãi | Có thể cần | Không bắt buộc | Cần |
| Số lượng đặt mua | Không bắt buộc | Không bắt buộc | Cần |
| Phí vận chuyển | Không bắt buộc | Không bắt buộc | Cần |
| Thông tin đơn hàng | Không bắt buộc | Không bắt buộc | Cần |

### 2.6. Đối chiếu với cấu trúc AI Service hiện tại

Qua kiểm tra `app/schemas.py`, AI Service đã có mô hình `RequestContext` để tiếp nhận dữ liệu từ NestJS.

| Trường trong RequestContext | Chức năng |
|---|---|
| `product` | Tiếp nhận một sản phẩm đã xác thực. |
| `products` | Tiếp nhận danh sách sản phẩm. |
| `size_recommendation` | Tiếp nhận kết quả tư vấn size. |
| `policies` | Tiếp nhận nội dung chính sách. |
| `draft_order` | Tiếp nhận thông tin đơn hàng nháp. |
| `channel` | Xác định kênh hội thoại. |

Một số mô hình dữ liệu đã được định nghĩa:

- `VerifiedProduct`: Thông tin sản phẩm, giá, tồn kho, màu sắc và size.
- `SizeRecommendation`: Kết quả tư vấn kích cỡ.
- `PolicyChunk`: Nội dung chính sách.
- `DraftOrder`: Thông tin đơn hàng nháp.

**Đánh giá:**

- AI Service đã có cấu trúc tiếp nhận phần lớn dữ liệu nghiệp vụ cần thiết.
- Chưa có đầy đủ các trường chuyên biệt cho khuyến mãi, phí vận chuyển, thông tin biến thể và dữ liệu khách hàng.
- Chưa xác nhận cấu trúc dữ liệu thực tế từ NestJS có tương thích hoàn toàn với các mô hình trên hay không.
- Dữ liệu mẫu trong các module Task 9–11 chưa thể thay thế dữ liệu kinh doanh thực tế.

### 2.7. Những nội dung cần phối hợp với nhóm Web

| STT | Nội dung cần xác nhận | Mục đích |
|---|---|---|
| 1 | Cấu trúc dữ liệu sản phẩm thực tế | Đảm bảo tương thích với `VerifiedProduct`. |
| 2 | Cách quản lý biến thể sản phẩm | Xác định chính xác màu và size. |
| 3 | Nguồn dữ liệu bảng size | Xác định bảng size theo sản phẩm hoặc danh mục. |
| 4 | Cách trả về kết quả tính size | Thống nhất với `SizeRecommendation`. |
| 5 | Dữ liệu khuyến mãi | Phục vụ báo giá chính xác. |
| 6 | Cách tính phí vận chuyển | Đảm bảo tổng thanh toán chính xác. |
| 7 | Cấu trúc đơn hàng nháp | Tương thích với `DraftOrder`. |
| 8 | Cách kiểm tra tồn kho | Tránh báo sai tình trạng sản phẩm. |

---

## 3. Xác định cách xác thực bằng Service Account

### 3.1. Mục tiêu xác thực

Thiết lập cơ chế xác thực giữa Web Backend (NestJS) và AI Service (FastAPI), bảo đảm chỉ Backend được cấp quyền mới có thể gửi yêu cầu đến API xử lý AI.

### 3.2. Cơ chế xác thực hiện có trong AI Service

Qua kiểm tra source code, AI Service đã có cơ chế xác thực bằng `X-Service-Key`.

- Biến cấu hình: `AI_SERVICE_KEY`.
- Header xác thực: `X-Service-Key`.
- API áp dụng xác thực: `POST /v1/ai/orchestrate`.
- AI Service lấy khóa từ cấu hình `AI_SERVICE_KEY` để kiểm tra khóa do Backend gửi lên.
- Nếu khóa không hợp lệ, AI Service trả về HTTP 401 với mã lỗi `INVALID_SERVICE_KEY`.
- Cơ chế kiểm tra khóa được triển khai trong `app/main.py`, sử dụng `compare_digest` để so sánh giá trị khóa.

### 3.3. Phương thức cấu hình

Trong file `.env.example`, dự án đã khai báo:

```env
AI_SERVICE_KEY=
```

Khi triển khai thực tế, cần tạo khóa bí mật và cấu hình cùng một giá trị ở hai phía:

| Thành phần | Cấu hình |
|---|---|
| NestJS Backend | Lưu khóa bí mật để gửi khi gọi AI Service. |
| AI Service | Lưu khóa tại biến môi trường `AI_SERVICE_KEY`. |
| Request Header | Gửi khóa thông qua `X-Service-Key`. |

**Ví dụ request header:**

```http
Content-Type: application/json
X-Service-Key: <SERVICE_SECRET_KEY>
```

### 3.4. Luồng xác thực dự kiến

1. NestJS Backend tiếp nhận yêu cầu từ Frontend.
2. Backend sử dụng khóa Service Account đã được cấu hình.
3. Backend gửi request đến `POST /v1/ai/orchestrate` kèm header `X-Service-Key`.
4. AI Service nhận request và kiểm tra khóa.
5. Nếu khóa hợp lệ, AI Service tiếp tục xử lý yêu cầu.
6. Nếu khóa không hợp lệ, AI Service từ chối request và trả về HTTP 401.

### 3.5. Những điểm cần phối hợp với nhóm Web

- Thống nhất cơ chế lưu trữ và quản lý khóa Service Account giữa NestJS và AI Service.
- Xác nhận phía NestJS có hỗ trợ gửi header `X-Service-Key` khi gọi AI Service hay chưa.
- Thống nhất cách cấu hình biến môi trường ở môi trường Development, Testing và Production.
- Đảm bảo khóa không được gửi trực tiếp từ Frontend đến AI Service.
- Sử dụng HTTPS khi giao tiếp qua mạng và có phương án thay đổi khóa khi cần thiết.

### 3.6. Đánh giá hiện trạng

| Nội dung | Kết quả |
|---|---|
| AI Service có biến cấu hình `AI_SERVICE_KEY` | Đã có |
| AI Service hỗ trợ nhận `X-Service-Key` | Đã có |
| API `/v1/ai/orchestrate` có kiểm tra khóa | Đã có |
| Trả lỗi khi khóa không hợp lệ | Đã có |
| NestJS đã cấu hình và gửi khóa thực tế | Chưa xác nhận |
| Hai bên đã thống nhất khóa và quy trình quản lý khóa | Chưa xác nhận |

---

## 4. Đề xuất cách xử lý Timeout và lỗi kết nối

### 4.1. Mục tiêu

Đề xuất phương án xử lý khi quá trình giao tiếp giữa NestJS Backend và AI Service gặp tình trạng quá thời gian chờ (Timeout), mất kết nối hoặc AI Service không phản hồi.

Mục tiêu là hạn chế ảnh hưởng đến trải nghiệm người dùng, tránh gửi yêu cầu lặp ngoài ý muốn và bảo đảm hệ thống có thể ghi nhận lỗi để kiểm tra.

### 4.2. Hiện trạng xử lý Timeout và lỗi kết nối trong AI Service

Qua rà soát source code dự án, ghi nhận:

- Biến `LLM_TIMEOUT_SECONDS` quy định thời gian chờ cho mỗi lần gọi LLM, mặc định là 8 giây.
- Biến `LLM_RETRIES` quy định số lần thử lại; cấu hình hiện tại mặc định là 0.
- AI Service có cơ chế retry với một số lỗi từ nhà cung cấp LLM như HTTP 429, 500, 502, 503 và 504.
- Có cơ chế Backoff để giãn thời gian giữa các lần thử lại.
- Có Circuit Breaker để hạn chế tiếp tục gọi đến nhà cung cấp LLM khi dịch vụ đang gặp lỗi liên tục.
- Khi NestJS ngắt kết nối trước khi AI Service hoàn thành xử lý, AI Service có cơ chế nhận biết và hủy tác vụ đang chạy.
- Lỗi LLM hoặc Timeout có thể được xử lý bằng phản hồi dự phòng với `status = fallback` và mã lỗi tương ứng, thay vì mặc định trả HTTP 503.

Các mã lỗi dự phòng được ghi nhận trong tài liệu dự án:

| Mã lỗi | Ý nghĩa |
|---|---|
| `LLM_TIMEOUT` | Nhà cung cấp LLM phản hồi quá thời gian quy định. |
| `LLM_RATE_LIMITED` | Nhà cung cấp giới hạn số lượng yêu cầu. |
| `LLM_UPSTREAM_ERROR` | Nhà cung cấp LLM gặp lỗi. |
| `LLM_CIRCUIT_OPEN` | Circuit Breaker đang ngăn yêu cầu đến nhà cung cấp. |
| `CLIENT_DISCONNECTED` | Backend đã ngắt kết nối trước khi AI Service trả kết quả. |
| `INTERNAL_ERROR` | AI Service gặp lỗi nội bộ không dự kiến. |

### 4.3. Phương án xử lý Timeout

Đề xuất thống nhất thời gian chờ giữa hai dịch vụ theo nguyên tắc: thời gian chờ của NestJS phải lớn hơn thời gian xử lý tối đa dự kiến của AI Service.

| Thành phần | Cấu hình / Đề xuất |
|---|---|
| AI Service gọi LLM | Hiện tại mặc định 8 giây/lần gọi. |
| AI Service retry | Hiện tại mặc định 0 lần. |
| NestJS HTTP Client | Đề xuất timeout khoảng 30 giây. |
| AI Service | Trả phản hồi dự phòng khi LLM Timeout nếu có thể xử lý an toàn. |

### 4.4. Phương án xử lý lỗi kết nối

Khi NestJS gọi AI Service nhưng không thể kết nối, đề xuất:

- Kiểm tra trạng thái AI Service thông qua API `GET /health`.
- Kiểm tra cấu hình địa chỉ kết nối, cổng và network giữa hai container Docker.
- Ghi nhận lỗi kết nối cùng `request_id` để thuận tiện truy vết.
- Không tiếp tục gửi yêu cầu liên tục khi AI Service đang không khả dụng.
- Trả thông báo phù hợp cho Frontend, tránh hiển thị lỗi kỹ thuật trực tiếp cho khách hàng.
- Chỉ cho phép thử lại đối với những lỗi được xác định là có thể phục hồi.

### 4.5. Phương án Retry và tránh xử lý trùng yêu cầu

Khi xảy ra Timeout hoặc mất kết nối, cần phân biệt giữa hai trường hợp:

- **Yêu cầu chưa được AI Service tiếp nhận:** Có thể cho phép Backend thử gửi lại sau một khoảng thời gian ngắn.
- **Yêu cầu đã được tiếp nhận nhưng Backend không nhận được phản hồi:** Không nên tự động gửi lại các thao tác có khả năng tạo đơn nháp hoặc thay đổi trạng thái nếu chưa có cơ chế chống xử lý trùng.

Đề xuất:

- Sử dụng `request_id` để nhận diện và truy vết từng yêu cầu.
- Backend quản lý trạng thái yêu cầu và kiểm soát việc gửi lại.
- Giới hạn số lần retry, sử dụng Backoff giữa các lần thử.
- Với thao tác tạo đơn nháp, cần có cơ chế idempotency hoặc kiểm tra trạng thái trước khi thực hiện lại.

### 4.6. Những nội dung cần phối hợp với nhóm Web

| Nội dung | Yêu cầu phối hợp |
|---|---|
| Timeout | Thống nhất thời gian chờ HTTP Client phía NestJS. |
| Kết nối | Xác nhận địa chỉ, cổng và Docker Network giữa hai dịch vụ. |
| Retry | Thống nhất số lần thử lại và khoảng thời gian chờ. |
| Request ID | Bảo đảm truyền và ghi nhận `request_id` xuyên suốt hai dịch vụ. |
| Lỗi kết nối | Thống nhất cách Backend xử lý khi AI Service không phản hồi. |
| Đơn nháp | Thống nhất cơ chế chống tạo đơn trùng khi gửi lại yêu cầu. |
| Health Check | Thống nhất cách NestJS kiểm tra trạng thái hoạt động của AI Service. |

### 4.7. Đánh giá hiện trạng

| Nội dung | Kết quả |
|---|---|
| Cấu hình Timeout khi gọi LLM | Đã có |
| Cơ chế Retry và Backoff | Đã có trong LLM Client |
| Circuit Breaker | Đã có |
| Nhận biết khi Backend ngắt kết nối | Đã có |
| Phản hồi dự phòng khi LLM Timeout | Đã có |
| Timeout HTTP Client phía NestJS | Chưa xác nhận |
| Cơ chế retry khi NestJS gọi AI Service | Chưa xác nhận |
| Cơ chế chống xử lý trùng khi tạo đơn nháp | Cần thống nhất |
| Kiểm thử lỗi kết nối thực tế giữa hai dịch vụ | Chưa thực hiện |

---

## 5. Xác định cách xử lý khi Backend không trả dữ liệu hoặc trả dữ liệu không hợp lệ

### 5.1. Mục tiêu

Xác định cách AI Service xử lý khi dữ liệu do Web Backend cung cấp bị thiếu, không đầy đủ, không đúng định dạng hoặc không hợp lệ.

Mục tiêu là tránh để AI tự suy đoán thông tin sản phẩm, giá bán, tồn kho, kích thước và đơn hàng khi chưa có dữ liệu xác thực.

### 5.2. Nguyên tắc xử lý dữ liệu

Trong quá trình tích hợp, cần tuân thủ các nguyên tắc:

- NestJS Backend là nguồn dữ liệu nghiệp vụ chính thức (Source of Truth).
- AI Service chỉ sử dụng dữ liệu đã được Backend cung cấp và xác thực.
- Không tự tạo giá bán, số lượng tồn kho, khuyến mãi hoặc thông tin size khi dữ liệu bị thiếu.
- Nếu thiếu thông tin từ khách hàng, AI yêu cầu khách hàng bổ sung.
- Nếu thiếu dữ liệu nghiệp vụ từ Backend, AI yêu cầu Backend truy xuất và cung cấp dữ liệu.
- Nếu dữ liệu không hợp lệ, không sử dụng dữ liệu đó để đưa ra kết quả tư vấn hoặc báo giá.

### 5.3. Các trường hợp dữ liệu cần xử lý

| Trường hợp | Ví dụ | Hướng xử lý |
|---|---|---|
| Thiếu thông tin sản phẩm | Không có mã sản phẩm | Yêu cầu khách hàng cung cấp mã hoặc tên sản phẩm. |
| Không tìm thấy sản phẩm | Mã sản phẩm không tồn tại | Thông báo không tìm thấy sản phẩm, không tự tạo thông tin. |
| Thiếu giá bán | Backend không trả về giá | Không đưa ra báo giá; yêu cầu Backend bổ sung dữ liệu. |
| Thiếu tồn kho | Không có thông tin tồn kho | Không khẳng định sản phẩm còn hàng. |
| Thiếu bảng size | Backend không cung cấp bảng size | Không tự đề xuất size; yêu cầu bổ sung dữ liệu. |
| Thiếu số đo khách hàng | Chưa có vòng ngực hoặc vòng eo cần thiết | Yêu cầu khách hàng cung cấp số đo còn thiếu. |
| Dữ liệu size không hợp lệ | Số đo sai định dạng hoặc không hợp lý | Yêu cầu khách hàng kiểm tra và nhập lại. |
| Thiếu thông tin biến thể | Không xác định được màu hoặc size tương ứng | Yêu cầu kiểm tra lại biến thể. |
| Thiếu dữ liệu tính giá | Chưa có đơn giá hoặc phí vận chuyển cần thiết | Chưa xác nhận tổng tiền. |
| Dữ liệu đơn hàng không hợp lệ | Số lượng không hợp lệ hoặc biến thể không tồn tại | Từ chối tạo đơn nháp và yêu cầu kiểm tra lại. |

### 5.4. Cơ chế xử lý hiện có trong AI Service

Qua rà soát source code, ghi nhận một số cơ chế:

- `app/schemas.py` sử dụng Pydantic để định nghĩa cấu trúc dữ liệu Request và Response, đồng thời kiểm tra một số trường bắt buộc như `request_id`, `conversation_id` và `message`.
- `RequestContext` cho phép tiếp nhận dữ liệu nghiệp vụ từ Backend như `product`, `products`, `size_recommendation`, `policies` và `draft_order`.

Status đã có các trạng thái:

| Status | Ý nghĩa |
|---|---|
| `success` | Xử lý thành công. |
| `need_more_info` | Cần khách hàng bổ sung thông tin. |
| `need_backend_data` | Cần Backend cung cấp dữ liệu nghiệp vụ. |
| `fallback` | Sử dụng phản hồi dự phòng khi gặp lỗi. |
| `error` | Lỗi trong quá trình xử lý request. |

- `app/pipeline.py` kiểm tra các trường thông tin cần thiết trước khi xử lý yêu cầu tư vấn size, tra cứu sản phẩm và tạo đơn hàng.
- Khi thiếu dữ liệu nghiệp vụ, AI Service có thể trả về `tool_calls` để NestJS thực hiện truy xuất dữ liệu và gửi lại trong `RequestContext`.

### 5.5. Phương án xử lý dữ liệu thiếu hoặc không hợp lệ khi tích hợp

Đề xuất thống nhất quy trình xử lý như sau:

1. NestJS truy vấn dữ liệu từ cơ sở dữ liệu hoặc các module nghiệp vụ.
2. Backend kiểm tra tính đầy đủ và hợp lệ của dữ liệu trước khi gửi sang AI Service.
3. AI Service tiếp nhận request và kiểm tra các trường dữ liệu cần thiết.
4. Nếu thiếu thông tin khách hàng, AI trả về `need_more_info` và danh sách `missing_fields`.
5. Nếu thiếu dữ liệu nghiệp vụ, AI trả về `need_backend_data` cùng `tool_calls` để Backend thực hiện truy xuất.
6. Nếu dữ liệu không hợp lệ, Backend hoặc AI Service trả về lỗi tương ứng, không tiếp tục xử lý nghiệp vụ dựa trên dữ liệu sai.
7. Sau khi dữ liệu được bổ sung và xác thực, Backend gửi lại request để AI Service tiếp tục xử lý.

### 5.6. Những nội dung cần phối hợp với nhóm Web

| Nội dung | Yêu cầu phối hợp |
|---|---|
| Dữ liệu sản phẩm | Thống nhất các trường bắt buộc khi trả về thông tin sản phẩm. |
| Giá bán | Xác định cách xử lý khi sản phẩm chưa có giá hoặc giá không hợp lệ. |
| Tồn kho | Thống nhất cách biểu diễn trạng thái tồn kho chưa xác định, còn hàng và hết hàng. |
| Bảng size | Xác định cách phản hồi khi sản phẩm chưa có bảng size hoặc thiếu thông số. |
| Biến thể | Kiểm tra tính hợp lệ của mã SKU, màu sắc và kích thước. |
| Báo giá | Thống nhất các trường bắt buộc để tính tổng tiền chính xác. |
| Đơn hàng nháp | Kiểm tra dữ liệu trước khi tạo đơn và tránh tạo đơn khi thông tin chưa đầy đủ. |
| Mã lỗi | Thống nhất cấu trúc lỗi và mã lỗi giữa NestJS và AI Service. |

### 5.7. Đánh giá hiện trạng

| Nội dung | Kết quả |
|---|---|
| Kiểm tra một số trường bắt buộc của Request | Đã có |
| Kiểm tra dữ liệu đầu vào bằng Pydantic | Đã có |
| Phân biệt thiếu thông tin khách hàng và thiếu dữ liệu Backend | Đã có |
| Trả về danh sách `missing_fields` | Đã có |
| Hỗ trợ `tool_calls` khi thiếu dữ liệu nghiệp vụ | Đã có trong luồng xử lý |
| Kiểm tra một số điều kiện về sản phẩm, size và đơn hàng | Đã có |
| Backend kiểm tra dữ liệu trước khi gửi sang AI Service | Chưa xác nhận |
| Quy ước chung về dữ liệu thiếu và dữ liệu không hợp lệ giữa hai bên | Cần thống nhất |
| Kiểm thử các trường hợp dữ liệu Backend bị thiếu hoặc sai | Chưa thực hiện trong môi trường tích hợp thực tế |

---

## 6. Kết luận

Qua rà soát source code AI Service, hệ thống đã có các cấu trúc dữ liệu, chức năng nghiệp vụ và một số cơ chế hỗ trợ cho quá trình tích hợp với Web Backend.

Tuy nhiên, chưa có bằng chứng cho thấy AI Service đã thực sự kết nối và gọi các API HTTP tương ứng từ NestJS Backend. Các endpoint, phương thức HTTP, cấu trúc dữ liệu thực tế và cơ chế phối hợp giữa hai dịch vụ vẫn cần được nhóm Web xác nhận.

Các nội dung trong tài liệu này là cơ sở chuẩn bị tích hợp, không đồng nghĩa với việc toàn bộ chức năng đã được tích hợp và kiểm thử thành công trên môi trường thực tế.

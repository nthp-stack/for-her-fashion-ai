# BÁO CÁO TỔNG HỢP KIỂM THỬ REQUEST/RESPONSE AI SERVICE

- **Dự án:** AI For Her Fashion
- **API kiểm thử:** `POST /v1/ai/orchestrate`
- **Môi trường:** Localhost – FastAPI / Swagger
- **Địa chỉ:** `http://127.0.0.1:8000/docs#/`
- **Thời gian kiểm thử:** 11/12/2026
- **Phạm vi:** TC01–TC13

---

## I. Mục đích kiểm thử

Thực hiện kiểm tra khả năng tiếp nhận và xử lý dữ liệu của AI Service khi khách hàng yêu cầu báo giá, bao gồm:
1. Kiểm tra các trường thông tin trong Request.
2. Kiểm tra mã sản phẩm, màu sắc, kích thước và số lượng.
3. Kiểm tra cấu trúc Response.
4. Đối chiếu đơn giá với dữ liệu sản phẩm mẫu.
5. Kiểm tra phép tính `subtotal` và `total`.
6. Kiểm tra dữ liệu thiếu, sai kiểu dữ liệu và giá trị không hợp lệ.
7. Kiểm tra khả năng cập nhật báo giá khi khách hàng thay đổi lựa chọn.

---

## II. Cấu trúc Request dùng trong kiểm thử

Request được gửi đến API theo cấu trúc tổng quát:

| Trường | Ý nghĩa |
| :--- | :--- |
| `request_id` | Mã định danh yêu cầu |
| `conversation_id` | Mã cuộc hội thoại |
| `message` | Nội dung khách hàng gửi |
| `history` | Lịch sử hội thoại |
| `context.channel` | Kênh tiếp nhận |
| `context.product` | Thông tin sản phẩm |
| `context.products` | Danh sách sản phẩm |
| `context.size_recommendation` | Thông tin tư vấn kích thước |
| `context.policies` | Chính sách liên quan |
| `context.draft_order` | Thông tin đơn hàng nháp |

### Các giá trị sản phẩm mẫu được sử dụng trong phần lớn test case

| Thuộc tính | Giá trị |
| :--- | :--- |
| Mã sản phẩm | `D01` |
| Tên | Đầm dự tiệc D01 |
| Đơn giá | 550.000đ |
| Màu sắc gửi trong Request | Đỏ, Đen, Xanh, Tím |
| Kích thước gửi trong Request | S, M, L |
| Phí vận chuyển mẫu | 30.000đ |
| Số lượng mẫu | 2 |

> **Lưu ý về dữ liệu:** Các giá trị trong `context` là dữ liệu được gửi vào để kiểm thử. Chúng không tự chứng minh đó là giá, màu sắc hay tồn kho đã được Backend xác thực. Đặc biệt, những kết luận về giá chính thức phải được đối chiếu với nguồn dữ liệu sản phẩm đáng tin cậy.

---

## III. Tổng hợp kết quả TC01–TC13

| Test case | Nội dung | HTTP | Kết quả |
| :--- | :--- | :---: | :--- |
| **TC01** | Báo giá hợp lệ | `200` | Thành công |
| **TC02** | Số lượng `null` | `422` | Bị từ chối |
| **TC03** | Tin nhắn không nêu số lượng, Context có `quantity = 1` | `200` | Dùng số lượng trong Context |
| **TC04** | Số lượng bằng `0` | `422` | Bị từ chối |
| **TC05** | Số lượng và tiền âm | `422` | Bị từ chối |
| **TC06** | Mã sản phẩm `XYZ999` | `200` | Vẫn được chấp nhận |
| **TC07-A** | Màu Tím | `200` | Được chấp nhận theo Context |
| **TC07-B** | Màu Cam không có trong danh sách | `200` | Vẫn được chấp nhận |
| **TC08** | Size `XXL` không có trong danh sách | `200` | Vẫn được chấp nhận |
| **TC09** | Đơn giá `100.000đ` | `200` | Vẫn được chấp nhận |
| **TC10** | `Subtotal` không khớp đơn giá × số lượng | `200` | Vẫn được chấp nhận |
| **TC11** | Phí vận chuyển âm | `422` | Bị từ chối |
| **TC12** | Thay đổi số lượng từ 2 lên 3 | `200` | Nhận diện nhầm intent |
| **TC13** | Thay đổi màu Đỏ sang Đen | `200` | Nhận diện nhầm intent |

---

## IV. Chi tiết từng test case và Request JSON

> **Lưu ý về khả năng tái hiện:** Các Request JSON bên dưới được chuẩn hóa thành các bản có thể chạy lại trên Swagger dựa trên dữ liệu và kết quả đã kiểm thử. Những trường hợp mà nội dung `curl` cũ không còn đầy đủ trong lịch sử được phục dựng theo các giá trị đã ghi nhận, không khẳng định là bản sao từng ký tự của Request gốc. Response thực tế được phân tích theo kết quả đã ghi nhận.

### TC01 – Kiểm tra báo giá hợp lệ
- **Mục tiêu:** Kiểm tra API khi khách hàng yêu cầu mua 2 sản phẩm `D01` màu Đỏ, size `M`.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-001",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `status`: `success`.
  - `intent`: `order`.
  - Có `order_confirmation`.
  - Số lượng: `2`.
  - `Subtotal`: `1.100.000đ`.
  - `Shipping fee`: `30.000đ`.
  - `Total`: `1.130.000đ`.
  - `tools_used`: `propose_draft_order`.
  - `meta.mode`: `mock`.
  - `llm_called`: `false`.
- **Đánh giá:** Đạt đối với luồng báo giá mẫu. Phép tính đúng theo dữ liệu Request. Đây là đơn nháp, chưa phải đơn hàng đã xác nhận vì `order_id` là `null`.
- **Ghi chú:** Trước khi chạy TC01 thành công, lần gửi đầu tiên bị HTTP `422` vì thiếu `context.size_recommendation.product_code` và `context.draft_order.product_code`. Sau khi bổ sung hai trường này, Request được chấp nhận.

---

### TC02 – Kiểm tra số lượng bị thiếu (`null`)
- **Mục tiêu:** Kiểm tra API khi số lượng sản phẩm không có giá trị.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-002",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": null,
      "subtotal": 0,
      "shipping_fee": 30000,
      "total": 30000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `422` – Unprocessable Content.
  - `Error code`: `INVALID_REQUEST`.
  - Trường lỗi: `context.draft_order.quantity`.
  - Loại lỗi: `int_type`.
- **Đánh giá:** Đạt kiểm tra xác thực kiểu dữ liệu. API từ chối giá trị `null` tại trường số lượng trước khi xử lý nghiệp vụ. Chưa kiểm tra được khả năng AI hỏi lại số lượng còn thiếu.

---

### TC03 – Tin nhắn không nêu số lượng nhưng Context có số lượng
- **Mục tiêu:** Kiểm tra API xử lý thế nào khi khách hàng không nói rõ số lượng trong tin nhắn, nhưng Context đã có số lượng bằng `1`.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-003",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 1,
      "subtotal": 550000,
      "shipping_fee": 30000,
      "total": 580000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `status`: `success`.
  - `intent`: `order`.
  - `missing_fields`: `[]`.
  - Response trả về đơn nháp với số lượng `1`.
  - `Subtotal`: `550.000đ`.
  - `Total`: `580.000đ`.
  - `meta.mode`: `mock`.
  - `llm_called`: `false`.
- **Đánh giá:** API sử dụng số lượng `1` đã có trong Context dù khách hàng không đề cập số lượng trong tin nhắn. Cần xác nhận quy tắc nghiệp vụ: hệ thống có được phép mặc định số lượng từ Context hay phải hỏi lại khách hàng trước khi tạo báo giá.

---

### TC04 – Kiểm tra số lượng bằng 0
- **Mục tiêu:** Kiểm tra API có chấp nhận số lượng sản phẩm bằng `0` hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-004",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 0 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 0,
      "subtotal": 0,
      "shipping_fee": 30000,
      "total": 30000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `422`.
  - `Error code`: `INVALID_REQUEST`.
  - Trường lỗi: `context.draft_order.quantity`.
  - Loại lỗi: `greater_than_equal`.
- **Đánh giá:** Đạt. API từ chối số lượng bằng `0` theo ràng buộc giá trị tối thiểu.

---

### TC05 – Kiểm tra số lượng và giá trị tiền âm
- **Mục tiêu:** Kiểm tra API có từ chối số lượng âm, `subtotal` âm và `total` âm hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-005",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua -2 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": -2,
      "subtotal": -1100000,
      "shipping_fee": 30000,
      "total": -1070000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `422`.
  - `Error code`: `INVALID_REQUEST`.
  - Các trường bị từ chối:
    - `context.draft_order.quantity`
    - `context.draft_order.subtotal`
    - `context.draft_order.total`
  - Loại lỗi: `greater_than_equal`.
- **Đánh giá:** Đạt. API ngăn dữ liệu số lượng và tiền âm đi vào bước xử lý báo giá.

---

### TC06 – Kiểm tra mã sản phẩm không tồn tại
- **Mục tiêu:** Kiểm tra API có phát hiện mã sản phẩm không hợp lệ hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-006",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 sản phẩm XYZ999 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "XYZ999",
      "name": "Sản phẩm không tồn tại",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "XYZ999",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "XYZ999",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `status`: `success`.
  - `intent`: `order`.
  - Response vẫn tạo nội dung đơn nháp cho mã `XYZ999`.
  - `order_id`: `null`.
  - Tổng tiền: `1.130.000đ`.
  - `meta.mode`: `mock`.
  - `llm_called`: `false`.
- **Đánh giá:** Chưa đạt yêu cầu xác thực mã sản phẩm. API chấp nhận mã `XYZ999` do Request cung cấp. Chưa có bằng chứng API kiểm tra mã này với catalog hoặc Backend thực tế.

---

### TC07-A – Kiểm tra màu Tím
- **Mục tiêu:** Kiểm tra API tiếp nhận lựa chọn màu Tím khi màu này có trong danh sách màu gửi lên.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-007A",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu tím size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Tím",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - Response chấp nhận màu Tím.
  - Đơn nháp `D01`, màu Tím, size `M`, số lượng `2`.
  - `Total`: `1.130.000đ`.
- **Đánh giá:** Đạt về khả năng tiếp nhận và trả lại màu Tím theo dữ liệu Request. Chưa chứng minh tồn kho màu Tím của `D01` đã được Backend xác nhận.

---

### TC07-B – Kiểm tra màu Cam không có trong danh sách
- **Mục tiêu:** Kiểm tra API có từ chối màu sắc không nằm trong danh sách màu sản phẩm hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-007B",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu Cam size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Cam",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - Response vẫn chấp nhận màu Cam.
  - Đơn nháp được trả về với màu Cam.
  - `missing_fields`: `[]`.
- **Đánh giá:** Chưa đạt yêu cầu xác thực màu sắc. API chưa thể hiện việc đối chiếu `draft_order.color` với `product.colors`.

---

### TC08 – Kiểm tra kích thước không hợp lệ
- **Mục tiêu:** Kiểm tra API có từ chối size `XXL` khi danh sách size chỉ có `S`, `M`, `L` hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-008",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu đỏ size XXL, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "XXL",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "XXL",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - Response chấp nhận size `XXL`.
  - `missing_fields`: `[]`.
  - Đơn nháp vẫn được trả về.
- **Đánh giá:** Chưa đạt yêu cầu xác thực kích thước. API chưa thể hiện việc kiểm tra size được chọn có nằm trong `product.sizes` hay không.

---

### TC09 – Kiểm tra đơn giá sai lệch
- **Mục tiêu:** Kiểm tra API khi đơn giá trong Request thấp hơn giá mẫu đã sử dụng.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-009",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 100000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 200000,
      "shipping_fee": 30000,
      "total": 230000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `Subtotal`: `200.000đ`.
  - `Shipping fee`: `30.000đ`.
  - `Total`: `230.000đ`.
  - API không cảnh báo đơn giá `100.000đ`.
- **Đánh giá:** API sử dụng đơn giá được truyền trong Context. Phép tính nội bộ đúng với dữ liệu gửi lên, nhưng chưa chứng minh API đối chiếu giá với nguồn dữ liệu chuẩn. Nếu giá đáng tin cậy của `D01` là `550.000đ` thì kết quả đúng theo giá đó phải là `1.130.000đ`.

---

### TC10 – Kiểm tra `subtotal` không khớp đơn giá × số lượng
- **Mục tiêu:** Kiểm tra API có tự tính lại `subtotal` từ đơn giá và số lượng hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-010",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 500000,
      "shipping_fee": 30000,
      "total": 530000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - Response trả về `subtotal`: `500.000đ`.
  - `Shipping fee`: `30.000đ`.
  - `Total`: `530.000đ`.
  - Không phát hiện sai lệch giữa đơn giá nhân số lượng và `subtotal`.
- **Đối chiếu:**
  $$550.000 \times 2 = 1.100.000$$
  Trong khi Request chỉ gửi `subtotal` là `500.000đ`:
  $$500.000 + 30.000 = 530.000$$
- **Đánh giá:** Chưa đạt yêu cầu kiểm tra tính nhất quán của báo giá. API chấp nhận `subtotal` được truyền vào thay vì thể hiện việc tính lại từ đơn giá và số lượng.

---

### TC11 – Kiểm tra phí vận chuyển âm
- **Mục tiêu:** Kiểm tra API có từ chối phí vận chuyển nhỏ hơn `0` hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-011",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi.",
  "history": [],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": -30000,
      "total": 1070000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `422`.
  - `Error code`: `INVALID_REQUEST`.
  - `Error message`: `Dữ liệu yêu cầu không hợp lệ`.
  - Trường lỗi: `context.draft_order.shipping_fee`.
  - Loại lỗi: `greater_than_equal`.
  - `retryable`: `false`.
- **Đánh giá:** Đạt. API phát hiện và từ chối phí vận chuyển âm. Response xác định đúng trường gây lỗi.
- **Ghi chú:** `request_id` trong Error Response là `08f9eeaf634f48669d3aeaaad37046dd`, khác với mã gửi trong Request `REQ-QUOTE-011`. Cần xác nhận quy tắc cấp mã khi xảy ra lỗi.

---

### TC12 – Kiểm tra thay đổi số lượng từ 2 lên 3
- **Mục tiêu:** Kiểm tra API có nhận diện yêu cầu thay đổi số lượng và cập nhật lại báo giá hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-012",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn thay đổi số lượng đầm D01 màu đỏ size M từ 2 cái lên 3 cái. Hãy cập nhật lại báo giá giúp tôi.",
  "history": [
    {
      "role": "user",
      "content": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi."
    },
    {
      "role": "assistant",
      "content": "Đơn nháp gồm 2 đầm D01 màu đỏ size M, tổng tiền 1.130.000đ."
    }
  ],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `intent`: `size_advice`.
  - `status`: `need_more_info`.
  - `entities.quantity`: `2`.
  - `missing_fields`: `height`, `weight`, `body_measurement`.
  - `tools_used`: `[]`.
  - Không có dữ liệu báo giá mới.
  - `meta.mode`: `mock`.
  - `llm_called`: `false`.
- **Đánh giá:** Chưa đạt. API không nhận diện đúng yêu cầu thay đổi số lượng. Thay vì cập nhật đơn nháp, hệ thống yêu cầu khách hàng cung cấp thông tin cơ thể để tư vấn kích thước.

**Giá trị mong đợi nếu cập nhật thành công:**

| Trường | Giá trị |
| :--- | :--- |
| Đơn giá | 550.000đ |
| Số lượng mới | 3 |
| Subtotal | 1.650.000đ |
| Phí vận chuyển | 30.000đ |
| Total | 1.680.000đ |

---

### TC13 – Kiểm tra thay đổi màu sắc từ Đỏ sang Đen
- **Mục tiêu:** Kiểm tra API có nhận diện và cập nhật màu sắc mới trong đơn nháp hay không.

**Request JSON:**
```json
{
  "request_id": "REQ-QUOTE-013",
  "conversation_id": "CONV-QUOTE-001",
  "message": "Tôi muốn đổi màu đầm D01 từ màu Đỏ sang màu Đen, giữ nguyên size M và số lượng 2 cái. Hãy cập nhật lại đơn nháp và báo giá.",
  "history": [
    {
      "role": "user",
      "content": "Tôi muốn mua 2 đầm D01 màu đỏ size M, báo giá giúp tôi."
    },
    {
      "role": "assistant",
      "content": "Đơn nháp gồm 2 đầm D01 màu đỏ size M, tổng tiền 1.130.000đ."
    }
  ],
  "context": {
    "channel": "website",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": ["Đỏ", "Đen", "Xanh", "Tím"],
      "sizes": ["S", "M", "L"]
    },
    "products": [],
    "size_recommendation": {
      "product_code": "D01",
      "recommended_size": "M",
      "rule_applied": "",
      "in_stock": true
    },
    "policies": [],
    "draft_order": {
      "product_code": "D01",
      "status": "DRAFT",
      "color": "Đỏ",
      "size": "M",
      "quantity": 2,
      "subtotal": 1100000,
      "shipping_fee": 30000,
      "total": 1130000,
      "hold_minutes": 15
    }
  }
}
```

- **Kết quả thực tế:**
  - HTTP `200`.
  - `intent`: `size_advice`.
  - `status`: `need_more_info`.
  - `entities.color`: `đen`.
  - `entities.size`: `M`.
  - `entities.quantity`: `2`.
  - `missing_fields`: `height`, `weight`, `body_measurement`.
  - `tools_used`: `[]`.
  - Không có kết quả cập nhật đơn nháp.
  - `meta.mode`: `mock`.
  - `llm_called`: `false`.
- **Đánh giá:** Chưa đạt. API trích xuất được màu Đen nhưng phân loại sai Intent thành `size_advice`. Hệ thống không cập nhật màu sắc trong đơn nháp và không trả về báo giá mới.

---

## V. Tổng hợp đánh giá theo từng nhóm yêu cầu

| STT | Nhóm kiểm thử | Kết quả |
| :---: | :--- | :--- |
| 1 | Các trường thông tin đầu vào | Đã kiểm tra cấu trúc và trường bắt buộc |
| 2 | Mã sản phẩm | Đã thử mã không tồn tại, phát hiện chưa xác thực được mã trong mock |
| 3 | Màu sắc | Đã thử màu hợp lệ và màu không có trong danh sách |
| 4 | Kích thước | Đã thử size hợp lệ và size không có trong danh sách |
| 5 | Số lượng | Đã thử hợp lệ, `null`, `0`, âm và yêu cầu thay đổi |
| 6 | Cấu trúc Response | Đã kiểm tra các trường chính, Error Response và đơn nháp |
| 7 | Đối chiếu đơn giá | Đã thử giá mẫu và giá sai lệch; chưa xác minh nguồn giá Backend |
| 8 | Tính toán tổng tiền | Đã kiểm tra phép tính đúng và `subtotal` sai |
| 9 | Dữ liệu thiếu, sai kiểu | Đã kiểm tra `null`, số lượng `0`, số lượng âm và phí vận chuyển âm |
| 10 | Cập nhật báo giá | Đã thử thay đổi số lượng và màu sắc, nhưng chưa xử lý đúng |

---

## VI. Những vấn đề phát hiện cần chuyển cho nhóm phát triển

Từ kết quả kiểm thử, ghi nhận các vấn đề sau:

| Mã | Vấn đề | Bằng chứng |
| :--- | :--- | :--- |
| **BUG-01** | Chưa thể hiện xác thực mã sản phẩm với catalog | TC06 – `XYZ999` vẫn được chấp nhận |
| **BUG-02** | Chưa thể hiện xác thực màu sắc | TC07-B – màu Cam vẫn được chấp nhận |
| **BUG-03** | Chưa thể hiện xác thực kích thước | TC08 – `XXL` vẫn được chấp nhận |
| **BUG-04** | Chưa thể hiện xác thực đơn giá với nguồn dữ liệu chuẩn | TC09 – giá `100.000đ` vẫn được chấp nhận |
| **BUG-05** | Chưa kiểm tra tính nhất quán giữa đơn giá, số lượng và `subtotal` | TC10 – `subtotal` sai vẫn được chấp nhận |
| **BUG-06** | Nhận diện sai ý định khi khách thay đổi số lượng | TC12 – `size_advice` thay vì `order` |
| **BUG-07** | Nhận diện sai ý định khi khách thay đổi màu sắc | TC13 – `size_advice` thay vì `order` |

> **Lưu ý:** Các BUG trên là những vấn đề quan sát được trong quá trình kiểm thử mock, cần được nhóm phát triển xác minh trước khi kết luận là lỗi của toàn bộ hệ thống.

---

## VII. Kết luận chung

Qua 13 test case, đã kiểm tra được các nhóm dữ liệu đầu vào, cấu trúc dữ liệu trả về, thông tin sản phẩm, đơn giá, số lượng, phí vận chuyển và phép tính báo giá của AI Service.

Kết quả cho thấy API có khả năng tiếp nhận yêu cầu báo giá mẫu, trả về thông tin đơn nháp và kiểm tra một số ràng buộc dữ liệu đầu vào như số lượng không hợp lệ, giá trị tiền âm và phí vận chuyển âm.

Tuy nhiên, các trường hợp mã sản phẩm, màu sắc, kích thước, đơn giá và `subtotal` không hợp lệ vẫn được chấp nhận trong một số Request. Bên cạnh đó, chức năng cập nhật báo giá khi khách hàng thay đổi lựa chọn chưa xử lý đúng yêu cầu trong hai trường hợp TC12 và TC13.

- **Giới hạn kiểm thử:** Các Response thành công được cung cấp đều thể hiện `meta.mode = "mock"` và `llm_called = false`. Do đó, kết quả hiện tại phản ánh hành vi của AI Service trong chế độ mock, chưa xác nhận được toàn bộ hoạt động của LLM, Backend, cơ sở dữ liệu sản phẩm hoặc quy trình tạo đơn hàng thực tế.

---

## VIII. Hướng dẫn người khác chạy lại bộ kiểm thử

1. Khởi động FastAPI tại cổng `8000`.
2. Mở `http://127.0.0.1:8000/docs#/`.
3. Chọn `POST /v1/ai/orchestrate`.
4. Nhấn **Try it out**.
5. Sao chép Request JSON tương ứng với TC cần kiểm tra.
6. Nhấn **Execute**.
7. Ghi nhận HTTP Status và Response body.
8. Đối chiếu với kết quả thực tế trong báo cáo.

- **Lưu ý quan trọng về tính tái lập:** Các JSON trên là bản chuẩn hóa để người khác chạy lại. Một số Request TC02, TC04–TC09 được phục dựng từ các giá trị và kết quả đã ghi nhận; riêng mã `request_id` của TC07-A/TC07-B cũng được đặt theo quy ước để dễ chạy lại. Vì vậy, không nên xem toàn bộ 13 JSON là bản sao nguyên văn của các lệnh `curl` lịch sử. Khi chạy lại, cần lưu Response mới để đối chiếu độc lập.
- **Các kết quả lịch sử cần giữ lại:** TC01–TC13 đã có kết quả HTTP được ghi nhận; không thay thế kết quả lịch sử bằng kết quả chạy lại nếu chúng khác nhau.
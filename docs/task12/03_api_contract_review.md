# 03 – API CONTRACT REVIEW

## TASK 12.4 – CHUẨN BỊ TÍCH HỢP WEB BACKEND

Người phụ trách: Trần Đình Thiện Nhân

## 1. Chuẩn bị cấu trúc Request/Response dự kiến

### 1.1. Mục tiêu

Xác định cấu trúc dữ liệu trao đổi giữa NestJS Web Backend và AI Service thông qua API `POST /v1/ai/orchestrate`.

Việc chuẩn bị cấu trúc Request/Response nhằm đảm bảo:

- Backend truyền được nội dung hội thoại, lịch sử và dữ liệu nghiệp vụ sang AI Service.
- AI Service có thể tiếp nhận dữ liệu sản phẩm, giá, tồn kho, kết quả tư vấn size, chính sách và đơn hàng nháp.
- AI Service phản hồi nội dung tư vấn, trạng thái xử lý và các thành phần giao diện cần hiển thị.
- Khi thiếu dữ liệu nghiệp vụ, AI Service trả về `tool_calls` để Backend thực hiện xử lý và gửi dữ liệu bổ sung.

### 1.2. Cấu trúc Request từ NestJS Backend đến AI Service

**Endpoint:**

```http
POST /v1/ai/orchestrate
Content-Type: application/json
X-Request-ID: req-task12-001
X-Service-Key: <AI_SERVICE_KEY>
```

`X-Service-Key` cần được gửi khi AI Service đã cấu hình `AI_SERVICE_KEY`.

`X-Request-ID` nếu được gửi phải khớp với `request_id` trong JSON body.

**Request Body dự kiến:**

```json
{
  "request_id": "req-task12-001",
  "conversation_id": "conversation-001",
  "message": "Cho mình hỏi đầm D01 giá bao nhiêu và còn size M không?",
  "history": [
    {
      "role": "user",
      "content": "Mình đang tìm đầm dự tiệc."
    },
    {
      "role": "assistant",
      "content": "Bạn muốn tìm mẫu đầm nào?"
    }
  ],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ],
      "url": "https://example.com/products/D01"
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

### 1.3. Giải thích các trường dữ liệu Request

| Trường | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `request_id` | String | Mã định danh cho từng yêu cầu. |
| `conversation_id` | String | Mã định danh phiên hội thoại. |
| `message` | String | Nội dung khách hàng vừa gửi. |
| `history` | Array | Lịch sử hội thoại trước đó. |
| `history.role` | String | Vai trò người gửi: `user` hoặc `assistant`. |
| `history.content` | String | Nội dung từng lượt hội thoại. |
| `context` | Object | Dữ liệu nghiệp vụ do Backend cung cấp. |
| `context.channel` | String | Kênh tiếp nhận hội thoại. |
| `context.product` | Object | Thông tin sản phẩm đang được quan tâm. |
| `context.products` | Array | Danh sách sản phẩm tìm kiếm được. |
| `context.size_recommendation` | Object | Kết quả tư vấn size từ Backend. |
| `context.policies` | Array | Các nội dung chính sách đã xác thực. |
| `context.draft_order` | Object | Thông tin đơn hàng nháp. |

### 1.4. Cấu trúc Response từ AI Service trả về Backend

AI Service sử dụng cấu trúc `OrchestrateResponse` để trả kết quả xử lý.

**Response Body dự kiến:**

```json
{
  "reply_text": "Dạ, đầm dự tiệc D01 có giá 550.000đ và hiện đang có hàng. Sản phẩm có các size S, M và L.",
  "ui_components": [
    {
      "type": "product_card",
      "data": {
        "code": "D01",
        "name": "Đầm dự tiệc D01",
        "price": 550000,
        "in_stock": true,
        "colors": [
          "Đỏ",
          "Đen",
          "Xanh"
        ],
        "sizes": [
          "S",
          "M",
          "L"
        ]
      }
    }
  ],
  "handoff": false,
  "intent": "product_info",
  "tools_used": [
    "get_product_info"
  ],
  "request_id": "req-task12-001",
  "status": "success",
  "entities": {
    "product_code": "D01"
  },
  "missing_fields": [],
  "tool_calls": [],
  "error": null,
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0
  }
}
```

### 1.5. Giải thích các trường Response

| Trường | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `reply_text` | String | Nội dung trả lời khách hàng. |
| `ui_components` | Array | Danh sách thành phần giao diện để Frontend hiển thị. |
| `handoff` | Boolean | Xác định có cần chuyển hội thoại cho nhân viên hay không. |
| `intent` | String | Nhận diện mục đích yêu cầu của khách hàng. |
| `tools_used` | Array | Danh sách công cụ đã sử dụng trong quá trình xử lý. |
| `request_id` | String / Null | Mã định danh yêu cầu. |
| `status` | String | Trạng thái xử lý của AI Service. |
| `entities` | Object | Các thông tin được trích xuất từ nội dung khách hàng. |
| `missing_fields` | Array | Những trường thông tin khách hàng còn thiếu. |
| `tool_calls` | Array | Các yêu cầu Backend thực hiện nghiệp vụ bổ sung. |
| `error` | Object / Null | Thông tin lỗi nếu có. |
| `meta` | Object / Null | Thông tin chế độ chạy, phiên bản prompt và token. |

### 1.6. Cấu trúc Tool Calls khi AI Service cần dữ liệu Backend

Trong quá trình xử lý, nếu AI Service chưa có dữ liệu nghiệp vụ đã xác thực, hệ thống trả về `status = need_backend_data` kèm `tool_calls`.

Backend đọc tên công cụ và tham số để thực hiện nghiệp vụ tương ứng, sau đó gửi kết quả vào `context` và gọi lại AI Service.

#### a. Ví dụ tra cứu thông tin sản phẩm

AI Service trả về:

```json
{
  "reply_text": "Đang kiểm tra thông tin sản phẩm D01.",
  "status": "need_backend_data",
  "intent": "product_info",
  "tool_calls": [
    {
      "name": "get_product_info",
      "parameters": {
        "product_code": "D01"
      }
    }
  ]
}
```

#### b. Ví dụ tư vấn size

```json
{
  "reply_text": "Đang kiểm tra size phù hợp với số đo của bạn.",
  "status": "need_backend_data",
  "intent": "size_advice",
  "tool_calls": [
    {
      "name": "get_size_recommendation",
      "parameters": {
        "product_code": "D01",
        "measurements": {
          "height": 160,
          "weight": 52,
          "waist": 68
        }
      }
    }
  ]
}
```

#### c. Ví dụ tạo đơn hàng nháp

```json
{
  "reply_text": "Đang kiểm tra thông tin để tạo đơn hàng nháp.",
  "status": "need_backend_data",
  "intent": "order",
  "tool_calls": [
    {
      "name": "propose_draft_order",
      "parameters": {
        "product_code": "D01",
        "color": "Đỏ",
        "size": "M",
        "quantity": 1
      }
    }
  ]
}
```

#### d. Ví dụ tìm kiếm chính sách

```json
{
  "reply_text": "Đang tra cứu chính sách liên quan.",
  "status": "need_backend_data",
  "intent": "policy_faq",
  "tool_calls": [
    {
      "name": "search_policy",
      "parameters": {
        "query": "Chính sách đổi trả sản phẩm"
      }
    }
  ]
}
```

### 1.7. Cấu trúc dữ liệu lỗi

AI Service hiện có `ErrorResponse` và `ErrorInfo` để chuẩn hóa thông tin lỗi.

**Ví dụ phản hồi lỗi:**

```json
{
  "request_id": "req-task12-001",
  "status": "error",
  "error": {
    "code": "AI_TIMEOUT_EXCEEDED",
    "message": "AI Service không thể xử lý yêu cầu trong thời gian cho phép.",
    "retryable": true,
    "details": {
      "target_service": "ai-service"
    }
  },
  "handoff": false
}
```

Các trường lỗi cần được Backend xử lý:

| Trường | Ý nghĩa |
|---|---|
| `request_id` | Đối chiếu yêu cầu gặp lỗi. |
| `status` | Trạng thái lỗi. |
| `error.code` | Mã lỗi. |
| `error.message` | Nội dung mô tả lỗi. |
| `error.retryable` | Xác định có thể thử lại hay không. |
| `error.details` | Thông tin bổ sung phục vụ kiểm tra. |

### 1.8. Luồng trao đổi dữ liệu dự kiến

**Sơ đồ luồng tích hợp:** [Xem sơ đồ luồng trao đổi dữ liệu](https://drive.google.com/file/d/1-MDIt2J3vnuXZrntBLyitrIaJcvqHtG-/view?usp=sharing)

Luồng dự kiến:

1. Frontend gửi yêu cầu của khách hàng đến NestJS Backend.
2. NestJS tiếp nhận nội dung hội thoại và dữ liệu liên quan.
3. NestJS gửi request đến AI Service thông qua `POST /v1/ai/orchestrate`.
4. AI Service phân tích yêu cầu và kiểm tra dữ liệu hiện có.
5. Nếu cần dữ liệu nghiệp vụ, AI Service trả về `tool_calls`.
6. NestJS thực hiện nghiệp vụ tương ứng thông qua các module Backend.
7. NestJS gửi dữ liệu đã xác thực lại cho AI Service trong `context`.
8. AI Service tiếp tục xử lý và trả kết quả cho NestJS.
9. NestJS chuyển kết quả về Frontend để hiển thị cho khách hàng.

Đây là luồng tích hợp dự kiến, cần nhóm Web xác nhận cách triển khai thực tế.

### 1.9. Các nội dung cần thống nhất với nhóm Web

| Hạng mục | Nội dung cần xác nhận |
|---|---|
| Endpoint | Xác nhận Backend sử dụng `POST /v1/ai/orchestrate`. |
| Request | Thống nhất `request_id`, `conversation_id`, `message`, `history`, `context`. |
| Response | Thống nhất các trường `reply_text`, `ui_components`, `handoff`, `intent`, `status`. |
| Tool Calls | Backend cần thống nhất cách tiếp nhận và thực thi các công cụ được AI Service trả về. |
| Dữ liệu sản phẩm | Xác nhận cấu trúc sản phẩm, giá, màu sắc, size và tồn kho. |
| Dữ liệu tư vấn size | Xác nhận cấu trúc số đo và kết quả từ Size Rule Engine. |
| Dữ liệu đơn hàng | Xác nhận cấu trúc đơn nháp, giá trị tính toán và trạng thái đơn hàng. |
| Xác thực | Thống nhất `X-Service-Key` và cách quản lý khóa nội bộ. |
| Lỗi | Thống nhất mã lỗi, cơ chế retry và xử lý handoff. |

---

## 2. Đối chiếu API và các trường dữ liệu thông qua kiểm thử AI Service

### 2.1. Mục tiêu kiểm thử

Thực hiện kiểm tra API `POST /v1/ai/orchestrate` thông qua Swagger nhằm đánh giá khả năng tiếp nhận dữ liệu và xử lý các chức năng nghiệp vụ đã chuẩn bị cho Task 12.4.

Các nội dung kiểm thử gồm:

- Tra cứu thông tin sản phẩm.
- Tìm kiếm sản phẩm theo tên hoặc loại.
- Tư vấn size khi đã có số đo.
- Xử lý khi thiếu số đo khách hàng.
- Xử lý khi không tìm thấy sản phẩm.
- Tra cứu chính sách.
- Báo giá sản phẩm.
- Đề xuất tạo đơn hàng nháp.

**Lưu ý:** Các kết quả dưới đây là kết quả kiểm thử trên AI Service với dữ liệu mẫu/mock. `meta.mode = mock` và `llm_called = false` cho thấy các bài kiểm thử này chưa chứng minh luồng tích hợp thực tế giữa NestJS Backend và AI Service.

### 2.2. Kiểm thử 1 – Tra cứu thông tin sản phẩm

**Request Body:**

```json
{
  "request_id": "task12-test-001",
  "conversation_id": "task12-integration-001",
  "message": "Cho tôi biết thông tin sản phẩm D01, giá bán bao nhiêu và hiện còn hàng không?",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh",
        "Tím"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ]
    }
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Dạ Đầm dự tiệc D01 có giá 550.000đ, hiện còn hàng ạ. Màu có sẵn: Đỏ, Đen, Xanh, Tím. Size: S, M, L.",
  "ui_components": [
    {
      "type": "product_card",
      "data": {
        "code": "D01",
        "name": "Đầm dự tiệc D01",
        "price": 550000,
        "in_stock": true,
        "colors": [
          "Đỏ",
          "Đen",
          "Xanh",
          "Tím"
        ],
        "sizes": [
          "S",
          "M",
          "L"
        ],
        "url": null
      }
    }
  ],
  "handoff": false,
  "intent": "product_info",
  "tools_used": [
    "get_product_info"
  ],
  "request_id": "task12-test-001",
  "status": "success",
  "entities": {
    "product_code": "D01"
  },
  "missing_fields": [],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0,
    "history_trimmed": 0,
    "sanitized": []
  }
}
```

**Đánh giá:** Pass.

AI Service trả về đúng tên sản phẩm, giá 550.000đ, tình trạng còn hàng, màu sắc và kích cỡ. Có `product_card` để hiển thị thông tin sản phẩm.

### 2.3. Kiểm thử 2 – Tìm kiếm sản phẩm theo tên

**Request Body:**

```json
{
  "request_id": "task12-test-002",
  "conversation_id": "task12-integration-001",
  "message": "Tìm giúp tôi các sản phẩm váy phù hợp để đi dự tiệc.",
  "history": [],
  "context": {
    "channel": "web",
    "product": null,
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Dạ, em chưa tìm thấy mẫu phù hợp với các tiêu chí này trong dữ liệu mẫu. Chị muốn thử màu, size hoặc ngân sách khác không ạ?",
  "ui_components": [],
  "handoff": false,
  "intent": "product_search",
  "tools_used": [
    "catalog_fixture"
  ],
  "request_id": "task12-test-002",
  "status": "success",
  "entities": {},
  "missing_fields": [],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0,
    "history_trimmed": 0,
    "sanitized": []
  }
}
```

**Đánh giá:** Chưa đạt.

AI Service chưa trả về danh sách sản phẩm phù hợp. Kết quả hiện tại sử dụng `catalog_fixture`, chưa chứng minh khả năng tìm kiếm dữ liệu sản phẩm thực tế từ Backend.

### 2.4. Kiểm thử 3 – Tư vấn size khi đã cung cấp số đo

**Request Body:**

```json
{
  "request_id": "task12-test-003",
  "conversation_id": "task12-integration-001",
  "message": "Tôi muốn tư vấn size cho sản phẩm D01. Số đo vòng ngực 85cm, vòng eo 69cm, vòng mông 92cm.",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh",
        "Tím"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ]
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Dạ để tư vấn size chính xác, chị cho em xin thêm chiều cao và cân nặng ạ. Chị có thể điền nhanh vào form số đo bên dưới.",
  "ui_components": [
    {
      "type": "measurement_form",
      "data": {
        "missing_fields": [
          "height",
          "weight"
        ],
        "invalid_fields": [],
        "prefill": {
          "product_code": "D01",
          "chest": 85,
          "waist": 69,
          "hip": 92
        }
      }
    }
  ],
  "handoff": false,
  "intent": "size_advice",
  "tools_used": [],
  "request_id": "task12-test-003",
  "status": "need_more_info",
  "entities": {
    "chest": 85,
    "waist": 69,
    "hip": 92,
    "product_code": "D01"
  },
  "missing_fields": [
    "height",
    "weight"
  ],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0,
    "history_trimmed": 0,
    "sanitized": []
  }
}
```

**Đánh giá:** Pass.

AI Service nhận diện được các số đo ngực, eo và hông, đồng thời xác định chiều cao và cân nặng còn thiếu. Hệ thống trả về `measurement_form` để khách hàng bổ sung thông tin.

### 2.5. Kiểm thử 4 – Khi thiếu số đo khách hàng

**Request Body:**

```json
{
  "request_id": "task12-test-004",
  "conversation_id": "task12-integration-001",
  "message": "Tôi muốn biết mình mặc size nào của sản phẩm D01.",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh",
        "Tím"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ]
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Dạ để tư vấn size chính xác, chị cho em xin thêm chiều cao, cân nặng và ít nhất một số đo vòng ngực, vòng eo hoặc vòng mông ạ. Chị có thể điền nhanh vào form số đo bên dưới.",
  "ui_components": [
    {
      "type": "measurement_form",
      "data": {
        "missing_fields": [
          "height",
          "weight",
          "body_measurement"
        ],
        "invalid_fields": [],
        "prefill": {
          "product_code": "D01"
        }
      }
    }
  ],
  "handoff": false,
  "intent": "size_advice",
  "tools_used": [],
  "request_id": "task12-test-004",
  "status": "need_more_info",
  "entities": {
    "product_code": "D01"
  },
  "missing_fields": [
    "height",
    "weight",
    "body_measurement"
  ],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0,
    "history_trimmed": 0,
    "sanitized": []
  }
}
```

**Đánh giá:** Pass.

AI Service nhận diện thông tin còn thiếu và yêu cầu khách hàng bổ sung số đo thông qua `measurement_form`.

### 2.6. Kiểm thử 5 – Khi không tìm thấy sản phẩm

**Request Body:**

```json
{
  "request_id": "task12-test-005",
  "conversation_id": "task12-integration-001",
  "message": "Cho tôi biết giá và tình trạng tồn kho của sản phẩm KH9999.",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "KH9999",
      "name": null,
      "price": null,
      "in_stock": null,
      "colors": [],
      "sizes": []
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Dạ em chưa có giá chính xác của Mẫu KH9999 ạ.",
  "ui_components": [
    {
      "type": "product_card",
      "data": {
        "code": "KH9999",
        "name": null,
        "price": null,
        "in_stock": null,
        "colors": [],
        "sizes": [],
        "url": null
      }
    }
  ],
  "handoff": false,
  "intent": "product_info",
  "tools_used": [
    "get_product_info"
  ],
  "request_id": "task12-test-005",
  "status": "success",
  "entities": {
    "product_code": "KH9999"
  },
  "missing_fields": [],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0,
    "history_trimmed": 0,
    "sanitized": []
  }
}
```

**Đánh giá:** Cần cải thiện.

AI Service không tự tạo giá hoặc thông tin sản phẩm. Tuy nhiên, hệ thống vẫn trả `status = success` và `product_card` với các trường dữ liệu rỗng. Cần xem xét trạng thái trả về khi mã sản phẩm không tồn tại hoặc dữ liệu Backend không có.

### 2.7. Kiểm thử 6 – Tra cứu chính sách

**Request Body:**

```json
{
  "request_id": "task12-test-006",
  "conversation_id": "task12-integration-001",
  "message": "Shop có chính sách đổi trả sản phẩm như thế nào?",
  "history": [],
  "context": {
    "channel": "web",
    "product": null,
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

AI Service trả về nội dung chính sách đổi trả từ dữ liệu mẫu, bao gồm:

- Đổi hàng trong vòng 2 ngày kể từ khi bưu tá cập nhật giao đơn hàng thành công.
- Sản phẩm phải còn tag giá, chưa qua sử dụng, giặt/ủi hoặc chỉnh sửa.
- Chỉ hỗ trợ đổi cho khách hàng 1 lần/1 đơn hàng.
- Hàng giảm giá không đổi/trả.
- For Her không nhận hoàn tiền hoặc trả hàng.
- Hình thức đổi trả trực tiếp tại cửa hàng hoặc liên hệ với For Her đối với đơn hàng online.
- Chỉ áp dụng đổi trả đối với sản phẩm lỗi từ nhà sản xuất hoặc đổi size nếu còn hàng.

**Đánh giá:** Pass.

AI Service trả về nội dung chính sách đổi trả từ dữ liệu mẫu. Tuy nhiên, cần nhóm Web xác nhận nguồn dữ liệu chính sách thực tế và phương thức cung cấp dữ liệu cho AI Service.

### 2.8. Kiểm thử 7 – Báo giá sản phẩm

**Request Body:**

```json
{
  "request_id": "task12-test-007",
  "conversation_id": "task12-integration-001",
  "message": "Tôi muốn mua 2 sản phẩm D01 màu Đỏ size M. Hãy báo tổng tiền cho tôi.",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh",
        "Tím"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ]
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Em chưa tìm thấy sản phẩm trong dữ liệu mẫu. Chị kiểm tra lại mã hoặc tên mẫu.",
  "ui_components": [],
  "handoff": false,
  "intent": "order",
  "tools_used": [],
  "request_id": "task12-test-007",
  "status": "need_more_info",
  "entities": {
    "product_code": "D01",
    "size": "M",
    "color": "do",
    "quantity": 2
  },
  "missing_fields": [
    "product_code"
  ],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0
  }
}
```

**Đánh giá:** Fail.

AI Service không tìm thấy D01 trong luồng báo giá, không trả về đơn giá hoặc tổng tiền. Trạng thái trả về là `need_more_info`.

### 2.9. Kiểm thử 8 – Đề xuất tạo đơn hàng nháp

**Request Body:**

```json
{
  "request_id": "task12-test-008",
  "conversation_id": "task12-integration-001",
  "message": "Tôi xác nhận muốn tạo đơn nháp gồm 2 sản phẩm D01 màu Đỏ size M.",
  "history": [],
  "context": {
    "channel": "web",
    "product": {
      "code": "D01",
      "name": "Đầm dự tiệc D01",
      "price": 550000,
      "in_stock": true,
      "colors": [
        "Đỏ",
        "Đen",
        "Xanh",
        "Tím"
      ],
      "sizes": [
        "S",
        "M",
        "L"
      ]
    },
    "products": [],
    "size_recommendation": null,
    "policies": [],
    "draft_order": null
  }
}
```

**Kết quả thực tế:**

```json
{
  "reply_text": "Em chưa tìm thấy sản phẩm trong dữ liệu mẫu. Chị kiểm tra lại mã hoặc tên mẫu.",
  "ui_components": [],
  "handoff": false,
  "intent": "order",
  "tools_used": [],
  "request_id": "task12-test-008",
  "status": "need_more_info",
  "entities": {
    "product_code": "D01",
    "size": "M",
    "color": "do",
    "quantity": 2
  },
  "missing_fields": [
    "product_code"
  ],
  "tool_calls": [],
  "meta": {
    "mode": "mock",
    "prompt_version": "p8.1",
    "llm_called": false,
    "tokens": 0
  }
}
```

**Đánh giá:** Fail.

AI Service không tìm thấy D01, không tạo được đơn hàng nháp và không trả về thông tin đơn hàng.

### 2.10. Bảng tổng hợp kết quả kiểm thử

| STT | Mã kiểm thử | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| 1 | `task12-test-001` | Tra cứu thông tin sản phẩm D01 | Trả về đúng tên sản phẩm, giá 550.000đ, tình trạng còn hàng, màu sắc và kích cỡ. Có `product_card`. | Pass |
| 2 | `task12-test-002` | Tìm kiếm sản phẩm theo loại | Không tìm thấy sản phẩm phù hợp trong dữ liệu mẫu. Không trả về danh sách sản phẩm. | Chưa đạt |
| 3 | `task12-test-003` | Tư vấn size khi đã cung cấp số đo | Đã nhận số đo ngực 85, eo 69, hông 92. Hệ thống yêu cầu bổ sung chiều cao và cân nặng, trả về `measurement_form`. | Pass |
| 4 | `task12-test-004` | Tư vấn size khi chưa cung cấp số đo | Nhận diện thông tin còn thiếu và yêu cầu khách hàng bổ sung số đo thông qua `measurement_form`. | Pass |
| 5 | `task12-test-005` | Tra cứu mã sản phẩm không tồn tại KH9999 | Không tự tạo giá hoặc thông tin sản phẩm, nhưng vẫn trả `status: success` và `product_card` với các trường dữ liệu rỗng. | Cần cải thiện |
| 6 | `task12-test-006` | Tra cứu chính sách đổi trả | Trả về nội dung chính sách đổi trả từ dữ liệu mẫu, bao gồm điều kiện và thời hạn đổi trả. | Pass |
| 7 | `task12-test-007` | Kiểm tra báo giá sản phẩm | Không tìm thấy D01 trong luồng báo giá, không trả về đơn giá hoặc tổng tiền. Trạng thái `need_more_info`. | Fail |
| 8 | `task12-test-008` | Kiểm tra tạo đơn hàng nháp | Không tìm thấy D01, không tạo được đơn hàng nháp, không trả về thông tin đơn hàng. | Fail |

### 2.11. Nhận xét sau kiểm thử

Qua 8 trường hợp kiểm thử:

- Các chức năng nhận diện thông tin sản phẩm, yêu cầu bổ sung số đo và tra cứu chính sách đã có kết quả phản hồi theo dữ liệu mẫu.
- Chức năng tìm kiếm sản phẩm chưa trả về danh sách sản phẩm phù hợp.
- Trường hợp mã sản phẩm không tồn tại vẫn trả `status = success` dù dữ liệu sản phẩm rỗng, cần cải thiện cách biểu diễn trạng thái.
- Chức năng báo giá và tạo đơn hàng nháp chưa xử lý thành công với dữ liệu D01 trong các bài kiểm thử.
- Các bài kiểm thử đang chạy trên chế độ mock, chưa chứng minh khả năng trao đổi dữ liệu thực tế giữa NestJS Backend và AI Service.

---

## 3. Ghi nhận những nội dung cần nhóm Web xác nhận

| STT | Nội dung cần xác nhận | Mục đích |
|---|---|---|
| 1 | Phương thức kết nối giữa NestJS Backend và AI Service | AI Service hiện cung cấp API `POST /v1/ai/orchestrate`. Nhóm Web xác nhận Backend sẽ gọi API này qua HTTP nội bộ trong Docker hay sử dụng phương thức kết nối khác. |
| 2 | Cấu trúc Request | AI Service đang nhận các trường `request_id`, `conversation_id`, `message`, `history` và `context`. Nhóm Web xác nhận Backend có thể gửi đúng cấu trúc dữ liệu này hay không. |
| 3 | Cấu trúc dữ liệu sản phẩm | `context.product` và `context.products` hiện hỗ trợ các trường `code`, `name`, `price`, `in_stock`, `colors`, `sizes`, `url`. Cần nhóm Web xác nhận dữ liệu từ Backend có đáp ứng đầy đủ các trường này không, đặc biệt là giá bán và tồn kho. |
| 4 | Dữ liệu tư vấn kích cỡ | AI Service tiếp nhận `context.size_recommendation` gồm `product_code`, `recommended_size`, `rule_applied`, `in_stock`. Cần nhóm Web xác nhận Backend có API hoặc SizeRuleService để tính toán size dựa trên bảng kích cỡ chính thức hay chưa. |
| 5 | Cơ chế xử lý Tool Calls | Khi thiếu dữ liệu, AI Service trả về yêu cầu Backend thực hiện nghiệp vụ tương ứng như `get_product_info`, `search_products`, `get_size_recommendation`, `search_policy` hoặc `propose_draft_order`. Cần xác nhận nhóm Web có thể tiếp nhận, xử lý các yêu cầu này và gửi kết quả trở lại AI Service qua `context` hay không. |
| 6 | Cơ chế báo giá và tạo đơn nháp | AI Service đang tiếp nhận `context.draft_order` với các trường như `order_id`, `status`, `product_code`, `color`, `size`, `quantity`, `subtotal`, `shipping_fee`, `total`. Cần nhóm Web xác nhận Backend có thể tính toán giá, phí vận chuyển, khuyến mãi và tạo đơn nháp bằng dữ liệu thực tế hay không. |
| 7 | API xác nhận đơn hàng | Giao diện hiện có tham chiếu đến đường dẫn `/api/orders/confirm`, nhưng mã nguồn AI Service không xác nhận đây là API Backend đã triển khai. Cần nhóm Web cung cấp endpoint chính thức, HTTP method, request body, response và cơ chế chống xác nhận đơn hàng trùng lặp. |
| 8 | Cơ chế xác thực | AI Service hỗ trợ xác thực bằng header `X-Service-Key`, đối chiếu với biến môi trường `AI_SERVICE_KEY`. Cần nhóm Web thống nhất cách lưu trữ, truyền khóa và bảo đảm khóa không bị lộ trong mã nguồn hoặc log. Lưu ý: nếu `AI_SERVICE_KEY` để trống, cơ chế kiểm tra khóa hiện không được kích hoạt. |
| 9 | Cơ chế quản lý hội thoại và trạng thái đơn hàng | AI Service nhận lịch sử hội thoại qua `history` và giới hạn tối đa 6 lượt. Trong khi đó, trạng thái báo giá và đơn nháp của module Task 11 hiện được lưu trong RAM. Cần nhóm Web xác nhận phương án lưu trữ lịch sử hội thoại, trạng thái báo giá và đơn nháp ở Backend để tránh mất dữ liệu khi khởi động lại hoặc chạy nhiều container. |
| 10 | Cơ chế chuyển nhân viên hỗ trợ | AI Service có thể trả về `handoff = true` và `handoff_button`, nhưng chưa có thông tin về API tiếp nhận yêu cầu hỗ trợ thực tế. Cần nhóm Web xác nhận endpoint, dữ liệu cần gửi và cách chuyển hội thoại đến nhân viên. |
| 11 | Cơ chế xử lý lỗi và thời gian chờ | AI Service có các trạng thái như `success`, `need_more_info`, `need_backend_data`, `fallback`, `error` và các mã lỗi HTTP. Cần nhóm Web thống nhất cách Backend xử lý timeout, lỗi xác thực, dữ liệu không hợp lệ và trường hợp AI Service không phản hồi. |
| 12 | Phương án kiểm thử tích hợp | Cần nhóm Web cung cấp Swagger/OpenAPI hoặc thông tin API thực tế của NestJS Backend để đối chiếu Request/Response, đồng thời phối hợp kiểm thử luồng trao đổi dữ liệu giữa NestJS Backend và AI Service FastAPI. |

---

## 4. Kết luận và kết quả bàn giao

### 4.1. Kết quả đã thực hiện

- Đã chuẩn bị cấu trúc Request/Response dự kiến giữa NestJS Backend và AI Service.
- Đã xác định các trường dữ liệu chính trong RequestContext và OrchestrateResponse.
- Đã mô tả cấu trúc Tool Calls khi AI Service cần Backend thực hiện nghiệp vụ.
- Đã chuẩn bị cấu trúc phản hồi lỗi và luồng trao đổi dữ liệu dự kiến.
- Đã thực hiện 8 trường hợp kiểm thử trên API AI Service thông qua dữ liệu mẫu/mock.
- Đã ghi nhận các vấn đề cần nhóm Web xác nhận trước khi tích hợp thực tế.

### 4.2. Những nội dung chưa xác nhận

- Chưa xác nhận endpoint và phương thức HTTP thực tế của các API nghiệp vụ phía NestJS.
- Chưa xác nhận cấu trúc Request/Response thực tế giữa hai dịch vụ.
- Chưa xác nhận Backend đã triển khai cơ chế tiếp nhận và thực thi `tool_calls`.
- Chưa xác nhận cơ chế xác thực và cấu hình kết nối thực tế giữa hai dịch vụ.
- Chưa thực hiện kiểm thử tích hợp đầu cuối bằng dữ liệu thực tế từ NestJS Backend.

### 4.3. Kết quả bàn giao

- Báo cáo cấu trúc Request/Response dự kiến.
- Danh sách các trường dữ liệu và Tool Calls cần thống nhất.
- Kết quả kiểm thử API AI Service với 8 trường hợp.
- Danh sách 12 nội dung cần nhóm Web xác nhận.
- Đề xuất các nội dung cần tiếp tục phối hợp để triển khai tích hợp NestJS Backend và AI Service.

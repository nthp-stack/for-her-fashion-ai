# Task 8 – Cơ chế xử lý yêu cầu AI: mô tả kỹ thuật và hướng dẫn tích hợp

## 1. Luồng xử lý một yêu cầu

```
NestJS ──POST /v1/ai/orchestrate──▶ FastAPI
  1. Che PII (email, SĐT) trong message, history, context
  2. NLU luật: intent + entities (gộp thực thể từ history)
  3. Nhánh xác định, KHÔNG gọi LLM:
       prompt_injection → rejected · out_of_scope → out_of_scope · greeting → success
       thiếu thông tin khách → need_more_info (+ measurement_form)
       thiếu dữ liệu xác thực → need_backend_data (+ tool_calls)
  4. Đủ dữ liệu xác thực:
       mock → câu mẫu dựng từ dữ liệu
       live → LLM (system prompt + hướng dẫn tình huống + DỮ LIỆU XÁC THỰC)
  5. Guard đầu ra (live): giá/size/tồn kho/khuyến mãi/rò rỉ prompt → vi phạm thì thay bằng câu mẫu
  6. LLM timeout/lỗi → status=fallback, câu mẫu từ dữ liệu xác thực + nút liên hệ nhân viên
```

## 2. Vòng gọi tool với NestJS

AI không tự tính size, giá, tồn kho, không tạo đơn. Khi cần dữ liệu, AI trả `need_backend_data`:

```json
{ "status": "need_backend_data", "intent": "size_advice",
  "tool_calls": [{ "name": "get_size_recommendation",
                   "parameters": { "product_code": "D01", "measurements": { "height": 160, "weight": 52, "waist": 68 } } }],
  "reply_text": "Dạ em đã nhận đủ số đo, em đang đối chiếu với bảng size của mẫu D01 ạ." }
```

NestJS gọi service tương ứng, rồi gọi lại endpoint **cùng message/history** và thêm kết quả vào `context`:

| tool_calls.name | Service NestJS (Task 5) | Gửi lại trong `context` |
|---|---|---|
| `get_size_recommendation` | `SizeRuleService.getRecommendation()` | `size_recommendation` (+ `product` nếu có) |
| `get_product_info` | ProductModule | `product` |
| `search_products` | ProductModule / RAG | `products` (tối đa 10) |
| `search_policy` | RAG Vector DB | `policies` (tối đa 5 đoạn) |
| `propose_draft_order` | `OrderModule.createDraftOrder()` | `draft_order` (+ `product`) |

Giới hạn vòng: NestJS nên gọi tối đa `MAX_LOOPS = 3` lượt cho một tin nhắn. Có thể hiển thị `reply_text` của
`need_backend_data` như trạng thái chờ, hoặc chỉ hiển thị phản hồi cuối.

## 3. Request

| Trường | Bắt buộc | Quy tắc |
|---|---|---|
| `request_id` | có | 1–128 ký tự `A-Z a-z 0-9 . _ -`; nếu gửi `X-Request-ID` thì phải trùng |
| `conversation_id` | có | 1–128 ký tự sau trim |
| `message` | có | ≤ 2000 ký tự, không rỗng sau trim |
| `history` | không | ≤ 6 lượt `{role: user|assistant, content}`, theo thứ tự thời gian |
| `context` | không | Dữ liệu xác thực từ Backend (bảng mục 2). Trường lạ như `channel` vẫn được nhận |

`context.product`: `code`, `name`, `price` (VND, số nguyên), `in_stock`, `colors[]`, `sizes[]`, `url`.
`context.size_recommendation`: `product_code`, `recommended_size` (null = ngoài bảng size), `rule_applied`, `in_stock`.
`context.draft_order`: `order_id`, `status` (DRAFT | OUT_OF_STOCK | FAILED), `product_code`, `color`, `size`,
`quantity`, `subtotal`, `shipping_fee`, `total`, `hold_minutes`.
`context.policies[]`: `title`, `content`, `source`.

## 4. Response

Giữ nguyên 5 trường Task 7 (`reply_text`, `ui_components`, `handoff`, `intent`, `tools_used`) và bổ sung:

| Trường | Ý nghĩa |
|---|---|
| `request_id` | ID truy vết |
| `status` | `success`, `need_more_info`, `need_backend_data`, `out_of_scope`, `rejected`, `fallback` |
| `entities` | Thực thể đã trích xuất (đã gộp lịch sử) – Frontend dùng để bind lại form số đo |
| `missing_fields` | `product_code`, `height`, `weight`, `body_measurement`, `color`, `size`, `query` |
| `tool_calls` | Tool NestJS cần gọi khi `need_backend_data` |
| `error` | Có khi `fallback` do LLM lỗi: `code` = `LLM_TIMEOUT` / `LLM_UPSTREAM_ERROR` / `LLM_BAD_RESPONSE` |
| `meta` | `mode`, `prompt_version`, `llm_called`, `tokens`, `fallback_reason` |

`ui_components[].type`: `product_card`, `size_result`, `measurement_form`, `order_confirmation`,
`policy_source`, `handoff_button`, `quick_replies`.

Ánh xạ với Task 5: `handoff` ≙ `is_human_takeover`; `tool_calls` cùng tên trường Task 5.

## 5. Lỗi HTTP (định dạng chuẩn Task 5)

```json
{ "request_id": "req-1", "status": "error",
  "error": { "code": "INVALID_REQUEST", "message": "Dữ liệu yêu cầu không hợp lệ.", "retryable": false,
             "details": { "fields": [{ "loc": ["body", "message"], "type": "missing", "msg": "Field required" }] } },
  "handoff": false }
```

| HTTP | `error.code` |
|---|---|
| 401 | `INVALID_SERVICE_KEY` |
| 422 | `INVALID_REQUEST`, `REQUEST_ID_MISMATCH` |
| 500 | `INTERNAL_ERROR` |

Thay đổi so với Task 7: LLM timeout/lỗi **không còn trả 503** mà trả 200 với `status=fallback`, để Frontend luôn có
câu trả lời hiển thị được. Lỗi 422 đổi từ `detail` của FastAPI sang body chuẩn ở trên.

## 6. Prompt

- `app/prompts/system.py`: vai trò, giọng điệu, 8 quy tắc bắt buộc (chống bịa dữ liệu, không kết luận size,
  không tạo đơn, không hứa khuyến mãi, giữ phạm vi, chống tiêm lệnh/rò rỉ, giữ token PII). Có `PROMPT_VERSION`.
- `app/prompts/intents.py`: hướng dẫn riêng cho từng intent. Thêm tình huống mới = thêm một khóa.
- `app/prompts/templates.py`: câu mẫu cố định cho mock, nhánh xác định và dự phòng.

## 7. Timeout và retry

Mỗi lần gọi LLM: `LLM_TIMEOUT_SECONDS` (mặc định 8s); thử lại `LLM_RETRIES` lần (mặc định 0) với lỗi kết nối,
timeout, HTTP 429/5xx, chờ 0,25s × lần thử. Ngân sách tối đa ≈ `timeout × (retries + 1) + 0,25 × Σ`. Gateway NestJS
phải đặt timeout lớn hơn con số này (ví dụ 8s, retry 1 → ≥ 17s) để không cắt kết nối giữa lần thử.

## 8. Giới hạn hiện tại

- NLU bằng luật, chưa phủ hết cách viết tự do; câu không nhận diện được đi nhánh `unknown`.
- Che PII mới gồm email và SĐT di động; chưa che địa chỉ và tên (Presidio ở Pha 2).
- Chưa lưu lịch sử theo `conversation_id`; NestJS gửi `history`.
- Chưa kiểm thử live với nhà cung cấp thật (chưa có API key); live đã được kiểm thử bằng upstream giả lập.

# THIẾT KẾ HỆ THỐNG & TIÊU CHÍ NGHIỆM THU – TASK 11
## CHỨC NĂNG: AI QUOTATION & ORDER ASSISTANT
* **Dự án:** For Her Fashion AI (`for-her-fashion-ai`)
* **Người thực hiện:** Trần Phú Quốc – Phân tích và Thiết kế Hệ thống (System Analysis & Design)
* **Ngày lập:** 10/12/2026
* **Căn cứ tài liệu:**
  * Đặc tả Yêu cầu MVP (Task 1 – Nhóm 3: AI Quotation & Order Assistant: FR15–FR21, FR40–FR42)
  * Kiến trúc AI Service & Hợp đồng API (Task 8: `app/main.py`, `app/schemas.py`, `app/pipeline.py`)
  * Dữ liệu & Module kế thừa (Task 9: `app/modules/sales_assistant/`, Task 10: `app/modules/size_consultant/`, `data/forher_dataset_v2.10.json`)
  * Luồng hội thoại Task 11 (`docs/task11/02_conversation_flow.md`)

---

## 1. ĐỐI CHIẾU PHẠM VI MVP & RANH GIỚI TASK 11

### 1.1. Đối chiếu với Phạm vi MVP đã thống nhất (Task 1 – Nhóm 3)
| Mã FR (Task 1) | Yêu cầu MVP gốc | Phạm vi thực hiện tại Task 11 (Thử nghiệm) |
| :--- | :--- | :--- |
| **FR15 – FR17** | Tiếp nhận nhu cầu đặt hàng, thu thập sản phẩm, màu sắc, kích thước, số lượng; hỏi lại khi thiếu. | **Thực hiện đầy đủ** trên dữ liệu mẫu (`forher_dataset_v2.10.json`), giữ ngữ cảnh các trường hợp lệ qua nhiều lượt hội thoại. |
| **FR18 – FR19** | Tra cứu giá từ nguồn chuẩn, tính tạm tính và hiển thị báo giá minh bạch. | **Thực hiện đầy đủ** ở mức tra cứu giá từ `Catalog` mẫu, tính `total_price = unit_price * quantity` bằng logic code xác định (không để LLM tự tính). |
| **FR20, FR40–FR42** | Xác nhận trước khi tạo đơn nháp; cập nhật khi khách thay đổi; không tự tạo đơn chính thức. | **Thực hiện đầy đủ** luồng xác nhận báo giá $\rightarrow$ tạo đối tượng đơn nháp (`DraftOrder` trạng thái `DRAFT` phục vụ kiểm thử), vô hiệu hóa báo giá cũ khi khách thay đổi lựa chọn. |
| **FR21** | Tính phí vận chuyển / khuyến mãi / tồn kho thực tế từ Backend & đồng bộ đơn thật. | **Chưa yêu cầu ở Task 11** (chỉ ghi nhận cấu trúc dự phòng; không kết nối Website/DB thật, không tích hợp thanh toán/vận chuyển). |

### 1.2. Các nội dung ngoài phạm vi Task 11
* Không kết nối cơ sở dữ liệu Website chính thức (WooCommerce/NestJS live DB).
* Không tạo đơn hàng kinh doanh chính thức, không trừ tồn kho thật.
* Không tích hợp cổng thanh toán, tính phí vận chuyển thực tế hoặc kết nối CRM.

---

## 2. CÁC THÀNH PHẦN KẾ THỪA TỪ TASK 8, TASK 9 VÀ TASK 10

Để tránh trùng lặp module và đảm bảo tương thích ngược, Task 11 kế thừa trực tiếp các thành phần sau:

| Nguồn kế thừa | Thành phần / File | Cách thức kế thừa cho Task 11 | Điểm cần mở rộng / điều chỉnh |
| :--- | :--- | :--- | :--- |
| **Task 8** | `app/main.py`, `app/schemas.py` (`OrchestrateRequest`, `OrchestrateResponse`, `DraftOrder`) | Giữ nguyên endpoint `POST /v1/ai/orchestrate` và cấu trúc `DraftOrder`, `UIComponent` (`order_confirmation`). | Bổ sung cấu trúc payload hiển thị báo giá (`quotation_card`) và trạng thái phiên báo giá trong `ui_components[].data` / `entities`. |
| **Task 8** | `app/nlu.py`, `app/pii.py`, `app/guard.py`, `app/sanitize.py` | Tái sử dụng lớp làm sạch chuỗi, che PII, chống Prompt Injection và trích xuất thực thể cơ bản (`product_code`, `color`, `size`, `quantity`). | Bổ sung nhận diện ý định báo giá, xác nhận đồng ý, yêu cầu chỉnh sửa và hủy báo giá. |
| **Task 8** | `app/pipeline.py` (`_plan_order`) | Tham chiếu mô hình kiểm tra trường thiếu và sinh `order_confirmation`. | `_plan_order` cũ mặc định `quantity=1` và chưa có bước báo giá/xác nhận trước khi tạo nháp; Task 11 tách sang module mới để quản lý đầy đủ vòng đời báo giá. |
| **Task 9** | `app/modules/sales_assistant/catalog.py` (`Catalog`, `Product`, `Variant`, `matching_variants`) | Tái sử dụng trực tiếp `Catalog` và `matching_variants` để tra cứu mã/tên sản phẩm, màu sắc, kích thước, đơn giá từ `data/forher_dataset_v2.10.json`. | Dùng chung nguồn dữ liệu, không viết lại bộ đọc JSON riêng. |
| **Task 9** | `app/modules/sales_assistant/service.py` (`SalesAssistant`) | Kế thừa `_previous_product` để giữ mã sản phẩm từ các lượt hỏi trước. | Gỡ bỏ câu chặn cứng ở `if intent == Intent.order:` (`service.py:88-90`) để điều phối sang `QuotationOrderService`. |
| **Task 10** | `app/modules/size_consultant/` | Tái sử dụng cơ chế `prefill` giữ lại các trường hợp lệ khi hỏi lại (`missing_fields`, `invalid_fields`). | Cho phép chuyển tiếp mượt từ lượt tư vấn size (Task 10) sang yêu cầu báo giá/đặt hàng (Task 11) trên cùng sản phẩm. |

---

## 3. KIẾN TRÚC MODULE & LUỒNG XỬ LÝ DỮ LIỆU

### 3.1. Tổ chức Module đề xuất
* Đặt module mới tại: **`app/modules/quotation_order/`** (gồm `__init__.py` và `service.py` / `models.py` nếu cần tách nhỏ).
* **Nguyên tắc tích hợp:** `SalesAssistant` (`app/modules/sales_assistant/service.py`) đóng vai trò điều phối tại lớp fixture (`SALES_FIXTURE_ENABLED=true`), chuyển tiếp các yêu cầu thuộc nhóm báo giá / đặt hàng / xác nhận / chỉnh sửa / hủy báo giá sang `QuotationOrderService` trong `app/modules/quotation_order/`. Không tạo trùng `Catalog` hay `pipeline.py`.

### 3.2. Luồng xử lý từ yêu cầu khách hàng đến báo giá và đơn hàng nháp

```text
[1. Tiếp nhận Request] (POST /v1/ai/orchestrate: message, history, context)
        │
        ▼
[2. Tiền xử lý & NLU] (sanitize -> PII mask -> Guardrail -> extract_entities + intent)
        │
        ▼
[3. Hợp nhất Ngữ cảnh Phiên] (Lấy product_code, color, size, quantity, quote_state từ history/turn trước)
        │  ├─ Nếu khách HỦY yêu cầu ──────────────────► [CANCELLED] (Dừng quy trình, không tạo đơn)
        │  └─ Nếu khách THAY ĐỔI thông tin ───────────► Vô hiệu hóa báo giá cũ (confirmed = False), cập nhật slot mới
        ▼
[4. Kiểm tra Đầy đủ & Hợp lệ (Slot & Variant Validation)]
        │  ├─ Thiếu trường bắt buộc / quantity <= 0 ──► [COLLECTING_INFO] (status=need_more_info, hỏi đúng trường thiếu)
        │  └─ Không tìm thấy SP / biến thể / thiếu giá ► Báo rõ giới hạn dữ liệu hoặc chuyển nhân viên [HANDOFF]
        ▼
[5. Tra cứu Giá & Tính Toán Xác Định] (unit_price từ Catalog; total_price = unit_price * quantity)
        │
        ├─ Chưa có xác nhận rõ ràng từ khách ─────────► [PENDING_CONFIRMATION] (Hiển thị bảng báo giá + yêu cầu xác nhận)
        │
        └─ Khách ĐÃ xác nhận rõ ràng trên báo giá mới nhất
                │
                ▼
[6. Khởi tạo Đơn hàng Nháp (Draft Order)] ────► [DRAFT_CREATED] (Trả DraftOrder status="DRAFT", order_confirmation)
```

### 3.3. Cấu trúc dữ liệu Đầu vào & Đầu ra

#### Dữ liệu thu thập đầu vào (Quotation Slot State)
| Trường dữ liệu | Kiểu dữ liệu | Bắt buộc | Quy tắc kiểm tra hợp lệ |
| :--- | :--- | :---: | :--- |
| `product_code` | `str` | Có | Phải khớp mã hoặc tên sản phẩm có trong `Catalog` mẫu. |
| `color` | `str` | Có *(nếu SP có màu)* | Phải thuộc danh sách màu hợp lệ của biến thể sản phẩm đó. |
| `size` | `str` | Có *(nếu SP có size)* | Phải thuộc danh sách size hợp lệ của biến thể sản phẩm đó (hỗ trợ `FREESIZE`). |
| `quantity` | `int` | Có | Bắt buộc là số nguyên dương (`quantity >= 1`), không chấp nhận số âm, `0`, số thập phân hoặc chuỗi không hợp lệ. |

#### Dữ liệu đầu ra chuẩn hóa (`ui_components[].data` trong `OrchestrateResponse`)
1. **Khi hiển thị báo giá (`quotation_card` – trạng thái `PENDING_CONFIRMATION`):**
   ```json
   {
     "quote_status": "PENDING_CONFIRMATION",
     "quote_version": 1,
     "product_code": "AO0474",
     "product_name": "Áo kiểu cổ nơ lụa AO0474",
     "color": "Trắng",
     "size": "FREESIZE",
     "quantity": 2,
     "unit_price": 345000,
     "total_price": 690000,
     "currency": "VND",
     "is_sample_data": true,
     "requires_confirmation": true
   }
   ```
2. **Khi tạo đơn hàng nháp thành công (`order_confirmation` – trạng thái `DRAFT_CREATED`):**
   * Tuân thủ cấu trúc `DraftOrder` trong `app/schemas.py` (`status: "DRAFT"`, `order_id`, `product_code`, `color`, `size`, `quantity`, `subtotal`, `total`) kèm `is_sample_data: true` và `quote_version` tương ứng với báo giá vừa được xác nhận.

---

## 4. DANH SÁCH TRẠNG THÁI CỦA BÁO GIÁ & ĐƠN HÀNG NHÁP

### 4.1. Trạng thái của Báo giá (`QuotationStatus`)
| Trạng thái | Ý nghĩa nghiệp vụ | Điều kiện chuyển tiếp |
| :--- | :--- | :--- |
| `COLLECTING_INFO` | Đang thu thập hoặc yêu cầu bổ sung `product_code`, `color`, `size`, `quantity`. | Đủ 4 thông tin hợp lệ và tra cứu được giá $\rightarrow$ `PENDING_CONFIRMATION`. |
| `PENDING_CONFIRMATION` | Đã lập và hiển thị bảng báo giá hợp lệ, đang chờ khách xác nhận, sửa hoặc hủy. | • Khách đồng ý rõ ràng $\rightarrow$ `CONFIRMED` $\rightarrow$ tạo đơn nháp.<br>• Khách đổi thông tin $\rightarrow$ `SUPERSEDED` (lập báo giá mới).<br>• Khách hủy $\rightarrow$ `CANCELLED`. |
| `SUPERSEDED` | Báo giá cũ đã bị vô hiệu hóa do khách hàng thay đổi sản phẩm, màu sắc, kích thước hoặc số lượng. | Không bao giờ được dùng lại để tạo đơn hàng nháp. |
| `CONFIRMED` | Khách hàng đã xác nhận đồng ý rõ ràng với phiên bản báo giá mới nhất. | Chuyển sang bước khởi tạo đơn hàng nháp (`DRAFT_CREATED`). |
| `CANCELLED` | Khách hàng từ chối hoặc yêu cầu hủy báo giá hiện tại. | Dừng quy trình, không tạo đơn hàng nháp. |
| `HANDOFF` | Không đủ dữ liệu xác thực (thiếu giá, không tìm thấy SP) hoặc khách yêu cầu gặp nhân viên. | Trả `handoff=True` kèm `handoff_button` và thông tin đã thu thập. |

### 4.2. Trạng thái của Đơn hàng Nháp (`DraftOrderStatus`)
| Trạng thái | Ý nghĩa nghiệp vụ | Ghi chú kiểm soát |
| :--- | :--- | :--- |
| `DRAFT` | Đơn hàng nháp thử nghiệm đã được tạo thành công sau khi khách xác nhận báo giá mới nhất. | Chỉ dùng cho kiểm thử PoC; không phải đơn hàng kinh doanh chính thức. |
| `OUT_OF_STOCK` | Không thể tạo đơn nháp do biến thể được chọn hết hàng theo dữ liệu mẫu (nếu có kiểm tra tồn kho). | Thông báo rõ và gợi ý màu/size khác còn hàng. |
| `CANCELLED` | Đơn nháp bị hủy theo yêu cầu dừng giao dịch của khách hàng. | Không giữ trạng thái chờ xác nhận. |
| `FAILED` | Không tạo được đơn nháp do thiếu dữ liệu giá hợp lệ hoặc lỗi hệ thống. | Báo rõ chưa tạo được đơn nháp, không trả thành công giả. |

---

## 5. ĐIỀU KIỆN ĐƯỢC PHÉP TẠO ĐƠN HÀNG NHÁP (CONFIRMATION GATE)

Hệ thống **CHỈ ĐƯỢC PHÉP** tạo đối tượng đơn hàng nháp (`status="DRAFT"`) khi thỏa mãn **đồng thời tất cả 6 điều kiện** sau:

1. **Sản phẩm xác thực:** `product_code` tồn tại trong `Catalog` mẫu (`forher_dataset_v2.10.json`).
2. **Biến thể hợp lệ:** `color` và `size` khớp chính xác với một biến thể có trong dữ liệu của sản phẩm đó.
3. **Số lượng hợp lệ:** `quantity` là số nguyên dương (`int >= 1`).
4. **Giá xác thực:** `unit_price` đọc trực tiếp từ dữ liệu mẫu có giá trị hợp lệ (`int >= 0`, không `None`), `total_price = unit_price * quantity` đã được tính đúng.
5. **Báo giá còn hiệu lực:** Phiên bản báo giá được xác nhận phải là báo giá **mới nhất** (chưa chuyển sang trạng thái `SUPERSEDED` hoặc `CANCELLED`).
6. **Xác nhận rõ ràng từ khách hàng:** Lượt tin nhắn của khách hàng thể hiện rõ sự đồng ý đặt hàng / chốt đơn đối với báo giá vừa hiển thị (ví dụ: *"OK chốt giúp mình"*, *"Xác nhận đặt hàng"*, *"Đặt đơn này nhé"*). Tuyệt đối **không** xem câu hỏi giá hoặc phản hồi mơ hồ (ví dụ: *"Để mình xem lại"*) là xác nhận đặt hàng.

---

## 6. CƠ CHẾ XỬ LÝ KHI THÔNG TIN ĐẶT HÀNG THAY ĐỔI

Khi khách hàng thay đổi bất kỳ thông tin nào sau khi đã nhận báo giá (`PENDING_CONFIRMATION`), hệ thống thực hiện theo 4 quy tắc cứng sau:

1. **Vô hiệu hóa báo giá cũ ngay lập tức:** Báo giá trước đó chuyển sang trạng thái `SUPERSEDED`; mọi trạng thái xác nhận cũ bị xóa bỏ (`confirmed = False`).
2. **Cập nhật có chọn lọc theo loại thay đổi:**
   * **Đổi số lượng** (vd: *"đổi thành 3 cái"*): Giữ nguyên `product_code`, `color`, `size`; kiểm tra lại `quantity >= 1`.
   * **Đổi màu sắc hoặc kích thước** (vd: *"đổi sang màu đen size L"*): Giữ nguyên `product_code`, `quantity`; kiểm tra tổ hợp `(color, size)` mới có tồn tại trong biến thể sản phẩm không.
   * **Đổi sang sản phẩm khác** (vd: *"đổi sang mẫu DA0831"*): Reset `color`, `size` (trừ khi khách nêu luôn trong câu đổi) để tránh gán nhầm màu/size của sản phẩm cũ sang sản phẩm mới; giữ `quantity` nếu vẫn hợp lệ.
   * **Đổi gộp nhiều trường** (vd: *"đổi sang DA0831 màu đỏ 2 cái"*): Cập nhật toàn bộ các trường được nêu và kiểm tra lại tính hợp lệ của biến thể mới.
3. **Tính lại báo giá mới:** Nếu sau khi cập nhật vẫn đủ 4 thông tin hợp lệ $\rightarrow$ tra cứu lại `unit_price`, tính lại `total_price`, tăng `quote_version` và hiển thị lại bảng báo giá mới; nếu thiếu/sai biến thể $\rightarrow$ quay về `COLLECTING_INFO` hỏi đúng phần thiếu.
4. **Bắt buộc xác nhận lại:** Yêu cầu khách hàng xác nhận lại trên bảng báo giá mới trước khi cho phép tạo đơn hàng nháp.

---

## 7. DANH SÁCH TIÊU CHÍ NGHIỆM THU CÓ THỂ KIỂM TRA ĐƯỢC (ACCEPTANCE CRITERIA)

| Mã AC | Nhóm kiểm tra | Điều kiện (Given) | Hành động (When) | Kết quả kỳ vọng có thể kiểm tra (Then) |
| :--- | :--- | :--- | :--- | :--- |
| **`AC-T11-01`** | Nhận diện ý định báo giá / đặt hàng | Khách gửi tin nhắn hỏi giá hoặc đặt mua bằng tiếng Việt tự nhiên. | Hệ thống phân tích qua `POST /v1/ai/orchestrate`. | Nhận diện đúng `intent` liên quan đến báo giá / đặt hàng; trích xuất chính xác `product_code`, `color`, `size`, `quantity` nếu có trong câu. |
| **`AC-T11-02`** | Thu thập thông tin thiếu | Khách gửi yêu cầu báo giá/đặt hàng nhưng thiếu ít nhất 1 trường bắt buộc (`product_code`, `color`, `size`, hoặc `quantity`). | Hệ thống xử lý ở trạng thái `COLLECTING_INFO`. | Trả `status="need_more_info"`, liệt kê đúng các trường thiếu trong `missing_fields`, giữ lại các trường đã nhập đúng và hỏi ngắn gọn đúng phần thiếu; **chưa** tạo báo giá hay đơn nháp. |
| **`AC-T11-03`** | Kiểm tra tính hợp lệ của số lượng | Khách nhập `quantity <= 0` (vd: `0`, `-2`) hoặc số lượng không phải số nguyên. | Hệ thống validate slot `quantity`. | Không tính tiền với số lượng âm/0; trả `status="need_more_info"`, `missing_fields` chứa `"quantity"` và yêu cầu nhập lại số nguyên dương `>= 1`. |
| **`AC-T11-04`** | Tra cứu giá & tính tổng tiền chính xác | Khách cung cấp đủ 4 thông tin hợp lệ của 1 sản phẩm có giá trong `forher_dataset_v2.10.json`. | Hệ thống tra cứu `Catalog` và tính toán. | `unit_price` khớp 100% giá trong dữ liệu mẫu; `total_price == unit_price * quantity`; hiển thị đủ tên/mã SP, màu, size, số lượng, đơn giá, tổng tiền và yêu cầu xác nhận. |
| **`AC-T11-05`** | Chặn tự suy đoán khi thiếu sản phẩm / giá / biến thể | Khách hỏi mã không tồn tại (vd: `XYZ999`), hoặc màu/size không có trong biến thể sản phẩm, hoặc sản phẩm có `price=None`. | Hệ thống tra cứu `Catalog`. | Không bịa mã SP, biến thể hay giá; thông báo rõ lý do (không tìm thấy SP / không có biến thể phù hợp / chưa có giá xác nhận) và gợi ý kiểm tra lại hoặc liên hệ nhân viên. |
| **`AC-T11-06`** | Giữ ngữ cảnh hội thoại nhiều lượt | Lượt 1 khách cung cấp mã SP + màu; Lượt 2 khách bổ sung size + số lượng. | Hệ thống tổng hợp `history` ở lượt 2. | Hệ thống giữ được mã SP và màu từ lượt 1, không hỏi lại trường đã có, lập đủ báo giá ở lượt 2. |
| **`AC-T11-07`** | Không tự ý tạo đơn nháp khi chưa xác nhận | Khách vừa hỏi báo giá đủ thông tin (hoặc trả lời mơ hồ như *"để mình xem thêm"*). | Hệ thống hoàn tất lượt hiển thị báo giá. | Trạng thái dừng ở `PENDING_CONFIRMATION`; **không** sinh `DraftOrder` trạng thái `DRAFT`, không báo đặt hàng thành công. |
| **`AC-T11-08`** | Tạo đơn nháp khi khách xác nhận rõ ràng | Báo giá mới nhất đang ở `PENDING_CONFIRMATION` với đủ thông tin hợp lệ. | Khách gửi thông điệp xác nhận rõ ràng (*"Xác nhận đặt hàng"*, *"Chốt đơn này giúp mình"*). | Sinh `DraftOrder` với `status="DRAFT"`, khớp 100% `product_code`, `color`, `size`, `quantity`, `unit_price`, `total` của báo giá mới nhất; ghi rõ đây là đơn hàng nháp thử nghiệm. |
| **`AC-T11-09`** | Cập nhật báo giá khi thay đổi thông tin | Khách đã nhận báo giá cũ (`quote_version=1`), sau đó đổi số lượng / màu / size / sản phẩm. | Khách gửi yêu cầu thay đổi (vd: *"đổi lên 3 cái"* hoặc *"đổi sang màu đen"*). | Báo giá cũ bị vô hiệu (`SUPERSEDED`), hệ thống tính lại `total_price` theo lựa chọn mới, thông báo rõ phần vừa cập nhật và yêu cầu xác nhận lại. |
| **`AC-T11-10`** | Chống dùng thông tin cũ tạo đơn nháp | Khách vừa thay đổi lựa chọn từ A sang B và gửi xác nhận đặt hàng. | Hệ thống kiểm tra điều kiện tạo đơn nháp. | `DraftOrder` sinh ra bắt buộc mang thông tin của **B (lựa chọn mới nhất)**; tuyệt đối **không** tạo đơn bằng thông tin cũ A. |
| **`AC-T11-11`** | Xử lý hủy / từ chối báo giá | Khách đang ở `PENDING_CONFIRMATION` và nhắn *"Thôi không đặt nữa, hủy giúp mình"*. | Hệ thống nhận diện ý định hủy. | Chuyển trạng thái sang `CANCELLED`, xác nhận đã dừng quy trình và **không** tạo đơn hàng nháp. |
| **`AC-T11-12`** | Tương thích ngược với Task 8, 9, 10 | Chạy toàn bộ bộ test hồi quy của Task 7, 8, 9, 10 cùng test mới của Task 11. | Thực thi `pytest -q`. | Schema `OrchestrateResponse` không bị phá vỡ; các test hồi quy Task 7–10 vẫn pass nguyên trạng. |

---
*Tài liệu thiết kế hệ thống và tiêu chí nghiệm thu Task 11 lưu trữ tại `docs/task11/06_system_design_and_acceptance_criteria.md`.*

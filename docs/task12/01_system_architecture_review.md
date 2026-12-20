# RÀ SOÁT KIẾN TRÚC HỆ THỐNG – TASK 12.3
## ĐÓNG GÓI DOCKER & CHUẨN BỊ TÍCH HỢP AI SERVICE VỚI WEB BACKEND

* **Dự án:** For Her Fashion AI (`for-her-fashion-ai`)
* **Người phụ trách:** Trần Phú Quốc – Rà soát kiến trúc hệ thống (Task 12.3)
* **Hỗ trợ:** Nguyễn Thị Hồng Phúc (AI Project Leader)
* **Nhánh thực hiện:** `task12-docker-integration-preparation`
* **Ngày lập:** 16/12/2026
* **Căn cứ mã nguồn thực tế:** `app/main.py`, `app/config.py`, `app/schemas.py`, `app/pipeline.py`, `app/modules/sales_assistant/`, `app/modules/size_consultant/`, `app/modules/quotation_order/`, `Dockerfile`, `docker-compose.yml`, `.env.example`.

---

## 1. RÀ SOÁT KIẾN TRÚC AI SERVICE HIỆN TẠI

### 1.1. Cấu trúc tổng thể & Hai chế độ vận hành
AI Service được xây dựng bằng **FastAPI + Pydantic v2**, đóng gói trong container Docker (cổng `8000`) với hai endpoint chính:
* `GET /health`: Kiểm tra trạng thái sống (`status`), chế độ LLM (`llm_mode`), phiên bản prompt (`prompt_version`) và trạng thái Circuit Breaker của các provider.
* `POST /v1/ai/orchestrate`: Điểm tiếp nhận duy nhất cho toàn bộ nghiệp vụ hội thoại (Task 7–11).

Hiện tại, bên trong `Orchestrator` (`app/pipeline.py`), luồng xử lý đang rẽ nhánh theo biến cấu hình `SALES_FIXTURE_ENABLED`:
1. **Chế độ PoC / Dữ liệu mẫu (`SALES_FIXTURE_ENABLED=true`):**
   * Yêu cầu đi qua lớp tiền xử lý (`sanitize.py`), che PII (`pii.py`), kiểm duyệt đầu vào (`guard.py`), NLU (`nlu.py`), sau đó chuyển vào `SalesAssistant` (`app/modules/sales_assistant/service.py`).
   * `SalesAssistant` đọc dữ liệu JSON tĩnh (`forher_dataset_v2.10.json`, `ForHer_AI_Quotation_Order_Assistant_v2.11.1.json`) qua `Catalog`, điều phối sang `SizeConsultant` (Task 10) hoặc `QuotationOrder` (Task 11).
2. **Chế độ Tích hợp Backend (`SALES_FIXTURE_ENABLED=false` – mặc định cho môi trường triển khai):**
   * `Orchestrator` chạy luồng `Plan` dựa hoàn toàn trên dữ liệu xác thực do Backend gửi kèm trong `RequestContext` (`product`, `products`, `size_recommendation`, `policies`, `draft_order`).
   * Khi thiếu dữ liệu xác thực, AI Service trả về `status="need_tool"` kèm danh sách `tool_calls` để Backend gọi nghiệp vụ tương ứng rồi gửi lại request tiếp theo cho AI Service (tối đa `max_loops=3` vòng).
   * Nếu `LLM_MODE=live`, `LLMClient` gọi API OpenAI-compatible qua HTTPS, có cơ chế Retry + Backoff, Fallback provider và Circuit Breaker (`app/breaker.py`).

### 1.2. Sơ đồ kiến trúc hiện tại (PoC & Docker Task 12)

```mermaid
flowchart LR
    Client["Client / Swagger / TestClient"] -->|POST /v1/ai/orchestrate + X-Service-Key| FastAPI["FastAPI Container (:8000)"]
    subgraph AI_Container["AI Service Container (Docker)"]
        FastAPI --> MW["RequestContextMiddleware + Auth (X-Service-Key)"]
        MW --> Pre["Sanitize -> RegexPIIMasker -> Input Guard -> NLU"]
        Pre --> Switch{"SALES_FIXTURE_ENABLED?"}
        Switch -- "true (PoC)" --> Sales["SalesAssistant"]
        Sales --> Size["SizeConsultant (Task 10)"]
        Sales --> Quote["QuotationOrder (Task 11)\n[OrderedDict in RAM]"]
        Sales -.-> JSON[("Fixture JSON\nv2.10 / v2.11.1")]
        Switch -- "false (Integration)" --> Orch["Orchestrator (Task 8)\n[Stateless + Tool Loop]"]
        Orch --> LLM["LLMClient + CircuitBreaker\n(Mock / Live HTTPS)"]
        LLM --> OutGuard["Output Guard"]
    end
```

---

## 2. RANH GIỚI TRÁCH NHIỆM GIỮA AI SERVICE VÀ WEB BACKEND

Để đảm bảo nguyên tắc **"AI không tự suy đoán giá, tồn kho, size hoặc tạo đơn kinh doanh thật"**, ranh giới trách nhiệm giữa hai hệ thống được phân định rõ như sau:

| Thành phần nghiệp vụ | Trách nhiệm của AI Service | Trách nhiệm của Web Backend (NestJS) |
| :--- | :--- | :--- |
| **Giao tiếp người dùng & Ngữ cảnh** | Tiếp nhận tin nhắn tự nhiên, nhận diện ý định (`Intent`), bóc tách thực thể (`product_code`, `color`, `size`, số đo, số lượng), sinh câu trả lời tự nhiên và `ui_components`. | Quản lý kênh chat (Web/Widget), lưu trữ lịch sử hội thoại dài hạn và gửi `history` (tối đa 6 lượt) + `conversation_id` sang AI Service. |
| **Sản phẩm, Giá & Tồn kho** | Đọc thông tin từ `RequestContext` để giải thích/gợi ý; tuyệt đối không tự bịa giá hoặc trạng thái còn hàng. | **Source of Truth:** Truy vấn MySQL/WooCommerce, cung cấp `VerifiedProduct` (giá, biến thể, tồn kho) qua `context` hoặc thực thi tool `lookup_product` / `search_products`. |
| **Tư vấn kích cỡ (Size)** | Trích xuất số đo (`chest`, `waist`, `hip`), báo trường thiếu/sai qua `measurement_form`, giải thích kết quả. | Lưu bảng size chuẩn và thực thi `SizeRuleService` (`get_size_recommendation`) khi tích hợp thật (hoặc cung cấp bảng size chuẩn hóa). |
| **Báo giá & Đơn hàng nháp** | Thu thập đủ 4 thông tin, xử lý hội thoại thay đổi/hủy/xác nhận, kiểm tra điều kiện xác nhận. | Tính giá chính thức, áp dụng khuyến mãi/phí ship (nếu có), thực thi `OrderModule.createDraftOrder` (`propose_draft_order`) và lưu đơn nháp vào CSDL. |
| **Chính sách & Chuyển nhân viên** | Trả lời dựa trên `PolicyChunk` được cấp; kích hoạt `handoff=true` + `handoff_button` khi vượt phạm vi hoặc khách yêu cầu. | Lưu tài liệu chính sách/RAG (`search_policy`), tiếp nhận hàng đợi nhân viên (Live Agent Queue) khi `handoff=true`. |
| **Bảo mật & Hạ tầng** | Che PII cơ bản (`phone`, `email`) trước khi gửi LLM đám mây, kiểm duyệt đầu vào/đầu ra, Circuit Breaker. | Xác thực người dùng cuối (JWT), giữ khóa `AI_SERVICE_KEY`, gọi AI Service qua mạng nội bộ. |

---

## 3. RÀ SOÁT CÁCH AI SERVICE TIẾP NHẬN DỮ LIỆU TỪ BACKEND

Hiện tại trong `app/schemas.py` (`RequestContext`) và `app/pipeline.py` (`Orchestrator`), AI Service đang tiếp nhận dữ liệu từ Backend theo cơ chế **Backend-pushed Context + Tool Loop**:

1. **Cơ chế hoạt động:**
   * AI Service **không tự mở kết nối HTTP hay SQL sang Web Backend**. Mọi dữ liệu xác thực đều được NestJS đóng gói vào `OrchestrateRequest.context` (`product`, `products`, `size_recommendation`, `policies`, `draft_order`).
   * Nếu AI Service nhận thấy thiếu dữ liệu để trả lời, nó trả về `status="need_tool"` cùng `tool_calls` (tên tool + tham số). NestJS Backend thực thi nghiệp vụ tương ứng, điền kết quả vào `context` và gọi lại `POST /v1/ai/orchestrate`.
2. **Đánh giá & Khoảng trống cần lưu ý khi tích hợp Task 9–11:**
   * Khi `SALES_FIXTURE_ENABLED=false`, các module mới của Task 9–11 (`SalesAssistant`, `SizeConsultant`, `QuotationOrder`) **chưa được nối vào luồng `Orchestrator`** mà mới chạy độc lập ở chế độ fixture JSON.
   * Cần thống nhất với nhóm Web: giữ nguyên mô hình **NestJS đẩy `context` (push)** qua `tool_calls` hay bổ sung **Adapter gọi API chỉ-đọc của NestJS (pull)**. Theo thiết kế hiện tại của Task 8, mô hình **NestJS thực thi tool và đẩy `context`** an toàn hơn vì AI Service không cần giữ DB credentials hay phân quyền phức tạp.

---

## 4. QUẢN LÝ BIẾN MÔI TRƯỜNG & SERVICE ACCOUNT

### 4.1. Quản lý biến môi trường (`app/config.py`, `.env.example`, `docker-compose.yml`)
* **Đã đạt:**
  * Sử dụng `pydantic-settings` (`Settings`), tự động đọc `.env` hoặc biến môi trường hệ điều hành.
  * Các khóa bí mật (`ai_service_key`, `llm_api_key`, `llm_fallback_api_key`) đều dùng kiểu `SecretStr` kèm `hide_input_in_errors=True`, ngăn rò rỉ khóa trong log lỗi.
  * `Settings.validate_live_settings` ép buộc `LLM_BASE_URL` và `LLM_FALLBACK_BASE_URL` phải dùng `https://` và không chứa thông tin đăng nhập trên URL khi chạy `LLM_MODE=live`.
  * `.gitignore` và `.dockerignore` đã loại trừ `.env`, `.venv`, `__pycache__`, đảm bảo không lộ khóa lên GitHub hoặc Docker image.
* **Điểm cần lưu ý:**
  * Trong `.env.example` và `docker-compose.yml`, `AI_SERVICE_KEY` mặc định đang để trống. Khi chạy `LLM_MODE=live` hoặc triển khai tích hợp với Backend, cần kiểm tra bắt buộc thiết lập `AI_SERVICE_KEY` khác rỗng.

### 4.2. Cơ chế xác thực Service Account (`app/main.py:143–146`)
* **Hiện trạng:** AI Service xác thực caller thông qua header `X-Service-Key`, đối chiếu bằng hàm `hmac.compare_digest` với `AI_SERVICE_KEY`.
* **Rủi ro phát hiện:**
  * Hiện tại câu lệnh là `if expected and not compare_digest(...)`: nếu `AI_SERVICE_KEY` bị bỏ trống (như mặc định `.env.example`), AI Service sẽ **tắt hoàn toàn kiểm tra xác thực** (ai gọi cũng trả HTTP 200).
  * Chưa có cơ chế **Service Account JWT** hoặc **xoay khóa (key rotation)** nếu triển khai nhiều service gọi vào AI Service.
* **Đề xuất:**
  * Ở môi trường Staging/Integration, bắt buộc đặt `AI_SERVICE_KEY` (tối thiểu 32 ký tự ngẫu nhiên) và chỉ expose cổng container trong mạng Docker nội bộ (không mở thẳng ra Internet công cộng).
  * Ở pha Production, xem xét bổ sung xác thực bằng JWT (mà nhóm Web cấp cho Service Account) hoặc kiểm tra thêm `AI_SERVICE_KEY` bắt buộc khi `APP_ENV != "local"`.

---

## 5. ĐÁNH GIÁ CÁCH LƯU TRẠNG THÁI HỘI THOẠI HIỆN TẠI

Qua kiểm tra toàn bộ mã nguồn, hệ thống đang có **hai cơ chế lưu trạng thái khác nhau** giữa Task 8–10 và Task 11:

1. **Task 8, 9, 10 (`Orchestrator`, `SalesAssistant`, `SizeConsultant`): Stateless (Không lưu trạng thái trong AI Service)**
   * Dựa hoàn toàn vào `history: list[Turn]` (tối đa `MAX_HISTORY = 6` lượt) do client/Backend gửi lên mỗi request.
   * **Ưu điểm:** Khởi động lại container không mất dữ liệu, chạy nhiều Uvicorn workers (`--workers N`) hoặc scale nhiều container không bị lỗi.
   * **Hạn chế:** Giới hạn `MAX_HISTORY = 6` có thể làm rơi ngữ cảnh nếu khách hỏi dài hơn 6 lượt trước khi chốt đơn.
2. **Task 11 (`QuotationOrder` trong `app/modules/quotation_order/service.py:56–60`): Stateful In-Memory**
   * `QuotationOrder` lưu `selection`, `quote`, `draft`, `quote_version` trong `self.sessions: OrderedDict[str, Conversation]` kèm `threading.Lock()` **nằm trực tiếp trong RAM của process Python**.
   * **Ảnh hưởng nghiêm trọng khi chạy Docker / Production thật:**
     * **Khi container khởi động lại (restart/redeploy):** Toàn bộ phiên báo giá và đơn hàng nháp đang chờ xác nhận trong RAM sẽ **bị mất sạch**.
     * **Khi chạy nhiều worker (`uvicorn --workers 2+`) hoặc nhiều container sau Load Balancer:** Mỗi worker có một `OrderedDict` riêng biệt. Lượt 1 khách hỏi báo giá rơi vào Worker 1, lượt 2 khách xác nhận rơi vào Worker 2 $\rightarrow$ Worker 2 không thấy báo giá cũ, dẫn đến báo lỗi hoặc mất ngữ cảnh.
* **Hướng xử lý đề xuất:**
  * **Ngắn hạn (Task 12):** Giữ chạy `1 worker` trong Docker (`uvicorn app.main:app --host 0.0.0.0 --port 8000`) và ghi nhận rõ giới hạn này trong tài liệu vận hành.
  * **Trước khi triển khai thật:** Chuyển trạng thái phiên báo giá (`QuotationState`) ra **Redis dùng chung** (theo `conversation_id`) hoặc để **NestJS Backend lưu trong DB/Redis** và truyền kèm vào `RequestContext` mỗi lượt gọi, đưa AI Service về trạng thái **stateless 100%**.

---

## 6. ĐỀ XUẤT KIẾN TRÚC TÍCH HỢP DỰ KIẾN (AI SERVICE ↔ WEB BACKEND)

### 6.1. Nguyên tắc kiến trúc tích hợp
1. **Single Entry Point từ Web Backend:** Giao diện Web/Chatbot chỉ giao tiếp với **NestJS Web Backend**; NestJS là lớp điều phối gọi vào **AI Service** qua mạng nội bộ Docker (`http://ai-service:8000/v1/ai/orchestrate`) kèm `X-Service-Key` và `X-Request-ID`.
2. **Backend giữ Source of Truth & Trạng thái dài hạn:** NestJS quản lý CSDL sản phẩm/giá/tồn kho, quy tắc size chuẩn, đơn hàng nháp, lịch sử hội thoại và phiên báo giá (`Redis`/`MySQL`).
3. **AI Service Stateless:** Không giữ `OrderedDict` trong RAM khi lên production; mọi dữ liệu nghiệp vụ mới nhất đi qua `RequestContext` (hoặc `tool_calls`).

### 6.2. Sơ đồ kiến trúc tích hợp dự kiến

```mermaid
flowchart TB
    User["Khách hàng (Web / Chat Widget)"] -->|HTTPS| WebBE["NestJS Web Backend (API Gateway + Business Logic)"]
    
    subgraph Private_Net["Private Docker / Internal Network"]
        WebBE <-->|SQL / Cache| DB[("MySQL + Redis\n(Catalog, SizeRule, DraftOrder, SessionState)")]
        WebBE -->|"1. POST /v1/ai/orchestrate\n(X-Service-Key + history + context)"| AISvc["AI Service Container (FastAPI - Stateless)"]
        AISvc -->|"2a. Trả need_tool (nếu thiếu dữ liệu)"| WebBE
        AISvc -->|"2b. Trả reply_text + ui_components + handoff"| WebBE
    end

    AISvc -->|"HTTPS (PII Masked)"| LLM["External LLM Provider\n(Primary + Fallback + Circuit Breaker)"]
    WebBE -->|"handoff = true"| Agent["Live Agent Queue (Nhân viên tư vấn)"]
```

---

## 7. CÁC ĐIỂM CẦN THỐNG NHẤT VỚI NHÓM WEB

Trước khi bước vào giai đoạn tích hợp thực tế sau Task 12, nhóm AI và nhóm Web cần thống nhất **6 đầu mục** sau:

1. **Cơ chế trao đổi dữ liệu (Push vs Pull):** Xác nhận NestJS sẽ thực hiện vòng lặp `need_tool` $\rightarrow$ đẩy dữ liệu vào `RequestContext` (theo hợp đồng Task 8), hay cung cấp REST API Swagger chỉ-đọc để AI Service gọi trực tiếp.
2. **Lưu trữ trạng thái báo giá & hội thoại (`Session State`):** Thống nhất NestJS lưu toàn bộ trạng thái báo giá (`quote_version`, `selection`, `draft`) vào DB/Redis rồi truyền sang `RequestContext`, hay cấp một instance Redis dùng chung cho AI Service.
3. **Cấu trúc xác thực Service Account:** Chốt dùng chung `X-Service-Key` trong mạng nội bộ Docker hay nâng cấp lên Service Account JWT (do NestJS cấp) kèm quy trình xoay khóa.
4. **Hợp đồng Swagger cho Sản phẩm, Size & Đơn nháp:** Nhóm Web bàn giao Swagger cho các API: tra cứu sản phẩm/biến thể theo SKU, kiểm tra tồn kho thực tế, tính bảng size chuẩn (`SizeRuleService`), tạo đơn nháp (`createDraftOrder`) và hàng đợi chuyển nhân viên (`handoff`).
5. **Chính sách che dữ liệu cá nhân (PII) trước khi gọi LLM đám mây:** Hiện `RegexPIIMasker` mới che SĐT và Email; cần thống nhất việc NestJS không gửi địa chỉ giao hàng / họ tên thật sang AI Service (chỉ thu thập thông tin giao hàng qua form riêng phía Web sau bước xác nhận đơn).
6. **Cấu hình mạng & Timeout đồng bộ:** Hiện `LLM_TIMEOUT_SECONDS=8` (cộng tối đa `max_loops=3` và retries); nhóm Web cần cấu hình HTTP client timeout phía NestJS lớn hơn ngưỡng tổng xử lý của AI Service (khuyến nghị `>= 15–20 giây`) và xử lý đúng mã lỗi `401`, `422`, `499`, `500`.

---
*Tài liệu rà soát kiến trúc hệ thống Task 12.3 lưu trữ tại `docs/task12/01_system_architecture_review.md`.*

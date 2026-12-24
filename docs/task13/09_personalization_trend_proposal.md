# ĐỀ XUẤT CÁ NHÂN HÓA GỢI Ý SẢN PHẨM & PHÂN TÍCH TREND – TASK 13.8
## DỰ ÁN: FOR HER FASHION AI

* **Người phụ trách chính:** Trần Phú Quốc (AI System Analysis & Design)
* **Người hỗ trợ:** Nguyễn Đặng Xuân Phát (Frontend/UI)
* **Người review:** Nguyễn Thị Hồng Phúc (AI Project Leader)
* **Nhánh thực hiện:** `task13-sales-assistant-crm-mvp`
* **Ngày lập:** 24/12/2026
* **Phạm vi:** Tài liệu nghiên cứu mở rộng (không bắt buộc triển khai prototype trong Core MVP Task 13)
* **Căn cứ đối chiếu:** `docs/task13/04_data_schema_mapping.md`, `app/modules/sales_assistant/`, `app/modules/size_consultant/`, `app/modules/quotation_order/`.

---

## 1. MỤC TIÊU & BỐI CẢNH NGHIÊN CỨU

Sau khi hoàn thành Core MVP (tư vấn sản phẩm, tư vấn size, báo giá, tạo đơn nháp và lưu hồ sơ CRM Lite), hệ thống hội thoại sẽ tích lũy dữ liệu tương tác tự nhiên của khách hàng. Tài liệu này đề xuất phương án mở rộng cho giai đoạn sau MVP gồm:
1. Cách ghi nhận sở thích và nhu cầu mua sắm từ hội thoại, kèm yêu cầu bảo vệ dữ liệu cá nhân.
2. Lộ trình gợi ý sản phẩm cá nhân hóa gắn với điều kiện chuyển cấp dữ liệu.
3. Cách tổng hợp sản phẩm, màu sắc, kích cỡ được quan tâm và bộ chỉ số theo dõi xu hướng (Trend).
4. Dữ liệu cần bổ sung, rủi ro giả định và lộ trình triển khai sau MVP.

---

## 2. CÁCH GHI NHẬN SỞ THÍCH VÀ NHU CẦU MUA SẮM

Trong hội thoại, khách hàng thường nêu nhu cầu theo ngữ cảnh (ví dụ: *"tìm đầm đi tiệc, thích màu pastel, form suông"*). Hệ thống phân tách hai loại dữ liệu thu thập:

### 2.1. Dữ liệu tường minh do khách hàng cung cấp
Theo báo cáo *The State of Fashion: Technology* (McKinsey & The Business of Fashion, 2022), việc siết chặt quy định bảo vệ dữ liệu cùng động thái của Apple và Google làm hạn chế dữ liệu bên thứ ba, khiến các doanh nghiệp tập trung hơn vào thu thập dữ liệu bên thứ nhất (first-party data) và cá nhân hóa dựa trên dữ liệu khách hàng trực tiếp cung cấp.

Trong For Her Fashion AI, các thông tin khách hàng chủ động nêu và xác nhận được lưu vào `confirmed_preferences` và `purchase_needs` của CRM Lite:
* Thông tin kích cỡ: số đo (`chest`, `waist`, `hip`), `recommended_size` kèm `customer_size_confirmed=true` khi khách xác nhận lựa chọn.
* Thuộc tính ưa thích: màu sắc (`preferred_colors`), chất liệu, phom dáng, khoảng ngân sách (`max_price`).
* Nhu cầu theo dịp mặc: công sở, đi tiệc, dạo phố, du lịch gắn trạng thái `active` hoặc `completed`.

### 2.2. Tín hiệu ngầm định từ tương tác
Thu thập từ hành vi trong phiên chat và hệ thống Web (khi tích hợp), lưu vào `interests` kèm thời gian ghi nhận để giảm trọng số theo thời gian:
* Sản phẩm, danh mục (`dam`, `ao`, `quan`, `ao_dai`, `ao_ba_ba`), màu sắc được hỏi nhiều lần trong `product_search` và `product_info`.
* Biến thể từng được lập `CheckoutQuote` nhưng chưa chốt đơn.
* Dữ liệu Web liên kết: `WishlistItem`, lịch sử `OrderItem`.
* Nhu cầu chưa có sản phẩm đáp ứng: các câu hỏi trả về 0 kết quả (`Zero-Result Queries`).

### 2.3. Nguyên tắc ghi nhận, đồng ý và thời hạn lưu dữ liệu
* **Tách hỏi thử và xác nhận:** Chỉ cập nhật `confirmed_preferences` khi khách xác nhận rõ hoặc hoàn tất báo giá/đơn nháp; không mặc định gán thành sở thích cố định khi khách mới hỏi tham khảo.
* **Thông báo, đồng ý và thời hạn lưu (Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15, hiệu lực từ 01/01/2026):** Việc ghi nhận sở thích ngầm kèm trọng số theo thời gian là hoạt động lập hồ sơ khách hàng. Hệ thống cần thông báo rõ mục đích và xin sự đồng ý (opt-in) trước khi lưu hồ sơ sở thích dài hạn, đặt thời hạn lưu giữ (TTL) cho `interests` không còn tương tác, và có cơ chế xóa hoặc ẩn danh hồ sơ khi khách yêu cầu. Nghĩa vụ pháp lý cụ thể cần doanh nghiệp xác nhận với bộ phận pháp chế.
* **Tách biệt định danh khi phân tích chung:** Không đưa số điện thoại, email, địa chỉ vào tập dữ liệu tổng hợp xu hướng.

---

## 3. PHƯƠNG PHÁP GỢI Ý SẢN PHẨM & ĐIỀU KIỆN CHUYỂN CẤP

Hiện tại catalog thử nghiệm chỉ có 15–30 sản phẩm mẫu, lượng đơn và hồ sơ khách hàng còn nhỏ. Do đó, các phương pháp gợi ý phải đi theo từng cấp độ gắn với điều kiện dữ liệu thực tế:

### Cấp độ 1: Lọc theo luật và độ vừa (Rule-based & Fit-Aware Scoring)
* **Điều kiện bắt đầu:** Đã có CRM Lite lưu `confirmed_preferences` và catalog đã bổ sung `occasion_tags`.
* **Cách hoạt động:** Xếp hạng sản phẩm trong `Catalog` bằng điểm cộng theo quy tắc xác định:
  * Lọc cứng qua `SizeConsultant` để ưu tiên các mẫu còn biến thể đúng size của khách (`in_stock=true`).
  * Cộng điểm cho mẫu khớp `preferred_colors`, `category` trong `interests` và khoảng ngân sách lịch sử.
  * Giải thích được căn cứ gợi ý cho khách (ví dụ: khớp màu đã chọn và còn hàng size M), không cần dữ liệu lớn.

### Cấp độ 2: Gợi ý theo phiên và mô hình lai (Session-Based & Hybrid Recommender)
* **Điều kiện bắt đầu:** Catalog đạt tối thiểu khoảng 100–200 sản phẩm hoạt động, có tối thiểu 500–1.000 đơn hàng/phiên tương tác có nhãn phản hồi (`OrderItem`, `WishlistItem`) để tránh ma trận dữ liệu quá thưa (con số cụ thể do nhóm chốt khi vào pha tích hợp).
* **Cách hoạt động:**
  * **Gợi ý theo phiên (Session-Based):** Phân tích chuỗi câu hỏi ngay trong `conversation_id` hiện tại để phục vụ khách vãng lai chưa có hồ sơ dài hạn (vì nhu cầu thời trang thay đổi theo từng dịp).
  * **Lọc theo nội dung (Content-Based):** Dùng embedding văn bản/hình ảnh sản phẩm (phom dáng, chất liệu, dịp mặc) để gợi ý mẫu mới nhập kho chưa có lượt mua (giải quyết Cold-Start).
  * **Lọc cộng tác (Collaborative Filtering):** Tìm nhóm sản phẩm hay được mua/lưu cùng nhau từ `OrderItem` và `WishlistItem`, sau đó vẫn lọc qua `SizeConsultant` trước khi trả lời khách.

### Cấp độ 3: Gợi ý phối đồ hoàn chỉnh (Complete-the-Look)
* **Điều kiện bắt đầu:** Đạt đủ điều kiện của Cấp độ 2, có dữ liệu gán nhãn phối bộ (outfit tags) trên catalog và lịch sử mua nhiều món trong cùng một đơn.
* **Cách hoạt động:** Khi khách chọn một món lẻ (ví dụ quần baggy hoặc chân váy), AI gợi ý thêm áo hoặc phụ kiện cùng tông và phù hợp dịp mặc.
* *(Ghi chú về số liệu tham khảo ngành: các case study của nhà cung cấp về tính năng gợi ý phối đồ công bố mức tăng AOV rất khác nhau, từ khoảng 3% đến 39% — ví dụ Forrester TEI của Stylitics ghi nhận 10%, PUMA 3%, Boohoo 12%, Stefanel 23%, Rhone 39%; các số này chưa được kiểm chứng độc lập và không dùng làm mức kỳ vọng cho For Her Fashion).*

---

## 4. TỔNG HỢP SẢN PHẨM, MÀU SẮC VÀ SIZE ĐƯỢC QUAN TÂM

Luồng tổng hợp chạy định kỳ (theo ngày/tuần) qua 3 bước:
1. **Ghi nhận sự kiện hội thoại ẩn danh:** Mỗi lượt gọi `POST /v1/ai/orchestrate` ghi lại bản ghi không chứa PII, gồm `timestamp`, `intent`, `product_codes`, `product_type`, `colors`, `sizes`, `measurements_bucket`, `budget_range`, `result_count`, `quote_created`, `draft_created`, `reason`.
2. **Tổng hợp theo thuộc tính:**
   * Theo sản phẩm (`product_code`, `sku`): đếm lượt hỏi thông tin, tư vấn size, lập báo giá và tạo đơn nháp.
   * Theo màu sắc & chất liệu: chuẩn hóa các từ đồng nghĩa (ví dụ `"kem"`, `"be"`) về danh sách `colors` chuẩn của cửa hàng.
   * Theo kích cỡ (`size_code` và nhóm số đo): thống kê phân bố nhu cầu `S / M / L / XL / FREESIZE` và tỷ lệ rơi vào nhánh `out_of_range`.
3. **Phân tích lệch cầu & phễu chuyển đổi:** Đối chiếu giữa nhu cầu khách hỏi trong chat với tồn kho và đơn hàng thực tế:
   * Mẫu được hỏi và báo giá nhiều nhưng ít chốt $\rightarrow$ kiểm tra lại giá, mô tả hoặc tình trạng thiếu size lẻ.
   * Màu sắc/size khách hỏi nhiều nhưng gặp `out_of_stock` hoặc `Zero-Result` $\rightarrow$ làm dữ liệu tham khảo cho việc nhập hàng.

---

## 5. CHỈ SỐ THEO DÕI XU HƯỚNG (TREND KPIs)

| Nhóm | Tên chỉ số | Công thức / Điều kiện tính | Ý nghĩa sử dụng |
| :--- | :--- | :--- | :--- |
| **Xu hướng nhu cầu** | **Demand Velocity** | `(Lượt hỏi tuần này - Tuần trước) / Tuần trước`. **Điều kiện:** chỉ tính khi tuần trước đạt ngưỡng tối thiểu (ví dụ $\ge 20$ lượt/tuần) để tránh nhiễu khi số lượng quá nhỏ (như 2 lên 4 lượt = +100%). | Nhận biết nhóm sản phẩm/màu sắc tăng nhu cầu thực sự theo tuần. |
| **Xu hướng nhu cầu** | **Top Requested Attributes** | Xếp hạng Top 10 `product_code`, `color`, `size_code`, `occasion` theo tuần/tháng | Hỗ trợ ưu tiên hiển thị và nhập hàng. |
| **Xu hướng nhu cầu** | **Zero-Result Rate** | `Số lượt tìm kiếm trả về 0 sản phẩm / Tổng số lượt tìm kiếm` | Phát hiện sản phẩm, size hoặc mức giá khách cần nhưng danh mục chưa có. |
| **Size & Vận hành** | **Size Demand vs. Stock Gap** | Chênh lệch tỷ lệ giữa `recommended_size` được hỏi và tồn kho thực tế theo size | Phát hiện tình trạng lệch cơ cấu size nhập kho. |
| **Size & Vận hành** | **Out-of-Range Size Rate** | `Số lượt vượt giới hạn bảng size / Tổng lượt tư vấn size` | Đánh giá nhu cầu bổ sung bảng size lớn/nhỏ được xác nhận. |
| **Size & Vận hành** | **Fit-Related Return Rate** *(Pha tích hợp)* | `Số đơn hoàn trả do không vừa size / Tổng đơn có AI tư vấn size` | Kiểm tra độ chính xác của `SizeConsultant` trên đơn hàng thật. |
| **Hiệu quả gợi ý** | **Recommendation CTR & Attribution Rate** | Tỷ lệ khách chọn mẫu AI gợi ý; tỷ lệ đơn nháp/đơn hàng có phát sinh từ gợi ý | Đánh giá mức độ phù hợp của hệ thống gợi ý. |
| **Hiệu quả gợi ý** | **Conversational CVR & AOV** | Tỷ lệ phiên chat tạo `DraftOrder` / `Order`; giá trị đơn trung bình theo phiên | Đo hiệu quả chuyển đổi thực tế (chỉ tính khi tích hợp đơn thật). |

---

## 6. DỮ LIỆU CẦN THIẾT & GHI CHÚ TÊN FIELD

### 6.1. Dữ liệu đã có / đang chuẩn hóa ở Task 13
* **Sản phẩm & biến thể:** `product_code`, `product_name`, `sku`, `color`, `size_code`, `price`, `in_stock`, `material`.
* **Kích cỡ:** `size_chart_id`, `measurements`, `recommended_size`, `customer_size_confirmed`.
* **CRM Lite & giao dịch:** `customer_id`, `interests`, `confirmed_preferences`, `purchase_needs`, `conversation_summary`, `CheckoutQuote`, `OrderItem`.

> **Ghi chú tương thích tên field (theo Review Task 13.3):** Tài liệu này dùng `size_code` và `size_chart_id` theo chuẩn tầng CRM Lite và DTO tích hợp Backend (`04_data_schema_mapping.md`). Trong các `ui_components` và `DraftOrder` hiện tại của Task 8–11, hệ thống vẫn giữ `size` và `chart_id` và ánh xạ qua lớp adapter để không làm gãy kiểm thử cũ.

### 6.2. Dữ liệu cần bổ sung sau MVP
1. **Nhãn ngữ cảnh sản phẩm:** Thêm `occasion_tags` (dịp mặc), `style_tags` (phong cách) và `fit_type` (phom dáng) vào bảng `Product` — hiện `service.py` (Task 9) chưa có nhãn dịp mặc nên phải báo giới hạn khi khách hỏi theo dịp.
2. **Event Log tương tác ẩn danh (`ai_interaction_events`):** Lưu `intent`, thuộc tính trích xuất, `result_count`, `recommended_codes`, `selected_code`, `quote_id`, `draft_created`.
3. **Phản hồi sau mua từ Backend:** `order_status` thực tế và `return_reason` (hoàn hàng do chật/rộng, khác màu, đổi ý).
4. **Ảnh sản phẩm chuẩn hóa:** Để phục vụ trích xuất đặc trưng hình ảnh khi đủ điều kiện lên Cấp độ 2.

---

## 7. RỦI RO, GIẢ ĐỊNH & LỘ TRÌNH SAU MVP

### 7.1. Rủi ro và giả định cần kiểm soát
* **Dữ liệu thưa (Cold-Start):** Mẫu mới nhập hoặc khách mới chưa có lịch sử sẽ không dùng được lọc cộng tác; cần dựa vào `SizeConsultant` và thuộc tính nội dung ở Cấp độ 1.
* **Bộ lọc quá hẹp:** Nếu kết hợp đồng thời nhiều điều kiện (size + màu + ngân sách + sở thích cũ), số mẫu trả về có thể bằng 0. Cần cơ chế nới lỏng dần tiêu chí mềm (giữ cứng size và tồn kho, nới màu/giá) kèm thông báo rõ cho khách.
* **Sở thích suy ra sai & hỏi hộ người khác:** Khách có thể mua tặng hoặc hỏi hộ bạn bè với số đo/màu sắc khác hẳn bản thân. Nếu tự động ghi đè vào `confirmed_preferences` sẽ làm sai lệch gợi ý về sau; cần hỏi xác nhận trước khi cập nhật hồ sơ chính.

### 7.2. Lộ trình triển khai sau khi hoàn thành MVP
1. **Pha 1 – Đo lường & Báo cáo Trend cơ bản (Ngay sau MVP):** Tích hợp Event Log ẩn danh vào `POST /v1/ai/orchestrate`, bổ sung `occasion_tags` / `style_tags` / `fit_type` cho danh mục và dựng báo cáo Trend cơ bản (Top SP/màu/size, tỷ lệ `Zero-Result`).
2. **Pha 2 – Cá nhân hóa Cấp độ 1 & Tích hợp Backend:** Đọc `confirmed_preferences` từ CRM Lite/Backend để xếp hạng gợi ý, lọc qua `SizeConsultant` để ưu tiên mẫu còn hàng đúng size khách.
3. **Pha 3 – Mô hình lai (Cấp độ 2–3):** Triển khai gợi ý theo phiên, Hybrid Recommender và gợi ý phối đồ khi đạt ngưỡng dữ liệu đơn hàng/sản phẩm tối thiểu.
4. **Hướng nghiên cứu xa (chưa xét triển khai):** Chuẩn hóa metadata cho công cụ tìm kiếm AI (GEO) và đối chiếu tín hiệu mạng xã hội (TikTok, Instagram, Pinterest) hiện chưa có nguồn dữ liệu, quyền truy cập và dự toán chi phí nên chỉ ghi nhận để xem xét ở các giai đoạn mở rộng sau Pha 3.

---

## 8. NGUỒN THAM KHẢO & ĐỐI CHIẾU

1. **Báo cáo ngành:** McKinsey & The Business of Fashion (BoF), *The State of Fashion: Technology* (2022) — về cá nhân hóa, thu thập dữ liệu bên thứ nhất và tác động của việc hạn chế dữ liệu bên thứ ba.
2. **Tài liệu nội bộ dự án:** `docs/task13/04_data_schema_mapping.md`, `app/modules/sales_assistant/`, `app/modules/size_consultant/`, `app/modules/quotation_order/`.
3. **Tài liệu/case study từ nhà cung cấp (chưa kiểm chứng độc lập, chỉ dùng tham khảo khái niệm và KPI):**
   * *Conversational Commerce & Fashion AI:* blog sản phẩm của Kleep.ai, Vizio.ai, Okundata (trích xuất thuộc tính hội thoại, Size Curve, Fit-Related Return Rate).
   * *AOV & Outfit Recommendation Case Studies:* báo cáo Forrester TEI của Stylitics và số liệu tự công bố của các thương hiệu/nhà cung cấp (PUMA, Boohoo, Stefanel, Rhone).
   * *Trend Forecasting & Session-Based Recommendation:* blog kỹ thuật của Heuritech và tài liệu tổng quan về Session-Based Recommendation Systems.

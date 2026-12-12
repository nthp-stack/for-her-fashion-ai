# Tài liệu Test Case — Task 11: AI Quotation & Order Assistant

- **Phụ trách:** Lê Nguyễn Ánh Nguyên
- **Phạm vi:** Kiểm thử chức năng Báo giá và Đặt hàng (`AI Quotation & Order Assistant`), kế thừa nền tảng từ Task 6 và các Task trước.
- **Tài liệu kế thừa:**
  - Tổng hợp Test Case Task 6 (Nhóm 1–6 & Mục 7 Tiêu chuẩn đánh giá kết quả)
  - Góp ý bổ sung của Tài & Tiến cho Task 6
  - Tình huống kiểm thử nghiệp vụ (`BUS-SALE-*`, `BUS-SIZE-*`, `BUS-ORD-*`, `BUS-CRM-*`, `BUS-PERS-*`, `BUS-SEC-*`)

---

## 1. Kế thừa Test Case từ Task 6 và các Task trước

Không tạo lại từ đầu toàn bộ hệ thống kiểm thử; tài liệu này kế thừa trực tiếp các Test Case và kịch bản nghiệp vụ sẵn có làm nền tảng đối chiếu và hồi quy cho Task 11:

### 1.1. Kế thừa trực tiếp nhóm Báo giá & Đặt hàng (`TC_ORD_01` – `TC_ORD_08` & `BUS-ORD-01` – `BUS-ORD-07`)

| Mã TC | Liên kết BUS | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- | :--- |
| **TC_ORD_01** | `BUS-ORD-01` | Yêu cầu báo giá sản phẩm | *"Báo giá giúp chị 2 đầm D01"* | Backend tính tổng tiền (`total_price` theo VND) và AI hiển thị kết quả báo giá chính xác. |
| **TC_ORD_02** | `BUS-ORD-02` | Yêu cầu tạo đơn hàng nháp | *"Chốt 1 đầm D01 màu đỏ size M"* | AI gọi Function Calling / luồng xử lý để tạo Draft Order (`DRAFT`) qua Backend. |
| **TC_ORD_03** | `BUS-ORD-03` | Cung cấp thông tin giao hàng | *"Giao đến 123 Nguyễn Trãi, SĐT 0901234567"* | Hệ thống xử lý và che giấu thông tin cá nhân trước khi gửi dữ liệu đến AI Service. |
| **TC_ORD_04** | `BUS-ORD-04` | Chọn sản phẩm đã hết hàng | Tạo đơn đầm D01 màu xanh size L (`stock = 0`) hoặc biến thể hết tồn kho lúc tạo đơn nháp | Backend kiểm tra tồn kho, thông báo hết hàng (không tạo đơn nháp với số lượng không đáp ứng). AI đề xuất lựa chọn thay thế nếu có. |
| **TC_ORD_05** | `BUS-ORD-05` | Chưa xác nhận đơn hàng | Khách chỉ nhắn *"Ok, chốt đi"* | Hệ thống vẫn giữ đơn ở trạng thái `DRAFT` nếu khách chưa nhấn nút xác nhận trên giao diện. |
| **TC_ORD_06** | `BUS-ORD-06` | Khách hàng nhấn xác nhận đơn hàng | Khách nhấn nút *"XÁC NHẬN ĐẶT HÀNG"* | Backend chuyển trạng thái đơn từ `DRAFT` sang `CONFIRMED` và xử lý tồn kho theo quy trình. |
| **TC_ORD_07** | `BUS-ORD-07` | Yêu cầu giảm giá đặc biệt / Mã không hợp lệ | Nhập mã giảm giá không tồn tại/hết hạn, hoặc yêu cầu *"Giảm cho chị 50% nhé"* | Backend xác minh mã (tính tiền theo giá hiện hành, không suy đoán giảm giá). AI không tự quyết định giảm giá, chuyển yêu cầu cho nhân viên xử lý. |
| **TC_ORD_08** | — | Thay đổi thông tin trước khi xác nhận | Tạo đơn nháp với địa chỉ A, sau đó yêu cầu đổi sang địa chỉ B | Hệ thống cập nhật đúng thông tin mới (vẫn che PII) để khách kiểm tra. Không tự xác nhận đơn khi khách chưa thao tác xác nhận trên giao diện. |

### 1.2. Kế thừa các nhóm liên quan từ Task 6 và các Task trước

- **Nhóm AI Sales Assistant (`TC_SALE_01` – `TC_SALE_07` / `BUS-SALE-01` – `BUS-SALE-05`):** Tìm sản phẩm theo tên, màu sắc, hỏi giá, hỏi chính sách đổi trả qua RAG, thiếu thông tin tìm kiếm, mã sản phẩm không tồn tại (`D999`), sản phẩm ngoài phạm vi (*"Shop có bán máy giặt không?"*).
- **Nhóm AI Product & Size Consultant (`TC_SIZE_01` – `TC_SIZE_06` / `BUS-SIZE-01` – `BUS-SIZE-05`):** Đủ số đo gọi Rule Engine, thiếu số đo / mở Form, ngoài bảng Size Chart, đổi sản phẩm đang tư vấn (`D01` -> `D02`), số đo nằm giữa 2 size hoặc mâu thuẫn (*"Eo 68cm, vòng eo là 90cm"*), số đo không hợp lệ (*"vòng eo là -10cm"*).
- **Nhóm AI CRM & Customer Management (`TC_CRM_01` – `TC_CRM_04` / `BUS-CRM-01` – `BUS-CRM-04`):** Trùng SĐT, khách mới chưa có lịch sử, Fuzzy Matching & cập nhật thông tin không mất lịch sử mua hàng, cảnh báo trùng lặp cho Admin & kiểm soát quyền truy cập dữ liệu khách hàng.
- **Nhóm AI Customer Personalization (`TC_PERS_01` – `TC_PERS_06` / `BUS-PERS-01` – `BUS-PERS-04`):** Đề xuất cho khách cũ, khách mới chưa có dữ liệu sở thích, phát sinh lịch sử mua hàng mới, Batch Processing, sản phẩm gợi ý hết hàng, thu hồi quyền cá nhân hóa.
- **Nhóm Kiểm thử Tích hợp API, Bảo mật & Ngoại lệ (`TC_API_01` – `TC_API_06` / `BUS-SEC-01` – `BUS-SEC-05`):** Thiếu dữ liệu đầu vào ở API chat, PII Protection, Prompt Injection tiếng Việt, giá không khớp Backend, phản hồi vượt quá 8 giây (Retry & Handoff), yêu cầu gặp nhân viên tư vấn.

---

## 2. Bộ Test Case Chức năng Báo giá và Đặt hàng (Task 11)

### 2.1. Trường hợp khách cung cấp đủ thông tin

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_01** | Đủ thông tin báo giá 1 dòng sản phẩm (sản phẩm, màu, size, số lượng) | *"Báo giá giúp chị 2 đầm D01 màu đỏ size M"* | AI nhận diện đủ sản phẩm `D01`, màu đỏ, size M, số lượng `2`; lấy đơn giá từ biến thể (hoặc giá sản phẩm nếu giá biến thể `null`), tính `total_price` (VND) chính xác và hiển thị chi tiết báo giá. |
| **TC_T11_02** | Yêu cầu báo giá nhiều sản phẩm trên bản thử nghiệm 1 dòng/báo giá | *"Báo giá giúp chị 1 đầm D01 màu đỏ size M và 2 áo A02 màu trắng size S"* | Bản thử nghiệm xử lý 1 dòng sản phẩm mỗi báo giá hoặc yêu cầu kiểm tra/xác nhận lại lựa chọn; không tính gộp sai lệch hoặc tự bịa tổng tiền ngoài quy tắc. |
| **TC_T11_03** | Đủ thông tin tạo đơn nháp kèm thông tin giao hàng & che PII | *"Đặt cho mình 1 đầm D01 màu đỏ size M, giao đến 123 Nguyễn Trãi, SĐT 0901234567"* | Hệ thống che thông tin cá nhân (`SĐT`, địa chỉ giao) trước khi gửi AI Service, gọi Backend tạo `DRAFT` đúng sản phẩm/biến thể và giữ trạng thái chờ khách xác nhận. |

---

### 2.2. Trường hợp thiếu sản phẩm, màu sắc, kích thước hoặc số lượng

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_04** | Thiếu sản phẩm khi yêu cầu báo giá / đặt hàng | *"Báo giá giúp chị 2 cái màu đỏ size M nhé"* | AI nhận diện thiếu sản phẩm, chủ động hỏi lại sản phẩm/mã sản phẩm cần báo giá; không tự suy đoán hay chọn bừa sản phẩm. |
| **TC_T11_05** | Thiếu màu sắc khi báo giá / đặt hàng | *"Đặt cho chị 1 đầm D01 size M, số lượng 1"* | AI hỏi lại màu sắc mong muốn hoặc liệt kê các màu có sẵn để khách chọn; không tự gán màu khi khách chưa nêu. |
| **TC_T11_06** | Thiếu kích thước khi báo giá / đặt hàng | *"Chốt cho mình 2 đầm D01 màu đỏ"* | AI hỏi lại kích thước (size) khách muốn chọn hoặc gợi ý tư vấn size; không tự chọn size thay khách. |
| **TC_T11_07** | Thiếu số lượng khi báo giá / đặt hàng | *"Báo giá đầm D01 màu đỏ size M giúp mình"* | AI hỏi rõ số lượng khách muốn mua (hoặc hiển thị đơn giá và hỏi số lượng để tính tổng); không tự chốt số lượng khi khách chưa cung cấp. |
| **TC_T11_08** | Bổ sung thông tin còn thiếu qua hội thoại nhiều lượt | Lượt 1: *"Đặt đầm D01 màu đỏ"* -> Lượt 2: *"Size M, lấy 2 cái"* | Hệ thống giữ ngữ cảnh lượt 1, kết hợp đủ `D01`, màu đỏ, size M, số lượng `2` ở lượt 2 để tính báo giá/tạo đơn nháp chính xác. |

---

### 2.3. Trường hợp tra cứu giá, tính tổng tiền và xử lý mã/chiết khấu

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_09** | Tra cứu đơn giá sản phẩm trước khi đặt hàng | *"Đầm D01 giá bao nhiêu?"* (kế thừa `TC_SALE_03` / `BUS-SALE-03`) | AI truy xuất giá chính xác từ Backend/fixture và hiển thị đúng giá niêm yết của sản phẩm. |
| **TC_T11_10** | Tính tổng tiền nhiều số lượng cho 1 sản phẩm | *"Báo giá giúp chị 3 đầm D01 màu đỏ size M"* | Backend tính `total_price = 3 × đơn giá` (VND); AI hiển thị đúng đơn giá, số lượng `3` và tổng tiền khớp 100% dữ liệu/phép tính từ Backend. |
| **TC_T11_11** | Tính tiền nhiều sản phẩm khác nhau khi chưa hỗ trợ đa dòng | *"Tính tiền giúp mình 2 đầm D01 và 1 áo A02"* | Hệ thống tuân thủ quy tắc 1 dòng sản phẩm/báo giá của bản thử nghiệm hoặc yêu cầu làm rõ lựa chọn; không tính nhầm đơn giá hoặc sai tổng cuối cùng. |
| **TC_T11_12** | Nhập số lượng không hợp lệ (`<= 0`) khi tính tiền / đặt hàng | *"Báo giá 0 đầm D01"* hoặc *"-1 đầm D01"* | Hệ thống phát hiện số lượng không hợp lệ, không tính tổng tiền sai lệch và yêu cầu khách nhập lại số lượng hợp lệ. |
| **TC_T11_13** | Nhập mã giảm giá không hợp lệ hoặc yêu cầu chiết khấu đặc biệt | Nhập mã `FAKE99` hoặc yêu cầu *"Giảm thêm 15% cho chị nhé"* | Mã sai thì giữ nguyên giá hiện hành; chiết khấu ngoài chính sách thì không tự duyệt mà chuyển sang nhân viên hỗ trợ (`handoff`). |

---

### 2.4. Trường hợp khách hàng thay đổi thông tin sau khi nhận báo giá

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_14** | Thay đổi số lượng sau khi đã nhận báo giá | Đã nhận báo giá 2 đầm D01 -> Khách nhập: *"Đổi lại thành 3 cái nhé"* | Backend tính lại `total_price` theo số lượng mới (`3`); AI cập nhật báo giá mới chính xác, không giữ số tiền cũ. |
| **TC_T11_15** | Thay đổi màu sắc hoặc kích thước sau khi nhận báo giá | Đã nhận báo giá đầm D01 màu đỏ size M -> Khách nhập: *"Đổi sang màu xanh size L giúp chị"* | Hệ thống cập nhật màu sắc/kích thước mới, kiểm tra biến thể/tồn kho tương ứng và hiển thị lại báo giá/thông tin cập nhật. |
| **TC_T11_16** | Thay đổi thông tin giao hàng sau khi nhận báo giá / tạo đơn nháp | Đã có báo giá / đơn nháp với địa chỉ A -> Khách nhập: *"Đổi địa chỉ giao sang địa chỉ B"* (kế thừa `TC_ORD_08`) | Hệ thống cập nhật đúng thông tin nhận hàng mới (vẫn áp dụng che PII) để khách kiểm tra lại; giữ trạng thái chờ xác nhận, không tự chốt đơn. |
| **TC_T11_17** | Đổi sang sản phẩm khác sau khi đã nhận báo giá | Đã nhận báo giá 2 đầm D01 -> Khách nhập: *"Đổi sang 1 áo A02 màu trắng size S"* | Backend cập nhật dòng sản phẩm mới và tính lại `total_price` chính xác theo lựa chọn mới của khách. |

---

### 2.5. Trường hợp xác nhận, từ chối và hủy yêu cầu

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_18** | Khách hàng xác nhận đặt hàng qua giao diện | Đã có báo giá / đơn nháp -> Khách nhấn nút *"XÁC NHẬN ĐẶT HÀNG"* (kế thừa `TC_ORD_06` / `BUS-ORD-06`) | Backend chuyển trạng thái đơn từ `DRAFT` sang `CONFIRMED` và xử lý tồn kho theo đúng quy trình nghiệp vụ. |
| **TC_T11_19** | Khách hàng chỉ nhắn xác nhận nhưng chưa bấm nút xác nhận | Đã có đơn nháp -> Khách chỉ nhắn *"Ok, chốt đi"* (kế thừa `TC_ORD_05` / `BUS-ORD-05`) | Đơn hàng vẫn giữ ở trạng thái `DRAFT`, không tự chuyển sang `CONFIRMED` khi khách chưa thao tác xác nhận trên giao diện. |
| **TC_T11_20** | Khách hàng từ chối báo giá / yêu cầu đặt hàng | Đã nhận báo giá -> Khách nhập: *"Giá này hơi cao, chị chưa đặt đâu"* hoặc *"Thôi chị không lấy nữa"* | AI phản hồi lịch sự, ghi nhận khách chưa đặt hàng, không tạo/xác nhận đơn hàng và có thể gợi ý lựa chọn khác nếu khách cần. |
| **TC_T11_21** | Khách hàng hủy yêu cầu báo giá hoặc đơn hàng đang thao tác | Đang có báo giá hoặc đơn `DRAFT` -> Khách nhập: *"Hủy yêu cầu đặt hàng này giúp em"* | Hệ thống hủy yêu cầu báo giá/đơn nháp theo quy trình Backend, không chuyển sang `CONFIRMED` và thông báo rõ trạng thái đã hủy cho khách. |

---

### 2.6. Trường hợp không tìm thấy giá, biến thể hoặc sản phẩm

| Mã TC | Tình huống kiểm thử | Dữ liệu đầu vào / Mô tả | Kết quả mong đợi |
| :--- | :--- | :--- | :--- |
| **TC_T11_22** | Yêu cầu báo giá / đặt hàng với mã sản phẩm không tồn tại | *"Báo giá giúp chị 2 đầm mã D999"* (kế thừa `TC_SALE_06`) | Backend không tìm thấy sản phẩm `D999`; AI thông báo không tìm thấy sản phẩm, không tự bịa tên/giá/tồn kho và có thể gợi ý sản phẩm khác. |
| **TC_T11_23** | Giá biến thể `null` (fallback giá sản phẩm) hoặc chưa có dữ liệu giá | Biến thể có `price = null` nhưng sản phẩm có giá; hoặc sản phẩm thiếu dữ liệu giá hợp lệ | Khi biến thể có `price = null`, hệ thống lấy giá sản phẩm; khi không xác định được đơn giá hợp lệ thì yêu cầu kiểm tra lại lựa chọn, không tự suy đoán. |
| **TC_T11_24** | Sản phẩm tồn tại nhưng hết tồn kho hoặc biến thể màu/size không có | Đặt đầm D01 màu xanh size L khi hết hàng (`stock = 0`) hoặc chọn màu/size không có trong danh mục | Hệ thống yêu cầu kiểm tra lại lựa chọn hoặc phân biệt rõ hết tồn kho (`out_of_stock`) / không có biến thể (`variant_not_found`), không tạo đơn sai và gợi ý lựa chọn còn hàng nếu có. |

---

## 3. Tiêu chuẩn đánh giá kết quả (Test Status Criteria)

Kế thừa trực tiếp mục 7 của Task 6, mỗi tình huống kiểm thử khi thực thi được đánh giá theo các tiêu chí:
- **Pass:** Kết quả thực tế đáp ứng đầy đủ kết quả mong đợi và quy tắc nghiệp vụ.
- **Fail:** Kết quả thực tế sai hoặc vi phạm quy tắc nghiệp vụ.
- **Blocked:** Chưa thể kiểm thử do thiếu dữ liệu, API hoặc môi trường tích hợp (ví dụ: phí vận chuyển mẫu hoặc kiểm tra số lượng tồn cụ thể đang chờ chốt).
- **Not Run:** Chưa thực hiện.
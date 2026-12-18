# Task 12.9 — Rà soát giao diện Chat để chuẩn bị tích hợp

## 1. Thông tin Task, mục tiêu và giới hạn

| Nội dung | Thông tin |
|---|---|
| Dự án | AI FOR HER / For Her Fashion — AI Sales Assistant |
| Phụ trách chính | Nguyễn Đặng Xuân Phát — UI/UX |
| Hỗ trợ theo phân công | Nguyễn Trung Tiến; chưa ghi nhận phản hồi review tài liệu này |
| Hạn hoàn thành | 18/12/2026; không có thông tin về giờ bàn giao |
| Ngày rà soát | 18/12/2026, múi giờ Việt Nam UTC+7 |
| Sản phẩm | `docs/task12/08_chat_ui_integration_review.md` |
| Phạm vi | Rà soát thiết kế, dữ liệu hiển thị và trạng thái Chat; chuẩn bị yêu cầu cho giai đoạn tích hợp |
| Ngoài phạm vi | Lập trình/tích hợp Frontend, gọi AI Service/Backend thật, sửa nghiệp vụ/API/database/dependency/cấu hình triển khai |

**Căn cứ hoàn thành phần việc:** thực hiện đủ bảy nội dung rà soát và chuẩn bị luồng UI, ghi lại bằng chứng, quy tắc hiển thị và điểm còn thiếu trong tài liệu này. Việc xác nhận contract Web, triển khai cơ chế Backend hoặc chạy kiểm thử tích hợp thuộc giai đoạn sau; các phụ thuộc đó không phải phần việc phải triển khai để hoàn thành Task 12.9 của Phát.

Repository được rà soát: `https://github.com/nthp-stack/for-her-fashion-ai`. Sản phẩm bàn giao chỉ gồm tài liệu này; bộ mockup Task 11 hiện có được dẫn chiếu để đối chiếu, không đưa thêm mã Frontend vào AI Service.

**Mốc dữ liệu Git được đối chiếu:** nhánh `task12-docker-integration-preparation`, commit [186823dc8b71f4ee34861168eefd791e2ccf725f](https://github.com/nthp-stack/for-her-fashion-ai/commit/186823dc8b71f4ee34861168eefd791e2ccf725f). So với mốc khảo sát ban đầu `8a8aa4b6623cc12221faa27bad000a02bd1fc7d5`, mốc này chỉ bổ sung ba tài liệu Task 12: `02_backend_integration_preparation.md`, `03_api_contract_review.md`, `06_business_data_requirements.md`. Source ứng dụng và bộ mockup Task 11 không thay đổi giữa hai mốc. Các liên kết nguồn được cố định theo commit để truy vết nội dung đã rà soát.

Quy ước kết luận trong tài liệu:

- **Hiện trạng có bằng chứng:** nội dung đã đọc trong Git, dữ liệu JSON đã đối chiếu hoặc hình đã mở quan sát; ghi rõ loại bằng chứng.
- **Đề xuất Task 12.9:** quy tắc UI cho tích hợp sau này, chưa được lập trình hay kiểm thử tích hợp.
- **Cần xác nhận:** còn thiếu hợp đồng, dữ liệu hoặc quyết định nghiệp vụ; không tự đặt tên API, trường dữ liệu hoặc mã trạng thái mới.

## 2. Nguồn đã rà soát

Các nguồn Git dưới đây được đọc tại mốc 186823dc nêu trên; file có liên kết tương đối thuộc cùng repository. Số dòng trong liên kết source cố định theo commit, không phải kết quả chạy ứng dụng.

| Mã | Nguồn / vị trí cụ thể | Nội dung sử dụng và giới hạn |
|---|---|---|
| S01 | `TASK_TRACKING_AI (13).pdf`, phần Task 12.9, trang 6 | Phân công, hạn 18/12, bảy nội dung và đường dẫn bàn giao. Tài liệu phân công đầu vào nằm ngoài repository; không đính kèm PDF trong gói bàn giao này. |
| S02 | [Thiết kế Task 11](../task11/05_ui_design.md), [hồ sơ xác nhận dữ liệu](../task11/DUC_CONFIRMATION_2026-12-12.md) | Bộ thiết kế xuất phát từ `giao-dien-mau-ai`, commit `8a691e93a668e7c24e65befbd0b86eff51ce056e`; kế thừa Chat Task 8–9. Xác nhận dữ liệu AI Service không đồng nghĩa nghiệm thu UI hoặc hợp đồng NestJS. |
| S03 | [Response 01 — hai áo](../task11/sources/swagger/01-bao-gia-2-ao.json), [02 — ba áo](../task11/sources/swagger/02-bao-gia-cap-nhat-3-ao.json), [03 — đơn nháp](../task11/sources/swagger/03-don-nhap-3-ao.json) | Đối chiếu JSON của cùng luồng AO0839; `meta.mode=mock`, `llm_called=false`, `is_sample_data=true`. Không gọi lại Swagger trong lần rà soát này. |
| S04 | [Danh mục hình Task 11, mục 4](../task11/05_ui_design.md#4-danh-sách-mockup-và-cách-xem), thư mục [ui_mockup](../task11/ui_mockup/) | Đọc đủ 23 SVG, mở quan sát đủ 23 PNG hiện có trong lượt rà soát này. Danh sách nhóm hình ở mục 9 dưới đây. |
| S05 | [01_system_architecture_review.md](01_system_architecture_review.md), nhất là mục 2–5 | Phân biệt fixture và Backend-pushed context; hướng Frontend → NestJS → AI Service. Tên `need_tool` trong tài liệu này khác enum thực tế, xem mục 3. |
| S06 | [02_backend_integration_preparation.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/docs/task12/02_backend_integration_preparation.md) | Nhu cầu dữ liệu, luồng công cụ, xác thực nội bộ; chưa có hợp đồng HTTP Web hoàn chỉnh. Tên công cụ không phải endpoint HTTP đã được chốt. |
| S07 | [03_api_contract_review.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/docs/task12/03_api_contract_review.md) | Hồ sơ kiểm tra mock do tài liệu nguồn ghi nhận; request/response, giới hạn RAM và các điểm API còn mở. Không nhận kết quả trong hồ sơ là kiểm thử do Task 12.9 thực hiện. |
| S08 | [05_data_mapping.md](05_data_mapping.md), [06_business_data_requirements.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/docs/task12/06_business_data_requirements.md) | Ánh xạ dữ liệu và yêu cầu nghiệp vụ tích hợp: nguồn giá/tồn kho, thiếu dữ liệu, thay đổi điều kiện mua. Các quy tắc Web trong 06 vẫn là đề xuất cần thống nhất. |
| S09 | [07_integration_scenarios.md](07_integration_scenarios.md), TH01–TH08 | Kịch bản dự kiến, gồm thiếu giá/tồn kho, thay đổi lựa chọn, giá đổi lúc xác nhận, lỗi kết nối. Không phải log thực thi. `need_tool` cần được đối chiếu lại với schema. |
| S10 | [app/schemas.py, dòng 77–198](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/app/schemas.py#L77-L198), [app/pipeline.py](../../app/pipeline.py) | Request/context, enum trạng thái, tám loại UIComponent, lỗi; cơ chế fixture và tool loop. `UIComponent.data` là dictionary, chưa bảo đảm toàn bộ trường bên trong hợp lệ. |
| S11 | [quotation_order/service.py, dòng 47–82](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/app/modules/quotation_order/service.py#L47-L82), [dòng 242–339](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/app/modules/quotation_order/service.py#L242-L339) | Trạng thái phiên trong RAM, payload báo giá/nháp, xác nhận mã hiện hành, kiểm tra biến thể và boolean tồn kho. Chỉ đọc source, không chạy luồng này. |
| S12 | [task8Adapter.ts, dòng 79–182](https://github.com/nthp-stack/for-her-fashion-ai/blob/186823dc8b71f4ee34861168eefd791e2ccf725f/chatbot-source/src/adapters/task8Adapter.ts#L79-L182), [registry khối](../../chatbot-source/src/components/blocks/index.tsx), [kiểu component](../../chatbot-source/src/types/components.ts) | Adapter/renderer Chat kế thừa chỉ hỗ trợ bảy loại cũ; cần phân biệt tồn tại source với hành vi đã chạy. |
| S13 | [OrderConfirmation.tsx](../../chatbot-source/src/components/blocks/OrderConfirmation.tsx), [useChat.ts](../../chatbot-source/src/chat/useChat.ts), [SalesAssistantWidget.tsx](../../chatbot-source/src/components/SalesAssistantWidget.tsx), [styles.css](../../chatbot-source/src/styles.css) | Đối chiếu nút đơn hàng kiểu cũ, khóa gửi/retry trong source, hiển thị text và xuống dòng. Không mở demo ứng dụng trong Task 12.9. |

### 2.1. Dữ liệu mẫu dùng làm căn cứ

| Nội dung | Q1 — response 01 | Q2 — response 02 | D — response 03 |
|---|---|---|---|
| Báo giá | `BG-995137CF2A9043A7`, version 1 | `BG-B3219FB78B9A4DB1`, version 2 | Tham chiếu Q2, version 2 |
| Sản phẩm / biến thể | Áo cổ V đắp chéo AO0839 / `AO0839C063M`, trắng, M | Giữ nguyên sản phẩm/biến thể | Giữ nguyên Q2 |
| Số lượng / đơn giá | 2 / 350.000đ | 3 / 350.000đ | 3 / 350.000đ |
| Tiền hàng dự kiến | 700.000đ | 1.050.000đ | `subtotal=total=1050000`, VND |
| Trạng thái | `quote_status=PENDING_CONFIRMATION`, `requires_confirmation=true` | Như Q1 nhưng là bản mới | `status=DRAFT`, `order_id=DRAFT-017144A43E634A15` |

Ba response không có ảnh, thông tin khách hàng, phí vận chuyển, giảm giá hoặc thời điểm hết hiệu lực. Không lấy phí mẫu 30.000đ/tổng 720.000đ của fixture AO0474 cũ đưa vào luồng này. `in_stock` trong quotation là boolean của dữ liệu mẫu, không phải số lượng khả dụng hoặc cam kết giữ hàng [S02–S03, S11].

## 3. Kết quả rà soát đủ bảy nội dung

Ưu tiên **P1**: cần thống nhất trước khi bật hành động tạo nháp ở giai đoạn tích hợp; **P2**: hoàn thiện cách trình bày và kiểm tra UI trước review tích hợp. Đây là mức ưu tiên chuẩn bị, không phải xác nhận lỗi đang xảy ra trên Website chính thức.

| Nội dung | Bằng chứng / hiện trạng | Khoảng trống | Đề xuất Task 12.9 | Mức ưu tiên |
|---|---|---|---|---|
| 1. Mockup Task 11 | Đã mở đủ 23 PNG và đọc 23 SVG. Header, transcript, composer và nhãn người dùng/AI nhất quán. Chuỗi 09 → 04 → 05 → 06 → 10 → 03 → 11 thể hiện Q1, đổi 2 thành 3 áo, Q2 và nháp D [S02–S04]. | Board dài, không phải viewport hoạt động. Chưa có bằng chứng cuộn, focus, thao tác bàn phím hay mọi trạng thái ở 768px. | Giữ bộ hình hiện có; bổ sung quy tắc và kịch bản ở mục 4–8, kiểm tra tương tác khi có bản tích hợp. | P2 |
| 2. Thẻ báo giá | Nhóm 09/06/10 có tên, SKU, màu, size, số lượng, đơn giá, tiền hàng và VND đúng S03. Thiếu ảnh có placeholder, không dùng phí 0đ tự tạo. | Chưa có nhãn hàng ngay trên thẻ, không có dữ liệu hạn dùng/số lượng khả dụng; chưa có mẫu stress tên rất dài. Một sản phẩm mỗi báo giá, chưa có contract nhiều dòng. | Bổ sung nhãn tồn kho có căn cứ, không countdown tự đặt; quy tắc thiếu dữ liệu và bố cục tại mục 4.1. Nhiều mặt hàng là phụ thuộc tương lai, không tự tạo `items`. | P1: dữ liệu; P2: bố cục |
| 3. Đơn nháp | Hình 11 ghi đúng mã nháp, Q2/version 2, 3 áo, 1.050.000đ; nhãn thử nghiệm, chưa thanh toán. Hình 03 là đang ghi nhận, chưa có mã [S03–S04]. | Chưa có quy tắc hoàn chỉnh cho nháp đã tạo khi lựa chọn/giá thay đổi. Component React cũ yêu cầu phí và hạn giữ hàng, dùng ngôn ngữ xác nhận đặt hàng [S13]. | Thiết kế nháp chỉ xem/đối chiếu; đánh dấu nháp cần rà soát khi nguồn đổi, không tự cập nhật hay xác nhận đơn thật. Tách nhu cầu hiển thị Task 11 khỏi component đơn hàng Task 8 ở lần phát triển sau. | P1 |
| 4. Nhận và hiển thị dữ liệu | Schema có tám type, gồm `quotation_card`; adapter/registry Chat cũ có bảy type và bỏ qua type không biết. Adapter nháp không giữ quote ID/version, SKU, đơn giá, currency, nhãn mẫu [S10–S13]. | Chưa có contract NestJS → Frontend cuối cùng. S05/S09 dùng `need_tool` nhưng schema, S06/S07 dùng `need_backend_data`. Không thể coi Chat cũ đã tương thích Task 11. | Dùng enum thực tế làm căn cứ hiện tại; đề nghị chủ tài liệu xác nhận/chỉnh tên trạng thái. Chốt bảng ánh xạ và xử lý type lạ ở mục 5 trước triển khai; không sửa source trong Task này. | P1 |
| 5. Loading và lỗi | Hình 05 đang cập nhật, 03 đang ghi nhận, 07 thiếu/sai dữ liệu, 08 lỗi và kết quả chưa rõ. Source có cơ chế khóa gửi và request ID, chưa phải chứng cứ chạy đúng [S04, S12–S13]. | Thiếu hợp đồng thời gian chờ, đối soát kết quả sau mất mạng và retry an toàn cho thao tác tạo nháp. `retryable=true` không đủ để chứng minh yêu cầu trước chưa tạo nháp. | Tách các trạng thái tại mục 6; giữ nội dung, khóa xác nhận khi chưa rõ kết quả; đối soát trước khi gửi lại thao tác có thể tạo nháp. | P1 |
| 6. Vô hiệu hóa báo giá cũ | Nhóm 02/04–06 có nhãn và nút khóa bản cũ. Service chỉ nhận mã hiện hành, lặp cùng mã trả lại nháp trong cùng phiên RAM [S04, S11]. | Chưa có hợp đồng nhóm thay thế, epoch phiên, lịch sử chuẩn, idempotency bền vững; chưa chứng minh chống phản hồi đến muộn. Version chỉ tăng trong trạng thái conversation còn tồn tại. | Quy tắc khóa theo phạm vi, tương quan yêu cầu và không hạ phiên bản ở mục 7.1; bản cũ chỉ xem, thêm hành động tới bản hiện hành khi xác định được. Backend phải kiểm tra lại. | P1 |
| 7. Backend trả giá/tồn kho mới | Mockup hiện minh họa khách đổi số lượng. S08–S09 mô tả yêu cầu đổi giá/hết hàng. Source xác nhận kiểm tra lại biến thể và `stock is False`, nhưng lấy giá/tổng đã lưu trong báo giá; chưa đối soát giá mới hay số lượng khả dụng [S11, dòng 303–322]. | Chưa có response/event tích hợp, revision dữ liệu giá/tồn kho, quy tắc cập nhật nháp và xử lý thay đổi trong lúc xác nhận. | Luồng cũ–mới, khóa, phát hành báo giá mới và xác nhận lại tại mục 7.2–7.3. Giá giảm cũng cần xem lại. Không tự giảm số lượng hoặc nhận điều kiện mới. | P1 |

**Điểm đã đạt trong phạm vi thiết kế tĩnh:** bộ hình nhất quán với ba response mẫu; tiền hàng tách khỏi thanh toán; nháp được phân biệt; thay đổi số lượng khóa báo giá cũ; có thiết kế loading/lỗi/thiếu dữ liệu. **Chưa đủ để tích hợp trực tiếp:** adapter Chat cũ, hợp đồng Web, nguồn giá/tồn kho, chống lặp và phục hồi xác nhận chưa được khép kín. Không chuyển các khoảng trống tích hợp này thành kết luận Website có lỗi đã tái hiện.

Hồ sơ S07 ghi nhận các bài kiểm tra mock D01, gồm báo giá/tạo nháp chưa đạt khi gửi `context.product`. Luồng fixture Task 11 tra catalog riêng [S11; pipeline trong S10]; vì vậy không suy ra chỉ cần truyền sản phẩm bất kỳ vào context là đã dùng được luồng AO0839. Cần chốt chế độ, bộ dữ liệu và đường xử lý khi tích hợp. Cũng không dùng việc `success` kèm thẻ sản phẩm thiếu trường để khẳng định “đã tìm thấy sản phẩm hợp lệ” hoặc “không tìm thấy”; cần tín hiệu nghiệp vụ rõ [S07].

## 4. Quy tắc hiển thị thẻ báo giá và đơn nháp

### 4.1. Thẻ báo giá

Các trường trong cột nguồn dưới đây đã tồn tại ở S03/S11. Quy tắc xử lý thiếu và khóa hành động là yêu cầu UI đề xuất cho tích hợp.

| Thành phần | Nguồn hiện có | Cách trình bày / xử lý thiếu hoặc sai |
|---|---|---|
| Ngữ cảnh | `product_name`, `product_code`, `sku`, `color`, `size` | Tên xuống dòng; mã, màu, size có label riêng. Thiếu trường thì ghi rõ trường chưa xác định; không lấy tên/mã của thẻ khác hoặc đoán từ reply_text. Khóa xác nhận nếu chưa xác định đúng biến thể. |
| Số lượng | `quantity` | Số nguyên dương, có label “Số lượng”. Không mặc định 1 nếu thiếu; giá trị không hợp lệ dẫn về sửa lựa chọn. |
| Đơn giá và tiền hàng | `unit_price`, `total_price`, `currency` | VND theo mẫu: 350.000đ, 700.000đ. Nhãn tổng là “Tiền hàng dự kiến”; không cộng lại lần nữa khi cùng giá trị hiện ở dòng và tổng. Thiếu/sai kiểu/số âm thì “Chưa xác định”, khóa xác nhận, yêu cầu nguồn kiểm tra. Giá 0 chỉ hiển thị khi nguồn thực sự trả 0 hợp lệ và nghiệp vụ cho phép; không thay null bằng 0. |
| Đối chiếu số tiền | Các trường tiền có cấu trúc của cùng báo giá | Nếu tổng, đơn giá, số lượng hoặc currency mâu thuẫn thì báo “Thông tin báo giá chưa nhất quán”, không tự sửa số tiền để tạo báo giá hợp lệ. UI không trở thành nơi tính giá nghiệp vụ. |
| Phí / giảm giá | Chưa có trong quotation mẫu | Ẩn hoặc “Chưa xác định”. Tiền hàng chưa bao gồm khoản chưa xác định; không ghi “Tổng thanh toán” hoặc tự cộng phí mẫu. |
| Tình trạng hàng | `in_stock` là boolean/null, `is_sample_data` | Mẫu true: “Theo dữ liệu mẫu: còn hàng”; false: “Hết hàng theo nguồn”, khóa; null/thiếu: “Chưa xác minh tồn kho”, không đổi thành hết hàng. Boolean true không chứng minh đủ số lượng yêu cầu. Nguồn Web và khả năng đáp ứng phải được Backend xác minh trước tạo nháp khi tích hợp [S08]. |
| Hiệu lực | `quote_id`, `quote_version`, `quote_status`, `requires_confirmation` | “Bản 2 · Chờ xác nhận” hoặc “Báo giá trước · Đã khóa”. Không suy ra TTL từ version. Chưa có thời điểm hết hạn thì không thêm đếm ngược/giữ hàng 15 phút; nếu nghiệp vụ cần thời hạn, chờ contract. |
| Nút chính | `confirmation_message` của bản hiện hành | “Xác nhận báo giá” để tiến tới nháp thử nghiệm; không phải đặt hàng/thanh toán. Nội dung gửi theo S02: nguyên chuỗi này trong `message`, cùng `conversation_id`, do lớp Backend được thống nhất tiếp nhận. Chưa chốt endpoint Frontend → Backend. |
| Nút phụ | Hành vi thiết kế S02 | “Thay đổi lựa chọn”; trên bản cũ: “Xem báo giá hiện hành” chỉ khi biết chính xác bản đích, nếu chưa biết thì “Kiểm tra báo giá hiện hành”. Không phát hành báo giá chỉ bằng thao tác cuộn. |
| Ảnh / nhãn mẫu | Chưa có ảnh; `is_sample_data` | “Chưa có ảnh”; giữ tỷ lệ ô, không gán ảnh sản phẩm khác. true → “Dữ liệu mẫu”. Không tự suy môi trường kinh doanh chỉ vì nhãn này thiếu. |

**Điều kiện dự kiến cho phép xác nhận:** bản hiện hành được nhận diện đúng phiên/phạm vi; dữ liệu bắt buộc hợp lệ; `quote_status=PENDING_CONFIRMATION`; `requires_confirmation=true`; có nguyên chuỗi xác nhận; không bị thay thế/hủy/hết hiệu lực theo nguồn; không đang cập nhật, xác nhận hoặc chưa rõ kết quả; khách đã xem điều kiện mới. Khi tích hợp thật, Backend còn phải kiểm tra giá và khả năng đáp ứng theo nguồn có thẩm quyền. Quy tắc kiểm tra Web này chưa được chứng minh bằng fixture boolean hiện tại.

Nếu `data.status` và `data.quote_status` mâu thuẫn, thiếu dữ liệu xác định bản hiện hành hoặc trạng thái không hỗ trợ: hiển thị phần an toàn để tham khảo, khóa xác nhận và yêu cầu kiểm tra. Không chỉ nhìn `status=success` ngoài cùng để bật nút.

### 4.2. Đơn nháp

- Tìm `ui_components[].type=order_confirmation`; với mẫu Task 11, `data.status=DRAFT` → **“Đơn nháp thử nghiệm — chưa phải đơn hàng đã xác nhận”**. `status=success` ngoài cùng không phải đặt hàng thành công [S03, S10–S11].
- Hiện `order_id`, `quote_id`, `quote_version`, sản phẩm/biến thể, số lượng, đơn giá, `currency`, `subtotal`, `total`. Trong mẫu, subtotal và total cùng là tiền hàng; không ngụ ý đã gồm phí hoặc đã thanh toán.
- Thiếu mã nháp: chưa hiển thị như nháp đã được tạo. Có mã nhưng thiếu liên hệ báo giá hoặc dữ liệu mâu thuẫn: “Đơn nháp cần đối chiếu”; giữ thông tin để xem, không suy ra đã được Web Backend chấp nhận.
- Không thêm tên, điện thoại, địa chỉ, email, form khách hàng, phí hoặc đếm ngược: response chưa cung cấp. Chỉ mở rộng khi nghiệp vụ và dữ liệu được xác nhận.
- Sau khi khách yêu cầu thay đổi, giữ nguyên nháp cũ như bản ghi tham chiếu, gắn “Lựa chọn đã thay đổi — cần rà soát đơn nháp”. Không sửa số lượng/tổng của nháp ngay trên UI hoặc tự tuyên bố nháp bị hủy. Nháp mới/cập nhật chỉ hiển thị khi có response có thẩm quyền, liên hệ đúng báo giá mới.
- Lặp response có cùng `order_id` và cùng dữ liệu không tạo thêm một nháp trên màn hình. Nếu cùng mã nhưng dữ liệu khác, cần cơ chế revision do Backend xác nhận; trước khi có cơ chế đó phải khóa thao tác tiếp và đối soát, không mặc định response đến sau là mới hơn.

### 4.3. Nội dung dài và các kích thước màn hình

Giữ phong cách S02: màu đỏ thương hiệu kế thừa, bề mặt trắng/nhạt, Segoe UI/Georgia, nhịp 4/8px, label chữ đi cùng trạng thái. Chưa có căn cứ gọi đây là brandbook Web đã phê duyệt.

| Kích thước thiết kế | Quy tắc cần giữ / cần kiểm tra khi triển khai |
|---|---|
| 375px | Một cột; nhóm label–giá trị thay bảng nhiều cột; tổng và nút rõ; tên/SKU/ID dài xuống dòng; không ellipsis làm mất thông tin cần xác nhận. Vùng bấm khoảng 44px trở lên theo hướng thiết kế kế thừa. |
| 768px | Có thể tăng chiều rộng thẻ nhưng vẫn đọc theo thứ tự sản phẩm → lựa chọn → tiền → trạng thái → hành động. Chỉ có một hình 768px hiện hữu, chưa chứng minh mọi trạng thái ở kích thước này. |
| 1440px | Thẻ nằm trong luồng Chat, giới hạn chiều rộng đọc; tiền căn nhất quán, tên được xuống dòng. Không kéo các label cách xa giá trị để tận dụng toàn màn hình. |

Không chỉ phân biệt cũ/mới/lỗi bằng màu; dùng nhãn và lý do khóa. Khi có bản chạy, cần kiểm tra label, focus nhìn rõ, thông báo tiến trình cho công nghệ hỗ trợ, điều hướng bàn phím, xuống dòng và cuộn. Đề xuất giữ vị trí đọc nếu khách đang xem tin cũ; thông báo “Có báo giá mới” để chuyển tới bản hiện hành, không ép cuộn làm mất ngữ cảnh. Đây chưa phải kết quả kiểm thử accessibility/responsive.

Nhiều mặt hàng nằm ngoài hợp đồng một sản phẩm hiện tại. Nếu nhận payload nhiều dòng chưa được hỗ trợ, không cắt lấy dòng đầu hoặc cộng tổng tự phát; giữ lời giải thích an toàn, báo chưa hỗ trợ và khóa xác nhận, đề nghị thống nhất contract/bố cục trước. Kiểm thử tên rất dài/nhiều thẻ liên tiếp được đưa vào mục 8.

## 5. Ánh xạ dữ liệu AI Service / Backend sang UI

### 5.1. Luồng và thẩm quyền dữ liệu

Luồng chuẩn bị tích hợp theo S05–S08:

```mermaid
flowchart LR
  U[Người dùng / Chat] --> B[Web Backend NestJS]
  B -->|context xác thực, history, message| A[AI Service]
  A -->|need_backend_data và tool_calls khi thiếu| B
  B -->|bổ sung context| A
  A -->|reply_text và ui_components| B
  B -->|phản hồi đã đối chiếu nghiệp vụ| U
```

Đây là hướng kiến trúc đã được tài liệu đề xuất, **chưa phải kết nối đã chạy**. AI Service có `POST /v1/ai/orchestrate`; xác thực `X-Service-Key` là giữa các dịch vụ, không đưa khóa này vào Frontend. Chưa có endpoint/auth/response Web Backend → Frontend được xác nhận. `/api/orders/confirm` trong UI kế thừa không được coi là API chính thức [S07, S12–S13].

Giá, biến thể và khả năng đáp ứng khi tích hợp phải xuất phát từ Web Backend/hệ thống nghiệp vụ có thẩm quyền; AI diễn giải và đóng gói dữ liệu được cung cấp, không tự đặt giá/tồn kho. Fixture AO0839 chỉ là nguồn mẫu của giai đoạn trước. `tool_calls` là yêu cầu cho Backend điều phối, không phải lệnh Frontend được phép thực thi. Bản có `SALES_FIXTURE_ENABLED=false` và luồng báo giá fixture không được mặc định tương đương [S05, S08, S10–S11].

### 5.2. Bảng ánh xạ

| Dữ liệu / thông điệp đầu vào | Thành phần UI | Trạng thái | Khi thiếu / không hợp lệ và điểm cần xác nhận |
|---|---|---|---|
| `request_id`; request có `conversation_id` | Bộ đối chiếu yêu cầu, không phải nội dung khách cần đọc | Đúng yêu cầu / phản hồi cũ / không xác định | Response AI có request_id tùy chọn; Backend cần chốt cách bảo toàn tương quan. Mã không khớp hoặc không đủ căn cứ: không ghi đè trạng thái hiện hành, không bật xác nhận. Không lấy request_id làm quote_id. |
| `reply_text` | Bong bóng AI | Giải thích, yêu cầu bổ sung hoặc thông báo | Hiển thị text an toàn; không rút số tiền/stock từ văn bản thay dữ liệu có cấu trúc. Nếu thiếu cả text và khối hợp lệ thì lỗi phản hồi không hợp lệ. |
| `status=success` và mảng `ui_components` | Transcript và bộ dựng khối theo `type` | Có phản hồi | Thành công xử lý không đồng nghĩa có báo giá, nháp hay kết quả tìm kiếm. Không mặc định phần tử đầu là quotation. |
| `quotation_card.data` | Thẻ báo giá | Chờ xác nhận / khóa / cần cập nhật | Dùng các trường mục 4.1; inner data cần kiểm tra riêng vì schema chỉ là dictionary. Thiếu định danh/tiền/biến thể/quyền xác nhận thì không bật nút. |
| `order_confirmation.data` với `status=DRAFT` | Thẻ đơn nháp | Nháp thử nghiệm | Dùng mục 4.2, không dùng nhãn/thao tác đặt hàng thật của component cũ. Payload Task 8 có phí/giữ hàng không tự trộn với Task 11. |
| `product_card`, `size_result`, `measurement_form` | Thẻ sản phẩm, kết quả size, form còn thiếu | Tư vấn / cần bổ sung | Chỉ dùng trường thật từ nguồn; không suy size, giá hoặc số lượng. Việc adapter cũ có các loại này không chứng minh các hành vi đã kiểm thử trong Task 12.9. |
| `policy_source`, `quick_replies`, `handoff_button`; `handoff=true` | Nguồn chính sách, gợi ý, hỗ trợ nhân viên | Tham khảo / chuyển hỗ trợ | Link phải hợp lệ; handoff không được ghi “Đã kết nối nhân viên” khi chưa có cơ chế thật. Không tự bổ sung hotline hoặc dịch vụ mới. |
| `status=need_more_info`, `missing_fields` | Giải thích + đánh dấu trường cần bổ sung | Chờ người dùng sửa | Giữ dữ liệu đã có. `missing_fields` có thể rỗng khi thiếu giá: vẫn hiện reply_text, không yêu cầu khách tự cung cấp giá. Có quotation hiện hành kèm theo thì áp dụng đầy đủ điều kiện xác nhận, không tự coi mọi thẻ ở trạng thái này là vô hiệu. |
| `status=need_backend_data`, `tool_calls` | Lời báo đang đối chiếu + chỉ báo chờ | Chờ dữ liệu Backend | Backend thực hiện tool loop; Frontend không gọi tool hoặc phát lệnh theo tên tool. Đây là status thực tế; `need_tool` trong S05/S09 cần chủ tài liệu xác nhận lại, không thêm alias như contract đã chốt. |
| `status=out_of_scope`, `rejected`, `fallback` | Thông báo phù hợp, hỗ trợ nếu có | Ngoài phạm vi / từ chối / phản hồi dự phòng | Không bật thao tác xác nhận chỉ vì còn thẻ cũ trên màn hình. Không biến fallback thành khẳng định nghiệp vụ mới. |
| `status=error`, `error.code/message/retryable`; HTTP 401/422/500 | Thông báo lỗi an toàn | Cấu hình xác thực / request sai / dịch vụ lỗi | ErrorResponse có thể không có reply_text/ui_components. 401 chuyển bên tích hợp kiểm tra xác thực; 422 sửa request trước gửi lại. Không hiện stack trace, khóa, raw details. Retry theo mục 6, không chỉ dựa cờ retryable. |
| `entities.quote_status=OUT_OF_STOCK`, `missing_fields=["variant"]` trong luồng mẫu | Thông báo hết hàng và thay đổi lựa chọn | Không được xác nhận | Source có thể trả need_more_info mà không có quotation_card [S11]. Vì vậy không chờ duy nhất `quotation_card.quote_status` để nhận biết. Đây là hành vi source mẫu, chưa phải hợp đồng stock Web cuối cùng. |
| Không có product_card hoặc danh sách trống | Phản hồi văn bản / trạng thái chưa xác định | Chưa đủ căn cứ kết luận không có kết quả | Không suy “Không tìm thấy” chỉ từ mảng rỗng: phản hồi có thể chỉ là chào/chính sách. Cần Backend/nghiệp vụ xác nhận tín hiệu không tìm thấy riêng; chưa tự đặt field hay enum. |
| Type, status hoặc cấu trúc chưa hỗ trợ | Thông báo “Có nội dung chưa được hỗ trợ hiển thị” | Chỉ xem phần an toàn | Giữ text hợp lệ, không im lặng bỏ khối nghiệp vụ quan trọng rồi bật nút. Khóa hành động phụ thuộc khối không đọc được; chỉ ghi nhận thông tin kỹ thuật tối thiểu theo quy ước tích hợp, không đưa payload/PII ra màn hình. |
| Giá / tồn kho mới từ Backend | So sánh điều kiện cũ–mới | Chờ kiểm tra / xác nhận lại | Chưa có định dạng event, số lượng khả dụng, thời điểm/revision, cơ chế thay thế được chốt. Đây là **nhu cầu dữ liệu cần thống nhất**, không phải tên trường/API mới. |

### 5.3. Nội dung AI an toàn

Source kế thừa dùng nội dung React text và giới hạn URL http/https hoặc đường dẫn tương đối hợp lệ ở adapter [S12–S13]. Đây là quan sát source, chưa kiểm thử bảo mật trình duyệt. Khi tích hợp, giữ nguyên nguyên tắc: không render HTML/raw script từ reply hoặc dữ liệu sản phẩm; không thực thi tool/action do AI tự viết; không tự mở link; kiểm tra URL trước sử dụng và không hiển thị khóa/dữ liệu lỗi nội bộ. Nếu hỗ trợ Markdown sau này, cần thống nhất tập cú pháp và cách làm sạch riêng. Không tuyên bố đã có bộ lọc Markdown chỉ từ cơ chế hiển thị text hiện tại.

## 6. Trạng thái và chuyển trạng thái

Tên trạng thái ở bảng là **nhãn thiết kế UI đề xuất**, không bổ sung enum cho API. Thời gian timeout, số lần thử và giao thức đối soát phải do nhóm tích hợp xác nhận; Task 12.9 không tự đặt số giây.

| Tác nhân / sự kiện | Trạng thái trước | Trạng thái sau | Hiển thị | Nút được phép | Cách phục hồi |
|---|---|---|---|---|---|
| Mở Chat chưa có dữ liệu | Chưa mở | Ban đầu | Lời hướng dẫn, chưa có báo giá | Nhập/gửi nội dung hợp lệ | Giữ bản nháp nội dung theo thiết kế; không tự tạo quotation. |
| Gửi rỗng / số lượng sai | Đang nhập/chỉnh sửa | Cần sửa đầu vào | Lỗi đúng trường, đơn vị/giá trị cần nhập | Sửa; không gửi yêu cầu sai | Giữ phần đã nhập; không đổi số lượng thành 1 hoặc 0. |
| Gửi câu hỏi hợp lệ | Sẵn sàng | Chờ AI trả lời | Tin người dùng một lần, chỉ báo “Đang xử lý yêu cầu” | Không gửi lặp; không xác nhận khi còn thay đổi chưa đối chiếu | Kết thúc theo request tương ứng; phân biệt với chờ báo giá. |
| Backend còn cần dữ liệu nghiệp vụ | Chờ AI | Chờ dữ liệu Backend | reply_text tạm + chấm/chỉ báo chờ, giữ transcript | Không xác nhận báo giá đang cập nhật; không tự chạy tool | Backend hoàn tất vòng context; hết hạn chờ chuyển lỗi phù hợp. |
| Yêu cầu báo giá / đổi lựa chọn đã gửi | Có lựa chọn / báo giá cũ | Đang lấy/cập nhật báo giá | Khóa bản cũ, ghi “Đang cập nhật báo giá” | Không xác nhận cũ; không gửi đổi lặp | Nhận bản mới đúng yêu cầu hoặc hiện lỗi giữ lựa chọn. |
| Nhận quotation hợp lệ đúng phạm vi | Đang lấy/cập nhật | Chờ khách xác nhận | Thẻ hiện hành, nhắc kiểm tra màu/size/qty/tiền | Xác nhận theo điều kiện mục 4; thay đổi lựa chọn | Khách xem lại trước thao tác. Không tự xác nhận. |
| Nhận need_more_info | Đang xử lý | Cần bổ sung | reply_text và trường còn thiếu | Sửa đúng trường; xem báo giá kèm theo nếu có | Giữ trường hợp lệ; không yêu cầu khách tự điền giá/stock nguồn thiếu. |
| Thiếu giá / stock chưa rõ | Đang lấy/cập nhật | Chưa đủ dữ liệu | Phân biệt “Chưa xác định đơn giá” và “Chưa xác minh tồn kho” | Kiểm tra lại nguồn / thay lựa chọn; không xác nhận nháp thật khi chưa đủ căn cứ | Chờ dữ liệu có thẩm quyền; không chuyển thành 0đ/hết hàng. |
| Nguồn xác nhận không tìm thấy / hết hàng | Đang xử lý / chờ xác nhận | Không thể dùng lựa chọn này | Lý do cụ thể | Thay lựa chọn; không xác nhận thẻ bị ảnh hưởng | Không tự chọn biến thể thay thế. |
| Khách nhấn xác nhận hợp lệ | Chờ xác nhận | Đang ghi nhận đơn nháp | “Đang ghi nhận đơn nháp thử nghiệm”; khóa ngay thao tác cùng luồng | Không xác nhận lần hai; không gửi thay đổi đua với xác nhận | Chờ response; nếu mất kết nối thì sang trạng thái chưa rõ kết quả. |
| Nhận DRAFT khớp request/quote | Đang ghi nhận / đang đối soát | Có đơn nháp | Mã nháp, báo giá tham chiếu, nhãn thử nghiệm | Xem lại; yêu cầu chỉnh sửa theo nghiệp vụ | Không hiện đặt hàng/thanh toán thành công. Cùng order_id không sinh thẻ trùng. |
| Khách chỉnh sau khi có nháp | Có đơn nháp | Nháp cần rà soát + chờ báo giá mới | Giữ nháp cũ có nhãn lựa chọn đã thay đổi | Yêu cầu cập nhật theo luồng được chốt | Không tự sửa/hủy nháp; đợi dữ liệu Backend. |
| Nhận phản hồi sai định dạng / không tương quan | Bất kỳ trạng thái chờ nào | Phản hồi không hợp lệ hoặc phản hồi cũ bị bỏ qua | Thông báo an toàn; giữ bản hiện hành có nhãn phù hợp | Thử lại chỉ khi an toàn; không bật nút từ response không xác minh được | Ghi nhận để bên tích hợp đối chiếu request; không ghi đè kết quả mới. |
| Timeout/mất mạng khi chỉ lấy dữ liệu | Đang chờ câu trả lời/báo giá | Lỗi có thể thử lại | “Chưa lấy được báo giá. Lựa chọn của bạn được giữ lại.” | Thử lại có kiểm soát, không gửi lặp | Khóa thẻ cũ nếu đã có thay đổi; tải lại nguồn mới trước xác nhận. |
| Mất mạng/timeout sau gửi xác nhận | Đang ghi nhận nháp | Chưa rõ kết quả xác nhận | “Chưa xác định được kết quả ghi nhận đơn nháp. Cần kiểm tra trước khi gửi lại.” | Chỉ kiểm tra trạng thái nếu đã có cơ chế; không gửi lại xác nhận mù | Đối soát theo định danh/giao thức được Backend chốt. Chưa có cơ chế: giữ khóa, chuyển hỗ trợ tích hợp. |
| Thực hiện đối soát / retry an toàn | Lỗi / chưa rõ kết quả | Đang thử lại hoặc đang kiểm tra kết quả | Chỉ báo riêng theo thao tác | Khóa retry/confirm trùng | Có nháp: hiển thị nháp đó; xác nhận chưa thực thi: chỉ gửi lại theo quy tắc chống lặp đã chốt. |
| Lỗi 401 / 422 / dịch vụ | Đang chờ | Lỗi xác thực / yêu cầu / dịch vụ | Thông báo dễ hiểu, không lỗi nội bộ | 422 sửa đầu vào; 401 không retry vòng lặp; dịch vụ theo retryable và mức an toàn | Bên tích hợp xử lý cấu hình/request; không đổ lỗi cho khách hoặc mất dữ liệu đã nhập. |
| Backend thông báo giá/stock đổi | Đang xem / đang xác nhận | Cần rà soát điều kiện mới hoặc đang đối soát | So sánh cũ–mới, lý do khóa, ảnh hưởng tới nháp | Xem lại/thay đổi; chỉ xác nhận mới khi đủ căn cứ | Áp dụng mục 7; không coi hủy request trình duyệt là hủy thao tác Backend. |
| Mở lại lịch sử | Bản ghi cũ | Lịch sử chỉ xem, chờ xác minh | Nhãn bản cũ/chưa xác minh; bảo toàn thứ tự lịch sử | Xem; kiểm tra bản hiện hành | Không bật nút theo thời gian hiển thị hoặc chỉ theo version. |

Quy tắc chung: giữ nội dung nhập và lựa chọn qua lỗi; một lần gửi không tạo hai tin người dùng khi retry. Ghi nhận yêu cầu đang chạy ngay khi bấm, trước khi chờ giao diện cập nhật. Khi đang xác nhận, tạm khóa thay đổi trong cùng luồng để tránh thao tác đối nghịch; nếu cập nhật bên ngoài vẫn xảy ra thì đối soát kết quả, không giả định thao tác bị hủy. Source useChat có guard/retry cơ bản [S13], nhưng chưa chứng minh đầy đủ quy tắc phiên bản và chống tạo nháp trùng ở Backend.

## 7. Báo giá cũ và cập nhật giá / tồn kho

### 7.1. Nhận diện và khóa báo giá cũ

**Căn cứ hiện tại:** `quote_id` nhận diện báo giá, `quote_version` tăng trong trạng thái conversation của service mẫu. Service lưu một lựa chọn/báo giá/nháp cho mỗi conversation trong RAM; khởi động lại hoặc mất trạng thái không có bằng chứng giữ được version và lịch sử nháp [S11, S07]. `history` tối đa sáu lượt trong request không thay thế kho lưu trạng thái báo giá [S10]. Chưa có định danh nhóm báo giá độc lập, epoch phiên, revision lịch sử hoặc endpoint xác minh báo giá hiện hành.

**Quy tắc UI đề xuất cần Backend xác nhận:**

1. Trong luồng mẫu một lựa chọn của cùng conversation còn liên tục trạng thái, chỉ bản báo giá hiện hành có thể xác nhận. Khi khách thực sự yêu cầu thay sản phẩm/màu/size/qty, khóa bản bị ảnh hưởng ngay khi gửi thay đổi, kể cả giá dự kiến không đổi. Câu hỏi so sánh hoặc văn bản đang gõ chưa được xác nhận là thay lựa chọn không tự thay dữ liệu nghiệp vụ; có thể tạm khóa nút khi đang chỉnh để tránh nhầm.
2. Phạm vi thay thế phải là cùng yêu cầu/lựa chọn hoặc đơn nháp có quan hệ nguồn. Không khóa mọi báo giá trong toàn bộ lịch sử chỉ vì một card đứng sau, hoặc tự ghép các ý định độc lập. Hiện chưa có contract đa luồng; nếu mở rộng cần Backend cung cấp cách nhận diện phạm vi trước.
3. Gắn phản hồi với yêu cầu và ngữ cảnh lựa chọn đã gửi. Khi yêu cầu cũ trả sau yêu cầu mới, không cho nó thay bản hiện hành hoặc mở lại nút đã khóa. Việc kiểm tra request_id là một lớp tương quan, không thay việc xác minh quote và trạng thái phiên.
4. Trong cùng chuỗi trạng thái đã xác minh, không hạ version; cùng quote_id/version và cùng dữ liệu là lặp, không chèn thêm card nghiệp vụ. Cùng ID/version nhưng dữ liệu khác là xung đột cần kiểm tra. Không so version toàn cục giữa các conversation hoặc sau phiên bị mất/khởi động lại; thiếu bằng chứng liên tục thì khóa để xác minh.
5. Giữ dấu vết cục bộ của bản đã bị thay thế/hủy trong lượt hoạt động, không xóa khóa chỉ vì response hoặc lịch sử cũ tới sau. Đây là đề xuất quản lý trạng thái UI, không phải trường API mới. Sau tải lại, dấu vết cục bộ không đủ: lịch sử phải được Backend đối chiếu trước mở hành động.
6. Card cũ ghi **“Báo giá trước — không thể xác nhận”**, lý do cụ thể như “Lựa chọn đã thay đổi” hoặc “Đã có bản mới”. Nút xác nhận disabled thật; có label giải thích và “Xem báo giá hiện hành” khi biết bản đích. Không chỉ làm nhạt màu hoặc dựa vào vị trí cuối transcript.
7. Nhấp xác nhận lặp phải bị chặn ngay tại UI theo cùng luồng; không gửi hai yêu cầu. Backend vẫn phải kiểm tra mã/phiên bản hiện hành, điều kiện mua và chống lặp. Cơ chế trả cùng mã nháp trong một phiên RAM hiện tại không phải bảo đảm idempotency bền vững khi restart, nhiều tiến trình hoặc tích hợp Web.

```mermaid
flowchart TD
  Q[Báo giá hiện hành đã xác minh] --> C{Có thay đổi hoặc bản mới?}
  C -->|Có| L[Khóa bản bị ảnh hưởng, giữ để xem]
  L --> V[Đợi dữ liệu mới đúng yêu cầu và phạm vi]
  V --> N[Hiển thị bản mới và phần thay đổi]
  N --> R[Khách xem lại và xác nhận bản mới]
  C -->|Không, đủ điều kiện| R
  O[Phản hồi cũ hoặc lịch sử đến muộn] --> X[Không ghi đè, không mở lại bản đã khóa]
```

### 7.2. Điều kiện mua thay đổi từ Backend

Bảng dưới là **phương án hiển thị và nghiệp vụ cần thống nhất**, kế thừa S08–S09. Chưa có event/response Web đủ để thực thi và chưa có kiểm thử thật. Các ký hiệu “giá trước/giá mới/số lượng khả dụng” là nhãn mô tả dữ liệu cần nhận, không phải tên field chính thức. Không tự tính tổng mới hoặc tạo số minh họa ngoài nguồn.

| Biến động và thời điểm | Thông tin UI phải làm rõ | Báo giá / đơn nháp bị ảnh hưởng | Hành động tiếp theo |
|---|---|---|---|
| Giá tăng khi đang xem | “Đơn giá đã thay đổi”; giá trước → giá mới; tiền hàng dự kiến trước → mới theo Backend | Khóa báo giá trước; nháp tham chiếu cũ cần rà soát nếu có | Đợi báo giá mới; khách xem lại, chọn xác nhận hoặc thay đổi/hủy theo nghiệp vụ. |
| Giá giảm khi đang xem | Cùng cấu trúc cũ–mới, ghi rõ giảm; không chỉ đổi màu/số | Xác nhận cũ không tự chuyển sang điều kiện mới | Vẫn cần xem lại/xác nhận bản mới; không tự tạo nháp vì điều kiện có vẻ có lợi. |
| Tồn kho giảm nhưng vẫn đủ | Tình trạng mới và số lượng đáp ứng nếu nguồn cung cấp | Yêu cầu Backend xác minh báo giá còn dùng được; UI không tự quyết theo boolean | Nếu điều kiện mua thay đổi hoặc nguồn phát hành bản mới: khách xác nhận lại. Nếu nguồn xác nhận không đổi và vẫn hiện hành: chỉ mở theo quy tắc đã chốt. |
| Tồn kho không đủ số lượng yêu cầu | Số lượng yêu cầu, khả dụng nếu được cung cấp; “Không đáp ứng đủ lựa chọn hiện tại” | Khóa xác nhận; nháp cũ không tự giảm số lượng | Khách chủ động chọn số lượng mới/biến thể khác hoặc dừng; nhận báo giá mới rồi xác nhận lại. |
| Hết hàng / biến thể không còn | Phân biệt hết hàng với không tìm thấy biến thể; nêu đúng màu/size bị ảnh hưởng | Khóa bản liên quan; không tự thay sản phẩm, màu hoặc size | Đề nghị khách lựa chọn khác theo dữ liệu được cung cấp; không tự hứa bổ sung hàng. |
| Tồn kho chưa xác định | “Chưa xác minh tồn kho”; vẫn có thể xem giá tham khảo có căn cứ | Không coi là 0 hàng hoặc đảm bảo đủ hàng; không cho tạo nháp thật khi chưa đủ căn cứ | Kiểm tra nguồn hoặc hỗ trợ; quy tắc này cần thống nhất vì fixture hiện cho phép stock null khi lập báo giá. |
| Giá hoặc tồn kho đổi trong khi xác nhận | “Điều kiện mua đã thay đổi trong lúc ghi nhận”; chưa tuyên bố thành công/thất bại trước đối soát | Khóa cả xác nhận lại và sửa đua với yêu cầu đang chạy; giữ tham chiếu request/quote/nháp nhận được | Backend xác định yêu cầu trước đã tạo gì, theo điều kiện nào; sau đó trả kết quả có thẩm quyền và/hoặc báo giá mới để khách xem lại. |
| Dữ liệu cập nhật thiếu tiền, nguồn hoặc tương quan | “Chưa đủ dữ liệu để cập nhật báo giá” | Giữ số cũ với nhãn không còn dùng để xác nhận; không thay null bằng 0 hoặc tự cộng lại | Chờ phản hồi hợp lệ, giữ lựa chọn; không nhận điều kiện mới thay khách. |

Nếu không có hợp đồng giữ giá/giữ hàng, UI không dùng nhãn “Đã giữ giá” hoặc “Đã giữ hàng”. Nếu sau này có, Backend phải cung cấp hiệu lực và quy tắc cập nhật; Task này không đặt TTL. Giá/stock thay đổi phải được kiểm tra lại phía Backend tại thời điểm xử lý xác nhận, không thể chỉ dựa vào chặn nút UI.

### 7.3. Kết quả xác nhận chưa rõ và nháp cũ

```mermaid
flowchart TD
  S[Đã gửi xác nhận] --> W{Nhận kết quả tin cậy?}
  W -->|DRAFT khớp| D[Hiển thị đúng nháp, chưa phải đơn thật]
  W -->|Mất mạng hoặc timeout| U[Chưa rõ kết quả, khóa gửi lại xác nhận]
  U --> K[Đối soát qua cơ chế Backend cần thống nhất]
  K -->|Đã có nháp| D
  K -->|Chưa thực thi và được phép thử lại| R[Thử lại có chống lặp theo contract]
  K -->|Chưa có cơ chế hoặc chưa rõ| H[Giữ khóa và chuyển hỗ trợ, không tự nhận thất bại]
```

Nếu response nháp cũ tới sau khi đã có lựa chọn mới: không dùng nó làm kết quả của lựa chọn mới, nhưng cũng không che giấu khả năng nháp đã được tạo. Gắn vào đúng báo giá nguồn, ghi “Đơn nháp theo lựa chọn trước — cần rà soát”, khóa hành động đua và đối soát với Backend. Việc hủy yêu cầu phía trình duyệt chỉ dừng chờ, không chứng minh tác vụ ở Backend chưa thực hiện. Cơ chế tra cứu, định danh chống lặp và chính sách chỉnh/hủy nháp hiện là phụ thuộc, không tự đặt endpoint.

## 8. Kịch bản nghiệm thu dự kiến khi tích hợp

**Toàn bộ các dòng sau là kịch bản chưa thực thi trong Task 12.9.** Không có dòng nào được đánh dấu PASS từ việc đọc source/hình. Chuẩn bị môi trường thử nghiệm và dữ liệu có kiểm soát, không dùng dữ liệu khách hàng thật. Điều kiện xác nhận còn phải tuân thủ mục 4.1 và Backend đối soát, không chỉ dựa vào trạng thái visual.

| Mã | Điều kiện | Sự kiện kiểm tra | Kết quả UI mong đợi | Điều kiện cho phép xác nhận |
|---|---|---|---|---|
| UI12-01 | Luồng AO0839 mẫu S03; Q1 hiện hành | Nhận Q1, cập nhật Q2, xác nhận Q2 rồi nhận D | Các trường đúng S03; D tham chiếu Q2, 3 áo, 1.050.000đ; nhãn nháp thử nghiệm, không thành công thanh toán | Chỉ Q2 sau khi cập nhật; một lần xác nhận; nhận D thì không xác nhận tạo thêm nháp. |
| UI12-02 | Hai version trong cùng luồng đã xác minh | Q1 và Q2 xuất hiện liên tiếp | Q1 có lý do khóa và đường tới Q2; Q2 hiện hành; không xóa lịch sử | Chỉ Q2, không dựa việc card đứng cuối. |
| UI12-03 | Đã nhận Q2 và đánh dấu Q1 bị thay thế | Response yêu cầu Q1 đến muộn hoặc đảo thứ tự | Không ghi đè Q2, không mở lại Q1, không thêm thẻ trùng | Chỉ bản hiện hành được xác minh, response cũ không cấp quyền. |
| UI12-04 | Đang xác nhận, Backend trả giá tăng hoặc giảm có căn cứ | Giá/tổng mới khác báo giá đã xem | Khóa bản cũ; đối soát yêu cầu đang chạy; hiển thị cũ–mới và nháp nguồn nếu đã có | Chỉ báo giá mới sau khi khách xem lại và kết quả yêu cầu trước đã rõ. |
| UI12-05 | Đang xác nhận số lượng đã chọn | Tồn kho giảm không đủ hoặc hết hàng | Không tự giảm qty/đổi biến thể; giải thích thiếu/hết hàng; không ghi đặt hàng thành công | Không xác nhận lựa chọn cũ; khách chọn lại, nguồn xác minh và phát hành bản mới. |
| UI12-06 | Báo giá hiện hành đủ dữ liệu | Nhấn xác nhận hai lần nhanh, kể cả bàn phím | Nút khóa ngay; một hành động gửi; một nháp hiển thị. Backend chống lặp vẫn phải được kiểm tra riêng | Chỉ thao tác đầu; thao tác tiếp không tạo yêu cầu mới. |
| UI12-07 | Yêu cầu xác nhận đã gửi nhưng chưa nhận response | Mất mạng, Backend có thể đã tạo nháp | Nhãn chưa rõ kết quả, giữ lựa chọn và tham chiếu; không hiện thất bại chắc chắn, không tự retry xác nhận | Chỉ sau đối soát; nếu có nháp thì dùng nháp đó, không tạo lại. |
| UI12-08 | Đang lấy báo giá, chưa gửi xác nhận | Timeout rồi bấm thử lại nhiều lần | Nội dung giữ nguyên; một lượt retry hoạt động; không lặp tin người dùng; bản cũ vẫn khóa nếu lựa chọn đã đổi | Sau response hợp lệ mới đúng ngữ cảnh, không dùng lại bản bị thay thế. |
| UI12-09 | Payload thiếu giá/qty/currency/ID hoặc sai kiểu/số âm | Nhận quotation hoặc draft không hợp lệ | Placeholder/lỗi cụ thể, không 0đ/qty1 mặc định; không crash; giữ dữ liệu để sửa | Không cho tới khi trường bắt buộc và tương quan hợp lệ. |
| UI12-10 | Lịch sử có Q1/Q2/D từ trước; phiên có thể đã mất | Mở lại Chat hoặc tải lịch sử cũ sau dữ liệu mới | Lịch sử chỉ xem cho tới xác minh; không mở lại Q1 hay lấy version cao nhất toàn cục làm chuẩn | Theo kết quả hiện hành của Backend trong đúng phiên/phạm vi. |
| UI12-11 | Đã xác nhận hoặc mất kết quả; service khởi động lại | Cùng conversation_id nhưng trạng thái RAM mất/version đổi | Không suy ra lần xác nhận trước thất bại; khóa và yêu cầu đối soát | Không tự xác nhận lại từ lịch sử; chờ contract phục hồi/chống lặp. |
| UI12-12 | Đang xem báo giá hợp lệ, chưa xác nhận | Backend trả giá giảm/tồn kho đổi hoặc khách đổi màu mà giá giữ nguyên | Nêu rõ phần thay đổi; khóa điều kiện cũ, chờ bản hiện hành; không tự chấp nhận vì tiền bằng/giảm | Xem lại và xác nhận điều kiện mới theo quyết định nghiệp vụ. |
| UI12-13 | Có giá nhưng stock null; hoặc in_stock=true không có số lượng khả dụng | Yêu cầu số lượng cần kiểm tra khả năng đáp ứng | Phân biệt chưa xác minh với hết hàng; không cam kết đủ qty từ boolean | Tích hợp thật chỉ mở sau quy tắc kiểm tra khả năng đáp ứng do Backend xác nhận. |
| UI12-14 | need_more_info có missing_fields rỗng hoặc có quotation hiện hành | Thiếu giá / yêu cầu xác nhận lại | Vẫn hiện reply_text; không yêu cầu khách đặt giá; thẻ kèm theo được xét đúng trạng thái và tương quan | Chỉ khi thẻ hiện hành đủ điều kiện, không bật/tắt chỉ từ need_more_info. |
| UI12-15 | Phản hồi có type lạ / need_backend_data / error không có reply_text | Nhận payload đó ở Chat | Thông báo an toàn; progress do Backend điều phối; không im lặng bỏ khối quan trọng, không chạy tool ở browser | Không bật hành động phụ thuộc dữ liệu chưa đọc/đối chiếu được. |
| UI12-16 | Chỉ có lời chào/chính sách; và một ca nguồn xác nhận không tìm thấy | Nhận phản hồi không kèm product_card | Ca chỉ text không bị ghi “Không tìm thấy”; ca không tìm thấy có lời hướng dẫn đúng nguồn | Không tạo báo giá từ việc mảng UI rỗng hoặc tự sinh sản phẩm. |
| UI12-17 | Đã có nháp D theo Q2; đang yêu cầu đổi lựa chọn | D hoặc response Q2 bị gửi lặp/đến sau yêu cầu mới | Nháp chỉ hiện một lần, gắn đúng Q2; ghi cần rà soát theo lựa chọn trước, không tự sửa/hủy | Không dùng D như xác nhận cho lựa chọn mới; đối soát trước thao tác tiếp. |
| UI12-18 | Dữ liệu thử tên/SKU dài, nhiều thẻ liên tiếp; 375/768/1440px | Xuống dòng, zoom/bàn phím/cuộn, thiếu ảnh; thử payload nhiều mặt hàng chưa hỗ trợ | Không tràn ngang/cắt tiền/nút; label/focus rõ; giữ vị trí đọc. Payload nhiều dòng không bị lấy im lặng dòng đầu | Chỉ bản một sản phẩm được hỗ trợ, đủ dữ liệu; nhiều mặt hàng chờ contract. |

Nhóm Backend cần kiểm tra tương ứng việc từ chối báo giá bị thay thế, kiểm tra giá/tồn kho tại xác nhận, chống lặp và phục hồi sau restart. UI khóa nút không thay thế các kiểm tra này. Nhóm kiểm thử cần ghi request/response và minh chứng thực tế của từng trường hợp khi có môi trường; hiện chưa có kết quả thực thi để điền thay.

## 9. Mockup và kết quả tự kiểm tra thực tế

### 9.1. Bộ hình đã xem và quyết định điều chỉnh

| Nhóm hiện có trong Task 11 | Hình / trạng thái đã mở quan sát | Ý nghĩa đối với Task 12.9 |
|---|---|---|
| 01 | [Desktop](../task11/ui_mockup/01-quote-desktop.png), [mobile](../task11/ui_mockup/01-quote-mobile.png), [tablet](../task11/ui_mockup/01-quote-tablet.png) | Thiếu thông tin trước báo giá; tablet rộng 768px. |
| 02–03 | [02 desktop](../task11/ui_mockup/02-check-information-desktop.png), [02 mobile](../task11/ui_mockup/02-check-information-mobile.png), [03 desktop](../task11/ui_mockup/03-draft-order-desktop.png), [03 mobile](../task11/ui_mockup/03-draft-order-mobile.png) | Xác nhận lại và đang ghi nhận nháp, chưa phải nháp đã có mã. |
| 04–06 | [04 desktop](../task11/ui_mockup/04-change-selection-desktop.png), [04 mobile](../task11/ui_mockup/04-change-selection-mobile.png), [05 desktop](../task11/ui_mockup/05-updating-quote-desktop.png), [05 mobile](../task11/ui_mockup/05-updating-quote-mobile.png), [06 desktop](../task11/ui_mockup/06-updated-quote-desktop.png), [06 mobile](../task11/ui_mockup/06-updated-quote-mobile.png) | Thay đổi lựa chọn, cập nhật, bản mới; khóa bản cũ. |
| 07–08 | [07 desktop](../task11/ui_mockup/07-data-states-desktop.png), [07 mobile](../task11/ui_mockup/07-data-states-mobile.png), [08 desktop](../task11/ui_mockup/08-process-states-desktop.png), [08 mobile](../task11/ui_mockup/08-process-states-mobile.png) | Thiếu/sai dữ liệu, lỗi, thử lại và kết quả nháp chưa rõ. |
| 09–11 | [09 desktop](../task11/ui_mockup/09-quote-fixture-desktop.png), [09 mobile](../task11/ui_mockup/09-quote-fixture-mobile.png), [10 desktop](../task11/ui_mockup/10-check-information-fixture-desktop.png), [10 mobile](../task11/ui_mockup/10-check-information-fixture-mobile.png), [11 desktop](../task11/ui_mockup/11-draft-order-fixture-desktop.png), [11 mobile](../task11/ui_mockup/11-draft-order-fixture-mobile.png) | Q1, xem lại Q2 trước xác nhận, D theo ba response S03. Hậu tố fixture là tên được giữ từ bộ thiết kế. |

Mỗi PNG trên có SVG cùng tên tại [thư mục nguồn chỉnh sửa được](../task11/ui_mockup/). **Không sửa SVG/PNG, không xuất ảnh hoặc tạo mockup mới trong Task 12.9.** Các hình đang khớp dữ liệu mẫu; phần thiếu là quy tắc tích hợp, quan hệ phiên bản và phục hồi trạng thái. Bảng hiển thị mục 4, bảng chuyển trạng thái mục 6, sơ đồ và bảng cũ–mới mục 7 minh họa trực tiếp các điều chỉnh thiết kế cần thiết, không cần tạo thêm một bộ hình trùng lặp. Hình minh họa giá/tồn kho Web cụ thể sẽ cần response có căn cứ; hiện chưa có để sửa số liệu trên hình.

### 9.2. Kết quả quan sát và đối chiếu

| Hạng mục | Cách kiểm tra đã làm | Kết quả thực tế / giới hạn |
|---|---|---|
| Phiên bản và thay đổi | Đọc remote, HEAD, trạng thái Git, đối chiếu hai commit nguồn | Đúng repository; đã đối chiếu ba tài liệu bổ sung tại mốc 186823dc. Thay đổi bàn giao chỉ thuộc tài liệu rà soát; không thay đổi source hoặc mockup. |
| Tài sản thiết kế | Đọc XML đủ 23 SVG; mở đủ 23 PNG hiện có | 11 desktop rộng 1440px, 11 mobile rộng 375px, một tablet rộng 768px; SVG đọc được, không có script node. Không tái xuất hình. |
| Bố cục trong ảnh | Quan sát chữ, ô ảnh, số tiền, label, nút và transcript | Không phát hiện chữ chồng, ảnh méo, nội dung bị cắt hoặc tràn ngang rõ ràng trong các hình đã mở. Kết luận giới hạn ở ảnh tĩnh, không phải toàn bộ viewport/thiết bị. |
| Dữ liệu báo giá / nháp | Đối chiếu S03 với hình 09/06/10/11 | AO0839, trắng/M, 2→3, đơn giá 350.000đ, 700.000đ→1.050.000đ, Q2 và D nhất quán; phí/ảnh/customer không bị tự thêm. |
| Tương thích source | Đọc schema, pipeline, service và Chat adapter/renderer | Ghi nhận các khoảng trống mục 3; không chạy ứng dụng để tái hiện lỗi nên không ghi PASS/FAIL runtime. |
| Trạng thái và chuyển tiếp | Đối chiếu S02/S04/S08/S09, bổ sung mục 6–8 | Đủ bảy nội dung và kịch bản dự kiến; quy tắc mới vẫn là đề xuất chờ thống nhất, chưa được thực thi. |
| Chất lượng tài liệu bàn giao | Kiểm tra mười mục, 18 mã tình huống, đường dẫn trong repository, đối chiếu ba JSON; xem phần thay đổi và chạy `git diff --check` | Các đích liên kết trong repository tồn tại; dữ liệu mẫu khớp; không có lỗi whitespace được báo. Phạm vi thay đổi chỉ gồm file bàn giao. Liên kết Git trỏ đúng đường dẫn có trong cây commit đã đọc, không dựa vào tên nhánh có thể đổi. |
| Tương tác, responsive, bảo mật nội dung | Chỉ đọc source và xem hình | Chưa kiểm tra thao tác nút, keyboard/focus, screen reader, stress nội dung, mạng thật, thứ tự response, chống lặp hoặc tích hợp. Không có kết quả kiểm thử để kết luận các hành vi này đạt. |

## 10. Kết quả hoàn thành phạm vi UI và ghi chú tích hợp sau

### 10.1. Phụ thuộc dành cho giai đoạn tích hợp sau

Các câu hỏi dưới đây ghi nhận giới hạn đầu vào để nhóm tích hợp tiếp nhận sau Task 12.9; không mở rộng phần việc của Phát thành triển khai hoặc hoàn tất xác nhận Backend. Người/nhóm được nêu là đầu mối đề nghị phối hợp theo nội dung và tài liệu phân công, không phải người đã nhận lỗi hoặc đã cam kết thời hạn xử lý. Chưa có phản hồi mới cho tài liệu này.

| Mã | Câu hỏi / phụ thuộc | Đầu mối cần phối hợp | Ảnh hưởng nếu chưa chốt |
|---|---|---|---|
| Q01 | Chốt luồng Web Backend → Frontend: endpoint/auth/envelope/progress/error, tương quan request và conversation; không đưa X-Service-Key xuống browser. Chốt mode và bộ dữ liệu dùng để báo giá khi bỏ fixture. | Đặng Ngọc Anh Đức; Trần Hữu Lợi; nhóm Web Backend/Trần Đình Thiện Nhân | Chưa thể ánh xạ transport chính thức hoặc coi truyền context là đủ chạy báo giá. |
| Q02 | Xác nhận dùng need_backend_data theo schema; xử lý tên need_tool trong tài liệu 01/07; terminal response và progress được chuyển tới UI thế nào? | Đức; chủ tài liệu kiến trúc Trần Phú Quốc; Nguyễn Trung Tiến | Tránh sai chuyển trạng thái hoặc treo loading. Task 12.9 chỉ ghi sai khác, không sửa tài liệu của người khác. |
| Q03 | Cách xác định báo giá hiện hành, phạm vi thay thế, trạng thái phiên sau restart, version/revision và lịch sử chuẩn? Có hỗ trợ nhiều yêu cầu độc lập trong một conversation không? | Đức; nhóm Web Backend; Nguyễn Trung Tiến | Không thể tự mở xác nhận từ lịch sử/version hoặc khóa đúng mọi trường hợp đa luồng. |
| Q04 | Ai xác minh giá/tồn kho tại xác nhận; dữ liệu chứng minh đủ số lượng; cập nhật khi đang xem/xác nhận đến bằng cơ chế nào; có giữ giá/hàng hoặc hạn hiệu lực không? | Nhóm Web Backend; Ngô Hoàng Thức/Đỗ Thanh Tiến; Dương Minh Tài; Đức | Boolean stock và giá mẫu không đủ cho giao dịch. Không tự thêm tồn kho, TTL hay field/event mới. |
| Q05 | Cơ chế chống tạo nháp trùng, tra kết quả sau timeout/mất mạng và phục hồi sau restart/nhiều instance? Khi nào an toàn để gửi lại xác nhận? | Đức; Trần Hữu Lợi; nhóm Web Backend | Phải khóa xác nhận lại khi chưa rõ kết quả; retryable không thay thế idempotency. |
| Q06 | Nháp nguồn cũ được giữ, cập nhật hay thay bằng nháp khác sau đổi lựa chọn/giá? Backend trả mối liên hệ và kết quả xử lý nháp cũ thế nào? | Đức; Dương Minh Tài; Nguyễn Trung Tiến; nhóm Web Backend | UI chỉ đánh dấu cần rà soát, không tự sửa/hủy hay tạo lại nháp. |
| Q07 | Phí, giảm giá, tiền tệ, tổng tiền, dữ liệu khách hàng và ảnh nào thực sự thuộc phạm vi tích hợp? Khi thiếu giá/stock hoặc không tìm thấy dùng tín hiệu nào? | Nhóm dữ liệu/nghiệp vụ; Đức; nhóm Web Backend | Giữ placeholder/ẩn trường; không đặt giá 0, không thu thông tin ngoài nghiệp vụ, không suy không có kết quả từ mảng rỗng. |
| Q08 | Duyệt cách diễn đạt: “Tiền hàng dự kiến”, “Đơn nháp thử nghiệm”, nhãn bản cũ, thiếu tồn kho và kết quả xác nhận chưa rõ; điều kiện cho phép xác nhận sau thay đổi. | Nguyễn Trung Tiến hỗ trợ; Dương Minh Tài; Trần Phú Quốc; Đức | Các câu mới trong tài liệu là đề xuất UI, chưa phải nội dung đã được nhóm phê duyệt. |

### 10.2. Nội dung sẵn sàng chuyển review

Nội dung đề nghị review gồm: đối chiếu thẻ quotation_card và order_confirmation với ba response Task 11; kiểm tra bảng ánh xạ, tên trạng thái, phạm vi thay thế báo giá, điều kiện mở nút và luồng phục hồi khi chưa rõ kết quả. Nguyễn Trung Tiến là đầu mối hỗ trợ đối chiếu diễn đạt/luồng hội thoại; Đức và nhóm Backend xác nhận Q01–Q06; nhóm nghiệp vụ/dữ liệu xác nhận Q04/Q07–Q08 trong giai đoạn tích hợp. Các kịch bản mục 8 chưa phải kết quả kiểm thử; tài liệu chưa ghi nhận phản hồi hoặc nghiệm thu mới.

### 10.3. Kết luận

**Đã hoàn thành đủ bảy nội dung rà soát và chuẩn bị giao diện thuộc phần việc Task 12.9 của Nguyễn Đặng Xuân Phát.** Kết quả cụ thể:

| Nội dung được giao | Sản phẩm rà soát đã hoàn thành | Vị trí trong tài liệu |
|---|---|---|
| 1. Rà soát mockup Task 11 đã có | Xác định phiên bản, mở quan sát 23 PNG, đọc 23 SVG và đối chiếu chuỗi báo giá → cập nhật → đơn nháp; ghi điểm đạt và khoảng trống. | Mục 2, 3 và 9 |
| 2. Kiểm tra cách hiển thị thẻ báo giá | Đối chiếu các trường với response nguồn; mô tả số tiền, biến thể, trạng thái hàng/hiệu lực, dữ liệu thiếu, nút và bố cục màn hình nhỏ. | Mục 3, 4.1 và 4.3 |
| 3. Kiểm tra cách hiển thị đơn nháp | Đối chiếu mã nháp, báo giá/phiên bản nguồn, sản phẩm và tiền; phân biệt nháp thử nghiệm, quy định khi lựa chọn nguồn thay đổi. | Mục 3 và 4.2 |
| 4. Xác định cách nhận và hiển thị dữ liệu AI Service | Mô tả luồng qua Backend, bảng ánh xạ dữ liệu sang khối UI, xử lý thông điệp không hỗ trợ và nội dung AI an toàn; chỉ rõ contract còn thiếu. | Mục 5 |
| 5. Xác định loading và lỗi kết nối | Tách chờ AI, chờ báo giá, ghi nhận nháp, thử lại và chưa rõ kết quả; nêu hiển thị, khóa nút, giữ dữ liệu và cách phục hồi. | Mục 6 và 7.3 |
| 6. Kiểm tra vô hiệu hóa nút xác nhận báo giá cũ | Đối chiếu thiết kế/source hiện có, xác định phạm vi nhận diện bản cũ và quy tắc khóa; bổ sung xử lý phản hồi muộn, lịch sử và nhấp lặp. | Mục 3, 7.1 và 8 |
| 7. Chuẩn bị luồng khi Backend trả giá/tồn kho mới | Mô tả luồng giá tăng/giảm, thiếu/hết/chưa rõ tồn kho khi xem hoặc xác nhận; so sánh cũ–mới, ảnh hưởng tới nháp và yêu cầu khách xác nhận lại. | Mục 7.2–7.3 và 8 |

Các mục “kiểm tra” trên là **rà soát hình, dữ liệu mẫu và source liên quan**, không phải chứng nhận hành vi tích hợp đã chạy. Bộ mockup Task 11 được giữ nguyên vì khớp response mẫu; các bổ sung cần thiết được thể hiện bằng bảng và sơ đồ trong tài liệu, không tạo thêm hình trùng lặp.

**Sản phẩm rà soát UI sẵn sàng bàn giao review.** Những vấn đề contract Web, tương thích adapter Chat, nguồn giá/tồn kho, chống lặp và đối soát được ghi để giai đoạn tích hợp sau tiếp nhận; chưa có bằng chứng đã triển khai hoặc kiểm thử thật. Không kết luận AI/Backend hoặc toàn Task 12 đã hoàn thành, không ghi nhận review/nghiệm thu chưa có bằng chứng.

**Phạm vi bàn giao trên Git:** chỉ tài liệu `docs/task12/08_chat_ui_integration_review.md` trên nhánh `task12-docker-integration-preparation`. Không cần mockup điều chỉnh mới; các hình Task 11 được giữ nguyên và liên kết ở mục 9. Không sửa mã ứng dụng, API, nghiệp vụ, database, dependency hoặc cấu hình triển khai; không gọi dịch vụ thật, tích hợp Frontend, tạo PR, merge hoặc deploy. Không bổ sung file tạm, ảnh chụp hay script thử nghiệm vào sản phẩm bàn giao.

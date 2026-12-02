# Đầu vào và căn cứ thiết kế — AI Product & Size Consultant

Nguyễn Đặng Xuân Phát · Frontend/UI · Task 10 · cập nhật 02/12/2026, giờ Việt Nam (UTC+7).

Tài liệu ghi nhận các nguồn đã đọc để làm giao diện thử nghiệm. “Đã đọc/đối chiếu source” không có nghĩa dữ liệu đã được nghiệp vụ phê duyệt hoặc nhóm đã nghiệm thu. Không có nguồn trực tuyến hay phản hồi thành viên mới được giả định trong bộ bàn giao này.

## 1. Phạm vi đã được giao

`D:/Download/TASK_TRACKING_AI (11).pdf`, trang 362–367, xác định Task 10 từ 30/11 đến 06/12/2026. Trang 363 giao Phát hoàn thiện giao diện mẫu tư vấn sản phẩm và kích cỡ, thể hiện thông tin sản phẩm/thông tin khách/kết quả, kiểm tra cách hiển thị phản hồi, thiếu dữ liệu và lỗi; bàn giao hình ảnh hoặc demo, chưa yêu cầu tích hợp Website chính thức. Trang 365 giao Phát review giao diện, cách hiển thị kết quả và thông báo.

Bản trích đã đọc ở `D:/AI FOR HER/tmp/pdfs/task-tracking-ai-11/pages.json`, phần tử 361–366 tương ứng số trang hiển thị 362–367. Ảnh trang nằm cùng thư mục, từ `task10-362.png` đến `task10-367.png`.

Các mốc kế hoạch, chưa phải sự kiện đã diễn ra: 02/12 lúc 20:00 review tiến độ; 03/12 lúc 18:00 giao bản thử và 20:00 review; 05/12 lúc 18:00 giao cập nhật và 20:00 review cuối; 06/12 lúc 22:00 chốt/nghiệm thu. Tất cả theo UTC+7. Tài liệu này không tự ghi nhận các buổi review đã diễn ra.

## 2. Bảng đầu vào

Đường dẫn bắt đầu bằng `for-her-fashion-ai-main/` dưới đây là tên entry bên trong ZIP `D:/Download/for-her-fashion-ai-main (1).zip`, không phải thư mục đã được cài đặt hoặc deploy.

| Đầu vào | Vị trí nguồn | Nội dung sử dụng | Tình trạng xác minh | Người cần phối hợp |
|---|---|---|---|---|
| Phân công, phạm vi và review Task 10 | PDF trang 362–367 | Trách nhiệm UI của Phát; ba nhóm thông tin; yêu cầu thiếu dữ liệu; lịch review | Đã đọc nội dung PDF; chưa có bằng chứng nghiệm thu | Nhóm trưởng AI; Trần Phú Quốc |
| Runtime UI hiện có | `D:/AI FOR HER/Task8.2/ai-sales-assistant/demo/package.json` | React 19.3.1, TypeScript 6.0.3, Tailwind CSS 4.3.5, Vite 8.3.6; Node ≥22.12; tái sử dụng dependency hiện có | Đã đọc file cấu hình cục bộ; kết quả chạy cụ thể xem tài liệu kiểm tra | Phát; nhóm Web |
| Entry UI Task 10 | `index.html`, `src/main.tsx`, `src/ConsultationPanel.tsx`, `src/components.tsx`, `src/types.ts`, `src/provider.ts` trong thư mục bàn giao | Feature entry độc lập, tham chiếu runtime đã cài của Task 8.2/demo; không thêm package/dependency hoặc sửa entry cũ | Đã đọc implementation cục bộ; kết quả typecheck/build và UI chạy thật ghi riêng trong tài liệu kiểm tra | Phát |
| Dữ liệu chọn lọc cho demo | `sources/products.json` trong thư mục bàn giao | Chỉ 3 bản ghi QUA0109, DA0831, AO0474 và provenance từ fixture v2.10, không thay toàn catalog | Metadata lấy từ nguồn; ảnh chưa có file cục bộ, dùng placeholder, không tải ảnh ngoài mới | Phát; Thức/Đỗ Thanh Tiến |
| Response phát lại | `sources/recorded-responses.json`, `qa/capture-fixtures.py`, `qa/fixture-capture-results.json` | 20 response ghi từ pipeline mẫu chạy offline bằng TestClient của source ZIP; provider chỉ phát lại theo message khớp chính xác và history rỗng | File kết quả capture ghi 20 response, 54 assertion đạt, mạng ngoài bị chặn và source pipeline không sửa; đây không phải PASS UI hoặc nghiệm thu Task 10 | Phát; Lợi/Đức |
| Code được tái sử dụng nguyên trạng | `Task8.2/ai-sales-assistant/chatbot-source/src/components/blocks/ProductCardBlock.tsx`, `src/chat/useChatAutoScroll.ts`, `src/adapters/task8Adapter.ts` | Thẻ sản phẩm, cuộn hội thoại và `normalizeTask8Response`; demo mới import trực tiếp, không viết lại | Đã đối chiếu import ở `components.tsx` và `provider.ts`; source cũ được bảo toàn | Phát; Đức/Lợi |
| Thiết kế Task 9 | `D:/AI FOR HER/docs/task9/ui-ux/DESIGN.md`, `DESIGN.tokens.json`, `UI_SPEC.md` | Màu đỏ/trắng, chữ tối, khoảng cách, nút 44px, focus, trạng thái và tách dữ liệu khỏi văn bản | Đã đối chiếu tài liệu/source; đây là phương án UI kế thừa, chưa phải brandbook được phê duyệt | Phát; nhóm Web; Quốc |
| Chatbot Task 8.2/9 | `D:/AI FOR HER/Task8.2/ai-sales-assistant/chatbot-source/src/` | Quy ước dữ liệu, bộ phận hiển thị, hành vi cuộn và xử lý trạng thái | Chỉ tham chiếu; không sửa source chatbot hoặc áp dụng patch cũ vào source chung | Phát; Đức/Lợi |
| Request/response Task 8 | `for-her-fashion-ai-main/app/schemas.py` | `reply_text`, `ui_components`, `status`, `entities`, `missing_fields`, `error`; request có history và context | Đã đọc schema trong ZIP; chưa phải contract browser-gateway Task 10 đã xác nhận | Đặng Ngọc Anh Đức; Trần Hữu Lợi; Đỗ Thanh Tiến; Trần Đình Thiện Nhân |
| Pipeline thử nghiệm Task 9 | `for-her-fashion-ai-main/app/modules/sales_assistant/{catalog,service,sizing}.py` | Cách nguồn cung cấp product card, hỏi bổ sung, phân biệt bảng tham khảo và bảng có quy tắc | Đã đối chiếu source; UI không sao chép thuật toán chọn size | Lợi/Đức; Quốc |
| Hướng dẫn PoC | `for-her-fashion-ai-main/docs/task9/sales_assistant_poc.md` | Fixture được bật riêng; route Task 8; dữ liệu mẫu; các giới hạn | Đã đọc; không suy rằng Backend đang chạy hoặc browser đã kết nối | Lợi/Đức |
| Luồng hội thoại | `for-her-fashion-ai-main/docs/task9/02_conversation_flow.md` | Hỏi đúng số đo cần dùng; ví dụ DA0831 ngực 85cm, bổ sung eo 69cm; giữ mã ngữ cảnh | Đã đọc; phản hồi minh họa phải truy vết tới bản ghi/recorded response, chưa được BA xác nhận riêng cho Task 10 | Dương Minh Tài; Nguyễn Trung Tiến |
| Kịch bản nghiệp vụ Task 9 | `for-her-fashion-ai-main/docs/task9/01_business_scenarios.md` | Học cách hỏi lại, thiếu thuộc tính, ngoài bảng size và giới hạn thử nghiệm | Đã đọc. Các mã SM01/Q01/D01 trong tài liệu được ghi là giả định; không dùng làm catalog UI | Tài; Nguyễn Trung Tiến |
| Dataset v2.10 | `for-her-fashion-ai-main/data/forher_dataset_v2.10.json` | Sản phẩm, biến thể, giá, màu/size, bảng số đo, tham chiếu ảnh, quy ước dữ liệu thiếu | Đã đọc JSON trong ZIP và kiểm tra hash; 15 sản phẩm, 169 biến thể, 12 bảng, 33 dòng số đo | Ngô Hoàng Thức; Đỗ Thanh Tiến |
| Báo cáo chất lượng dữ liệu | `for-her-fashion-ai-main/docs/task9/03_data_quality_report.md` | DA0837, dòng size XL ước tính, màu Mặc định, tồn kho PENDING, khác biệt hash | Đã đọc. Báo cáo tự ghi đánh giá tĩnh có điều kiện, không phải phê duyệt doanh nghiệp | Thức; Đỗ Thanh Tiến |
| Tiêu chí/test Task 9 | `for-her-fashion-ai-main/docs/task9/{05_acceptance_criteria,06_test_cases,07_test_results,pre_handoff_test_results}.md` | Tham khảo tình huống có/thiếu dữ liệu và yêu cầu ghi bằng chứng thật | Tài liệu quá khứ; không coi kết quả cũ là PASS của UI Task 10 | Lê Nguyễn Ánh Nguyên; Quốc |
| Dữ liệu/contract Task 10 mới | Chưa có bản riêng được xác nhận trong các đầu vào đã nhận | Số đo bắt buộc theo từng nhóm, ngữ nghĩa size/body/garment, JSON response, gateway, lỗi, timeout | **Còn thiếu xác nhận**; demo tách adapter và ghi nhãn phát lại dữ liệu thử nghiệm | Lợi/Đức; Tài/Tiến; Thức; Backend |
| Nhận diện Web chính thức | Chưa có brandbook hoặc phê duyệt mới | Kế thừa phong cách cục bộ Task 9, không tải font/dịch vụ ngoài | **Phương án đề xuất**, không tuyên bố nhóm Web đã duyệt | Nhóm Web; Quốc |

## 3. Dấu vết phiên bản

Các SHA-256 dưới đây được tính trên byte file ZIP/entry đã nhận, dùng để nhận diện nguồn; không thay cho commit Git.

| File | SHA-256 |
|---|---|
| `for-her-fashion-ai-hoangthuc.zip` | `2ba469278608e5fdd303115b98b4dd2062988e948542b34a4731dea190b0f769` |
| `for-her-fashion-ai-danqduc (1).zip` | `a542ad4d1980b8dc242aeb8e3a5a813e4cb42f162954a466cd77a04160e8c6e3` |
| `for-her-fashion-ai-main (1).zip` | `72244a811d7ebcdaa80aee7fa6da401f4a625adf193749b2813376698abf91a6` |
| `for-her-fashion-ai-task9-sales-assistant.zip` | `7edf64d1e9dc8605078cf3af6f2f43aaf0feb3e719464f9fcd69fb0dc2939327` |
| `data/forher_dataset_v2.10.json` trong ZIP main | `5b3feac4a00f034c4d36a1bc8c277fbb9e0c62d6446153acbcdff6608269d41d` |

Báo cáo chất lượng ghi SHA-256 dataset là `0bce96e34bad874c25879379c4751e3b00d9dcd09de3098eefed96f55e3eedf3`, khác entry đang có. Cần Thức/Đỗ Thanh Tiến xác nhận bản dữ liệu chuẩn trước tích hợp. Bộ UI chỉ dẫn nguồn byte đã nhận, không tự hợp nhất hai bản.

## 4. Căn cứ dữ liệu và hạn chế cần giữ nguyên

| Nội dung | Quan sát có nguồn | Cách xử lý trong UI |
|---|---|---|
| Quy mô catalog | 15 `products`, 169 `productVariants`, 169 `inventories`, 12 `sizeCharts`, 33 `sizeChartRows`; tài liệu nghiệm thu Task 9 có chỗ yêu cầu 30 sản phẩm | Không ghi đã có 30 sản phẩm, không nhân bản sản phẩm để đủ số lượng |
| AO0474 | `products.id=1`, giá mẫu 345.000 VND, bảng 1, tên nguồn “Áo tay ngắn giấu nút AO0474 - AO0404 - AO0589” | Giữ mã và tên nguồn; FREESIZE là nhãn biến thể, không tự diễn giải mọi số đo đều mặc vừa |
| AO0839 | `products.id=2`, giá mẫu 350.000 VND, bảng 2, tên “Áo cổ V đắp chéo AO0839” | Nếu được chọn làm minh họa, thẻ/response phải cùng mã, cùng nguồn |
| DA0831 | `products.id=15`, giá mẫu 495.000 VND, bảng 8, tên “Váy cổ tròn xếp ly hoa nhí DA0831” | Kịch bản size chỉ phát lại phản hồi có căn cứ, không tính trong React |
| QUA0109 | `products.id=12`, giá mẫu 435.000 VND, bảng 5, tên “Quần cullotes QUA0109” | Minh họa kịch bản cần vòng eo; không ép thêm chiều cao/cân nặng/ngực nếu pipeline không yêu cầu |
| DA0837 | `products.id=18`, giá mẫu 520.000 VND; tên/mô tả được báo cáo là mâu thuẫn | Không dùng mô tả chưa xác minh để khẳng định chất liệu/đặc điểm; hiện ghi chú dữ liệu cần xác nhận |
| Ưu tiên bảng số đo | `Product.sizeChartId` nếu có; nếu null thì theo `Category.sizeChartId` | Adapter giữ provenance; UI không tự gán bảng chung cho mọi sản phẩm |
| Dòng XL ước tính | Row ID 15, 32, 33, 34 bị catalog PoC loại khỏi gợi ý; chart ID 6, 8, 9, 15 có dòng ước tính | Không dùng dòng ước tính để tạo gợi ý size xác nhận |
| Quy tắc `<` trong PoC | `sizing.py` dùng giới hạn nghiêm ngặt “dưới … cm” cho chart 2, 4, 5, 6, 8, 9 | Chỉ hiển thị lời giải thích do pipeline cung cấp; không viết lại cách chọn size trên Frontend |
| Size trong bảng khác biến thể | Một số bảng có XL nhưng biến thể chỉ S/M/L; AO1076 có M/L/XL và bảng tham khảo có S | Phân biệt “size trong bảng” với “size được liệt kê trong biến thể”; không biến gợi ý thành lời khẳng định còn hàng |
| Ảnh | `productImages` → `files`; `dataQuality.sourceImageReferences` là URL gốc tham chiếu; ảnh theo màu chưa được xác lập. Chưa có tệp ảnh cục bộ trong bộ đầu vào triển khai này | Demo chủ động dùng “Chưa có ảnh”, không tải ảnh ngoài mới để lấp thiếu; không gán ảnh sản phẩm khác hoặc ảnh màu khác |
| PENDING | 9 dòng tồn kho chưa xác nhận; các stock khác cũng là fixture mẫu | Hiển thị “Chưa xác nhận” khi không có căn cứ; mọi giá/stock đều có nhãn mẫu, không cam kết hiện tại |
| Màu Mặc định | Dữ liệu có màu tên “Mặc định”, không phải màu sắc cụ thể | Không suy thành trắng/đen; nếu cần hiện nguyên nhãn nguồn và giải thích chưa có màu cụ thể |

## 5. Phân biệt ba mức thông tin

Demo có hai chế độ: tư vấn sản phẩm và tư vấn kích cỡ. Bộ review điều khiển **20 tình huống** trong export `scenarios` của `src/ConsultationPanel.tsx`: `initial`, `unselected`, `valid`, `missing_required`, `need_info`, `invalid`, `loading`, `success`, `product_only`, `reference_only`, `missing_chart`, `no_results`, `out_of_range`, `invalid_response`, `network`, `timeout`, `retry`, `edited`, `partial_product`, `long_content`. Đây là mã điều khiển bản thử, không phải enum của API. Số 20 scenario UI và 20 response capture là hai tập có mục đích khác nhau, không phải mỗi scenario đều gọi đúng một response riêng.

Các tình huống mạng/timeout, response không hợp lệ, thiếu bảng và sản phẩm thiếu trường được ghi nhãn **UI fault injection** khi dùng dữ liệu can thiệp có kiểm soát. Không coi chúng là bằng chứng bản ghi gốc thiếu bảng/giá hay pipeline thật đã gặp sự cố. Provider không viết lại thuật toán size; chỉ chọn bản phản hồi có `request.message` khớp chính xác và `history=[]`. Input/ghi chú không có bản ghi khớp trả trạng thái `unrecorded` do UI kiểm soát, nói chưa đủ dữ liệu; không tự nội suy kết quả.

Form demo đang nhận số nguyên cm ở các ô số đo. Phạm vi nhập thử nghiệm trong `types.ts` (ngực 60–150, eo 45–150, mông 60–160) là validation giao diện **đề xuất cần BA/Backend xác nhận**, không là giới hạn sinh học, chuẩn bảng size hoặc thuật toán chọn size. Ghi chú giới hạn 1.200 ký tự để chừa chỗ trong message tối đa 2.000 ký tự. QUA0109 yêu cầu eo; DA0831 ngực+eo; AO0474 cho chọn một số đo cơ thể tùy chọn để nhận phản hồi tham khảo, không có quy tắc chọn size cơ thể xác nhận.

Đợt hoàn thiện UI bổ sung label số đo `(cm)` và `aria-required` đúng trường bắt buộc/tùy chọn; ngữ cảnh tìm không khớp giữ câu đã tìm và không tiếp tục gắn bộ chọn là bắt buộc. Sau form có nút “Xem trạng thái tư vấn”/“Đến kết quả tư vấn” để người dùng chủ động cuộn/focus tới kết quả; response đến không tự cuộn trang. Các thay đổi này là hành vi giao diện đã thấy trong source, kết quả kiểm thử trình duyệt phải ghi riêng theo báo cáo và bằng chứng thực tế.

**Có căn cứ trong đầu vào:** phân công UI của Phát, phạm vi thử nghiệm, runtime cục bộ, cấu trúc Task 8, các bản ghi/quan hệ trong fixture và source PoC đã đọc.

**Phương án đề xuất của UI:** bố cục ba nhóm, màu/font kế thừa, label/copy hỗ trợ, trạng thái cục bộ, revision chống kết quả cũ, cách xác nhận/sửa form, chuẩn adapter TypeScript và cách mở bộ chọn tình huống review. Chưa coi là API Task 10 được duyệt.

**Còn thiếu xác nhận:** fixture chính thức; dữ liệu và bảng size Task 10 đã được Thức rà soát; quy tắc xin số đo theo từng mẫu; phản hồi ngoài bảng và không có kết quả; hợp đồng browser-gateway; timeout/retry/idempotency; cách truyền progress; brand phê duyệt; phản hồi review và nghiệm thu.

## 6. Nội dung cần nhóm tiếp nhận

| Người/nhóm | Cần xác nhận cụ thể | UI có thể tiếp tục trong khi chờ |
|---|---|---|
| Trần Hữu Lợi, Đặng Ngọc Anh Đức | Kết quả `size_result`, `missing_fields`, dữ liệu sản phẩm thật trong response; mapping no-results/out-of-range; bảng tham khảo; contract Task 10 và giới hạn demo | Phát lại response kiểm soát; hiển thị thiếu dữ liệu; tách provider khỏi view |
| Dương Minh Tài, Nguyễn Trung Tiến | Câu hỏi bổ sung ngắn; đâu là số đo cần dùng; nội dung hướng dẫn, cảnh báo và diễn đạt kết quả | Label/copy ghi đề xuất; không tự soạn tư vấn sản phẩm vượt nguồn |
| Ngô Hoàng Thức, Đỗ Thanh Tiến | Hash dataset chuẩn, DA0837, dòng ước tính, ảnh, size/body/garment và đơn vị | Giữ thông tin nguồn, đánh dấu thiếu/chưa xác minh, không lấp dữ liệu |
| Trần Đình Thiện Nhân | Browser gateway, cách chuyển dữ liệu đến AI Service, xử lý lỗi và mã request | Demo không gọi dịch vụ; callback/adapter không chứa khóa |
| Trần Phú Quốc | Phạm vi, bố cục ba nhóm, trạng thái cần review và tiêu chí UI | Bàn giao spec và hình render, không tự kết luận nghiệp vụ đạt |
| Lê Nguyễn Ánh Nguyên | Bước kiểm tra UI và hồi quy, thiết bị thật, kiểm thử với pipeline Task 10 | Ghi kết quả quan sát thật riêng theo bằng chứng |
| Nhóm trưởng AI/Nguyễn Thị Hồng Phúc | Review đúng lịch, phân công xử lý phụ thuộc và nghiệm thu | Chuẩn bị sản phẩm và nội dung bàn giao, không tự gửi liên hệ |

Chưa có thông tin chứng minh các thành viên đã xác nhận các câu hỏi trên. Bộ bàn giao không tự gửi tin nhắn và không deploy. Yêu cầu mới của người phụ trách cho phép lưu bộ UI lên nhánh `giao-dien-mau-ai`, trong thư mục `docs/ui-product-size-consultation/`; không thay đổi hoặc merge pipeline AI. Bản sao `qa/reference-runtime/` chỉ phục vụ capture cục bộ và không nằm trong gói Git; script có thể tái tạo từ ZIP nguồn qua `FORHER_SOURCE_ZIP`. Các hash, JSON sản phẩm/phản hồi và kết quả capture được giữ để truy vết.

# Đầu vào và mức độ xác minh — UI/UX Task 9

Nguyễn Đặng Xuân Phát · đối chiếu ngày **26/11/2026, UTC+7**. Tài liệu ghi nhận những file đã đọc; việc file có trong repository không đồng nghĩa đã được nhóm duyệt hoặc nghiệm thu. Bộ UI/UX hiện ở trạng thái **chuẩn bị bàn giao review**.

## Phạm vi và mốc thời gian

Yêu cầu trực tiếp mới nhất của Phát là căn cứ thực hiện: hoàn thiện mockup hội thoại và khu vực sản phẩm trên màn hình thử nghiệm độc lập; không tạo ứng dụng mới, không sửa pipeline, không nhúng website/CRM, không thêm đặt hàng, đăng nhập hoặc thanh toán.

- Thực hiện Task 9: 24–28/11/2026.
- Bàn giao review phần UI/UX: **27/11/2026 lúc 18:00**.
- Chốt Task theo kế hoạch: **28/11/2026 lúc 22:00**.
- Múi giờ: Việt Nam, UTC+7. Đây là mốc kế hoạch, không phải bằng chứng việc đã được review.

PDF trang 271 ghi deadline UI ngày 27/11, không có giờ; giờ 18:00 áp dụng theo yêu cầu trực tiếp hiện tại. PDF đề nghị `docs/task9/04_ui_design.md` và `ui_mockup/`; yêu cầu hiện tại cho phép `docs/task9/ui-ux/` hoặc tương đương. Bộ bàn giao này giữ đặc tả chuẩn trong `ui-ux/`; `ui_mockup/` chứa sơ đồ vị trí và thư viện dẫn tới ảnh chuẩn, tránh sao chép nhiều bản đặc tả.

## Bảng đầu vào

| Đầu vào | Vị trí nguồn | Nội dung sử dụng | Đã xác minh / chưa có | Người cần phối hợp |
|---|---|---|---|---|
| Phân công, phạm vi và tiêu chí Task 9 | `D:/Download/TASK_TRACKING_AI (10).pdf`, trang 267–280; đã đọc bản PDF cục bộ; không kèm PDF hoặc bản trích trong repository thiết kế | Vai trò của Phát, độc lập AI Service, kế thừa Task 8, mockup phục vụ Frontend tương lai | Đã đọc nội dung tài liệu; chưa có bằng chứng nghiệm thu Task 9 | Phúc, Quốc |
| Luồng hỏi lại và giới hạn tư vấn | Cùng PDF, trang 283–288; bản trích trên | Hỏi đúng thông tin còn thiếu, không bắt buộc màu/ngân sách trước mọi lần tìm kiếm, không suy tồn kho, xử lý không có kết quả | Có tài liệu trong PDF. Chưa thấy file riêng `02_conversation_flow.md` ở các nhánh đã kiểm tra | Nguyễn Trung Tiến, Dương Minh Tài |
| Cấu trúc Task 7 gốc | `D:/AI FOR HER/REVIEW_TASK8_2_PHAT/sources/danqduc/README.md`, `app/schemas.py`, `app/main.py`; bản ZIP gốc được ghi trong `archive-manifest.json` cùng thư mục. Đây là snapshot lịch sử trên máy làm việc của Phát, không kèm bộ bàn giao này | Giữ tên 5 trường response, request ID, giới hạn message/history, service-to-service authentication; không xây service mới | Đã đọc bản sao ZIP có manifest. Không dùng snapshot lịch sử thay schema hiện tại; nguồn Task 8 có link commit ở các hàng dưới | Đức, Lợi |
| Cấu trúc Task 7 được giữ trong Task 8 v2 | `origin/main` commit `35ed7075c1b83338ea31eb27801d205843de046b`: `README.md`, `app/main.py`, `tests/test_task7_regression.py` | Tái sử dụng kiến trúc và phân biệt AI Service nội bộ với UI | Đã kiểm tra cây file và đọc README/main; không chạy lại test AI Service trong nhiệm vụ UI/UX này | Đức, Lợi |
| Request/response Task 8 hiện có | [app/schemas.py](https://github.com/nthp-stack/for-her-fashion-ai/blob/35ed7075c1b83338ea31eb27801d205843de046b/app/schemas.py) | `reply_text`, `ui_components`, status, nullable product fields, message ≤ 2.000 ký tự, history ≤ 6 lượt | Đã đọc source ở commit xác định. Hợp đồng Task 9/gateway mới chưa được xác nhận | Đức, Lợi |
| Nhánh xử lý và hiển thị Task 8 | [app/pipeline.py](https://github.com/nthp-stack/for-her-fashion-ai/blob/35ed7075c1b83338ea31eb27801d205843de046b/app/pipeline.py), [docs/TASK8.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/35ed7075c1b83338ea31eb27801d205843de046b/docs/TASK8.md) | `need_more_info`, `need_backend_data`, sản phẩm từ context xác thực, fallback HTTP 200 | Đã đọc mã và tài liệu; không giả định Task 9 đã nối dữ liệu hoặc có streaming | Đức, Lợi |
| Kịch bản Task 8 | [tests/scenarios.json](https://github.com/nthp-stack/for-her-fashion-ai/blob/35ed7075c1b83338ea31eb27801d205843de046b/tests/scenarios.json), [docs/scenario_results.md](https://github.com/nthp-stack/for-her-fashion-ai/blob/35ed7075c1b83338ea31eb27801d205843de046b/docs/scenario_results.md) | 21 fixture: chào hỏi, hỏi sản phẩm, cần thông tin, size, ngoài phạm vi…; dùng để đối chiếu hành vi, không lấy số liệu sản phẩm của fixture thay dataset Task 9 | Đã đọc file. Nhãn “21/21 đạt” là báo cáo có sẵn của tác giả, không phải kết quả chạy mới hay xác nhận nghiệp vụ Task 9 | Tài, Nguyễn Trung Tiến, Đức/Lợi |
| Dataset nhóm dữ liệu | `origin/hoangthuc` commit `eddeea78fb9dc0ee8ddbe0ae456e825f709222bb`: `data/forher_15_products_prisma_test_with_shared_size_charts.json` | Bản ghi nguồn để đối chiếu từng thẻ; không dùng catalog website hoặc dữ liệu tự tạo từ demo cũ | Đã xác minh có file ở ref này. Chi tiết bản ghi và thiếu trường xem tài liệu truy vết dữ liệu trong bộ bàn giao; chưa có xác nhận chất lượng Task 9 của nhóm | Thức, Đỗ Thanh Tiến |
| Source chatbot Task 8.2 | [chatbot-source/ tại commit 14537c5](https://github.com/nthp-stack/for-her-fashion-ai/tree/14537c57ab5e68f541a284ba2e3bb35465e46816/chatbot-source) của nhánh `giao-dien-mau-ai` | Kế thừa thứ bậc header/hội thoại/composer, focus, retry, phân tách block, responsive | Có source v0.2.0 và changelog. Không suy rằng các mock order/handoff/size chart là chức năng thật hoặc đã được nhóm duyệt | Phát, Đức, Quốc |
| Hướng thị giác trước đây | [Style Task 8.2 tại commit 14537c5](https://github.com/nthp-stack/for-her-fashion-ai/blob/14537c57ab5e68f541a284ba2e3bb35465e46816/chatbot-source/src/styles.css); tài liệu `website-trial/DESIGN.md` đã đọc ở bản làm việc cục bộ Task 8.2, không kèm bộ bàn giao này | Kế thừa đỏ/trắng, chữ dễ đọc, nút ≥44px, thẻ mobile xếp dọc | Đã đọc source và tài liệu lịch sử; token/font còn chờ Web duyệt. Chưa có brand book đã duyệt | Phát, Quốc; Web ở giai đoạn triển khai sau |
| Bộ tình huống Task 9 riêng | Dự kiến `docs/task9/01_business_scenarios.md` | Câu hỏi, kết quả mong đợi, nội dung gợi ý được xác nhận | **Chưa thấy** ở cây file `origin/main`, `origin/danqduc`, `origin/hoangthuc` đã kiểm tra ngày 26/11; không kết luận người phụ trách chưa làm | Dương Minh Tài |
| Báo cáo dữ liệu Task 9 | Dự kiến `docs/task9/03_data_quality_report.md` | Chốt dataset và các lỗi dữ liệu đã sửa | **Chưa thấy** ở các nhánh trên; không ghi dataset đã được duyệt | Đỗ Thanh Tiến, Thức |
| Tiêu chí nghiệm thu nghiệp vụ Task 9 riêng | Dự kiến `docs/task9/05_acceptance_criteria.md` | Đối chiếu chi tiết với MVP | **Chưa thấy** ở các nhánh trên. Dùng tiêu chí trong PDF và yêu cầu trực tiếp để soạn checklist UI chờ Quốc review | Quốc |
| Test case/kết quả Task 9 riêng | Dự kiến `docs/task9/06_test_cases.md`, `07_test_results.md` | Kết nối checklist UI với bộ kiểm thử chung | **Chưa thấy** ở các nhánh trên; chỉ ghi tự kiểm tra mockup khi có minh chứng render thực tế | Ánh Nguyên, Thiện Nhân |
| Nhánh/module Task 9 | Dự kiến `task9-sales-assistant`, `app/modules/sales_assistant/` | Xác nhận dữ liệu/khả năng phản hồi cuối cùng khi nhóm kỹ thuật tiếp nhận | Không có ref `origin/task9-sales-assistant` trong danh sách remote đã fetch; không có module này trong cây `main`/`danqduc` đã đọc. Chưa thể xác nhận khả năng chạy Task 9 thực tế | Đức, Lợi, Phúc |

## Cách phân loại căn cứ

**Đã xác định cho phạm vi bàn giao này:** vai trò UI/UX của Phát, màn hình thử nghiệm độc lập, không phát triển pipeline hay giao dịch; mốc review theo yêu cầu trực tiếp; dữ liệu phải truy vết về nguồn mẫu. Những nội dung này là yêu cầu thực hiện, không phải phê duyệt sản phẩm cuối.

**Đã xác minh trong file:** schema/pipeline Task 8 ở commit trên, dataset có mặt ở nhánh Thức, source giao diện v0.2.0 có mặt. Có file hoặc có test report không đủ để ghi “nhóm đã chốt”.

**Phương án đề xuất:** bố cục và token của mockup Task 9, lời chào/nút/nhãn hệ thống, cách biểu diễn không có kết quả, tên thuộc tính UI cho ảnh/mô tả/chi tiết sản phẩm, cách nhóm kỹ thuật chuyển kết quả cuối sang UI. Phải giữ nhãn đề xuất đến khi nhận phản hồi thật.

**Còn thiếu:** bản chốt dữ liệu, ảnh sản phẩm và quyền sử dụng ảnh, adapter dữ liệu Task 9, tín hiệu no-results, chi tiết contract gateway, kịch bản riêng và tiêu chí nghiệp vụ riêng của Task 9, phản hồi review/biên bản nghiệm thu.

## Các điểm kế thừa và những gì không chuyển sang Task 9

1. Task 7 cung cấp nền service và 5 trường response gốc. Task 8 bổ sung điều phối/status/UI blocks. Thiết kế chỉ dựa vào biên dữ liệu và thứ bậc UI này; không sao chép một service hoặc viết pipeline khác.
2. Task 8.2 v0.2.0 có 7 block và mẫu tượng trưng đơn nháp, giữ hàng, bảng size, liên hệ. Đó là lịch sử triển khai có thật; **không phải** yêu cầu thêm đặt hàng hoặc kết nối người thật cho Task 9 hiện tại. Mockup Task 9 không kích hoạt các hành động đó.
3. Không lấy sản phẩm D01/D05/D07, mức giá hoặc chính sách ở `tests/scenarios.json` trộn vào dataset Task 9. Chúng là fixture kiểm tra pipeline. Nếu hai nguồn khác nhau cùng mã, luôn dùng nguồn dữ liệu đã được chọn cho bộ mockup và ghi đúng vị trí bản ghi.
4. Màu đỏ/trắng là kế thừa một phương án đã có trong source, chưa chứng minh là nhận diện được duyệt. Không tải website hay dịch vụ thật để tạo nội dung bàn giao này.
5. Không sử dụng prompt, kế hoạch cũ hay nội dung PDF về kết quả mong đợi làm bằng chứng phần mềm đang chạy. Bản bàn giao mới chỉ ghi những gì thực sự được tạo/render trong nhiệm vụ UI/UX.

## Câu hỏi và người tiếp nhận

| Mã | Người cần phối hợp | Cần xác nhận / bàn giao | Trạng thái |
|---|---|---|---|
| DEP-01 | Đặng Ngọc Anh Đức, Trần Hữu Lợi | Gateway/UI nhận shape nào; kết quả tìm kiếm rỗng được đánh dấu ra sao; phân biệt đang tra dữ liệu và lỗi; ảnh/mô tả/chi tiết sản phẩm được ánh xạ thế nào | Chờ phản hồi thực tế |
| DEP-02 | Dương Minh Tài, Nguyễn Trung Tiến | Chốt lời chào, câu gợi ý, câu hỏi lại, câu không có kết quả và thông báo ngoài phạm vi. Không lấy lựa chọn UI làm phản hồi AI đã duyệt | Chờ phản hồi thực tế |
| DEP-03 | Ngô Hoàng Thức, Đỗ Thanh Tiến | Chốt commit dataset, ý nghĩa size/màu/tồn kho, bản ghi thiếu giá/ảnh, ảnh hợp lệ, báo cáo chất lượng dữ liệu | Chờ phản hồi thực tế |
| DEP-04 | Trần Phú Quốc | Đối chiếu scope, các trạng thái, dữ liệu minh họa và tiêu chí kiểm tra UI với nghiệp vụ Task 9 | Chờ review |
| DEP-05 | Lê Nguyễn Ánh Nguyên, Trần Đình Thiện Nhân | Nhận ma trận trạng thái/bước kiểm tra; ánh xạ sang test case chung; phân biệt tự kiểm tra mockup với test pipeline/live | Chờ phối hợp |
| DEP-06 | Nguyễn Thị Hồng Phúc | Nhận danh sách file, tình trạng bàn giao, mốc review và các phụ thuộc mở; tổ chức phản hồi theo kế hoạch | Chờ Phát tự gửi |

Tài liệu này chỉ chuẩn bị thông tin phối hợp; không gửi tin nhắn cho thành viên và không ghi nhận phản hồi thay nhóm. Chi tiết ánh xạ có trong [CONTRACT_MAPPING.md](CONTRACT_MAPPING.md).

BÁO CÁO NGHIỆM THU TASK 12 – ĐÓNG GÓI AI SERVICE BẰNG DOCKER VÀ CHUẨN BỊ TÍCH HỢP WEB BACKEND

Thời gian thực hiện: 15/12/2026 – 19/12/2026

Ngày cập nhật nghiệm thu: 20/12/2026

Người điều phối và nghiệm thu: Phúc – AI Project Leader

1. MỤC TIÊU NGHIỆM THU

Task 12 được thực hiện nhằm đóng gói AI Service bằng Docker, kiểm tra khả năng khởi chạy và vận hành trong container, rà soát kiến trúc và chuẩn bị các điều kiện cần thiết để tích hợp với Web Backend.

Các nội dung nghiệm thu chính:

- Kiểm tra Dockerfile, Docker Compose và cấu hình môi trường.
- Kiểm tra khả năng khởi động AI Service trong Docker.
- Kiểm tra API /health, /docs và POST /v1/ai/orchestrate.
- Rà soát kiến trúc và phương án tích hợp với Web Backend.
- Kiểm tra request, response, error handling và ánh xạ dữ liệu.
- Kiểm thử hồi quy các chức năng đã triển khai ở Task 9, 10 và 11.
- Tổng hợp các lỗi và vấn đề kỹ thuật còn tồn tại.

2. KẾT QUẢ NGHIỆM THU THEO TỪNG THÀNH VIÊN

2.1. Task 12.1 – Đóng gói AI Service bằng Docker

Người phụ trách: Đặng Ngọc Anh Đức

Người hỗ trợ: Trần Hữu Lợi

Kết quả: Đạt

Các nội dung đã thực hiện:

- Xây dựng Dockerfile sử dụng Python 3.12-slim.
- Cài đặt các thư viện cần thiết cho môi trường chạy AI Service.
- Chỉ đưa mã nguồn và dữ liệu fixture cần thiết vào Docker image.
- Thiết lập user không có quyền root.
- Cấu hình healthcheck thông qua endpoint /health.
- Thiết lập Docker Compose để khởi chạy AI Service.
- Giới hạn cổng truy cập ở 127.0.0.1:8000.
- Tách cấu hình môi trường và không đưa file .env vào Docker image.

Kết quả kiểm tra:

- Docker image build thành công.
- Container khởi chạy thành công.
- Container duy trì trạng thái healthy.
- API có thể truy cập thông qua cổng 8000.

Đánh giá: Đáp ứng yêu cầu đóng gói và chạy AI Service trong môi trường Docker phục vụ thử nghiệm nội bộ.

2.2. Task 12.3 – Rà soát kiến trúc hệ thống

Người phụ trách: Trần Phú Quốc

Người hỗ trợ: Phúc

Kết quả: Đạt

Đã rà soát kiến trúc AI Service và phương án tích hợp với Web Backend.

Các nội dung chính:

- AI Service được triển khai thành service riêng bằng Python.
- Web Backend giao tiếp với AI Service thông qua REST API.
- AI Service không truy cập trực tiếp database của Website.
- Web Backend chịu trách nhiệm cung cấp dữ liệu nghiệp vụ chính thức.
- AI Service xử lý intent, hội thoại, tư vấn và điều phối các chức năng AI.

Đánh giá: Kiến trúc phù hợp với phạm vi MVP và định hướng tích hợp giữa hai nhóm.

2.3. Task 12.4 – Chuẩn bị tích hợp Backend

Người phụ trách: Trần Đình Thiện Nhân

Người hỗ trợ: Đỗ Thanh Tiến

Kết quả: Đạt

Đã chuẩn bị phương án kết nối AI Service với Web Backend, bao gồm:

- Xác định endpoint giao tiếp.
- Rà soát cấu trúc request và response.
- Xác định các thông tin Backend cần cung cấp.
- Chuẩn bị phương án xử lý lỗi khi Backend không phản hồi hoặc dữ liệu không hợp lệ.
- Xác định các phần cần điều chỉnh khi chuyển từ dữ liệu mẫu sang dữ liệu thực tế.

Đánh giá: Đã có cơ sở chuẩn bị tích hợp. Việc kết nối với Backend thực tế vẫn phụ thuộc vào API và môi trường do nhóm Web cung cấp.

2.4. Task 12.5 – Request, Response và Error Handling

Người phụ trách: Đỗ Thanh Tiến

Người hỗ trợ: Trần Đình Thiện Nhân

Kết quả: Đạt có điều kiện

Đã rà soát các trường dữ liệu request, response, mã lỗi và phương án xử lý tình huống phát sinh.

Theo kết quả kiểm thử được tổng hợp:

- 51 kịch bản Swagger.
- 30 kịch bản PASS.
- 7 kịch bản PARTIAL.
- 7 kịch bản FAIL.
- 7 kịch bản BLOCKED.

Một số vấn đề còn tồn tại:

- Có trường hợp hiển thị tồn kho chưa phù hợp với dữ liệu đầu vào.
- Có trường hợp tổng tiền chênh lệch 70.000 VND.
- Thông tin vận chuyển và giảm giá chưa nhất quán ở một số kịch bản.

Đánh giá: Đã hoàn thành phần lớn nội dung rà soát nhưng cần tiếp tục xử lý các trường hợp chưa đạt trước khi tích hợp chính thức.

2.5. Task 12.6 – Ánh xạ dữ liệu

Người phụ trách: Ngô Hoàng Thức

Người hỗ trợ: Dương Minh Tài

Kết quả: Đạt

Đã tổng hợp và ánh xạ các nhóm dữ liệu mẫu phục vụ AI Service.

Dữ liệu hiện có:

- 15 sản phẩm.
- 169 biến thể sản phẩm.
- 169 bản ghi tồn kho mẫu.
- 61 màu sắc.
- 5 kích thước.
- 14 bảng size.
- 37 dòng dữ liệu số đo.

Các vấn đề cần bổ sung:

- Chưa có đầy đủ dữ liệu master khách hàng.
- Tồn kho hiện tại vẫn là dữ liệu mô phỏng.
- Cần xác nhận lại cấu trúc dữ liệu chính thức từ Web Backend.
- Các trường dữ liệu khuyến mãi và đơn hàng cần tiếp tục đối chiếu.

Đánh giá: Đủ dữ liệu mẫu phục vụ thử nghiệm MVP, chưa đủ điều kiện thay thế dữ liệu nghiệp vụ chính thức.

2.6. Task 12.7 – Yêu cầu dữ liệu nghiệp vụ

Người phụ trách: Dương Minh Tài

Người hỗ trợ: Nguyễn Trung Tiến

Kết quả: Đạt

Đã tổng hợp các nhóm dữ liệu cần thiết để phục vụ những chức năng AI:

- Thông tin sản phẩm và biến thể.
- Giá bán và tồn kho.
- Màu sắc và kích thước.
- Bảng size và số đo.
- Thông tin khách hàng.
- Lịch sử mua hàng và đơn hàng.
- Chính sách bán hàng, đổi trả và vận chuyển.

Đánh giá: Đáp ứng yêu cầu xác định dữ liệu nghiệp vụ cần thiết cho giai đoạn tích hợp.

2.7. Task 12.8 – Kịch bản kiểm thử tích hợp

Người phụ trách: Nguyễn Trung Tiến

Người hỗ trợ: Lê Nguyễn Ánh Nguyên

Kết quả: Đạt

Đã chuẩn bị các kịch bản kiểm thử phục vụ quá trình tích hợp AI Service và Web Backend.

Các nhóm tình huống bao gồm:

- Gửi yêu cầu tư vấn sản phẩm.
- Tư vấn size và yêu cầu bổ sung thông tin.
- Tra cứu dữ liệu sản phẩm.
- Tạo báo giá.
- Xác nhận báo giá và tạo đơn nháp.
- Xử lý dữ liệu thiếu hoặc không hợp lệ.
- Xử lý lỗi kết nối và phản hồi từ Backend.

Đánh giá: Có cơ sở để sử dụng làm kịch bản kiểm thử khi hai service được kết nối thực tế.

2.8. Task 12.9 – Rà soát giao diện Chat UI

Người phụ trách: Nguyễn Đặng Xuân Phát

Người hỗ trợ: Nguyễn Trung Tiến

Kết quả: Đạt

Đã rà soát phương án hiển thị kết quả AI trên giao diện chat.

Các thành phần cần hỗ trợ bao gồm:

- Tin nhắn hội thoại.
- Thẻ thông tin sản phẩm.
- Form thu thập số đo.
- Thẻ báo giá.
- Thông tin xác nhận đơn nháp.
- Trạng thái chờ bổ sung thông tin và xử lý lỗi.

Đánh giá: Đã chuẩn bị định hướng giao diện phục vụ tích hợp. Cần tiếp tục đối chiếu với response thực tế của AI Service khi kết nối Web Backend.

2.9. Task 12.2 – Review Docker và kỹ thuật triển khai

Người phụ trách: Trần Hữu Lợi

Người hỗ trợ: Đặng Ngọc Anh Đức

Kết quả: Đạt

Đã thực hiện rà soát Dockerfile, Docker Compose, dependency, cấu hình môi trường và các vấn đề liên quan đến triển khai.

Kết quả kiểm thử được báo cáo:

- 233 test passed.
- 0 test failed.
- Có 1 deprecation warning trong lần kiểm thử được báo cáo.
- docker compose config --quiet hợp lệ.
- pip check không phát hiện dependency thiếu hoặc xung đột.

Các vấn đề kỹ thuật được ghi nhận:

1. Trạng thái báo giá và đơn nháp hiện được lưu trong bộ nhớ của process, có thể mất khi restart hoặc khởi động lại container.
2. Chưa phù hợp để chạy nhiều worker hoặc nhiều replica khi trạng thái hội thoại chưa được lưu trữ tập trung.
3. Dữ liệu báo giá và tồn kho vẫn dựa trên fixture, chưa phải dữ liệu chính thức từ Backend.
4. Cần tiếp tục hoàn thiện việc khóa phiên bản dependency và kiểm tra bảo mật image.
5. Healthcheck hiện tại chủ yếu xác nhận AI Service còn hoạt động, chưa xác nhận đầy đủ khả năng kết nối các service phụ thuộc.

Lưu ý về minh chứng: Người review không thể build và chạy lại Docker trên đúng commit c7e07df do Docker Engine trên máy review không hoạt động. Vì vậy, cần phân biệt kết quả test trực tiếp trên mã nguồn với minh chứng Docker từ lần chạy trước đó.

Đánh giá: Hoàn thành review kỹ thuật, đã chỉ ra các rủi ro cần xử lý trước khi triển khai production.

2.10. Task 12.10 – Kiểm thử Docker và hồi quy chức năng

Người phụ trách: Lê Nguyễn Ánh Nguyên

Người hỗ trợ: Trần Hữu Lợi

Ngày kiểm thử thực tế: 20/12/2026

Hạn hoàn thành: 19/12/2026

Kết quả: Đạt có điều kiện

Nguyên đã hoàn thành báo cáo kiểm thử hồi quy và kiểm thử Docker, bao gồm kiểm tra môi trường chạy, API cơ bản, đối chiếu Local và Docker, đồng thời tổng hợp các vấn đề phát sinh sau đóng gói.

A. Kiểm thử môi trường Docker và API

Theo báo cáo của Nguyên:

- Docker build và khởi động AI Service thành công.
- Container ở trạng thái Up.
- Uvicorn hoạt động tại 0.0.0.0:8000.
- Cổng truy cập được giới hạn tại 127.0.0.1:8000.
- GET /docs trả về HTTP 200.
- POST /v1/ai/orchestrate với payload hợp lệ trả HTTP 200.
- Payload thiếu request_id và conversation_id trả lỗi INVALID_REQUEST đúng cấu trúc, không phát sinh lỗi 500.

B. Kiểm thử hồi quy trên môi trường Local

Nguyên thực hiện kiểm thử trên nhánh task11-quotation-order, commit d243a15.

Bộ kiểm thử Task 9 – Sales Assistant: 28/28 passed.

Bộ kiểm thử Task 10 – Size Consultant: 35/35 passed.

Bộ kiểm thử Task 11 – Quotation & Order: 73/73 passed.

Tổng cộng: 136/136 passed.

Docker image không đóng gói thư mục tests/ và pytest nên các bộ test hồi quy được thực hiện trên môi trường .venv, không chạy trực tiếp bên trong container.

C. Đối chiếu Local và Docker

Đã kiểm tra các nội dung:

- Cấu trúc request và response.
- HTTP status code.
- Khả năng khởi chạy API trong Docker.
- Encoding tiếng Việt.
- Giới hạn dependency và test trong Docker image.

Kết quả đạt yêu cầu kiểm tra cơ bản, đồng thời ghi nhận một số khác biệt và giới hạn cần xử lý.

D. Các lỗi phát sinh sau đóng gói

ENV-1210-01: Docker Desktop chưa bật ở lần đầu và có hiện tượng gọi API quá sớm khi service chưa sẵn sàng.

Người xử lý: Nguyên.

Trạng thái theo báo cáo: Closed.

PKG-1210-01: Image không chứa tests/pytest và Compose thiếu HEALTHCHECK.

Người xử lý: Lợi.

Trạng thái theo báo cáo: Open.

PKG-1210-02: Phản hồi tiếng Việt bị mojibake khi đọc qua PowerShell.

Người xử lý: Lợi.

Trạng thái theo báo cáo: Open.

PKG-1210-03: Một câu yêu cầu báo giá bị nhận diện thành size_advice.

Người xử lý: Lợi.

Trạng thái theo báo cáo: Open.

Các lỗi PKG-1210-01 đến PKG-1210-03 đã được tổng hợp và bàn giao cho Trần Hữu Lợi tiếp tục rà soát.

E. Kiểm thử nghiệm thu bổ sung bởi Phúc

Sau khi nhận kết quả của Nguyên, Phúc tiếp tục kiểm thử độc lập trên môi trường hiện tại.

Kết quả regression test:

- 233 passed.
- 0 failed.
- 373 warnings.
- Thời gian chạy: 6,52 giây.

Kết quả kiểm tra Docker:

- Container: Up (healthy).
- Endpoint /health: trả về status: ok.
- Chế độ hoạt động: mock.
- Prompt version: p8.1.
- Swagger /docs: truy cập được.

Kết quả kiểm thử API qua Docker:

1. Gửi yêu cầu báo giá sản phẩm AO0839: PASS.
2. Kiểm tra thông tin báo giá và tổng tiền: PASS.
3. Xác nhận báo giá: PASS.
4. Tạo đơn nháp thử nghiệm: PASS.
5. Đối chiếu thông tin báo giá và đơn nháp: PASS.
6. Xác nhận lại cùng báo giá: PASS.

Thông tin báo giá:

- Sản phẩm: AO0839 – Áo cổ V đắp chéo.
- SKU: AO0839C063M.
- Màu sắc: Trắng.
- Size: M.
- Số lượng: 2.
- Đơn giá: 350.000 VND.
- Tổng tiền: 700.000 VND.
- Trạng thái: PENDING_CONFIRMATION.

Sau khi xác nhận, hệ thống tạo đơn nháp DRAFT-53EE5A2458E14DE3, trạng thái DRAFT, tổng tiền 700.000 VND.

Khi gửi lại yêu cầu xác nhận cùng báo giá trong cùng conversation, hệ thống trả về đơn nháp cũ DRAFT-53EE5A2458E14DE3, không tạo mã đơn nháp mới.

Lưu ý phạm vi kiểm thử:

- Kết quả 136 test là kết quả của Nguyên trên commit d243a15.
- Kết quả 233 test là lần kiểm thử bổ sung của Phúc trên môi trường .venv hiện tại, không gộp thành cùng một lần chạy.
- Các test regression được chạy trên máy, không phải bên trong Docker container.
- Các luồng báo giá và đơn nháp sử dụng dữ liệu mẫu (sample_catalog), chưa phải dữ liệu chính thức từ Website Backend.
- Việc xác nhận lại báo giá mới được kiểm tra trong cùng phiên hội thoại.
- Chưa kiểm tra tính idempotency khi gửi đồng thời nhiều request hoặc sau khi restart container.

Đánh giá: Nguyên đã hoàn thành bộ test hồi quy và kiểm thử Docker theo phạm vi được giao. Phúc đã kiểm thử nghiệm thu bổ sung và xác nhận các luồng API chính hoạt động. Tuy nhiên, cần tiếp tục xử lý hoặc xác nhận các lỗi PKG-1210-01, PKG-1210-02 và PKG-1210-03 trước khi chốt triển khai.

3. TỔNG HỢP KẾT QUẢ NGHIỆM THU

Task 12.1 – Docker: Đặng Ngọc Anh Đức – Đạt.

Task 12.2 – Docker Technical Review: Trần Hữu Lợi – Đạt.

Task 12.3 – Architecture Review: Trần Phú Quốc – Đạt.

Task 12.4 – Backend Integration Preparation: Trần Đình Thiện Nhân – Đạt.

Task 12.5 – Request/Response/Error Handling: Đỗ Thanh Tiến – Đạt có điều kiện.

Task 12.6 – Data Mapping: Ngô Hoàng Thức – Đạt.

Task 12.7 – Business Data Requirements: Dương Minh Tài – Đạt.

Task 12.8 – Integration Scenarios: Nguyễn Trung Tiến – Đạt.

Task 12.9 – Chat UI Review: Nguyễn Đặng Xuân Phát – Đạt.

Task 12.10 – Docker & Regression Testing: Lê Nguyễn Ánh Nguyên – Đạt có điều kiện.

4. CÁC VẤN ĐỀ CÒN TỒN TẠI

4.1. Vấn đề kỹ thuật

- Trạng thái báo giá và đơn nháp chưa được lưu trữ bền vững.
- Chưa hỗ trợ an toàn khi chạy nhiều worker hoặc nhiều replica.
- Chưa sử dụng dữ liệu giá và tồn kho chính thức từ Web Backend.
- Một số kịch bản request/response còn kết quả PARTIAL hoặc FAIL.
- Cần tiếp tục rà soát dependency, bảo mật image và cơ chế giám sát khi triển khai.
- Cần xử lý hoặc xác nhận các lỗi PKG-1210-01, PKG-1210-02 và PKG-1210-03.

4.2. Phụ thuộc vào Web Backend

Để triển khai tích hợp thực tế, nhóm Web cần phối hợp cung cấp hoặc xác nhận:

- API tra cứu sản phẩm và biến thể.
- API tra cứu giá và tồn kho.
- API khách hàng và lịch sử mua hàng.
- API tạo và xác nhận đơn hàng.
- Cấu trúc dữ liệu và quy tắc nghiệp vụ chính thức.
- Cơ chế xác thực giữa Web Backend và AI Service.
- Môi trường kiểm thử tích hợp.

4.3. Phạm vi hiện tại

AI Service hiện mới được đóng gói và kiểm tra trong môi trường Docker độc lập, sử dụng chế độ mock và dữ liệu mẫu.

Chưa có kết nối chính thức với Web Backend, database Website, hệ thống thanh toán hoặc quy trình xử lý đơn hàng thực tế.

5. KẾT LUẬN NGHIỆM THU

Qua quá trình rà soát tài liệu, kết quả thực hiện của các thành viên và kiểm thử độc lập, có thể xác nhận AI Service đã được đóng gói bằng Docker và khởi chạy được trong môi trường thử nghiệm.

Các chức năng API cơ bản hoạt động. Luồng báo giá, xác nhận báo giá và tạo đơn nháp đã được kiểm tra trực tiếp qua Docker. Bộ kiểm thử hồi quy của Nguyên đạt 136/136 test; lần kiểm thử bổ sung của Phúc đạt 233/233 test trên môi trường Python.

Task 12 đã hoàn thành phần lớn nội dung đóng gói Docker, rà soát kiến trúc và chuẩn bị tài liệu tích hợp. Tuy nhiên, vẫn còn các vấn đề cần tiếp tục xử lý trước khi triển khai chính thức, đặc biệt là lưu trữ trạng thái hội thoại, sử dụng dữ liệu nghiệp vụ từ Backend và xử lý các lỗi sau đóng gói.

Kết luận chung: Task 12 hoàn thành phần chuẩn bị Docker và tài liệu tích hợp ở mức thử nghiệm nội bộ; chưa xác nhận sẵn sàng triển khai production hoặc tích hợp nghiệp vụ thực tế.

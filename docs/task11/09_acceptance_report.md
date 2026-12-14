# BÁO CÁO NGHIỆM THU TASK 11 – AI QUOTATION & ORDER ASSISTANT

Thời gian thực hiện: 08/12/2026 – 12/12/2026  
Thời gian kiểm tra, nghiệm thu: 13/12/2026  
Nhóm phụ trách: AI  
Người phụ trách: Nguyễn Thị Hồng Phúc

## I. MỤC TIÊU TASK

Task 11 được thực hiện nhằm phát triển chức năng AI Quotation & Order Assistant trên AI Service, hỗ trợ khách hàng trao đổi với AI để lấy báo giá và tạo đơn hàng nháp.

Các mục tiêu chính:

- Tiếp nhận thông tin sản phẩm, màu sắc, kích thước và số lượng khách hàng muốn mua.
- Kiểm tra thông tin còn thiếu và yêu cầu khách hàng bổ sung.
- Tra cứu giá sản phẩm, biến thể và số lượng tồn kho từ dữ liệu mẫu.
- Tính tổng tiền và hiển thị thông tin báo giá.
- Cho phép khách hàng thay đổi thông tin và cập nhật lại báo giá.
- Chỉ tạo đơn hàng nháp sau khi khách hàng xác nhận báo giá hợp lệ.
- Tránh sử dụng báo giá cũ khi khách hàng đã thay đổi thông tin sản phẩm.

## II. PHẠM VI THỰC HIỆN

Trong Task 11, nhóm tập trung phát triển và kiểm tra chức năng trên AI Service, sử dụng lại các thành phần đã có từ những task trước.

Phạm vi thực hiện bao gồm:

- Xây dựng module Quotation & Order Assistant.
- Xử lý hội thoại nhiều lượt để thu thập thông tin báo giá.
- Kiểm tra thông tin sản phẩm, màu sắc, size, số lượng và giá.
- Tính toán tổng tiền theo số lượng khách hàng yêu cầu.
- Quản lý trạng thái báo giá trong quá trình hội thoại.
- Kiểm tra điều kiện xác nhận và tạo đơn hàng nháp.
- Xây dựng các test case để kiểm tra chức năng và các trường hợp ngoại lệ.
- Xây dựng giao diện mockup để minh họa cách hiển thị báo giá và đơn hàng nháp.

Giới hạn của Task 11:

- Sử dụng dữ liệu mẫu (fixture), chưa sử dụng dữ liệu chính thức từ Website.
- Chưa tích hợp hoàn chỉnh với Website Backend.
- Đơn hàng được tạo chỉ là đơn hàng nháp để thử nghiệm, không phải đơn hàng kinh doanh thực tế.
- Chưa thực hiện thanh toán hoặc xác nhận đơn hàng chính thức.
- Giao diện hiện tại là mockup, chưa phải giao diện đã tích hợp vào Website.

## III. NỘI DUNG KIỂM TRA VÀ KẾT QUẢ THỰC HIỆN

### 3.1. Kiểm tra thu thập thông tin và tạo báo giá

Nhóm đã kiểm tra khả năng tiếp nhận thông tin từ khách hàng thông qua nhiều lượt hội thoại.

Các thông tin cần thu thập gồm:
- Mã hoặc tên sản phẩm.
- Màu sắc.
- Kích thước.
- Số lượng.

Khi khách hàng chưa cung cấp đủ thông tin, hệ thống yêu cầu bổ sung thay vì tự đưa ra báo giá khi chưa đủ dữ liệu.

Kết quả: Các trường hợp thu thập thông tin, bổ sung dữ liệu còn thiếu và tạo báo giá với biến thể hợp lệ đều đạt trong bộ kiểm thử Task 11.

### 3.2. Kiểm tra tính tiền và cập nhật báo giá

Nhóm kiểm tra việc tra cứu giá sản phẩm và tính tổng tiền theo số lượng khách hàng yêu cầu.

Ví dụ kiểm tra thực tế bằng dữ liệu mẫu:
- Sản phẩm AO0839, màu trắng, size M, số lượng 2.
- Đơn giá: 350.000 đồng.
- Tổng tiền: 700.000 đồng.
- Khi khách hàng cập nhật số lượng lên 4, hệ thống tạo báo giá phiên bản mới.
- Tổng tiền sau cập nhật: 1.400.000 đồng.

Nhóm cũng kiểm tra trường hợp khách hàng thay đổi sản phẩm, màu sắc, size hoặc nhập số lượng không hợp lệ.

Kết quả: Các test cập nhật thông tin và tính toán báo giá đều đạt. Báo giá cũ được vô hiệu hóa khi thông tin liên quan thay đổi. Những giá trị số lượng không hợp lệ hoặc biến thể không tồn tại được xử lý theo quy tắc kiểm tra.

### 3.3. Kiểm tra báo giá cũ và báo giá mới

Nhóm kiểm tra các trường hợp khách hàng tạo báo giá mới sau khi đã có báo giá trước đó.

Các trường hợp đã kiểm tra:
- Xác nhận báo giá mới nhất.
- Thử xác nhận báo giá cũ sau khi thông tin đã thay đổi.
- Sử dụng thông tin trong lịch sử hội thoại để tiếp tục lựa chọn sản phẩm.
- Thử xác nhận báo giá từ một cuộc hội thoại khác.
- Kiểm tra khi khách hàng gửi yêu cầu xác nhận nhiều lần.

Kết quả: Hệ thống chỉ cho phép xác nhận báo giá hiện tại hợp lệ. Thông tin trong lịch sử hội thoại không được tự động xem là căn cứ để xác nhận đơn nháp. Các test liên quan đến báo giá cũ, báo giá mới và xác nhận lặp lại đều đạt.

### 3.4. Kiểm tra sản phẩm và tồn kho

Nhóm đã kiểm tra các trường hợp:
- Sản phẩm có biến thể màu sắc và kích thước hợp lệ.
- Sản phẩm không tồn tại.
- Sản phẩm không có giá.
- Biến thể sản phẩm không tồn tại.
- Sản phẩm hết hàng.
- Khách hàng thay đổi sang màu sắc hoặc kích thước khác.
- Kiểm tra lại tồn kho trước khi tạo đơn nháp.

Kết quả: Các trường hợp sản phẩm không hợp lệ hoặc không đủ tồn kho được xử lý theo dữ liệu mẫu. Hệ thống không cho phép tạo báo giá hoặc đơn nháp khi biến thể không đáp ứng điều kiện. Khi thông tin thay đổi, báo giá cũ được vô hiệu hóa để khách hàng lựa chọn lại.

### 3.5. Kiểm tra xác nhận và tạo đơn hàng nháp

Nhóm kiểm tra điều kiện tạo đơn hàng nháp sau khi khách hàng đã có báo giá hợp lệ.

Các trường hợp đã kiểm tra:
- Xác nhận khi chưa có báo giá.
- Xác nhận báo giá hợp lệ.
- Xác nhận báo giá cũ đã bị thay thế.
- Xác nhận từ cuộc hội thoại khác.
- Gửi yêu cầu xác nhận nhiều lần.
- Kiểm tra lại tồn kho trước khi tạo đơn nháp.
- Khách hàng từ chối tiếp tục đặt hàng.
- Khách hàng thay đổi thông tin sau khi đã có báo giá.

Kết quả: Hệ thống yêu cầu có báo giá hợp lệ trước khi tạo đơn nháp. Khi xác nhận thành công, hệ thống ghi nhận đơn nháp. Nếu khách hàng gửi lại yêu cầu xác nhận, hệ thống sử dụng lại đơn nháp đã tạo thay vì tạo thêm đơn trùng lặp. Các trường hợp từ chối hoặc thay đổi thông tin được xử lý để tránh sử dụng báo giá cũ.

### 3.6. Kết quả chạy kiểm thử tự động

Ngày 13/12/2026, nhóm tiếp tục chạy kiểm thử riêng Task 11 và kiểm thử toàn bộ AI Service bằng pytest trên môi trường Python 3.15.2.

Kiểm thử riêng Task 11

Lệnh thực hiện:

`python -m pytest tests/test_task11_quotation_order.py -v`

Kết quả:
- Tổng số test: 58.
- Thành công: 58.
- Thất bại: 0.
- Thời gian chạy: 2,00 giây.
- Có 119 warnings, chủ yếu là cảnh báo deprecation từ các thư viện đang sử dụng.

Bộ kiểm thử bao gồm các trường hợp thu thập thông tin, tạo báo giá, cập nhật số lượng, thay đổi sản phẩm và biến thể, kiểm tra tồn kho, xác nhận báo giá, tạo đơn nháp, xử lý yêu cầu xác nhận lặp lại, từ chối đặt hàng và kiểm tra dữ liệu tiếng Việt UTF-8.

Kiểm thử toàn bộ AI Service

Lệnh thực hiện:

`python -m pytest`

Kết quả:
- Tổng số test: 234.
- Thành công: 224.
- Thất bại: 10.
- Tỷ lệ test thành công: khoảng 95,73%.
- Thời gian chạy: 6,62 giây.
- Có 375 warnings.

Cả 10 test thất bại đều thuộc file `tests/test_task_10.py`, không thuộc file kiểm thử riêng của Task 11.

Các lỗi còn lại tập trung vào những vấn đề sau:

1. Tin nhắn trống hoặc quá mơ hồ trả về HTTP 422 thay vì yêu cầu khách hàng bổ sung thông tin.
2. Một số trường hợp tư vấn size chưa trả về kích thước đề xuất phù hợp.
3. Nội dung so sánh giá chưa hiển thị đầy đủ mức giá mà test yêu cầu.
4. Một số trường hợp khách hàng chỉ cung cấp một số đo nhưng hệ thống chưa yêu cầu bổ sung số đo còn thiếu.
5. Một số kết quả tư vấn size tại mốc số đo biên chưa khớp với kết quả mong đợi trong test.
6. Câu trả lời về chính sách đổi hàng chưa có nguồn chính sách được xác nhận để cung cấp thời hạn cụ thể.

Như vậy, kết quả kiểm thử mới nhất cho thấy toàn bộ 58 test riêng của Task 11 đều thành công. Tuy nhiên, toàn bộ AI Service vẫn còn 10 test thất bại liên quan đến Task 10 và cần được tiếp tục kiểm tra, xử lý.

## IV. ĐÁNH GIÁ KẾT QUẢ

### 4.1. Những nội dung đã hoàn thành

- Hoàn thành chức năng thu thập thông tin để tạo báo giá.
- Kiểm tra thông tin sản phẩm, màu sắc, kích thước và số lượng.
- Tính tổng tiền dựa trên giá và số lượng trong dữ liệu mẫu.
- Hỗ trợ cập nhật báo giá khi khách hàng thay đổi thông tin.
- Vô hiệu hóa báo giá cũ khi thông tin sản phẩm thay đổi.
- Kiểm tra điều kiện xác nhận báo giá và tạo đơn hàng nháp.
- Kiểm tra tồn kho trước khi tạo báo giá và đơn nháp.
- Xử lý trường hợp xác nhận đơn nháp nhiều lần.
- Kiểm tra các trường hợp khách hàng từ chối tiếp tục đặt hàng.
- Kiểm tra dữ liệu tiếng Việt và phản hồi UTF-8.
- Hoàn thành bộ kiểm thử riêng Task 11 với kết quả mới nhất 58/58 test PASSED.
- Hoàn thành giao diện mockup minh họa chức năng báo giá và đơn hàng nháp.
- Rà soát lại kết quả kiểm thử toàn bộ AI Service và xác định các lỗi còn tồn đọng thuộc Task 10.

### 4.2. Những nội dung còn hạn chế

- Chức năng hiện tại vẫn sử dụng dữ liệu mẫu, chưa lấy dữ liệu chính thức từ Website.
- Chưa tích hợp hoàn chỉnh AI Service với Website Backend.
- Giao diện mockup chưa được tích hợp vào Website thực tế.
- Đơn hàng mới dừng ở trạng thái đơn nháp, chưa có nghiệp vụ tạo đơn chính thức và thanh toán.
- Cần tiếp tục mở rộng kiểm thử với nhiều cách diễn đạt tiếng Việt, từ viết tắt và teencode để đánh giá khả năng hiểu yêu cầu của khách hàng trong thực tế.
- Toàn bộ AI Service còn 10 test thất bại thuộc Task 10 cần được xử lý.

## V. CÁC NỘI DUNG CẦN TIẾP TỤC XỬ LÝ

1. Phối hợp với thành viên phụ trách Task 10 để kiểm tra và xử lý 10 test đang thất bại.
2. Tiếp tục kiểm tra khả năng hiểu các cách diễn đạt tiếng Việt khác nhau, bao gồm từ viết tắt và teencode.
3. Bổ sung kiểm thử hội thoại nhiều lượt và các trường hợp khách hàng thay đổi thông tin liên tục.
4. Kiểm tra lại dữ liệu sản phẩm, giá và tồn kho khi chuyển sang dữ liệu chính thức.
5. Phối hợp với nhóm Website để thống nhất API và thực hiện tích hợp AI Service với Website Backend.
6. Kiểm tra lại chức năng trên giao diện thực tế sau khi hoàn thành tích hợp.
7. Tiếp tục kiểm tra các trường hợp thay đổi sản phẩm, màu sắc, kích thước và số lượng để bảo đảm báo giá luôn được cập nhật chính xác.

## VI. KẾT LUẬN NGHIỆM THU

Sau quá trình thực hiện và kiểm tra bổ sung đến ngày 13/12/2026, nhóm đã hoàn thành các chức năng chính của Task 11 – AI Quotation & Order Assistant trong phạm vi AI Service và dữ liệu mẫu.

Kết quả kiểm thử riêng Task 11 đạt 58/58 test PASSED. Các chức năng thu thập thông tin, tạo và cập nhật báo giá, kiểm tra tồn kho, xác nhận báo giá và tạo đơn hàng nháp đều được kiểm tra thông qua các trường hợp kiểm thử tương ứng.

Khi chạy toàn bộ AI Service, kết quả đạt 224/234 test PASSED và còn 10 test FAILED, tất cả đều thuộc Task 10, không thuộc bộ kiểm thử riêng của Task 11.

Chức năng hiện tại vẫn sử dụng dữ liệu mẫu, chưa tích hợp hoàn chỉnh với Website Backend và chưa triển khai giao diện thực tế. Một số nội dung về dữ liệu, khả năng xử lý ngôn ngữ tự nhiên và kiểm thử tổng thể vẫn cần tiếp tục hoàn thiện.

Đề xuất nghiệm thu: Hoàn thành phần chức năng chính – nghiệm thu có điều kiện.

Các nội dung còn hạn chế sẽ tiếp tục được theo dõi và xử lý trong những task tiếp theo, đặc biệt là việc khắc phục các lỗi còn lại của Task 10, mở rộng kiểm thử hội thoại và tích hợp với hệ thống Website.

## VII. XÁC NHẬN

Người phụ trách kiểm tra và nghiệm thu: Nguyễn Thị Hồng Phúc

Nhóm thực hiện: AI

Ngày kiểm tra, cập nhật kết quả nghiệm thu: 13/12/2026
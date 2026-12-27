# TASK 13 – CÁC VẤN ĐỀ CÒN TỒN ĐỌNG

## 1. Tích hợp CRM Lite vào API

CRM Lite hiện đã có Models, Storage, Service và Adapter nhưng chưa được khởi tạo trong vòng đời ứng dụng FastAPI.

Cần thực hiện:
- Tích hợp CRMService vào cấu hình khởi tạo ứng dụng.
- Xây dựng luồng đọc và ghi hồ sơ khách hàng trong quá trình xử lý hội thoại.
- Đảm bảo dữ liệu CRM chỉ được cập nhật khi đáp ứng điều kiện xác nhận phù hợp.
- Kiểm thử luồng API thực tế sau khi tích hợp.

## 2. Thống nhất định danh khách hàng

API hiện chưa khai báo rõ customer_id và session_id trong RequestContext hoặc OrchestrateRequest.

Cần phối hợp với Web Backend để thống nhất:
- Nguồn cung cấp customer_id.
- Cách xác minh danh tính khách hàng đăng nhập.
- Cách cấp và quản lý định danh Guest.
- Nguồn cấp session_id và quy tắc liên kết với conversation_id.

Không sử dụng conversation_id thay thế customer_id hoặc tự suy đoán danh tính khách hàng.

## 3. Hoàn thiện cơ chế lưu trữ CRM

CRM Lite hiện sử dụng JSON Store.

Cần tiếp tục đánh giá:
- Khả năng duy trì dữ liệu khi khởi động lại dịch vụ.
- Cấu hình persistent volume khi triển khai Docker.
- Khả năng ghi dữ liệu đồng thời khi chạy nhiều tiến trình.
- Phương án chuyển sang hệ quản trị cơ sở dữ liệu phù hợp.
- Bảo vệ dữ liệu khách hàng và kiểm soát quyền truy cập.

## 4. Kiểm thử tích hợp đầu cuối

Sau khi hoàn thiện tích hợp CRM Lite, cần bổ sung kiểm thử xuyên suốt:

- Khách hàng bắt đầu hội thoại.
- AI tiếp nhận và xử lý yêu cầu.
- Khách hàng tư vấn sản phẩm và kích thước.
- AI thực hiện báo giá và xử lý đơn nháp.
- CRM ghi nhận lịch sử tương tác phù hợp.
- Khách hàng tiếp tục hội thoại và khôi phục thông tin đã xác nhận.
- Kiểm tra dữ liệu sau khi khởi động lại dịch vụ.

## 5. Xử lý cảnh báo kiểm thử

Kết quả kiểm thử hiện tại ghi nhận 447 cảnh báo.

Cần tiếp tục phân loại cảnh báo theo mức độ ảnh hưởng, xác định cảnh báo liên quan đến thư viện phụ thuộc, API framework và các thành phần nội bộ để có kế hoạch xử lý.

## 6. Định hướng tiếp theo

- Hoàn thiện tích hợp CRM Lite với AI Service và Web Backend.
- Nâng cao chất lượng nhận diện ý định và xử lý ngôn ngữ tự nhiên.
- Nghiên cứu và triển khai huấn luyện mô hình NLU phù hợp với dữ liệu nghiệp vụ thời trang.
- Tiếp tục kiểm thử và đánh giá chất lượng AI trên các tình huống bán hàng thực tế.
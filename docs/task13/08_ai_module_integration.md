# TASK 13.7 – HOÀN THIỆN ĐIỀU PHỐI VÀ TÍCH HỢP CÁC MODULE AI
Người thực hiện: Trần Đình Thiện Nhân
## 1. Mục tiêu

Hoàn thiện và kiểm tra khả năng điều phối giữa ba module AI chính trong hệ thống For Her Fashion, bao gồm:

- Sales Assistant.
- Size Consultant.
- Quotation & Order Assistant.

Mục tiêu là đảm bảo các module có thể phối hợp xử lý các nghiệp vụ bán hàng, trao đổi dữ liệu chính xác, duy trì context hội thoại và sử dụng thông tin khách hàng phù hợp.

Bên cạnh đó, kiểm tra khả năng xử lý dữ liệu thiếu, dữ liệu không hợp lệ và tính thống nhất của cấu trúc API Request/Response.

## 2. Nội dung thực hiện

### 2.1. Rà soát khả năng điều phối giữa các module AI

Tiến hành xây dựng và thực hiện các trường hợp kiểm thử nhằm đánh giá khả năng phối hợp giữa Sales Assistant, Size Consultant và Quotation & Order Assistant.

**Sales Assistant:**

- Kiểm tra khả năng nhận diện mã sản phẩm từ nội dung khách hàng.
- Kiểm tra khả năng truy xuất thông tin sản phẩm.
- Kiểm tra việc sử dụng thông tin sản phẩm đã được xác thực trong context.
- Kiểm tra trường hợp mã sản phẩm khách hàng nhập được ưu tiên hơn thông tin sản phẩm cũ trong context.

**Size Consultant:**

- Kiểm tra khả năng tiếp nhận số đo khách hàng.
- Kiểm tra khả năng trả về kết quả tư vấn size.
- Kiểm tra trường hợp thiếu số đo và yêu cầu khách hàng bổ sung.
- Kiểm tra việc không sử dụng lại kết quả tư vấn size thuộc sản phẩm khác.

**Quotation & Order Assistant:**

- Kiểm tra khả năng tiếp nhận mã sản phẩm, màu sắc, size và số lượng.
- Kiểm tra khả năng tạo báo giá dựa trên dữ liệu sản phẩm.
- Kiểm tra tính toán tổng tiền theo đơn giá và số lượng.
- Kiểm tra khả năng tạo đơn hàng nháp sau khi khách hàng xác nhận báo giá.
- Đảm bảo không tự động tạo đơn hàng chính thức.

### 2.2. Kiểm tra dữ liệu đầu vào và đầu ra của từng module

Tiến hành kiểm tra dữ liệu Request và Response trong quá trình xử lý của các module.

| Module | Dữ liệu đầu vào | Dữ liệu đầu ra |
|---|---|---|
| Sales Assistant | Nội dung yêu cầu, mã sản phẩm, context | Thông tin sản phẩm, product_card |
| Size Consultant | Mã sản phẩm, số đo khách hàng | Kết quả tư vấn size, size_result |
| Quotation & Order Assistant | Mã sản phẩm, màu sắc, size, số lượng | Báo giá, quotation_card, order_confirmation |

Các nội dung đã kiểm tra:

- Kiểu dữ liệu của các trường đầu vào.
- Tính hợp lệ của mã sản phẩm.
- Khả năng xử lý dữ liệu thiếu.
- Tính chính xác của các trường thông tin trả về.
- Khả năng sử dụng dữ liệu đã xác thực từ context.
- Khả năng từ chối dữ liệu đầu vào không đúng định dạng.

### 2.3. Kết hợp context và hồ sơ khách hàng

Kiểm tra khả năng duy trì thông tin giữa các lượt hội thoại và lưu trữ hồ sơ khách hàng thông qua CRM Lite.

Các nội dung đã triển khai kiểm thử:

- Lưu thông tin sở thích đã được khách hàng xác nhận.
- Lưu mã sản phẩm khách hàng quan tâm.
- Khôi phục thông tin khách hàng thông qua CRMService.
- Lưu lịch sử báo giá và đơn hàng nháp.
- Phân biệt thông tin khách hàng đã xác nhận với entity tạm thời trong hội thoại.
- Đảm bảo dữ liệu hồ sơ không bị sử dụng nhầm giữa các khách hàng khác nhau.

Các trường hợp kiểm thử xác nhận CRM Lite không tự động chuyển thông tin sản phẩm hoặc sở thích tạm thời thành dữ liệu khách hàng đã xác nhận.

### 2.4. Xử lý chuyển tiếp giữa các nghiệp vụ

Kiểm tra khả năng chuyển tiếp giữa các nghiệp vụ bán hàng thông qua các trường hợp kiểm thử.

**Luồng 1: Tra cứu sản phẩm → Tư vấn size**

1. Khách hàng yêu cầu thông tin sản phẩm.
2. Sales Assistant nhận diện mã sản phẩm.
3. Hệ thống trả về thông tin sản phẩm.
4. Khách hàng cung cấp số đo.
5. Size Consultant tiếp nhận thông tin và trả về kết quả tư vấn.

**Luồng 2: Tư vấn sản phẩm → Báo giá**

1. Khách hàng lựa chọn sản phẩm.
2. Hệ thống tiếp nhận màu sắc, size và số lượng.
3. Quotation & Order Assistant xử lý yêu cầu báo giá.
4. Hệ thống trả về thông tin báo giá.

**Luồng 3: Báo giá → Tạo đơn hàng nháp**

1. Khách hàng nhận thông tin báo giá.
2. Khách hàng thực hiện xác nhận báo giá.
3. Hệ thống kiểm tra thông tin xác nhận.
4. Hệ thống tạo đơn hàng ở trạng thái DRAFT.
5. Trả về thông tin đơn hàng nháp.

Ngoài ra, kiểm tra trường hợp báo giá cũ không được sử dụng để xác nhận sau khi khách hàng đã thay đổi thông tin báo giá.

### 2.5. Xử lý dữ liệu thiếu hoặc không thống nhất

Xây dựng các trường hợp kiểm thử nhằm đánh giá khả năng xử lý dữ liệu không đầy đủ hoặc không hợp lệ.

| Trường hợp | Kết quả kiểm tra mong đợi |
|---|---|
| Thiếu số đo khách hàng | Yêu cầu bổ sung thông tin |
| Thiếu mã sản phẩm | Yêu cầu bổ sung mã sản phẩm |
| Thiếu số lượng | Không tạo báo giá |
| Màu sắc không hợp lệ | Không tạo báo giá |
| Mã sản phẩm không thống nhất với context | Ưu tiên mã sản phẩm được nhập rõ ràng |
| Kết quả tư vấn size thuộc sản phẩm khác | Không sử dụng lại kết quả cũ |
| Giá sản phẩm sai kiểu dữ liệu | Từ chối Request |
| Request ID không hợp lệ | Trả về lỗi INVALID_REQUEST |
| Request ID Header khác Body | Trả về lỗi REQUEST_ID_MISMATCH |

Các trường hợp trên được kiểm tra nhằm đảm bảo hệ thống không sử dụng dữ liệu không hợp lệ để thực hiện các nghiệp vụ tiếp theo.

### 2.6. Thống nhất cấu trúc API Request/Response

Kiểm tra cấu trúc dữ liệu trao đổi thông qua API:

`POST /v1/ai/orchestrate`

**Các trường Request được sử dụng:**

- `request_id`: Mã định danh yêu cầu.
- `conversation_id`: Mã định danh cuộc hội thoại.
- `message`: Nội dung yêu cầu của khách hàng.
- `history`: Lịch sử hội thoại.
- `context`: Thông tin ngữ cảnh được truyền vào.

**Các trường Response được kiểm tra:**

- `reply_text`: Nội dung phản hồi.
- `ui_components`: Các thành phần giao diện trả về.
- `handoff`: Trạng thái chuyển nhân viên hỗ trợ.
- `intent`: Ý định khách hàng.
- `tools_used`: Danh sách công cụ đã sử dụng.
- `request_id`: Mã định danh yêu cầu.
- `status`: Trạng thái xử lý.
- `entities`: Các thực thể được nhận diện.
- `missing_fields`: Những trường dữ liệu còn thiếu.
- `tool_calls`: Các yêu cầu gọi công cụ.
- `meta`: Thông tin chế độ xử lý.

Đã xây dựng hàm `assert_response_contract()` để kiểm tra các trường bắt buộc, kiểu dữ liệu và tính thống nhất của Response API.

Ngoài ra, kiểm tra sự thống nhất giữa `request_id` trong Header và Body nhằm hạn chế sai lệch định danh yêu cầu.

### 2.7. Kiểm thử luồng bán hàng End-to-End

Xây dựng test case:

`test_end_to_end_product_to_size_to_quote_to_draft_order`

Kiểm tra luồng nghiệp vụ gồm bốn bước:

1. Tra cứu thông tin sản phẩm AO0839.
2. Tư vấn size dựa trên số đo khách hàng.
3. Tạo báo giá sản phẩm với màu sắc, size và số lượng cụ thể.
4. Xác nhận báo giá và tạo đơn hàng nháp.

Kết quả kiểm tra:

- Thông tin sản phẩm được trả về đúng mã.
- Kết quả tư vấn size được gắn với đúng sản phẩm.
- Báo giá sử dụng đúng sản phẩm, màu sắc, size và số lượng.
- Tổng tiền được tính bằng đơn giá nhân số lượng.
- Đơn hàng sau xác nhận có trạng thái DRAFT.
- Tổng tiền của đơn hàng nháp khớp với báo giá.

## 3. Kết quả kiểm thử

### 3.1. Môi trường kiểm thử

| Thành phần | Phiên bản / Cấu hình |
|---|---|
| Hệ điều hành | Windows |
| Python | 3.15.2 |
| Pytest | 9.2.0 |
| AI Mode | Mock |
| Dữ liệu sản phẩm | Sample Catalog |
| Test Client | FastAPI TestClient |

**File kiểm thử:**

`tests/test_task13_module_integration.py`

**Lệnh thực thi:**

`python -m pytest tests/test_task13_module_integration.py -v`

### 3.2. Kết quả theo nhóm kiểm thử

| STT | Nhóm kiểm thử | Tổng test | Passed | Failed |
|---|---|---:|---:|---:|
| 1 | Sales Assistant và dữ liệu sản phẩm | 3 | 3 | 0 |
| 2 | Size Consultant | 3 | 3 | 0 |
| 3 | Quotation & Order Assistant | 6 | 6 | 0 |
| 4 | Chuyển tiếp và End-to-End | 1 | 1 | 0 |
| 5 | CRM Lite và hồ sơ khách hàng | 4 | 4 | 0 |
| 6 | Dữ liệu thiếu và không hợp lệ | 3 | 3 | 0 |
| 7 | Tính thống nhất Response API | 1 | 1 | 0 |
| **Tổng** | | **21** | **21** | **0** |

### 3.3. Kết quả thực thi thực tế

Kết quả chạy Pytest lần gần nhất:

`21 passed, 20 warnings in 0.62s`

Các chỉ số:

- Tổng số test case: 21.
- Passed: 21.
- Failed: 0.
- Tỷ lệ thành công: 100%.
- Warnings: 20.
- Thời gian thực thi: 0.62 giây.

### 3.4. Đánh giá warnings

Trong quá trình kiểm thử ghi nhận 20 cảnh báo DeprecationWarning.

Các cảnh báo xuất phát từ thư viện phụ thuộc:

- Starlette: Cảnh báo về alias `anyio.abc.BlockingPortal` đã lỗi thời.
- FastAPI: Cảnh báo về việc sử dụng `asyncio.iscoroutinefunction`, được khuyến nghị thay bằng `inspect.iscoroutinefunction`.

Các cảnh báo không làm phát sinh test case thất bại trong lần chạy hiện tại. Cần tiếp tục theo dõi khả năng tương thích giữa các phiên bản thư viện và Python.

## 4. Đánh giá kết quả thực hiện

### 4.1. Nội dung đã đạt

- Đã xây dựng bộ kiểm thử gồm 21 test case cho các module AI.
- Đã kiểm tra khả năng xử lý thông tin sản phẩm của Sales Assistant.
- Đã kiểm tra khả năng tư vấn size và xử lý số đo thiếu.
- Đã kiểm tra chức năng báo giá và tạo đơn hàng nháp.
- Đã kiểm tra khả năng duy trì context và lưu trữ hồ sơ khách hàng bằng CRM Lite.
- Đã kiểm tra khả năng cách ly dữ liệu giữa các cuộc hội thoại và khách hàng.
- Đã kiểm tra các trường hợp dữ liệu thiếu, dữ liệu không hợp lệ và sai lệch Request ID.
- Đã kiểm tra tính thống nhất của cấu trúc Response API.
- Đã kiểm thử luồng bán hàng End-to-End từ tra cứu sản phẩm đến tạo đơn hàng nháp.
- Toàn bộ 21 test case đều Passed.

### 4.2. Nội dung cần tiếp tục hoàn thiện

- Tiếp tục kiểm tra khả năng tương thích của FastAPI, Starlette và AnyIO với phiên bản Python đang sử dụng.
- Rà soát và xử lý các cảnh báo DeprecationWarning khi nâng cấp thư viện phù hợp.
- Tiếp tục kiểm thử với dữ liệu Backend thực tế thay vì chỉ sử dụng dữ liệu mẫu.
- Kiểm tra khả năng phối hợp với LLM thật và các dịch vụ bên ngoài.
- Tiếp tục đánh giá khả năng duy trì context trong các phiên hội thoại thực tế.

Lưu ý: Các nội dung trên là những điểm cần tiếp tục xác minh, không phải lỗi đã được xác nhận trong 21 test case hiện tại.

## 5. Kết luận

Task 13.7 đã hoàn thành phần xây dựng bộ kiểm thử tích hợp giữa Sales Assistant, Size Consultant và Quotation & Order Assistant.

Thông qua 21 test case, hệ thống đã được kiểm tra các nội dung về dữ liệu đầu vào và đầu ra, context hội thoại, CRM Lite, chuyển tiếp nghiệp vụ, xử lý dữ liệu thiếu, cấu trúc API và luồng bán hàng End-to-End.

Kết quả kiểm thử thực tế đạt 21/21 Passed, không có test case thất bại, tỷ lệ thành công 100%.

Các cảnh báo DeprecationWarning được ghi nhận để tiếp tục theo dõi và xử lý trong quá trình nâng cấp thư viện.

Nhìn chung, các chức năng thuộc phạm vi bộ kiểm thử Task 13.7 đáp ứng các điều kiện kiểm tra đã xây dựng trong môi trường Mock và dữ liệu sản phẩm mẫu.

## 6. Kết quả bàn giao

| STT | Hạng mục | File / Thành phần |
|---|---|---|
| 1 | Tài liệu rà soát và đánh giá tích hợp module AI | `docs/task13/08_ai_module_integration.md` |
| 2 | Bộ kiểm thử tích hợp các module AI | `tests/test_task13_module_integration.py` |
| 3 | Kết quả kiểm thử | 21 Passed, 0 Failed |
| 4 | Source code liên quan | Các module AI và CRM Lite đã triển khai trong project |

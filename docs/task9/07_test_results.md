Người phụ trách: Trần Đình Thiện Nhân 
## I. KẾT QUẢ KIỂM THỬ AI SALES ASSISTANT 

## 1. Bảng kết quả kiểm thử

| Mã test | Nội dung kiểm thử | Kết quả thực tế | Đánh giá |
|---|---|---|---|
| A1 | Tìm kiếm sản phẩm theo mã AO0474 | AI trả về đúng tên sản phẩm, giá 345.000đ, chất liệu LỤA và size FREESIZE. | Pass |
| A2 | Tìm kiếm sản phẩm theo màu đỏ | AI tìm được 3 sản phẩm có màu đỏ trong danh mục mẫu. | Pass |
| A3 | Kiểm tra tồn kho AO0474 size FREESIZE | AI xác nhận có biến thể còn hàng trong dữ liệu mẫu. | Pass |
| A4 | Tư vấn sản phẩm theo số đo | AI không tìm được mẫu phù hợp và đề nghị thay đổi tiêu chí tìm kiếm. | Cần kiểm tra |
| A5 | Tư vấn size khi thiếu mã sản phẩm | AI yêu cầu khách hàng cung cấp mã hoặc tên sản phẩm để kiểm tra. | Pass |
| A6 | Kiểm tra giá sản phẩm AO0474 | AI trả về giá chính xác 345.000đ. | Pass |
| A7 | Hỏi ưu đãi khi mua 20 sản phẩm | AI chưa trả lời được thông tin ưu đãi số lượng lớn, chỉ hướng dẫn liên hệ cửa hàng. | Cần kiểm tra |
| A8 | Kiểm tra mã giảm giá FORHER10 | AI chưa nhận diện đúng yêu cầu kiểm tra mã giảm giá và chuyển sang hỏi nhu cầu tìm sản phẩm. | Fail |
| A9 | Hỏi chính sách đổi trả | AI thông báo chưa có nguồn chính sách được xác nhận và hướng dẫn liên hệ cửa hàng. | Pass |
| A10 | Hỏi chương trình khuyến mãi | AI chưa nhận diện đúng yêu cầu khuyến mãi và chuyển sang hỏi nhu cầu tìm sản phẩm. | Fail |

## 2. Tổng hợp kết quả

| Trạng thái | Số lượng |
|---|---:|
| Pass | 6 |
| Fail | 2 |
| Cần kiểm tra | 2 |
| **Tổng cộng** | **10** |

## 3. Các vấn đề cần ghi nhận

| Mã test | Vấn đề phát hiện |
|---|---|
| A4 | Chưa xử lý tốt yêu cầu tư vấn size dựa trên số đo khách hàng. |
| A7 | Chưa cung cấp được thông tin ưu đãi khi mua số lượng lớn. |
| A8 | Chưa nhận diện đúng ý định kiểm tra mã giảm giá. |
| A10 | Chưa nhận diện đúng ý định hỏi chương trình khuyến mãi. |

## 4. Nhận xét
AI xử lý tốt các trường hợp tra cứu sản phẩm theo mã, tìm kiếm theo màu sắc, kiểm tra giá và yêu cầu bổ sung thông tin khi thiếu dữ liệu.
Tuy nhiên, AI còn hạn chế trong việc tư vấn size theo số đo và nhận diện các yêu cầu liên quan đến ưu đãi, mã giảm giá và chương trình khuyến mãi.

## II. KIỂM TRA KHẢ NĂNG HỎI LẠI KHI THIẾU THÔNG TIN

| Mã test | Thông tin còn thiếu | Phản hồi thực tế của AI | Đánh giá |
| A4 | Khách cung cấp số đo nhưng chưa cung cấp mã hoặc tên sản phẩm cần tư vấn size. | AI thông báo chưa tìm thấy mẫu phù hợp và hỏi khách thay đổi màu, size hoặc ngân sách. | Fail |
| A5 | Khách cung cấp số đo nhưng chưa cung cấp mã hoặc tên sản phẩm cần tư vấn size. | AI yêu cầu khách cung cấp mã hoặc tên mẫu đang quan tâm để kiểm tra. | Pass |

### Nhận xét
- A4: AI chưa hỏi đúng thông tin còn thiếu là mã hoặc tên sản phẩm, dẫn đến phản hồi chưa phù hợp với yêu cầu tư vấn size.
- A5: AI đã nhận diện thông tin còn thiếu và chủ động yêu cầu khách cung cấp mã hoặc tên sản phẩm trước khi tư vấn.
**Kết luận:** AI đã có khả năng yêu cầu bổ sung thông tin khi thiếu dữ liệu, tuy nhiên khả năng xử lý chưa nhất quán giữa các trường hợp. Cần cải thiện việc xác định chính xác thông tin còn thiếu trước khi phản hồi.

## III. GHI NHẬN CÁC TRƯỜNG HỢP AI TRẢ LỜI SAI, THIẾU HOẶC KHÔNG PHÙ HỢP

| Mã test | Vấn đề ghi nhận | Mức độ đánh giá |
|---|---|---|
| A4 | AI chưa tư vấn được size theo số đo khách hàng, phản hồi chưa đúng trọng tâm yêu cầu. | Cần cải thiện |
| A7 | AI chưa cung cấp được thông tin ưu đãi khi khách hàng mua 20 sản phẩm. | Cần kiểm tra |
| A8 | AI không nhận diện đúng yêu cầu kiểm tra mã giảm giá FORHER10, chuyển sang hỏi nhu cầu tìm sản phẩm. | Không phù hợp |
| A10 | AI không nhận diện đúng yêu cầu hỏi chương trình khuyến mãi, chuyển sang hỏi nhu cầu tìm sản phẩm. | Không phù hợp |

### Nhận xét
Qua quá trình kiểm thử, ghi nhận 4 trường hợp AI cần được xem xét cải thiện:
- A4: Cần cải thiện khả năng tư vấn size dựa trên số đo.
- A7: Cần kiểm tra khả năng xử lý yêu cầu về ưu đãi khi mua số lượng lớn.
- A8: Cần cải thiện khả năng nhận diện yêu cầu kiểm tra mã giảm giá.
- A10: Cần cải thiện khả năng nhận diện yêu cầu về chương trình khuyến mãi.
Các trường hợp trên được ghi nhận để nhóm phát triển xem xét và điều chỉnh. Đối với những thông tin chưa có trong dữ liệu hoặc ngoài phạm vi MVP, AI cần phản hồi rõ ràng, tránh tự suy đoán hoặc chuyển sang trả lời một yêu cầu không liên quan.

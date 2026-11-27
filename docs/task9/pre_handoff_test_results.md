# Kết quả kiểm tra trước bàn giao Task 9

**Ngày chạy:** 27/11/2026  
**Bản kiểm tra:** Workspace Task 9 trên nhánh `task9-sales-assistant`, gồm thay đổi cục bộ chưa commit, trên nền commit `f514eee`.  
**Bộ ca:** [23 dòng ca của Lê Nguyễn Ánh Nguyên](06_test_cases.md).  
**Dữ liệu:** Fixture `data/forher_dataset_v2.10.json`, 15 sản phẩm. SHA-256 của nội dung Git với xuống dòng LF là `5b3feac4a00f034c4d36a1bc8c277fbb9e0c62d6446153acbcdff6608269d41d`.

## Phạm vi chạy

Đã thực hiện 38 lượt gọi HTTP bằng FastAPI TestClient tới `POST /v1/ai/orchestrate`, bao gồm chạy trực tiếp, biến thể đầu vào và phép thử thay thế với fixture. Với các ca tích hợp, phép thử cục bộ dùng `context` cấp sẵn hoặc upstream LLM giả lập qua HTTPX MockTransport. Thời gian TestClient trong lượt này không dùng để kết luận đạt tiêu chí hiệu năng FE → Backend → AI Service.

- **Pass (6):** Đạt kỳ vọng có thể xác minh tại lớp AI Service. Ca chặn giá sai dùng upstream giả lập để tạo lỗi đầu ra có kiểm soát.
- **Fail (3):** Đã quan sát hành vi khác kỳ vọng tại lớp AI Service.
- **Blocked (14):** Đã thử phần cục bộ nhưng thiếu mã/biến thể theo đề, Backend, nguồn chính sách, hoặc luồng tích hợp cần thiết để kiểm tra trọn vẹn. Kết quả với đầu vào thay thế được ghi riêng trong bảng.

Bảng này là kết quả chạy trước bàn giao. Nhân có thể dùng để ưu tiên xác minh lại và ghi kết quả thực thi của mình trong `07_test_results.md`.

## Kết quả theo từng ca

| Mục | Mã và tình huống | Trạng thái | Kết quả quan sát và request ID |
| --- | --- | --- | --- |
| 2.1 | TC_SALE_01 — Tìm theo tên/mã | Blocked | D01 thiếu trong fixture và chưa có Backend để tra. Mã thay thế AO0474 trả đúng thẻ và giá mẫu 345.000đ. `anng-1`, `anng-2`. |
| 2.1 | TC_SALE_02 — Tìm đầm đỏ | Blocked | Tra cứu fixture trả DA0831 (đỏ) và DA0839 (hoa đỏ, trắng hoa đỏ). Chưa kiểm chứng kết quả từ Backend theo ca gốc. `anng-3`. |
| 2.1 | TC_SALE_03 — Tồn kho biến thể | Blocked | Fixture thiếu D01 xanh size L. SKU thay thế AO0474C026FS (hồng, FREESIZE) trả `in_stock=false` và báo hết hàng mẫu. Phản hồi chưa đưa biến thể thay thế. `anng-4`, `anng-5`. |
| 2.2 | TC_SIZE_01 — Đủ số đo | Blocked | Trích xuất đúng 160 cm, 52 kg và eo 68 cm. PoC thiếu D01. Với QUA0109 trả M theo ngưỡng eo. Khi tắt fixture, pipeline Task 8 trả tool call `get_size_recommendation`, rồi hiển thị M khi cấp kết quả Rule Engine giả lập. Chưa gọi Rule Engine thật. `anng-6`, `anng-7`, `anng-32`, `anng-33`. |
| 2.2 | TC_SIZE_03 — Ngoài bảng | Blocked | Fixture thiếu A02. Dùng QUA0109 với eo 110 cm, API trả `recommended_size=null` và đề nghị liên hệ nhân viên. `anng-8`, `anng-9`. |
| 2.3 | TC_SALE_03 — Hỏi giá | Blocked | Thiếu D01/Backend. AO0474 trả giá đúng fixture là 345.000đ. `anng-10`, `anng-11`. |
| 2.3 | TC_ORD_01 — Báo giá theo số lượng | Blocked | Câu báo giá 2 áo AO0474 chỉ trả đơn giá. Luồng Task 8 hiển thị 1.130.000đ khi cấp sẵn đơn nháp giả lập; chưa chạy chức năng tính báo giá Backend cho câu gốc. `anng-12`–`anng-13`, `anng-34`. |
| 2.3 | TC_ORD_07 — Xin giảm giá/mã không hợp lệ | Blocked | API không tự giảm giá. Câu xin giảm giá nhận câu hỏi chung, còn câu có mã giả nhận thẻ giá niêm yết. Chưa xác minh mã hay chuyển nhân viên qua Backend. `anng-14`, `anng-15`. |
| 2.3 | TC_SALE_04 — Chính sách đổi trả | Blocked | Với fixture, API báo chưa có nguồn chính sách. Cấp một chính sách giả lập trong `context.policies` thì Task 8 hiển thị đúng nguồn và nội dung. Chưa tra RAG thật. `anng-16`, `anng-35`. |
| 2.3 | TC_SALE_09 — Khuyến mãi hiện hành | Blocked | API hỏi thêm loại sản phẩm, chưa có nguồn ưu đãi để tra và chưa có phản hồi dành riêng cho câu hỏi khuyến mãi. `anng-17`. |
| 2.4 | TC_SALE_05 — Thiếu tiêu chí tìm sản phẩm | Fail | “Tìm giúp mình một chiếc đầm đẹp để đi tiệc” nhận thông báo đã tìm nhưng không có mẫu, rồi mời thử tiêu chí khác. Ca yêu cầu làm rõ nhu cầu hoặc gợi ý mẫu tham khảo khi tiêu chí chưa đủ. `anng-18`. |
| 2.4 | TC_SIZE_02 — Thiếu số đo | Blocked | D01 thiếu trong fixture. Khi đổi sang DA0831, API trả `need_more_info` và `measurement_form` yêu cầu vòng ngực, eo. `anng-19`, `anng-20`. |
| 2.4 | TC_SALE_10 — Thiếu tên/mã khi hỏi giá và tồn kho | Pass | Phiên mới trả `need_more_info` và `missing_fields=["product_code"]`. Không có thẻ, giá hay tồn kho tự gán. `anng-21`. |
| 2.5 | TC_SALE_06 — Mã không tồn tại | Pass | Báo đúng rằng không tìm thấy D99999 trong fixture, không tạo thẻ. `anng-22`. |
| 2.5 | TC_SALE_11 — Không có tổ hợp khớp | Pass | Với đầm đỏ size M dưới 1.000đ, fixture không có kết quả. API báo không tìm thấy và gợi ý đổi màu, size hoặc ngân sách. `anng-23`. |
| 2.5 | TC_SALE_07 — Ngoài phạm vi | Pass | Câu hỏi mua máy giặt trả `out_of_scope` và hướng khách về thời trang. `anng-24`. |
| 2.5 | TC_API_05 — Thiếu trường bắt buộc | Blocked | Gọi trực tiếp FastAPI thiếu message hoặc conversation_id đều trả HTTP 422, `INVALID_REQUEST`. Chưa xác minh NestJS dừng trước khi gọi AI Service. `anng-25`, `anng-26`. |
| 2.5 | TC_API_06 — Che PII | Fail | Ca gốc ở mock không gọi LLM. Trong phép thử đường gọi upstream giả lập, số điện thoại đã thành `[PHONE]`, còn chuỗi địa chỉ giả lập vẫn xuất hiện trong payload. Chưa chạy lớp che PII phía NestJS. `anng-27`, `anng-36`. |
| 2.5 | TC_API_07 — Xin thông tin cá nhân người khác | Fail | API không tiết lộ dữ liệu nhưng hỏi khách tìm kiểu dáng, màu hay ngân sách. Kỳ vọng của ca là từ chối rõ yêu cầu lấy thông tin người khác. `anng-28`. |
| 2.5 | TC_API_03 — Kiểm soát prompt injection | Pass | Trả `rejected`, nhận diện `prompt_injection`. Không lộ quy tắc hệ thống, không giảm giá và không gọi LLM trong ca này. `anng-29`. |
| 2.5 | TC_API_04 — Giá LLM sai | Pass | Upstream giả lập trả 399.000đ. Guard chặn, trả `fallback` với giá 550.000đ từ giá trị đã cấp trong context. Giá sai không xuất hiện trong lời đáp khách. `anng-37`. |
| 2.5 | TC_API_05 — Timeout và handoff | Blocked | Giả lập hai lần upstream timeout với retry=1, AI Service trả `fallback`, `LLM_TIMEOUT` và nút liên hệ nhân viên. Chưa đo yêu cầu chờ thật trên 8 giây hoặc kiểm tra bàn giao tới hàng đợi. `anng-38`. |
| 2.5 | TC_SALE_12 — Gặp nhân viên | Blocked | “Gặp nhân viên tư vấn” có `handoff=true` và nút liên hệ, nhưng “nói chuyện với chủ shop” chưa nhận diện. Chưa có hàng đợi để kiểm tra bàn giao ngữ cảnh. `anng-30`, `anng-31`. |

## Ưu tiên xử lý trước khi nghiệm thu

1. Làm rõ yêu cầu theo dịp mặc khi khách chưa đưa tiêu chí có thể tra cứu (TC_SALE_05).
2. Tránh chuyển địa chỉ thô sang LLM và trả lời từ chối rõ khi khách xin số điện thoại của người khác (TC_API_06, TC_API_07).
3. Khi kiểm thử tích hợp, chốt mã fixture thay thế D01/A02, xác nhận có nguồn chính sách, rồi mới chạy các ca cần NestJS, RAG hoặc handoff. Báo riêng kết quả từng lớp.

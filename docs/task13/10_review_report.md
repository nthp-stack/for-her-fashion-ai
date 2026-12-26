# Báo cáo review Task 13

**Người review:** Trần Hữu Lợi
**Ngày review:** 26/12/2026
**Nhánh/commit đối chiếu:** `task13-sales-assistant-crm-mvp` / `073c91c`
**Phạm vi:** Task 13.1, 13.5, 13.6 và 13.7. Review chỉ đọc; không thay đổi source code.

## 1. Kết luận

Các tài liệu nghiệp vụ và module CRM Lite đã có nền tảng tốt. Test hội thoại, NLU, CRM và tích hợp hiện có đều chạy đạt trong phạm vi đã kiểm tra. Tuy nhiên, chưa nên xem các yêu cầu duy trì Context và tích hợp CRM qua API là hoàn tất: đầu ra bàn giao 13.5 còn thiếu, CRM hiện là module độc lập, và một ví dụ xác nhận báo giá trong tài liệu chưa khớp hành vi thực tế.

## 2. Phát hiện cần xử lý

### R1 — Ví dụ xác nhận báo giá không khớp hành vi service

**Mức độ: Cao nếu hệ thống yêu cầu xác nhận bằng hội thoại tự nhiên.**

Luồng tại `01_conversational_flow.md` minh họa khách trả lời “Đúng rồi, tạo đơn giúp mình.” Sau khi tạo quote, gửi câu này vào `QuotationOrder` không tạo đơn nháp; service chỉ nhận mẫu xác nhận chứa mã quote. Tái hiện trực tiếp cho kết quả phát hành quote mới thay vì chuyển sang `DRAFT`.

**Đề xuất:** thống nhất hợp đồng xác nhận. Hoặc hỗ trợ câu xác nhận tự nhiên nhưng chỉ khi gắn chắc chắn với quote hiện hành, hoặc sửa tài liệu để nói rõ UI gửi `confirmation_message` có mã quote. Bổ sung test cho đúng cách xác nhận được chọn.

### R2 — Thiếu tài liệu và test bàn giao cho Task 13.5

**Mức độ: Cao — chưa đủ căn cứ nghiệm thu Task 13.5.**

Không tìm thấy hai file được yêu cầu là `docs/task13/06_conversation_context.md` và `tests/test_task13_context.py`. Hiện NLU có thể gộp entity từ `history` do bên gọi gửi, nhưng Orchestrator chưa có Context store/service riêng để tự truy xuất trạng thái theo `conversation_id`. Nếu caller không gửi lại history, dịch vụ không có state hội thoại tổng quát để tiếp tục.

**Đề xuất:** bổ sung tài liệu Context, trạng thái và quy tắc merge/ghi đè; thêm test qua API cho lượt tiếp nối, đổi sản phẩm/màu/size/số lượng, thiếu hoặc xung đột dữ liệu và chuyển giữa các module. Ghi rõ history do caller quản lý khác với Context được AI Service lưu.

### R3 — Báo cáo tích hợp CRM rộng hơn bằng chứng test

**Mức độ: Cao — cần làm rõ trước khi nghiệm thu Task 13.7.**

`07_crm_lite_design.md` ghi rõ khởi động và API hiện chưa tự đọc/ghi CRM, phần tích hợp còn chờ. Trong khi đó, `08_ai_module_integration.md` mô tả đã kiểm tra duy trì Context và CRM. Các test CRM trong `test_task13_module_integration.py` tạo `CRMService` trực tiếp; `app.main` chỉ khởi tạo Orchestrator, chưa nối CRM vào vòng đời request. Test E2E có các bước sản phẩm → size → quote → draft, nhưng caller gửi history và thông tin sản phẩm ở các lượt sau, nên không chứng minh service tự giữ Context hoặc khôi phục CRM qua API.

**Đề xuất:** hoặc tích hợp và test `resume/record` qua API với identity được xác minh, hoặc giới hạn kết luận tài liệu thành “test module riêng; tích hợp API còn chờ”. Bổ sung kịch bản restart/phiên mới qua đúng luồng tích hợp trước khi tuyên bố CRM được kết nối.

### R4 — Thiết kế Prompt chưa ánh xạ rõ sang payload đang chạy

**Mức độ: Trung bình — cần làm rõ ranh giới thiết kế và triển khai.**

`02_prompt_design.md` liệt kê `conversation_id`, `customer_id`, context và dữ liệu quote/CRM như đầu vào Prompt. Trong code, `build_system()` nhận `intent` và dữ liệu `verified`; history được truyền riêng thành message. Chưa có mapping rõ phần nào là hợp đồng mục tiêu cho các task sau, phần nào đã được cung cấp thực tế cho LLM.

**Đề xuất:** bổ sung bảng trường dữ liệu → nguồn → nơi sử dụng (system prompt, history hay module nghiệp vụ), đánh dấu phần chưa tích hợp; không đưa ID khách hàng hoặc hồ sơ CRM vào prompt nếu không cần cho lượt xử lý.

### R5 — Chưa có bảng trạng thái và chuyển bước hội thoại tổng quát

**Mức độ: Trung bình.**

`01_conversational_flow.md` mô tả các luồng và danh sách dữ liệu cần lưu, nhưng chưa định nghĩa bảng trạng thái hội thoại tổng quát kèm sự kiện, điều kiện chuyển trạng thái, điều kiện hủy và kết quả khi dữ liệu thay đổi. State của quote/order hiện nằm riêng trong module giao dịch, chưa thay thế đặc tả Context cho toàn hành trình.

**Đề xuất:** ghi rõ các trạng thái, transition guard và tác động lên dữ liệu phụ thuộc; liên kết mỗi transition với test tương ứng.

## 3. Đánh giá CRM Lite Task 13.6

CRM Lite có model, adapter, service, JSON Store, dữ liệu mẫu và test. Ghi file dùng thay thế nguyên tử; lock bảo vệ đọc-sửa-ghi trong một process. Đây là mức phù hợp cho MVP thử nghiệm một worker nếu dùng đúng đường dẫn bền vững.

Tài liệu đã nêu các giới hạn: nhiều process có thể ghi đè nhau, cần volume nếu thay container, JSON chưa mã hóa và chỉ nên dùng dữ liệu thử nghiệm. Không xem các giới hạn này là lỗi ngoài phạm vi MVP, nhưng cần giữ cảnh báo trước khi triển khai thật.

## 4. Kết quả kiểm thử review

| Bộ kiểm thử | Kết quả |
|---|---:|
| `tests/test_task13_conversation_flow.py` | 11 passed |
| `tests/test_task13_crm_lite.py` và `tests/test_task13_module_integration.py` | 61 passed |
| `tests/test_task13_nlu.py` | 89 passed |

Mỗi lần chạy có một cảnh báo deprecation từ Starlette/AnyIO (`BlockingPortal`). Các test xác nhận module và hợp đồng hiện có; không thay thế test Context/CRM xuyên API đang còn thiếu.

## 5. Danh sách đề xuất trước nghiệm thu

1. Chốt và kiểm thử cách khách xác nhận quote mới nhất.
2. Hoàn thiện deliverables và test của Task 13.5.
3. Thống nhất trạng thái Context và quy tắc merge/ghi đè giữa history, Context và CRM.
4. Tích hợp CRM qua API với identity được xác minh, hoặc sửa báo cáo 13.7 để nêu rõ chưa tích hợp.
5. Bổ sung test xuyên API cho hội thoại nhiều lượt, thay đổi lựa chọn, CRM resume/record và restart; cập nhật ma trận yêu cầu–test.

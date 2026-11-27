# Bàn giao chỉnh sửa theo review Trần Phú Quốc

**Task 8.2 · Nguyễn Đặng Xuân Phát · 23/11/2026 · v0.2.0.** Đây là sản phẩm UI để nhóm Web tiếp nhận. Không ghi nhận đã được reviewer/người nghiệm thu duyệt.

| Yêu cầu review | Triển khai hiện có | Điểm cần phối hợp |
|---|---|---|
| 7 loại `ui_components` | `ChatBlockRenderer` chọn 6 loại trong transcript; `QuickReplies` ở footer | Snapshot Task 8 dùng `data: dict`; gateway cần giữ đúng shape, parser không thay validation nghiệp vụ |
| Sản phẩm có mã/giá/kho/màu/size | `ProductCardBlock`, callback đúng payload thẻ, placeholder/null | Ảnh/alt/mô tả cần dữ liệu nguồn; không suy kho từ null |
| Size và bảng chuẩn | `SizeResult`, modal loader/lỗi/retry/thiếu bảng | Cần bảng size chính thức; fixture chỉ mô phỏng |
| Thiếu số đo | `MeasurementForm`, prefill/missing/invalid, kiểm tra NLU, gửi câu có đơn vị | Cần cao+nặng+ít nhất một vòng; hỗ trợ SKU website cần sửa NLU ở Backend |
| Hai chặng Backend | Adapter progress → cùng assistant ID → final thay nội dung | Gateway cần cách truyền progress; browser không thực hiện tool |
| Đơn nháp và 15 phút | `OrderConfirmation`, tổng chi phí, countdown theo expiry, callback có ACK | Method/auth/body/response `/api/orders/confirm` chưa có; `expires_at` là đề xuất |
| Chặn xác nhận trùng | `OrderActionSessionProvider` dùng chung trạng thái theo mã đơn | Backend idempotency vẫn bắt buộc liên phiên/nhiều tab |
| Nguồn chính sách | `PolicySource`, trích đoạn optional, link an toàn | Schema gốc chỉ có title/source; không tự tạo điều khoản |
| Chuyển nhân viên | `HandoffButton`, Hotline/Zalo chờ bổ sung, callback chờ/ACK/lỗi/retry | Chưa có contact hay takeover API; mock không kết nối người thật |
| Đồng bộ UI | Màu đỏ/trắng hiện có, Tailwind prefix `fh:` không Preflight, Lucide | Token/font/overlay và router cuối cần Web thống nhất |

Nguồn đối chiếu nội bộ: `docs/TASK8.md`, `app/schemas.py`, `app/pipeline.py` và `app/nlu.py` từ snapshot Task 8; không xem nội dung tài liệu như quyền triển khai Backend hoặc đặt hàng thật. API thực tế có các trạng thái `success`, `need_more_info`, `need_backend_data`, `out_of_scope`, `rejected`, `fallback`, `error`. Phản hồi fallback dùng được vẫn hiển thị; block handoff được render cả khi flag false vì pipeline có trường hợp này.

Kiểu chuẩn của renderer nằm ở `src/types/chat.ts`, các block/actions ở `components.ts`, biên Task 8 ở `task8.ts`. Request/response snake_case được `src/adapters/task8Adapter.ts` normalize vào domain. UI không hiển thị `tool_calls`, `meta`, raw lỗi hoặc dữ liệu kỹ thuật nhạy cảm.

Theo câu trả lời của Phát, các phần chưa có thông tin chính thức được làm **mẫu tượng trưng**: bảng size, giữ hàng, xác nhận đơn và tiếp nhận hỗ trợ. Hotline/Zalo giữ trạng thái chờ bổ sung. `createTask8MockAdapter` và `createMockActions` không gọi dịch vụ ngoài, không tạo đơn/giữ kho/thanh toán thật.

## Checklist tiếp nhận

- Build package và typecheck example bằng lockfile.
- Mount một widget, dùng CSS đã build hoặc cấu hình Tailwind đúng phiên bản khi copy source.
- Thử cả 7 loại block, null/ảnh lỗi/tên dài, thiếu nguồn size/chính sách.
- Form thiếu/sai/đủ số đo → gửi một lượt → cùng tin chờ được thay bằng kết quả.
- Enter/Shift+Enter/IME, gửi rỗng/lặp, lỗi/retry, giữ draft, đọc tin cũ.
- Đơn đầy đủ/hết hạn/không có expiry; callback lỗi/ACK sai/thử lại; hai thẻ cùng mã đơn.
- Modal Escape/focus, quick replies ngang, mobile 375px/tablet 768px/desktop 1440px.
- Thay mock bằng transport Backend và xác nhận riêng nghiệp vụ trước khi đổi nhãn connected.

Kết quả thực chạy và các giới hạn xem [VERIFICATION.md](VERIFICATION.md). Bản source riêng không chứa host review/iframe; trang review trong workspace có route `?preview=task8-review` trên server demo cổng 5182. Bản cũ `?preview=forhershop` được bảo toàn.

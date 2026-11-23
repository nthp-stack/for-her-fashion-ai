# Changelog

## 0.2.0 — 23/11/2026

- Triển khai 7 khối UI theo review Trần Phú Quốc, với adapter kiểm dữ liệu Task 8 snake_case.
- Tiến trình `need_backend_data` và kết quả cuối dùng cùng message ID; bỏ progress đến muộn.
- Form số đo, quick replies một chạm, modal bảng size/nhân viên, nguồn chính sách và đơn nháp có expiry.
- Xác nhận đơn có ACK, lỗi/retry và trạng thái chung theo mã đơn trong phiên; chưa nối đặt hàng thật.
- Thêm mock theo contract Task 8, giữ mock/adapter v0.1 tương thích. Hotline/Zalo chờ bổ sung.
- Tailwind 4.3.5 prefix `fh:` không Preflight, Lucide React 1.77.0; kèm third-party notices.
- Tài liệu tích hợp, example transport/actions, đặc tả review và kiểm chứng riêng được cập nhật.

## Bản tách 0.1.0 — 22/11/2026

Tách từ prototype Task 8.2 ngày 22/11/2026, không chỉnh source bản thử.

- Giữ widget, hook, domain types, trạng thái, thẻ sản phẩm và mock adapter.
- Bỏ trang host, ProductDetailDialog, iframe, toolbar, catalog snapshot và adapter của website trial.
- Cô lập CSS dưới `.fh-chatbot`, giữ hướng đỏ For Her, bỏ global reset/Preflight và tên keyframe dùng chung.
- Đóng gói React library với peer dependencies, TypeScript declarations và mock entry riêng.
- Đổi đường dẫn ảnh mock thành import được bundle, không cần `/assets/` của host.
- Thêm wrapper quản lý portal, breakpoint, mobile inert; ID truy cập tạo bằng useId; offset/z-index cấu hình được.
- Nút xem sản phẩm dùng callback bắt buộc do Web cấp. Nhãn dữ liệu mock là mặc định; chế độ connected chỉ dành cho adapter dữ liệu đã xác thực.

Chưa kết nối Backend/AI, chưa phát hành npm, chưa tạo plugin WordPress hoặc deploy lên website.

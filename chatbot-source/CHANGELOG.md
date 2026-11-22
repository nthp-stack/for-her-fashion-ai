# Bản tách 0.1.0

Tách từ prototype Task 8.2 ngày 22/11/2026, không chỉnh source bản thử.

- Giữ widget, hook, domain types, trạng thái, thẻ sản phẩm và mock adapter.
- Bỏ trang host, ProductDetailDialog, iframe, toolbar, catalog snapshot và adapter của website trial.
- Cô lập CSS dưới `.fh-chatbot`, giữ hướng đỏ For Her, bỏ global reset/Preflight và tên keyframe dùng chung.
- Đóng gói React library với peer dependencies, TypeScript declarations và mock entry riêng.
- Đổi đường dẫn ảnh mock thành import được bundle, không cần `/assets/` của host.
- Thêm wrapper quản lý portal, breakpoint, mobile inert; ID truy cập tạo bằng useId; offset/z-index cấu hình được.
- Nút xem sản phẩm dùng callback bắt buộc do Web cấp. Nhãn dữ liệu mock là mặc định; chế độ connected chỉ dành cho adapter dữ liệu đã xác thực.

Chưa kết nối Backend/AI, chưa phát hành npm, chưa tạo plugin WordPress hoặc deploy lên website.

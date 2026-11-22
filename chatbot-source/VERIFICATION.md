# Kiểm chứng bản source đã tách

Ngày chạy: **22/11/2026**. Đây là kết quả của package `chatbot-source`, tách riêng với kết quả 60 ca của demo trước đó.

## Đã thực sự chạy

- TypeScript và Vite library build: **đạt, exit code 0**. Có ESM, CSS và declarations; React/React DOM được để external.
- Kiểm TypeScript cho `examples/MinimalUsage.tsx` qua public package exports: **đạt, exit code 0**.
- Playwright: **48/48 ca đạt**, gồm 16 luồng × 3 viewport **375×812, 768×1024, 1440×1000**. Không skipped, flaky hoặc unexpected; retries=0; errors rỗng.
- Lượt E2E bắt đầu `2026-11-22T04:20:18.244Z`, tức 11:20:18 giờ Việt Nam; thời lượng khoảng **59,4 giây**. Windows, Node 24.15.0, Playwright 1.65.0 và Chromium channel `msedge`.
- Test harness import trực tiếp **dist/index.js, dist/mock.js và dist/style.css** của package; không chạy UI trong iframe hoặc gọi website For Her. Wrapper adapter chỉ ghi nhận request rồi gọi mock thật.
- Đã mở xem ảnh sản phẩm của bản tách ở cả ba viewport. Header/composer, thẻ và vùng đọc hiển thị đúng; phần hội thoại phía trên có thể cuộn lại.

Các luồng được kiểm: mở/đóng/Escape/focus, whitespace/gợi ý/Shift+Enter, IME tổng hợp, gửi lặp và draft khi pending, sản phẩm/ảnh/giá/callback/màu đỏ, lỗi mạng và timeout retry giữ ID, text-only, empty, lỗi sản phẩm retry đúng message, thiếu dữ liệu/ảnh hỏng, giới hạn Unicode, cuộn tin cũ, viewport thấp 460px, CSS không đổi host và khôi phục inert/overflow khi đóng hoặc unmount.

Hai kiểm tra về cô lập có so sánh computed styles của host trước/sau nạp CSS, đồng thời kiểm phần tử vốn inert không bị mở lại. Đây là bằng chứng ở host QA đơn giản, chưa chứng minh mọi theme/plugin WordPress tương thích.

## Giới hạn

Chưa kiểm điện thoại thật, bàn phím ảo/OS IME thật, Safari/Firefox, screen reader, mọi trạng thái ở chế độ connected, nhiều modal cùng lúc hoặc CSS host có `!important`. Chưa kết nối HTTP Backend, AI model, catalog thật hay nhúng vào DOM WordPress. Contract và idempotency Backend vẫn cần xác nhận.

Vite config của test harness có cảnh báo optional imports khi bundling công cụ; server và toàn bộ test vẫn hoàn tất exit code 0. Không coi các kết quả trên là kiểm hiệu năng, kiểm dependency/security đầy đủ hoặc chứng nhận accessibility.

Raw JSON, log build, test source và ảnh được giữ trong workspace gốc tại `ai-sales-assistant/qa/chatbot-extraction/`; giao diện host kiểm thử không được cho vào ZIP source chatbot. Server QA dùng port 5183 đã kết thúc cùng Playwright; không thay đổi server demo port 5182 đang có.

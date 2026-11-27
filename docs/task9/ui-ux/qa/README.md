# Bằng chứng tự kiểm tra mockup

`observations.json` ghi kết quả thực thi `verify-mockup.mjs`. `FINISH_REVIEW.md` là lượt quan sát độc lập nội bộ do agent. Cả hai **không phải** bằng chứng nhóm đã review/nghiệm thu hoặc pipeline Task 9 chạy thành công.

## Tái lập

1. Xem bộ mockup không cần Node/Playwright: mở `../mockups/index.html`.
2. Để xuất lại ảnh/kiểm tra tự động, cần Node.js, Microsoft Edge và Playwright đã cài trong môi trường. Không có thư mục node_modules được đóng gói trong bộ UI/UX này.
3. Trên máy đã tạo bản bàn giao, script đọc module sẵn có tại `D:/AI FOR HER/Task8.2/ai-sales-assistant/demo/node_modules/playwright/index.mjs`. Trên máy khác đặt biến môi trường `PLAYWRIGHT_MODULE` tới file `playwright/index.mjs` tương ứng. Script dùng `channel: 'msedge'`; điều chỉnh channel có chủ đích nếu môi trường dùng trình duyệt khác, và ghi lại môi trường kiểm tra mới.
4. Chạy từ thư mục `ui-ux`: `node qa/verify-mockup.mjs`.

Script mở file local, không bật server, không gọi API và không cài dependency. Nó xuất PNG tại `mockups/png/` và ghi đè `qa/observations.json` bằng lần chạy mới; lưu bản evidence trước đó nếu nhóm cần lịch sử. Bản ghi có `executedAt` là ISO UTC, còn các deadline giao diện dùng UTC+7.

## Phạm vi bằng chứng hiện có

Lần chạy hoàn tất 26/11/2026: 102 kiểm tra local đạt ở ba viewport, 21 ảnh bảy trạng thái. Các kiểm tra gồm hình học layout/vùng bấm, gửi rỗng/giới hạn/IME, gửi trùng, giữ draft, retry, focus, modal chỉ đọc, cuộn tin cũ và giảm chiều cao viewport. Báo cáo tổng hợp ở `../REVIEW_CHECKLIST.md`.

Có một lần thử khởi chạy Edge trong sandbox không thành công; sau đó công cụ chạy với quyền mở trình duyệt local và tạo được bằng chứng. Lần chạy chưa hoàn tất đầu tiên dừng vì kiểm tra đếm cả card trong dialog đang ẩn; selector kiểm tra đã được sửa về vùng tin nhắn, rồi lần chạy đầy đủ đạt. Đây là sửa công cụ kiểm tra, không phải lỗi pipeline hoặc dữ liệu sản phẩm.

Chưa kiểm tra thiết bị/bàn phím mobile thật, trình đọc màn hình thật, mọi trình duyệt, zoom hoặc toàn bộ WCAG. Bộ quét Impeccable thiếu parser, dùng regex suy giảm và báo một cảnh báo font Open Sans; font được giữ theo giao diện Task 8.2. Không diễn giải quét này là kết luận tương phản đạt.

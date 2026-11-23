# Kiểm chứng bản source đã tách

## v0.2.0 — kiểm tra sau review ngày 23/11/2026

Đã thực chạy trên Windows, Node 24.15.0, Playwright 1.65.0, Chromium channel Microsoft Edge:

- Build TypeScript/Vite library và typecheck example: **exit code 0**. React/React DOM external; CSS, shared chunk và declarations đầy đủ.
- Contract tests qua public dist: **16/16 đạt**, không skip. Bản có thể chạy lại đã kèm tại `tests/contract.test.mjs`: `npm.cmd run test:contract` sau build.
- Suite review mới: **81/81 đạt** = 27 luồng × 3 viewport **375×812, 768×1024, 1440×1000**; retries=0, skipped=0, flaky=0, unexpected=0, errors rỗng. Raw report `qa/chatbot-review-v2/test-results/results.json` trong workspace; start UTC `2026-11-23T05:29:50.204Z`, thời lượng 140,38 giây.
- Suite hồi quy v0.1 được chạy lại trên gói v0.2 trong lượt phát triển: **48/48 đạt**; raw được giữ riêng ở `qa/chatbot-extraction/test-results/results-full-regression-48.json`. Sau đó bổ sung phòng vệ progress muộn, cập nhật thông báo phản hồi cuối và trạng thái xác nhận chung; các phần mới có ca kiểm tra riêng trong suite 81 ca.
- Sau bản build cuối, chạy lại nhóm hồi quy bàn phím/IME, pending/draft, cuộn, CSS host và inert: **15/15 đạt** trên ba viewport; raw `qa/chatbot-extraction/test-results/results.json`.
- Bản copy source độc lập, không có `node_modules` cũ: cài đúng lockfile từ npm bằng `npm ci --ignore-scripts`, build + typecheck examples + 16 contract tests đều đạt. Lần thử offline trước đó thiếu cache `source-map-js`; đã chuyển sang tải dependency theo lockfile và chạy lại thành công. Không dựa vào cache như một yêu cầu của gói bàn giao.
- Trang review mới ở cổng 5182: smoke **3/3 viewport đạt**, gồm route, form, không tràn ngang, callback mở/đóng modal sản phẩm và không có JavaScript page error. Script `qa/review-demo-smoke.mjs`, kết quả trong `qa/review-demo-artifacts/results.json`.
- Đã chụp và mở xem **9 ảnh** form/đơn/bảng size ở ba viewport trong `qa/chatbot-review-v2/screenshots/`. Transcript dài/form dài cuộn riêng; footer/composer vẫn nhìn thấy; modal bảng size vừa khung. Ảnh chụp có nhãn mô phỏng.
- Detector thiết kế chạy một lần: một cảnh báo font Open Sans phổ biến. Giữ font đang có để không tự đổi hướng nhận diện trong nhiệm vụ sửa theo review; không xem cảnh báo này là lỗi chức năng.

Các luồng mới đã kiểm: đủ 7 block; null/giá/kho/ảnh/thuộc tính; callback sản phẩm; prefill/missing/invalid và nhóm ít nhất một vòng; form → tin → progress → size; progress/final cùng ID và khi đóng; quick replies gửi một chạm/giữ draft; modal Escape/focus; thiếu bảng và lỗi/retry; countdown, hết hạn, thiếu expiry; xác nhận có ACK/sai ACK/lỗi/retry; nhiều thẻ cùng mã đơn chỉ gọi một lần; handoff khi flag false, thiếu contact và callback lỗi/retry; Hotline chỉ dấu phân cách không tạo link; nguồn chính sách an toàn; history 6 lượt/2.000 code point; late progress không đè final; final thay tin chờ vẫn báo phản hồi mới khi đọc tin cũ; CSS host và viewport thấp 460px.

Contract tests kiểm envelope sai/request ID, error an toàn, unknown/malformed block, URL nguy hiểm/credentials/backslash, null, không suy expiry từ duration, entity prefill, block-only reply, snake_case, progress muộn/khác request, abort và giới hạn request/history.

**Giới hạn:** chưa thử API/callback nghiệp vụ thật, số điện thoại/Zalo thật, đồng bộ giờ reservation server, điện thoại vật lý/bàn phím ảo/IME OS thật, Safari/Firefox, screen reader, React 18, WordPress DOM thật hoặc mọi theme/plugin/modal manager. Test viewport thấp không chứng minh bàn phím điện thoại đã được thử. Kết quả CSS host dùng host QA đơn giản. Chưa có phê duyệt nghiệm thu từ reviewer. Các suite có phạm vi riêng; không cộng kết quả cũ thành một chứng nhận mới duy nhất.

Bản review/demo host và raw QA giữ ngoài ZIP source. Đọc [TASK8_REVIEW_HANDOFF.md](TASK8_REVIEW_HANDOFF.md) để phân biệt schema Task 8 thực tế và contract mở rộng còn chờ chốt. Các callback mẫu không tạo đơn/giữ kho/chuyển nhân viên thật.

---

## Hồ sơ bản tách 0.1.0 — 22/11/2026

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

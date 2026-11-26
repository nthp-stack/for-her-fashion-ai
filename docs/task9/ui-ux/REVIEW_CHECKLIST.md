# Checklist review UI/UX Task 9 — Nguyễn Đặng Xuân Phát

**Bản chuẩn bị ngày 26/11/2026. Trạng thái nhóm: chờ review.** Mốc gửi review 27/11/2026 lúc 18:00; chốt 28/11/2026 lúc 22:00, UTC+7. Tài liệu này chỉ đánh giá bộ mockup UI/UX của Phát.

## 1. Bằng chứng tự kiểm tra đã có

- Mở và render `mockups/index.html` bằng Microsoft Edge headless 156.0.4314.42 qua Playwright, tại viewport **375×812, 768×1024, 1440×1000**.
- Lần chạy được ghi tại [qa/observations.json](qa/observations.json), thời điểm `2026-11-26T04:13:42.856Z` (11:13:42 ngày 26/11, UTC+7): **102 kiểm tra đạt, 0 không đạt**, 21 PNG, không có lỗi JavaScript hoặc yêu cầu HTTP/API trong bản mockup.
- Đã mở quan sát cả 21 PNG dưới đây. Ảnh đúng trạng thái, chữ đọc được, không có vùng ảnh đen/trống do tải thất bại. Header/composer đứng ngoài vùng hội thoại cuộn. Thẻ xếp dọc; ở `products` sản phẩm thứ hai nằm tiếp phía dưới vùng cuộn, không bị thu nhỏ để ép vừa màn hình.
- Đã đối chiếu dữ liệu hiển thị với snapshot và JSON pointer trong [sources/DATA_TRACEABILITY.md](sources/DATA_TRACEABILITY.md). Giá/tên/mã không được lấy từ demo tự tạo trước đây.
- Rà soát độc lập nội bộ do agent: [qa/FINISH_REVIEW.md](qa/FINISH_REVIEW.md), disposition `ship` trong phạm vi gửi bộ mockup để nhóm review. Không có phát hiện yêu cầu sửa trong lượt này; đây không phải ý kiến/phê duyệt của thành viên nhóm.

“Đạt tự kiểm tra” dưới đây là quan sát/kiểm tra của bộ mockup; **không phải** phản hồi của Quốc, kết quả kiểm thử hệ thống của Nguyên/Nhân hoặc nghiệm thu của Phúc. Bản này không chạy pipeline Task 9.

## 2. Bộ ảnh để review

Ảnh là full-page từ đầu tài liệu. Tên số là chiều rộng viewport; chiều cao PNG có thể lớn hơn viewport do phần chú thích review bên ngoài chat. Chat vẫn giữ composer trong vùng nhìn đã kiểm tra.

| Trạng thái | Mobile 375px | Tablet 768px | Desktop 1440px | Quan sát thực tế |
|---|---|---|---|---|
| Ban đầu | [Ảnh](mockups/png/375-initial.png) | [Ảnh](mockups/png/768-initial.png) | [Ảnh](mockups/png/1440-initial.png) | Có lời chào, hướng dẫn và ba gợi ý; composer có label |
| Hội thoại và sản phẩm | [Ảnh](mockups/png/375-products.png) | [Ảnh](mockups/png/768-products.png) | [Ảnh](mockups/png/1440-products.png) | Tin người dùng/AI phân biệt; thẻ có placeholder ảnh và giá VND; transcript cuộn |
| Đang xử lý | [Ảnh](mockups/png/375-loading.png) | [Ảnh](mockups/png/768-loading.png) | [Ảnh](mockups/png/1440-loading.png) | Dấu chờ kèm chữ; không tạo thẻ sản phẩm tạm |
| Không có kết quả | [Ảnh](mockups/png/375-empty.png) | [Ảnh](mockups/png/768-empty.png) | [Ảnh](mockups/png/1440-empty.png) | Thông báo riêng, khác phản hồi chỉ văn bản; mapping API còn đề xuất |
| Lỗi/thử lại | [Ảnh](mockups/png/375-error.png) | [Ảnh](mockups/png/768-error.png) | [Ảnh](mockups/png/1440-error.png) | Có icon, thông báo, nút thử lại; giữ nguyên câu hỏi |
| Hỏi thêm | [Ảnh](mockups/png/375-clarify.png) | [Ảnh](mockups/png/768-clarify.png) | [Ảnh](mockups/png/1440-clarify.png) | Hỏi loại sản phẩm còn thiếu; hai gợi ý đủ lớn |
| Thiếu dữ liệu | [Ảnh](mockups/png/375-missing.png) | [Ảnh](mockups/png/768-missing.png) | [Ảnh](mockups/png/1440-missing.png) | DA0837 giữ giá thật; mô tả/màu chưa xác nhận; khung thiếu giá chưa gắn sản phẩm nằm tiếp phía dưới trên mobile |

## 3. Tiêu chí và bước kiểm tra

Mọi mục trong cột cuối hiện là **chờ review nhóm**, dù phần tự kiểm tra đã có kết quả.

| ID | Tiêu chí / trạng thái | Bước đối chiếu | Kết quả tự kiểm tra thực tế | Người review phù hợp | Trạng thái nhóm |
|---|---|---|---|---|---|
| UI-01 | Màn hình độc lập, đủ cấu phần | Mở HTML; kiểm tra header, transcript, composer và nhãn mẫu | Có đủ; không nhúng Website, không có đăng nhập/giỏ hàng/đặt hàng/thanh toán | Quốc | Chờ review |
| UI-02 | Ban đầu | Chọn `initial`; chọn một gợi ý | Hiện hướng dẫn; gợi ý điền draft để sửa trước khi gửi | Tài, Trung Tiến | Chờ review |
| UI-03 | Rỗng/whitespace | Nhập khoảng trắng rồi Enter | Không thêm tin; nút gửi bị vô hiệu; có lỗi bằng chữ | Nguyên, Nhân | Chờ review |
| UI-04 | Giới hạn nội dung | Nhập 2.001 ký tự | Không gửi; có thông báo và `aria-invalid` | Đức/Lợi, Nguyên/Nhân | Chờ review |
| UI-05 | Enter / Shift+Enter | Gửi bằng Enter; Shift+Enter để xuống dòng | Enter tạo một yêu cầu; Shift+Enter chỉ xuống dòng | Nguyên, Nhân | Chờ review |
| UI-06 | IME | Phát sự kiện composition và Enter trong kiểm tra local | Không gửi khi composing; cần thử bộ gõ/thiết bị thực sau | Nguyên, Nhân | Chờ review |
| UI-07 | Chặn gửi trùng | Enter liên tiếp khi đang xử lý | Chỉ có một lượt gửi; pending khóa nút gửi | Đức/Lợi, Nguyên/Nhân | Chờ review |
| UI-08 | Chờ xử lý | Chọn `loading`, `retry` hoặc gửi câu mới | Có chỉ báo bằng chữ và dấu chờ; ảnh render dùng reduced motion | Đức/Lợi, Quốc | Chờ review |
| UI-09 | Bản nháp mới | Gửi rồi sửa draft trước khi kết quả về | Draft sửa trong khi chờ không bị xóa khi có kết quả | Nguyên, Nhân | Chờ review |
| UI-10 | Lỗi và thử lại | Chọn `error`, bấm Thử lại | Giữ câu hỏi; sau retry có một tin người dùng với cùng ID, không nhân đôi | Đức/Lợi, Nguyên/Nhân | Chờ review |
| UI-11 | Chỉ văn bản / không kết quả | So sánh `text` và `empty` | `text` không có thẻ/thông báo rỗng; `empty` có thông báo riêng | Đức/Lợi, Quốc | Chờ review |
| UI-12 | Cần thêm thông tin | Chọn `clarify`, bấm gợi ý | Hỏi đúng loại sản phẩm; điền draft, không ép thêm màu/ngân sách/số đo | Tài, Trung Tiến, Quốc | Chờ review |
| UI-13 | Sản phẩm có nguồn | So tên/mã/giá/size với selected-products và raw snapshot | AO0839/ID2: 350.000đ; DA0837/ID18: 520.000đ; mã là baseCode, không gọi SKU | Thức, Thanh Tiến | Chờ review |
| UI-14 | Thiếu ảnh, mô tả, màu | Xem `products` và `missing` | Không tải ảnh khác; DA0837 không dùng description nhắc DA0836; màu chưa xác định | Thức, Thanh Tiến, Quốc | Chờ review |
| UI-15 | Thiếu giá | Đọc khung chờ chưa gắn sản phẩm ở `missing` | Có nhãn chưa có dữ liệu; không sửa giá sản phẩm thật, không hiển thị mặc định 0 đồng | Thức, Thanh Tiến | Chờ review |
| UI-16 | Xem thông tin | Bấm “Xem thông tin mẫu”, đóng bằng Escape | Mở dialog đúng cùng sản phẩm; trả focus về nút xem; chỉ đọc | Quốc, Nguyên/Nhân | Chờ review |
| UI-17 | Thu gọn/mở lại | Thu gọn; Enter trên launcher để mở | Giữ hội thoại và draft trong tab; focus trả đúng launcher | Nguyên, Nhân | Chờ review |
| UI-18 | Đọc tin cũ | Chọn `long`; gửi rồi cuộn lên trước khi phản hồi về | Giữ vị trí đọc; hiện “Đến phản hồi mới”; bấm để đến cuối | Nguyên, Nhân | Chờ review |
| UI-19 | Responsive / vùng bấm | Xem 13 trạng thái tại ba viewport | Không tràn ngang; composer trong khung/màn hình; nút hiển thị cao ít nhất 44px | Nguyên, Nhân, Quốc | Chờ review |
| UI-20 | Chiều cao bị co | Mô phỏng 375×450 | Composer còn nhìn thấy; chưa thay kiểm thử bàn phím ảo thực | Nguyên, Nhân | Chờ review |
| UI-21 | Nội dung an toàn | Xem lỗi, JS và các lời đáp mẫu | Không có stack trace, tool output, khóa API hoặc số liên hệ tự tạo | Đức/Lợi, Quốc | Chờ review |
| UI-22 | Ranh giới pipeline | Đọc CONTRACT_MAPPING; đối chiếu `empty`/loading/fallback | Chỉ mô phỏng UI, không suy mảng rỗng là no-result hoặc fallback là mất mạng | Đức, Lợi | Chờ xác nhận mapping |

## 4. Giới hạn và phần chưa xác minh

### Bổ sung vị trí ở mức thiết kế ngày 26/11/2026

Theo lưu ý phạm vi, không yêu cầu lập trình Frontend hoặc tích hợp Website. Đã bổ sung [thư viện thiết kế đúng vị trí ui_mockup/](../ui_mockup/index.html), [desktop SVG](../ui_mockup/desktop-placement.svg)/[PNG](../ui_mockup/desktop-placement.png) và [mobile SVG](../ui_mockup/mobile-placement.svg)/[PNG](../ui_mockup/mobile-placement.png). Bộ 21 ảnh hội thoại vẫn được dẫn tới bản chuẩn, không sao chép hoặc sửa lại.

Hai PNG mới đã được mở quan sát: nền Website là sơ đồ có nhãn; desktop chỉ rõ nút góc phải dưới/cửa sổ phía trên; mobile thể hiện trạng thái thu gọn và mở toàn màn hình. Không có tư liệu Website thật hoặc sản phẩm tự tạo được thêm vào nền. AO0839 giữ đúng tên, giá 350.000đ, size S/M/L và excerpt nguồn; ảnh chưa có được ghi rõ.

[qa/placement-observations.json](qa/placement-observations.json) ghi lần xuất hai PNG và kiểm tra thư viện ở chiều rộng 375/1440px: ảnh tải đủ, không tràn ngang; text SVG không ra ngoài artboard. Đây là kiểm tra ảnh tĩnh/trang xem thiết kế, **không phải kiểm thử Frontend tích hợp** và không được cộng vào 102 kiểm tra mockup trước đó. Hai SVG là bản chỉnh sửa được; các offset và vùng điều khiển 72px vẫn là đề xuất để Web đối chiếu sau.

Rà soát độc lập nội bộ cho phần bổ sung: [qa/PLACEMENT_REVIEW.md](qa/PLACEMENT_REVIEW.md), disposition `ship` để gửi review thiết kế; hai ảnh hợp lệ và 32 tham chiếu trong thư viện tồn tại. Đây không phải phản hồi của Quốc/Phúc hoặc xác nhận của Anh Đức.

| ID | Tiêu chí bổ sung | Bằng chứng tự kiểm tra | Người review | Trạng thái nhóm |
|---|---|---|---|---|
| UI-23 | Vị trí nút mở/cửa sổ ở mức mockup | Hai SVG/PNG và chú thích desktop/mobile; chưa nhúng Website | Quốc; Đức kiểm tra giới hạn phản hồi | Chờ review |
| UI-24 | Đường dẫn bàn giao thiết kế | Gallery tại `docs/task9/ui_mockup/`, đã dẫn từ `04_ui_design.md` | Phúc, Nguyên/Nhân | Chờ review |

- Chưa chạy iOS/Android thật, bàn phím ảo thật, phần cứng safe area hoặc trình đọc màn hình. Chưa có kết luận WCAG đầy đủ/cross-browser; label, focus và tín hiệu chữ mới được kiểm tra ở phạm vi mockup.
- Script phát sự kiện IME để kiểm tra nhánh xử lý; chưa đủ chứng minh mọi bộ gõ ngoài thực tế.
- Không gọi AI Service/gateway: chưa kiểm tra dữ liệu phản hồi thật, timeout/idempotency Backend, `need_backend_data` → kết quả cuối hoặc chất lượng tư vấn.
- Chưa có brand book duyệt, kịch bản/tiêu chí Task 9 riêng được xác nhận, ảnh đúng mã và báo cáo chất lượng dữ liệu mới. Các phụ thuộc có người tiếp nhận trong [INPUTS.md](INPUTS.md).
- Bộ quét thiết kế chạy chế độ regex suy giảm vì thiếu parser; có cảnh báo font Open Sans. Giữ font kế thừa của giao diện tác vụ; không dùng kết quả quét làm chứng nhận tương phản/khả năng truy cập.

## 5. Ghi nhận phản hồi thực tế

**Chưa nhận phản hồi của nhóm trong lần bàn giao này.** Không tạo hàng phản hồi giả hoặc tự đánh dấu “đã sửa theo review”. Khi có phản hồi, thêm một hàng có: ngày giờ UTC+7, người gửi, trích ý kiến, UI-ID/state/ảnh liên quan, ưu tiên, quyết định sửa, file đã đổi, bằng chứng kiểm tra lại và trạng thái (đã có phản hồi / đang sửa / đã sửa — chờ xác nhận).

Nội dung nhờ review để Phát tự gửi nằm ở [HANDOFF.md](HANDOFF.md). Nguyễn Thị Hồng Phúc tiếp nhận danh sách đầu ra và phụ thuộc; quyền nghiệm thu giữ theo phân công của nhóm.

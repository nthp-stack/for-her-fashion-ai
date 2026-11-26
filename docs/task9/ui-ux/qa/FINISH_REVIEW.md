# Finish review UI/UX Task 9

**Disposition: `ship` — trong phạm vi bộ mockup sẵn sàng để nhóm review.**

**Ngày:** 26/11/2026 (UTC+7). **Loại:** preflight nội bộ do agent độc lập thực hiện. Đây không phải review/phê duyệt của Trần Phú Quốc, Nguyễn Thị Hồng Phúc hoặc nhóm; không xác nhận nghiệm thu hay hoàn thành toàn Task 9.

## 1. Phạm vi và tính hợp lệ của ảnh

Đã đọc `UI_SPEC.md`, `HANDOFF.md`, `INPUTS.md`, `CONTRACT_MAPPING.md`, `sources/DATA_TRACEABILITY.md` và bốn file HTML/CSS/JS của mockup. Đối tượng review là màn hình thử nghiệm UI/UX có dữ liệu cục bộ; không phải ứng dụng AI hay giao diện đã tích hợp.

Đã mở và kiểm tra trực tiếp **đủ 21 PNG** trong `mockups/png/`:

| Chiều rộng | Các trạng thái đã mở |
|---|---|
| 375px | `375-{initial,products,loading,empty,error,clarify,missing}.png` |
| 768px | `768-{initial,products,loading,empty,error,clarify,missing}.png` |
| 1440px | `1440-{initial,products,loading,empty,error,clarify,missing}.png` |

Ảnh đúng trạng thái ghi trong tên/bộ chọn, bắt đầu từ đầu trang, không có vùng đen/trắng do lỗi chụp, chữ tải dở hoặc thành phần bị giữ ẩn bởi hiệu ứng vào trang. Script dùng full-page và reduced motion. Phần thẻ sản phẩm tiếp tục dưới đáy transcript trong ảnh `products` là vùng cuộn có chủ đích; composer vẫn nhìn thấy, không phải ảnh chụp thiếu trang. Không cần recapture.

## 2. Độ trung thành và craft floor

Render giữ đúng hướng kế thừa Task 8.2 được giao: đỏ/trắng, chữ tối, khung tối đa 560px ở desktop/tablet và một cột trên mobile. Thứ bậc header → hội thoại → sản phẩm → composer rõ; thẻ sản phẩm là các hàng có đường phân cách, không chất nhiều lớp card. Chữ nội dung 16px và khoảng cách đủ đọc ở cả ba chiều rộng. Nút có icon SVG đồng bộ; trạng thái loading có chữ, lỗi có chữ/icon và đường thử lại. Không có thay thế nhận diện, hình ảnh sản phẩm hoặc nội dung bán hàng tự tạo.

Các ảnh `products`/`missing` khớp quy tắc nguồn: AO0839 giá 350.000 ₫; DA0837 giá 520.000 ₫, mô tả chờ xác nhận và màu chưa xác định; không hiển thị tồn kho. Ảnh thiếu được thể hiện bằng “Chưa có ảnh”. Khung chờ thiếu giá không bị gắn vào một sản phẩm thật.

Không có approved comp/QUALITY BAR để so sánh pixel; đây là refinement trong hệ giao diện đã có. Detector chỉ chạy chế độ regex suy giảm, báo một cảnh báo Open Sans. Giữ font stack sẵn có là lựa chọn phù hợp với phạm vi Operate/kế thừa, không phải lỗi cần đổi font. Kết quả detector không chứng minh đạt toàn bộ craft floor hoặc contrast.

## 3. UX, accessibility và responsive

Ảnh cho thấy không tràn ngang ở 375/768/1440px; composer và nút đóng còn trong vùng nhìn. Trên 375px, tên/màu xuống dòng tự nhiên, gợi ý hỏi thêm tách thành hai hàng; lỗi không đẩy composer ra khỏi màn hình. `empty` giải thích cách tiếp tục; `clarify` chỉ hỏi loại sản phẩm còn thiếu. Nhãn dữ liệu mẫu/lời thoại đề xuất luôn có trong khung chat.

Source có label thật cho textarea, tên truy cập cho nút icon, thông báo ngắn qua vùng live, focus-visible, reduced motion, kiểm tra IME, khóa gửi khi pending, retry không thêm tin người dùng và cơ chế giữ vị trí khi đọc tin cũ. Modal dùng dialog chuẩn, có nút đóng và trả focus về nút mở. Các hành động sản phẩm chỉ đọc cùng bản ghi mẫu, không dẫn tới mua hàng.

`qa/observations.json` báo 102 kiểm tra local đạt, không page error/HTTP request; đây là bằng chứng hỗ trợ hành vi, không được dùng thay phán đoán thị giác. Reviewer này không mở browser hoặc chạy lại tương tác. Chưa kiểm chứng trình đọc màn hình, bàn phím ảo/thiết bị thật, zoom và contrast bằng computed styles. Sáu trạng thái còn lại có trong source/ma trận nhưng không nằm trong bảy trạng thái ảnh được yêu cầu. Các giới hạn này không bị nâng thành kết luận accessibility hoặc kiểm thử AI đạt.

## 4. Phát hiện vật chất

| Mức độ | Phát hiện | Bằng chứng | Việc cần sửa trước bàn giao review |
|---|---|---|---|
| — | Không phát hiện lỗi vật chất buộc sửa trong phạm vi được review | 21 ảnh nêu trên; `mockups/index.html`, `mockup.css`, `mockup.js`, `products.js`; quy tắc dữ liệu trong `sources/DATA_TRACEABILITY.md` | Không có |

Các phụ thuộc đã ghi về ảnh, mâu thuẫn dữ liệu DA0837, contract gateway/no-results và copy chưa được duyệt vẫn thuộc danh sách chờ nhóm xác nhận; verdict này không giải quyết thay các phụ thuộc đó.

## 5. Disposition cuối

**`ship`** bộ mockup và tài liệu hiện tại để Phát bàn giao review nội bộ theo mốc **27/11/2026 18:00 UTC+7**. Không có yêu cầu fix/rebuild/recapture từ vòng review độc lập này. Giữ nguyên nhãn đề xuất và trạng thái chờ review nhóm; mốc **28/11/2026 22:00 UTC+7** là lịch chốt, không phải bằng chứng đã được chấp nhận.

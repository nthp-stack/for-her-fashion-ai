---
name: "For Her · Tư vấn sản phẩm & kích cỡ"
description: "Ghi nhận giao diện Task 10 đã dựng bằng mã, mở rộng Task 8.2–9; phương án chờ nhóm xác nhận."
colors:
  accent: "#aa1e1e"
  accent-hover: "#851717"
  action: "#951d1d"
  ink: "#252020"
  muted: "#6d6169"
  surface: "#fff"
  page: "#f6f4f1"
  line: "#e6dfe3"
  field-border: "#b9a5b1"
  wash: "#fcf5f5"
  error: "#88371f"
  evidence: "#315b3d"
  stale-ink: "#80501d"
  stale-background: "#faf2e7"
  stale-border: "#ead5b6"
typography:
  headline:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "28px"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.5px"
  title:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.6
  caption:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  control: "7px"
  mobile-panel: "10px"
  panel: "12px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
  page: "32px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "11px 16px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.action}"
    rounded: "{rounded.control}"
    padding: "11px 16px"
  field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "10px 12px"
  panel:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "24px"
---

# Design System: For Her · Tư vấn sản phẩm & kích cỡ

## Overview

Tài liệu ghi nhận giao diện hiện có trong [styles.css](src/styles.css), [components.tsx](src/components.tsx) và [ConsultationPanel.tsx](src/ConsultationPanel.tsx). Đây là phần mở rộng bằng mã của Task 8.2–9, kế thừa hướng đỏ/trắng và chữ tối từ [Task 9](../task9/ui-ux/DESIGN.md). Không có comp đã duyệt; hướng thương hiệu và bố cục hiện tại là phương án chờ nhóm xác nhận.

Giao diện dùng biểu mẫu sản phẩm/số đo và vùng kết quả riêng, kèm thông tin đã xác nhận và hội thoại trong phiên. Nhãn dữ liệu mẫu, nguồn phản hồi và trạng thái thiếu căn cứ luôn là một phần của nội dung đã dựng. Tài liệu mô tả mã, không xác nhận nghiệm thu nhóm hoặc toàn bộ tiêu chí accessibility.

## Colors

Đỏ là màu hành động, trên nền trắng và nền trang ngả ấm. Frontmatter giữ các màu tái sử dụng; mã CSS vẫn là nguồn đầy đủ cho màu phụ.

- **Primary:** `accent` cho CTA, radio và dấu chờ; `accent-hover` cho hover CTA; `action` cho hành động phụ, focus và size tham khảo.
- **Neutral:** `ink` cho nội dung; `muted` cho giải thích; `page` bao ngoài; `surface` cho form/kết quả; `line` chia vùng; `field-border` cho điều khiển; `wash` cho hover nút phụ.
- **State:** `error` đi cùng chữ/icon lỗi; `evidence` cho nhãn có căn cứ trong bảng mẫu. Bộ `stale-*` phân biệt kết quả thuộc thông tin trước, có lời giải thích rõ bên cạnh màu.

## Typography

Nội dung dùng stack cục bộ `"Open Sans", "Segoe UI", Arial, sans-serif`; không có tải font mạng hoặc `@font-face`. Open Sans chỉ được dùng nếu máy có sẵn. Georgia/Times New Roman chỉ dành cho chữ thương hiệu “For Her” (29px/1.2, letter-spacing −1px), không áp dụng cho tiêu đề hay nội dung.

H1 dùng vai trò headline; tiêu đề vùng dùng title. Nhãn form 14px/600, nội dung thường 16px; trường nhập 16px/1.5. Caption 13px, ghi nguồn 12px. Phản hồi chính dùng 16px/1.75 và giới hạn 68ch; hội thoại phụ dùng 14px/1.7. Size được nhấn ở 56px/1.15, weight 500; đây là kiểu hiển thị kết quả, không phải thang tiêu đề chung. Số đo trong bản tóm tắt và giá sản phẩm dùng tabular numerals.

## Layout

Header và main có bề rộng tối đa 1248px. Main desktop đệm 32px hai bên/trên, 24px dưới. Từ 1024px, grid có hai cột `minmax(0,1fr)` và `minmax(0,1.1fr)`, gap 24px: form bên trái, kết quả bên phải. Cột kết quả dùng `position:sticky; top:24px`; trang vẫn cuộn tự nhiên, không khóa toàn bộ form/kết quả vào một viewport cố định.

Từ 640–1023px, bố cục một cột và main tối đa 720px. Đến 639px, main đệm `24px 16px max(24px, env(safe-area-inset-bottom))`; vùng nội dung đệm 20px 16px thay cho 24px. H1 giảm còn 24px, tiêu đề vùng 17px, brand 25px và ẩn chữ FASHION. Form luôn trước kết quả; số đo chuyển từ hai cột sang một cột, trường đơn luôn chiếm cả hàng. Nhịp phổ biến là 8/12/16/20/24px; intro cách grid 28px desktop, 22px mobile.

Hội thoại có vùng cuộn riêng, cao tối thiểu 130px, tối đa 280px desktop/300px mobile; dùng `overscroll-behavior:contain` và tắt overflow anchoring. Hook kế thừa chỉ cuộn transcript: tiếp tục theo tin mới khi cách đáy dưới 56px, giữ vị trí khi đọc tin cũ, và theo đáy lại khi gửi/thử lại. Nút tròn 44px đưa đến tin mới nhất và trả focus cho transcript. Bảng tham khảo có wrapper `overflow:auto`; văn bản dài trong phản hồi, hội thoại và tóm tắt được phép ngắt dòng.

## Elevation & Depth

Form và kết quả phẳng: nền trắng, viền 1px, không bóng. Tóm tắt/hội thoại dùng khoảng cách và đường phân chia. Bóng duy nhất trong các thành phần đang hiển thị là nút đến tin mới: `0 3px 12px #392b351a`. Trạng thái cũ dùng nền cảnh báo nhẹ, không nâng cả thẻ kết quả.

Ba chấm chờ nhấp opacity trong 1.2s, lệch nhau 0.15s. `prefers-reduced-motion:reduce` tắt animation/transition và dùng cuộn tức thì. Không có chuyển động trang trí khác trong CSS hiện tại.

## Shapes

Điều khiển bo 7px; form và kết quả bo 12px desktop, 10px mobile. Ảnh/placeholder sản phẩm kế thừa bo 6px. Tin người dùng có góc `10px 10px 3px 10px`, nền `#f9eeee`; tin trợ lý nằm trên nền trang. Nút đến tin mới là hình tròn. Các ranh giới nội dung chủ yếu dùng viền mảnh thay cho nhiều thẻ lồng nhau.

## Components

- **Nút:** CTA chính rộng hết form, min-height 44px, chữ 14px/1.5/600. Nút phụ nền trắng, viền `#cbb9bd`; hover nền wash, viền action. Hành động dạng chữ có gạch dưới và padding 6px 0. Disabled dùng opacity 0.52. Nút xem sản phẩm kế thừa `ProductCardBlock`, padding 10px 14px và min-height 44px.
- **Focus và điều hướng:** button, link, input, textarea, select, summary và phần tử có tabindex dùng outline 3px màu action, offset 3px khi `:focus-visible`. Skip link xuất hiện khi focus. Validation đưa focus đến trường lỗi đầu tiên; nhận phản hồi đưa focus đến tiêu đề kết quả mà không tự cuộn trang. Nút “Đến kết quả” chủ động focus và cuộn đến tiêu đề, chừa 24px phía trên; nút sửa đưa focus về số đo đầu tiên hoặc bộ chọn sản phẩm.
- **Trường nhập:** min-height 46px, nền trắng, viền 1px, padding 10px 12px; textarea được kéo dọc đến max-height 220px. Nhãn thật ở trên, chữ “Bắt buộc”/“Tùy chọn” và trạng thái `aria-required` theo sản phẩm/ngữ cảnh. Trong lượt tìm kiếm không có kết quả, bộ chọn sản phẩm trở thành tùy chọn để tư vấn tiếp. Số đo hiện `(cm)` trong nhãn và hậu tố cm trong ô; chỉ nhập số nguyên, không nhập đơn vị. Lỗi dùng viền error, chữ giải thích, `aria-invalid` và liên kết mô tả. Hậu tố đơn vị không nhận tương tác.
- **Sản phẩm/bảng:** tái sử dụng `ProductCardBlock` của Task 8.2 và chỉnh ảnh thành 92×126px desktop, 72×104px mobile. Chưa có ảnh cục bộ nên hiển thị placeholder, không thay bằng ảnh mẫu khác. Nút xem mở thông tin tham chiếu tại chỗ; bảng số đo nằm trong disclosure có caption và tiêu đề hàng/cột. Nội dung phân biệt số đo sản phẩm với giới hạn số đo cơ thể.
- **Kết quả:** trạng thái ban đầu, loading, lỗi/thử lại, cần thêm thông tin, không có sản phẩm, ngoài phạm vi và chưa đủ dữ liệu dùng cùng vùng kết quả. Chỉ phản hồi có size mới hiện chữ size lớn. Kết quả cũ vẫn được nhận diện là thông tin trước, có cảnh báo cần tư vấn lại và size chuyển sang màu phụ. Sửa dữ liệu khi đang chờ hủy lượt chờ; xác nhận lại mới nhận kết quả cho bộ thông tin mới.
- **Tóm tắt/hội thoại:** tóm tắt phản ánh bộ dữ liệu đã gửi, không tự thay bằng bản đang chỉnh. Hội thoại phụ chỉ xuất hiện sau lượt gửi, phân biệt người dùng/trợ lý bằng nhãn và vị trí. Live status riêng thông báo thay đổi; transcript dùng `aria-live="off"` để tránh đọc lặp toàn bộ.
- **Điều khiển review:** bộ chọn tình huống và reset nằm ngoài giao diện khách hàng, có nhãn rõ. Nguồn phản hồi là dữ liệu ghi lại; trạng thái lỗi và độ trễ là mô phỏng, không trình bày như kết nối AI trực tiếp.

## Do's and Don'ts

- **Do** giữ màu đỏ/trắng, nền ngả ấm và font cục bộ kế thừa; giới hạn Georgia ở brand.
- **Do** giữ nhãn đơn vị, bắt buộc/tùy chọn, lỗi có chữ, focus nhìn thấy và đường quay lại phần nhập.
- **Do** phân biệt dữ liệu đang sửa, bộ thông tin đã xác nhận và kết quả trước; giữ ghi nguồn và giới hạn của dữ liệu mẫu.
- **Don't** suy ra size khi thiếu căn cứ, dùng bảng số đo áo như quy tắc vừa cơ thể hoặc bổ sung ảnh/thuộc tính chưa có nguồn.
- **Don't** coi hướng này là brandbook đã duyệt, comp được chấp thuận, nghiệm thu nhóm hay chứng nhận accessibility đầy đủ.
- **Don't** mở rộng bản thử sang website bán hàng, CRM, tài khoản, giỏ hàng, đơn hàng hoặc thanh toán.

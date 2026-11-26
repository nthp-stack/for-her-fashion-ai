---
name: "For Her · Task 9 mockup"
description: "Ghi nhận giao diện thử nghiệm UI/UX hiện có; phương án đề xuất để nhóm review."
colors:
  accent: "#aa1e1e"
  accent-deep: "#851717"
  action-text: "#951d1d"
  ink: "#252020"
  muted: "#6d6169"
  line: "#e6dfe3"
  wash: "#fcf5f5"
  surface: "#fff"
  error: "#88371f"
  review-background: "#f6f4f1"
typography:
  body:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
  title:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "18px"
    fontWeight: 600
    lineHeight: 1.35
  label:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.5
  caption:
    fontFamily: '"Open Sans", "Segoe UI", Arial, sans-serif'
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  control: "7px"
  composer: "10px"
  message: "12px"
  panel: "16px"
  chip: "24px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
components:
  send-button:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    width: "44px"
    height: "44px"
  send-button-hover:
    backgroundColor: "{colors.accent-deep}"
  secondary-button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.action-text}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "10px 14px"
  composer-field:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.composer}"
    padding: "7px"
---

# Design System: For Her · Task 9 mockup

## Overview

Tài liệu mô tả CSS đã xây dựng tại [mockups/mockup.css](mockups/mockup.css), chỉ áp dụng cho bộ mockup Task 9 của Phát. Hướng đỏ/trắng và chữ tối kế thừa Task 8.2; cách trình bày và lời thoại hiện tại đều là đề xuất chờ nhóm review, chưa phải nhận diện thương hiệu được duyệt.

Ưu tiên thao tác và khả năng đọc: một luồng hội thoại, tên người gửi rõ, sản phẩm xếp dọc, composer luôn có chỗ riêng. [UI_SPEC.md](UI_SPEC.md) giữ phạm vi, ma trận 13 trạng thái và quy tắc nội dung; [HANDOFF.md](HANDOFF.md) giữ hướng bàn giao. Tài liệu này không thay các đặc tả đó.

## Colors

Màu chính là đỏ kế thừa; nền trắng và các tông nhạt hỗ trợ phân vùng.

- **Primary:** `accent` cho nút gửi, mở chat và đến phản hồi mới; `accent-deep` cho hover nút gửi; `action-text` cho hành động dạng chữ, giá và focus.
- **Neutral:** `ink` cho nội dung chính; `muted` cho giải thích; `surface` cho panel; `line` cho đường phân cách; `wash` cho nhãn dữ liệu mẫu và hover; `review-background` cho trang review.
- **State:** `error` cho lỗi và validation, luôn đi cùng chữ hoặc icon. Nền tin người dùng là tông đỏ nhạt, không dùng đỏ đặc cho đoạn văn dài.

## Typography

Font stack ở frontmatter dùng font có sẵn; mockup không tải font ngoài. Chữ nội dung hội thoại dùng vai trò body; ô nhập cũng dùng cỡ body với line-height (24px). Chữ phụ của thẻ sản phẩm dùng cỡ label với trọng lượng thường; giá dùng cỡ title. Header trên mobile giảm còn (17px). Nhãn trạng thái/nguồn dùng caption; một số nhãn hỗ trợ trên mobile giảm còn (11px).

Tên thương hiệu ở trang review dùng Georgia, “Times New Roman”, serif (29px); đây là phần trình bày review, không phải font chung của chat.

## Layout

Desktop từ (1100px): trang review là hai cột trong container tối đa (1220px), gap (68px); cột chat tối đa (560px). Panel có `height:min(820px,calc(100dvh - 150px))` và `min-height:420px`. Header/composer giữ trong bố cục flex; chỉ transcript cuộn. Nội dung tin nhắn cách nhau (22px), lề transcript (22px 20px).

Tablet (640–1099px): một cột, chat tối đa (560px), chiều cao `calc(100dvh - 190px)`, tối thiểu (400px). Mobile đến (639px): panel chiếm phần còn lại dưới thanh review, bỏ viền/bo góc/bóng; lề transcript (20px 16px). Composer tính safe-area phía dưới và chiều cao nhìn thấy theo `visualViewport`. Chế độ mobile thấp đến (580px) thu gọn header và phần trợ giúp. Đây là hành vi mã hiện có; thiết bị thật còn cần kiểm chứng theo checklist.

Bổ sung design-only tại [sơ đồ vị trí](../ui_mockup/index.html): nền Website chỉ là sơ đồ minh họa, không phải Website thật. [Desktop](../ui_mockup/desktop-placement.png) đề xuất launcher cao (52px), minh họa rộng (212px), cách phải/dưới (24px); panel rộng (440px), cách phải (24px), cách dưới (96px), cao tối đa (740px). [Mobile](../ui_mockup/mobile-placement.png) minh họa hai khung (375×812px): launcher (52×52px), cách phải (16px), cách dưới (88px) để tránh vùng điều khiển dưới cao (72px) trong sơ đồ; mở chat toàn màn hình. Các thông số đề xuất kế thừa Task 8.2 này chờ nhóm Web đối chiếu; không đổi khung độc lập (560px) ở trên, không tạo yêu cầu triển khai Frontend/tích hợp hoặc xác nhận đã được nhóm duyệt.

## Elevation & Depth

Transcript và các hàng sản phẩm dùng nền/đường phân cách, không tạo một hộp nổi cho từng sản phẩm. Bóng chỉ phân biệt panel, nút đến tin mới, launcher và dialog; giá trị chính xác nằm trong [DESIGN.tokens.json](DESIGN.tokens.json). Panel mobile không có bóng. Dialog có backdrop tối để phân biệt vùng tương tác.

## Shapes

Điều khiển có góc mềm; composer và panel dùng mức bo lớn hơn. Tin người dùng có một góc dưới phải nhỏ (3px) để phân biệt hướng hội thoại. Hàng sản phẩm dùng đường trên và khoảng đệm thay cho khung bao; ảnh thiếu có placeholder bo nhẹ (6px). Dialog bo (12px), chip hỏi thêm dùng dạng pill. Không suy từ các hình dạng này thành quy tắc nhận diện toàn hệ thống.

## Components

- **Nút:** mục tiêu tương tác tối thiểu (44px); nút icon (44×44px), launcher cao tối thiểu (52px). Secondary có viền mảnh, hover nền wash. Focus-visible dùng outline (3px), offset (3px), màu action-text. Nút gửi bị vô hiệu có opacity (0,5).
- **Composer:** nhãn thật bên trên; viền focus đổi màu và thêm vòng (1px). Textarea tăng đến (120px), giữ cỡ chữ body; thông báo validation nằm dưới. Quy tắc gửi, IME và giới hạn nội dung ở UI_SPEC.
- **Hội thoại/trạng thái:** người dùng căn phải, trợ lý căn trái trên nền trắng; trạng thái chờ có nhãn chữ và ba chấm. Chuyển động chỉ nhấp opacity (1,2s); reduced motion tắt animation.
- **Sản phẩm:** hàng ảnh–nội dung theo chiều ngang, gap (16px), mobile (12px). Placeholder desktop (88×120px), mobile (72×104px); dialog mobile xếp ảnh phía trên. Nút xem chỉ mở cùng bản ghi mẫu tại chỗ. Không bổ sung ảnh hoặc trường bán hàng để lấp chỗ trống; quy tắc nguồn ở [sources/DATA_TRACEABILITY.md](sources/DATA_TRACEABILITY.md).
- **Thanh review:** bộ chọn trạng thái nằm ngoài panel; không chuyển thành navigation của giao diện khách hàng.

## Do's and Don'ts

- **Do** giữ một cột sản phẩm và thứ bậc hội thoại → sản phẩm → composer.
- **Do** giữ nhãn dữ liệu mẫu/lời thoại đề xuất trong panel và focus nhìn thấy.
- **Do** đối chiếu CSS khi triển khai; frontmatter chỉ giữ token tái sử dụng, không liệt kê mọi màu phụ một lần.
- **Don't** coi tài liệu này là brandbook, phê duyệt của nhóm hoặc bằng chứng kiểm thử pipeline.
- **Don't** mở rộng mockup sang API, Website, CRM, tài khoản, giỏ hàng, đơn hàng hay thanh toán.

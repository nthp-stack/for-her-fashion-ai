# Source riêng của chatbot For Her

Người bàn giao: **Nguyễn Đặng Xuân Phát**, Task 8.2. Ngày: **22/11/2026**.

Gói này chỉ chứa widget hội thoại AI và các phần cần để tích hợp vào website. Đã tách khỏi trang thời trang minh họa, iframe forhershop.vn, toolbar chọn kịch bản, khoảng trống 480px của wrapper và popup chi tiết sản phẩm của bản thử. Không sửa hoặc triển khai lên website thật.

## Thành phần

```text
src/
├── index.ts                       Public exports
├── ForHerChatbot.tsx               Mở đóng, breakpoint, portal và inert nền mobile
├── components/
│   ├── SalesAssistantWidget.tsx    Launcher, panel, hội thoại, thẻ, lỗi, composer
│   └── MockDataContext.ts          Nhãn dữ liệu giả lập hoặc dữ liệu đã kết nối
├── chat/useChat.ts                Phiên trong memory, gửi, retry và AbortSignal
├── types/chat.ts                  Kiểu domain và contract API đề xuất
├── mock/index.ts                  Adapter giả lập riêng, không gọi AI hoặc HTTP
├── assets/                        Ba SVG minh họa cho mock
└── styles.css                     CSS chatbot với namespace fh-chatbot
dist/                             Bundle ESM, CSS, TypeScript declarations đã build
examples/MinimalUsage.tsx          Cách nhúng component vào ứng dụng React hiện có
INTEGRATION.md                    Props, callback, API và lưu ý khi nhúng
VERIFICATION.md                   Kết quả kiểm tra riêng của bản tách
```

Các component UI con hiện cùng một file; không cần tách mỗi component thành file để dùng gói này. Icon là SVG inline, không cần thư viện icon. Gói không có trang chủ, index.html, dev server hoặc giao diện bản thử riêng.

## Dùng trong ứng dụng React hiện có

Yêu cầu React/React DOM **19.x**; build source cần Node **>=22.12.0**. Đây là phiên bản phù hợp prototype hiện có; chưa kiểm React 18. Từ project Web, cài package bằng đường dẫn tới thư mục đã giải nén, ví dụ:

```powershell
npm install ../chatbot-source
```

Sau đó thêm vào app shell một lần:

```tsx
import { useMemo } from 'react'
import { ForHerChatbot } from '@for-her/ai-sales-assistant'
import { createMockAdapter } from '@for-her/ai-sales-assistant/mock'
import '@for-her/ai-sales-assistant/style.css'

export function Chatbot() {
  const adapter = useMemo(() => createMockAdapter(() => 'auto', () => 650), [])

  return <ForHerChatbot
    adapter={adapter}
    onViewProduct={product => {
      // Thay bằng callback/router sản phẩm của Website.
      console.info('Sản phẩm được chọn', product.id)
    }}
  />
}
```

Callback mẫu trên chỉ minh họa API tích hợp, chưa mở trang sản phẩm. Nhóm Web phải nối `onViewProduct` với router hoặc hành động chi tiết thật. Component không tự tạo URL, thêm giỏ hàng hay đặt hàng. Callback nhận đúng object của thẻ vừa bấm, tránh lấy dữ liệu cũ khi ID xuất hiện nhiều lần.

Nếu muốn sửa trực tiếp source, copy toàn bộ `src/` vào project Web rồi import `ForHerChatbot` và `styles.css` theo đường dẫn mới. Với Vite, giữ khai báo `vite/client` để TypeScript nhận SVG; nếu dùng bundler khác, cấu hình loader SVG tương ứng. Không copy stylesheet của demo cũ.

## Build lại

Trong thư mục này:

```powershell
npm.cmd ci
npm.cmd run build
```

Lệnh build kiểm TypeScript, tạo ESM/CSS và khai báo kiểu vào `dist/`. React và React DOM là peer dependencies, không đóng lại một bản React bên trong widget. ZIP đã kèm `dist/`, nhưng không kèm `node_modules`; máy khác cần cài dependency khi sửa/build source.

## Dữ liệu giả lập

Mock adapter là entry riêng `@for-her/ai-sales-assistant/mock`; không import nó thì bundle ứng dụng không cần dùng mock. Ảnh SVG được bundle thành data URL, không phụ thuộc `/assets/` của website và không tải ảnh từ forhershop.vn.

Các kịch bản: `auto`, `products`, `single`, `text_only`, `empty`, `product_error`, `network_error`, `timeout`, `partial`, `long_reply`, `fallback`, `slow`. Đổi giá trị callback truyền vào `createMockAdapter` trước khi gửi lượt mới để thử. Retry giữ scenario của request cũ. Network/timeout lỗi lần đầu, retry cùng ID trả kết quả. `partial` cố ý có ảnh hỏng để kiểm placeholder.

Toàn bộ sản phẩm, giá và phản hồi của mock là dữ liệu minh họa. `dataMode="mock"` là mặc định và giữ nhãn công khai. Chỉ dùng `dataMode="connected"` sau khi thay adapter bằng Backend cung cấp dữ liệu xác thực; prop này chỉ đổi nhãn, không tạo kết nối hay xác nhận dữ liệu.

## Thiết kế và phạm vi

- Giữ hướng đỏ/trắng của bản thử For Her, chưa thay thế quyết định duyệt thương hiệu chính thức.
- CSS chỉ áp dụng dưới `.fh-chatbot`, không có Tailwind Preflight, reset `body` hay quy tắc đổi giao diện host. Các utility nhỏ trước đây dùng Tailwind đã được khai báo cục bộ; project dùng Tailwind có thể nhúng mà không cần sửa config Tailwind.
- Desktop/tablet là panel nổi; mobile dưới 640px mở toàn màn hình, khóa cuộn và làm nền inert. Không còn hành vi thu chiều rộng website để dành chỗ cho iframe.
- Đóng/mở giữ hội thoại và draft trong memory của trang. Reload hoặc unmount xóa phiên; chưa có lưu dài hạn hoặc đồng bộ tài khoản.
- Chưa kết nối Backend, AI model hoặc catalog thật. Contract FE → NestJS vẫn là đề xuất. Không đặt API key AI hoặc WooCommerce secret trong trình duyệt.

Xem [INTEGRATION.md](INTEGRATION.md) trước khi tích hợp Task 13 và [VERIFICATION.md](VERIFICATION.md) cho bằng chứng của bản tách.

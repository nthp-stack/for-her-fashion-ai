# Chatbot For Her — source riêng v0.2.0

Nguyễn Đặng Xuân Phát · AI Frontend · Task 8.2 · cập nhật **23/11/2026** theo review Trần Phú Quốc.

Gói React/TypeScript này chỉ chứa chatbot, các kiểu dữ liệu, adapter và mock. Không kèm trang thời trang thử, iframe website, màn hình chọn kịch bản hoặc Backend. Bản v0.1.0 được giữ riêng để đối chiếu.

## Đã bổ sung

- Đủ 7 `ui_components`: sản phẩm, kết quả size, form số đo, đơn nháp, nguồn chính sách, gợi ý nhanh và chuyển nhân viên.
- Adapter nhận đúng tên trường snake_case của Task 8, kiểm dữ liệu và URL trước khi render.
- `need_backend_data` hiển thị lời tạm và ba chấm; phản hồi cuối thay cùng tin nhắn. Browser không thực hiện tool của AI.
- Form điền sẵn số đo, gửi thành câu tiếng Việt; quick replies ở chân panel gửi bằng một chạm.
- Modal bảng size và hỗ trợ, trạng thái lỗi/thử lại, đồng hồ theo thời điểm hết hạn, chống xác nhận trùng theo mã đơn trong cùng phiên.
- Desktop panel nổi, mobile toàn màn hình, composer theo visual viewport; giữ hội thoại trong memory khi đóng/mở lại.

Hotline/Zalo, API đặt hàng và dữ liệu bảng size thật **chưa được cung cấp**. Theo yêu cầu của Phát, các thao tác này có mẫu mô phỏng để thử UI. Chưa tạo đơn, giữ hàng hoặc chuyển nhân viên thật.

## Nhúng vào ứng dụng React

Yêu cầu **React/React DOM 19.x**. Build source cần Node **>=22.12.0**. ZIP có sẵn `dist/`, không có `node_modules`.

Từ project Web:

```powershell
npm install ../chatbot-source
```

```tsx
import { useMemo } from 'react'
import { ForHerChatbot, type ProductSuggestion } from '@for-her/ai-sales-assistant'
import { createTask8MockAdapter, createMockActions } from '@for-her/ai-sales-assistant/mock'
import '@for-her/ai-sales-assistant/style.css'

export function WebsiteAssistant({ onViewProduct }: {
  onViewProduct: (product: ProductSuggestion) => void
}) {
  const adapter = useMemo(() => createTask8MockAdapter(), [])
  const actions = useMemo(() => createMockActions(), [])
  return <ForHerChatbot adapter={adapter} actions={actions}
    onViewProduct={onViewProduct} dataMode="mock" />
}
```

Host phải nối `onViewProduct` với router hoặc modal sản phẩm thật. Gói không tạo liên kết sản phẩm giả. Mount một widget trong app shell. Khi host mở modal sản phẩm trên mobile, phối hợp với vùng nền inert/modal manager; trang review cục bộ có ví dụ portal cùng widget.

## Build source

```powershell
npm.cmd ci
npm.cmd run build
npm.cmd run typecheck:examples
npm.cmd run test:contract
```

Build xuất ESM, CSS và declarations vào `dist/`. Cần copy **toàn bộ dist**, gồm shared chunks; React/React DOM được external. CSS dùng namespace `.fh-chatbot`, Tailwind **4.3.5** với prefix `fh:`, không nạp Preflight; Lucide **1.77.0** được tree-shake vào bundle. Khi dùng dist, host không cần thêm Tailwind plugin. Khi copy source để tự build, giữ plugin `@tailwindcss/vite` hoặc tích hợp pipeline Tailwind tương đương.

## Dữ liệu mô phỏng và cách thử

`createTask8MockAdapter(getScenario?, getDelay?)` dùng envelope Task 8 thực tế với fixture giả. `TASK8_SCENARIOS` cung cấp các giá trị: `auto`, `all_components`, `measurement`, `backend_size`, `order`, `order_expired`, `order_no_expiry`, `policy`, `handoff`, `fallback`, `network_error`, `partial`.

- `auto`: hỏi “Tư vấn size” → bổ sung cân nặng và một vòng → chờ tra cứu → xem size mẫu M. Không phải NLU hay quy tắc tư vấn thật.
- `all_components`: thử đủ 7 loại khối trong một phản hồi.
- `network_error`: lần đầu lỗi, retry cùng request ID thành công.
- `order` + `createMockActions({ failOrderOnce: true })`: thử lỗi xác nhận rồi thử lại; không tạo đơn thật.
- `order_expired` / `order_no_expiry`: khóa xác nhận khi hết hạn hoặc chưa có thời điểm được xác nhận.
- `handoff` + `createMockActions({ failHandoffOnce: true })`: thử tiếp nhận mẫu, lỗi và retry; không có kênh liên hệ giả.
- `partial`: giá/ảnh/thuộc tính thiếu không bị suy thành giá 0 hay hết hàng.

Entry mock cũ `createMockAdapter` và 12 kịch bản v0.1 vẫn được giữ để tương thích. Mock là entry riêng, không import thì không đưa fixture vào ứng dụng. Các SVG minh họa của mock cũ được bundle thành data URL.

Chỉ đổi `dataMode="connected"` sau khi thay mock bằng Backend và dịch vụ đã xác minh. Prop này chỉ đổi nhãn, không tạo kết nối hoặc xác thực dữ liệu.

## Cấu trúc và tài liệu

```text
src/ForHerChatbot.tsx              Portal, mobile/inert, phiên hành động
src/components/SalesAssistantWidget.tsx
src/components/blocks/            7 loại block + modal + trạng thái xác nhận chung
src/chat/useChat.ts               Gửi, progress, retry, draft, history
src/adapters/task8Adapter.ts      Kiểm tra/normalize hợp đồng Task 8
src/types/                       Domain, block, transport và callback
src/mock/                        Fixture và hành động giả lập
examples/                        Mẫu nhúng React và Task 8
dist/                            ESM/CSS/declarations đã build
```

Đọc [INTEGRATION.md](INTEGRATION.md) cho API nhúng; [TASK8_REVIEW_HANDOFF.md](TASK8_REVIEW_HANDOFF.md) cho phạm vi review và các contract cần thống nhất; [VERIFICATION.md](VERIFICATION.md) cho kết quả thực chạy. Giấy phép thư viện trong [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Chưa kết nối AI model, catalog, thanh toán hoặc Backend thật. Không đặt khóa AI/WooCommerce trong trình duyệt. Không tự lưu hội thoại hoặc số đo dài hạn; reload/unmount xóa phiên. Không deploy lên forhershop.vn.

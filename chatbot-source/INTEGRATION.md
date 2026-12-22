# Tích hợp chatbot v0.2.0

Ngày 23/11/2026. Các kiểu public xuất từ `src/index.ts`; source này là phần UI do Nguyễn Đặng Xuân Phát phụ trách. Method/URL/auth của gateway và thao tác đặt hàng vẫn cần Backend thống nhất.

## Props của ForHerChatbot

| Prop | Trách nhiệm |
|---|---|
| `adapter: ChatAdapter` | Bắt buộc; instance ổn định, ví dụ tạo bằng `useMemo` |
| `onViewProduct(product)` | Bắt buộc; host mở đúng sản phẩm bằng router/modal, nhận object của thẻ đã bấm |
| `actions?: ChatActionServices` | Host cung cấp tải bảng size, xác nhận đơn, tiếp nhận hỗ trợ và kênh liên hệ |
| `defaultOpen?: boolean` | Trạng thái mở ban đầu; không phải controlled prop |
| `onOpenChange?(open)` | Thông báo mở/đóng cho host |
| `notice?: string` | Dòng mô tả trên transcript; phải giữ công khai tính mô phỏng khi dùng mock |
| `dataMode?: 'mock' \| 'connected'` | Mặc định mock; chỉ điều khiển nhãn |
| `launcherOffset?` | Khoảng cách đáy desktop/mobile; mobile mặc định 88px để tránh thanh mua hàng phổ biến, cần đối chiếu website thật |
| `zIndex?: number` | Mặc định 1000; phối hợp thứ tự overlay của host |

Gói yêu cầu React 19.x; chưa kiểm React 18. Không copy global CSS của demo. Dùng toàn bộ `dist/` và import `style.css` một lần. Host Tailwind không cần scan source của thư viện nếu dùng CSS đã build. Khi tự build source dùng Tailwind 4.3.5/plugin Vite và Lucide 1.77.0 theo lockfile.

## Ranh giới dữ liệu

`ChatAdapter` giữ domain camelCase của renderer. `createTask8Adapter(transport)` chuyển request thành snake_case và kiểm response Task 8:

```ts
interface Task8Transport {
  send(request: Task8Request, options: {
    signal: AbortSignal
    onProgress?: (response: unknown) => void
  }): Promise<unknown>
}
```

Host triển khai transport gọi **Backend của dự án**. Transport này là **contract đề xuất giữa UI và gateway**, không khẳng định đã có endpoint HTTP. Không gọi trực tiếp `/v1/ai/orchestrate` hoặc gửi AI service key từ browser. Không dùng `tool_calls`, raw `error`, `meta` làm nội dung hội thoại.

```tsx
import { useMemo } from 'react'
import { ForHerChatbot, createTask8Adapter } from '@for-her/ai-sales-assistant'
import type { Task8Transport, ChatActionServices, ProductSuggestion } from '@for-her/ai-sales-assistant'
import '@for-her/ai-sales-assistant/style.css'

export function ConnectedAssistant({ gateway, actions, onViewProduct }: {
  gateway: Task8Transport
  actions: ChatActionServices
  onViewProduct: (product: ProductSuggestion) => void
}) {
  const adapter = useMemo(() => createTask8Adapter(gateway), [gateway])
  return <ForHerChatbot adapter={adapter} actions={actions}
    onViewProduct={onViewProduct} dataMode="connected" />
}
```

`Task8Request`: `request_id`, `conversation_id`, `message`, `history[{role,content}]`, `context?`. UI giới hạn 2.000 Unicode code point và 6 lượt history; nội dung history dài được giới hạn khi gửi, transcript đầy đủ vẫn còn đọc được. `context` không được dùng để giả mạo dữ liệu tồn kho/xác thực; Backend tự kiểm nguồn dữ liệu.

Response cuối: `request_id?`, `reply_text`, `status`, `handoff`, `ui_components`. Parser hỗ trợ 7 loại block; bỏ block sai/không nhận diện nhưng giữ text hợp lệ, giữ null là chưa biết. Link chỉ nhận HTTP(S) hoặc route tương đối được phép, không render HTML từ payload. Sai request ID, envelope lỗi hoặc kết thúc ở trạng thái trung gian sẽ báo lỗi công khai để retry.

## Tiến trình hai chặng

Nếu gateway có SSE/polling/callback, gọi `options.onProgress(rawEnvelope)` khi nhận `status='need_backend_data'`. Promise của transport chỉ resolve sau **kết quả cuối**. Adapter/hook bỏ progress đến muộn; UI thay nội dung cùng một assistant message ID. Không để Promise resolve bằng câu tạm vì sẽ làm mất trạng thái chờ.

Nếu gateway chỉ trả một JSON cuối cùng, UI dùng loading chung và vẫn render kết quả. NestJS sở hữu vòng tool; trình duyệt không tự gọi tồn kho/bảng size để hoàn tất vòng AI. Host chịu trách nhiệm timeout HTTP và chuẩn hóa lỗi; không gửi raw exception ra UI.

## Các callback hành động — contract đề xuất

```ts
interface ChatActionServices {
  loadSizeChart?: (productCode: string, options: { signal: AbortSignal }) => Promise<SizeChart>
  confirmOrder?: (order: DraftOrderData, options: {
    signal: AbortSignal; requestId: string
  }) => Promise<{ status: 'confirmed'; orderId: string }>
  requestHandoff?: (options: {
    signal: AbortSignal; requestId: string
  }) => Promise<{ status: 'accepted' | 'pending'; referenceId?: string }>
  contacts?: { hotline?: string; zaloUrl?: string }
}
```

- **Bảng size:** Task 8 hiện chỉ trả `show_size_chart`. Host cấp `chart` hoặc loader có nguồn. Không có dữ liệu thì hiện chờ bổ sung; mock có nhãn rõ.
- **Xác nhận đơn:** `/api/orders/confirm` chỉ là chuỗi được Task 8 trả về, chưa có hợp đồng HTTP được cung cấp. Widget không fetch chuỗi này. Callback phải xác thực, kiểm giá/kho và idempotency ở Backend. UI yêu cầu đơn DRAFT đầy đủ chi phí, mã, size/màu và `expires_at` hợp lệ còn hạn. ACK đề xuất cần trả đúng `orderId` đã gửi; nếu hệ thống tạo ID mới cần thống nhất mapper/correlation trước.
- **Thời hạn:** `expires_at` là phần mở rộng đề xuất. Không khởi động 15 phút mới từ `hold_minutes` mỗi lần render/retry; duration đơn thuần chưa chứng minh có reservation. Backend cần trả thời điểm hệ thống hoặc cách đồng bộ giờ; đồng hồ UI không thay kiểm hạn ở server.
- **Chống lặp:** state xác nhận dùng chung theo `order_id` trong một widget; retry giữ action request ID. Backend vẫn phải chống lặp nhiều tab, reload và kết quả timeout không rõ đã thành công hay chưa.
- **Nhân viên:** chỉ hiện tiếp nhận khi callback ACK hợp lệ. `pending` không đồng nghĩa nhân viên đã kết nối. Không có contact thì hiện chờ bổ sung; không tạo số điện thoại/Zalo giả. Hotline được kiểm sau khi bỏ phân cách.

Ảnh `image_url`/alt/mô tả, bảng `chart`, trích đoạn `policy_source.content` và `expires_at` chưa được schema Task 8 tối thiểu bảo đảm. Cần nhóm Web/Backend/AI Data duyệt các phần mở rộng này. NLU hiện giới hạn mã SP 1–3 chữ + 2–4 số; form chỉ phản ánh giới hạn đó, SKU `DA06860` cần Backend cập nhật.

## Phiên, tương tác và khả năng sử dụng

Phiên chỉ trong memory; đóng giữ draft/pending/history/action state, unmount/reload xóa. Không lưu số đo vào localStorage. Retry không tạo hai user message; form/chip gửi qua cùng hook và không xóa draft khác. Enter gửi, Shift+Enter xuống dòng, chặn Enter khi IME đang composition trong composer.

Desktop panel không modal; mobile dưới 640px full-screen, khóa body và làm các body sibling inert, phục hồi nguyên trạng khi đóng/unmount. Có safe area, visualViewport, focus trap mobile và focus về launcher khi đóng. Modal con dùng native dialog, Escape chỉ đóng modal con. Host cần phối hợp modal manager khi callback mở sản phẩm/modal ngoài widget; không mount nhiều widget hoặc chồng modal không điều phối.

Thông báo chờ/phản hồi dùng live region; lỗi có chữ và hành động phục hồi. Không kéo người đang đọc tin cũ xuống cuối; có nút xem phản hồi mới kể cả khi final thay message chờ. Kiểm tra thực tế và giới hạn trình duyệt được ghi tại [VERIFICATION.md](VERIFICATION.md).

# Tích hợp chatbot vào Task 13

## Public API

| Prop | Kiểu và mặc định | Trách nhiệm |
|---|---|---|
| `adapter` | `ChatAdapter`, bắt buộc | Cấp một instance ổn định, ví dụ tạo bằng `useMemo`. UI gọi `send(request, {signal})`. |
| `onViewProduct` | `(product: ProductSuggestion) => void`, bắt buộc | Web mở đúng trang hoặc chi tiết sản phẩm. Không tìm ID đầu tiên trong lịch sử. |
| `defaultOpen` | `boolean`, mặc định `false` | Trạng thái mở lúc mount; không phải controlled prop. |
| `onOpenChange` | `(open: boolean) => void`, tùy chọn | Thông báo khi người dùng đổi trạng thái mở/đóng. |
| `notice` | `string`, tùy chọn | Dòng thông tin dưới header. Không đưa cam kết không có dữ liệu xác minh. |
| `dataMode` | `'mock' \| 'connected'`, mặc định `'mock'` | Đổi nhãn dữ liệu minh họa. Không đổi adapter, xác thực dữ liệu hoặc bật tính năng Backend. |
| `launcherOffset` | `{desktopBottom?: number; mobileBottom?: number}` | Đơn vị px; mặc định 24px desktop và 88px mobile. Panel desktop theo launcher với khoảng cách 72px. |
| `zIndex` | `number`, mặc định `1000` | Panel cao hơn launcher 1 lớp. Chốt với menu, giỏ hàng, quick view và dialog của host. |

Chỉ mount một widget trên một trang. Component tạo portal riêng dưới `document.body`, tránh phần tử cha transform/overflow thông thường làm cắt panel. ID label/dialog/composer dùng `useId`. React session nằm phía trên phần panel ẩn; không remount component khi chỉ thu gọn.

Trên mobile, component lưu trạng thái `inert` của các phần tử cùng cấp portal rồi làm nền không tương tác; khôi phục khi đóng/unmount. Widget lưu/khôi phục `body.style.overflow` và theo visual viewport. Với hệ modal khác đang chạy đồng thời, nhóm Web cần phối hợp modal manager để tránh hai thành phần cùng đổi `inert`/overflow hoặc tranh focus. Gói chưa cung cấp modal stack dùng chung cho website.

## Tách UI khỏi Backend

Các kiểu đầy đủ nằm ở `src/types/chat.ts`, được export từ entry chính. UI sử dụng:

```ts
interface ChatAdapter {
  send(request: ChatRequest, options: { signal: AbortSignal }): Promise<ChatResponse>
}
```

FE → NestJS là **contract đề xuất**, dùng camelCase: request gồm `requestId`, `conversationId`, `message`, `history`, `context?`; response gồm `requestId`, `replyText`, `products`, `productResult`, `status`, `handoff` và các trường tùy chọn. Chưa có endpoint, auth hoặc cấu hình HTTP chính thức trong gói.

Task 8 FastAPI sử dụng snake_case, `reply_text` và `ui_components`; `/v1/ai/orchestrate` là endpoint nội bộ. Không trỏ trình duyệt trực tiếp đến endpoint đó. Backend dự án cần mapper và runtime validation, tự giải quyết `need_backend_data`/tool loop rồi trả kết quả cuối cho Frontend. Không thêm khóa nhà cung cấp AI vào source/browser.

`productResult` phân biệt `not_requested`, `found`, `empty`, `error`. Không suy không tìm thấy từ mảng `products=[]`. Ảnh/giá/mô tả nullable; tồn kho thiếu là chưa biết. Chỉ đưa size/màu/tồn kho đã có vào dữ liệu. HTML mô tả cần được chuẩn hóa thành text trước khi cấp cho UI.

`delivery` là trạng thái gửi của tin khách; `status` là trạng thái phản hồi AI. `fallback` còn dùng được nên resolve để render; transport lỗi thì reject bằng `UiError` chuẩn hóa. Hook chỉ kiểm một số bất biến cơ bản, chưa có validator đầy đủ cho mọi cấu trúc lồng nhau hoặc HTTP mapper.

`quickReplies`, `handoff` và `response.error` đã có trong kiểu nhưng chưa tạo action riêng. Welcome có ba câu hỏi tĩnh. Handoff cần acknowledgement thật; không hiển thị đã kết nối nhân viên từ một boolean. Form số đo, bảng size, đặt/xác nhận đơn hoặc payment nằm ngoài package.

## Giữ hành vi hội thoại

- Enter gửi, Shift+Enter xuống dòng; IME composition không gửi sớm. Chặn rỗng/whitespace và quá 2.000 Unicode code points; tối đa một request đang chạy.
- Lỗi giữ tin và draft; retry dùng cùng request ID/payload/message ID, không tạo hai tin khách. Idempotency server chưa được xác nhận.
- Soạn được trong lúc chờ; chỉ xóa draft sau response hợp lệ nếu nội dung hiện tại sau trim còn bằng tin đã gửi.
- Retry sản phẩm cập nhật đúng assistant message. Đóng panel không hủy request; unmount abort và bỏ response muộn. Abort client không chứng minh Backend đã hủy tác vụ.
- Tự cuộn khi gần cuối; đang đọc cũ thì giữ vị trí và hiện nút về phản hồi mới. Phản hồi/lỗi thông báo qua live region phù hợp.
- Escape đóng, focus trở về launcher. Mobile modal giữ Tab và nền inert; desktop/tablet không trap Tab hoặc khóa nền.

## Khi dùng cùng WordPress và Tailwind

Gói là module React để nhóm phát triển tích hợp, chưa phải plugin WordPress cài trực tiếp. Nếu dùng trên Flatsome, nhóm Web cần mount root và bundle qua plugin/child theme, có cách tắt/rollback. Không copy toàn bộ `demo/src/styles.css`, wrapper iframe hoặc Tailwind Preflight lên site.

Namespace CSS ngăn stylesheet của chatbot làm đổi các phần tử ngoài widget. CSS global của host vẫn có thể tác động vào bên trong chatbot, đặc biệt quy tắc `!important`; chưa có Shadow DOM. Cần kiểm lại font, button, headings, ảnh và focus trên staging thực tế. Gói khai báo Open Sans/Segoe UI/Arial nhưng không tải font ngoài.

Kiểm trên trang chủ, danh mục, trang sản phẩm, menu/quick view/cart/sticky CTA và các nút liên hệ nổi. Điều chỉnh offset/z-index để không che điều khiển mua hàng. Kiểm điện thoại thật, bàn phím ảo, Safari/Firefox và screen reader trước nghiệm thu; phạm vi kiểm tự động ghi riêng trong VERIFICATION.md.

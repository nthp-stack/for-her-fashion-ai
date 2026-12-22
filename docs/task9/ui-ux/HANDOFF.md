# Bàn giao UI/UX Task 9 — Nguyễn Đặng Xuân Phát

**Mục đích:** cung cấp mockup và đặc tả để nhóm kỹ thuật triển khai sau, nhóm kiểm thử/review đối chiếu. Phần việc Task 9 của Phát **chỉ yêu cầu thiết kế mẫu, không yêu cầu lập trình Frontend hoặc tích hợp Website**. Đây là phần UI/UX của Phát, không phải kết luận hoàn thành hoặc nghiệm thu toàn Task 9.

**Bản chuẩn bị review:** 26/11/2026. **Bàn giao review theo yêu cầu:** 27/11/2026 lúc 18:00; **mốc chốt:** 28/11/2026 lúc 22:00. Tất cả theo giờ Việt Nam (UTC+7). Chưa ghi nhận phản hồi/phê duyệt của nhóm.

## 1. Danh sách sản phẩm và cách xem

Thư mục chuẩn của bộ hội thoại/trạng thái này: `docs/task9/ui-ux/`. Thư viện review theo quy ước nhóm ở [../ui_mockup/index.html](../ui_mockup/index.html) dẫn tới 21 ảnh sẵn có, không sao chép ảnh hoặc tạo bản đặc tả trùng. Hai sơ đồ vị trí Website nằm riêng trong `ui_mockup/` và chỉ mô tả thiết kế kế thừa Task 8.2.

| File/thư mục | Nội dung | Cách sử dụng |
|---|---|---|
| [../ui_mockup/index.html](../ui_mockup/index.html) | Thư viện tĩnh: sơ đồ vị trí và ảnh hội thoại/trạng thái | Điểm mở nhanh để review thiết kế; không phải ứng dụng Website |
| Desktop: [SVG](../ui_mockup/desktop-placement.svg) / [PNG](../ui_mockup/desktop-placement.png) | Sơ đồ launcher/panel trên khung desktop minh họa | SVG chỉnh sửa được, PNG để xem; không phải ảnh Website thật |
| Mobile: [SVG](../ui_mockup/mobile-placement.svg) / [PNG](../ui_mockup/mobile-placement.png) | Sơ đồ launcher khi đóng và panel toàn màn hình khi mở | Có khoảng tránh điều khiển đáy giả định, không chứng minh đã tích hợp |
| `mockups/index.html` | Mockup desktop/tablet/mobile chỉnh sửa được, có tương tác mô phỏng | Mở bằng trình duyệt; xem hướng dẫn ngay trên màn hình review |
| `mockups/mockup.css` | Bố cục, token màu/chữ, responsive | Chỉnh thiết kế gốc; không phải CSS đã tích hợp Website |
| `mockups/mockup.js` | Bộ trạng thái và tương tác mẫu, dữ liệu cục bộ | Chỉ phục vụ trình bày; không có API/AI/NLU thật |
| `mockups/products.js` | Dữ liệu trình bày dẫn xuất từ hai bản ghi đã truy vết | Giúp mở HTML cục bộ; nguồn chuẩn và pointer giữ tại `sources/selected-products.json` |
| `mockups/png/` | Ảnh render thực tế của các trạng thái review | Đối chiếu tĩnh theo viewport và state, không dùng làm bằng chứng pipeline chạy |
| `UI_SPEC.md` | Phạm vi, component, luồng, field mapping, ma trận trạng thái, responsive và phụ thuộc | Tài liệu thiết kế chính |
| `REVIEW_CHECKLIST.md` | Checklist, kết quả tự quan sát thực tế và trạng thái review | Nhóm kiểm thử ghi bằng chứng và phát hiện; không tự chuyển thành đã nghiệm thu |
| `INPUTS.md` | Bảng đầu vào và mức độ xác minh | Phân biệt nguồn đã có với tài liệu chưa nhận được |
| `CONTRACT_MAPPING.md` | Đối chiếu Task 7–8 và ánh xạ UI đề xuất cho Task 9 | Đức/Lợi xác nhận trước khi nối dữ liệu |
| `sources/DATA_TRACEABILITY.md` | Bản ghi nguồn, commit/pointer, quy tắc thiếu dữ liệu | Thức/Tiến kiểm tra dữ liệu minh họa |
| `sources/selected-products.json` | Hai bản ghi chọn cho mockup và dấu vết nguồn | Dữ liệu mẫu, không phải catalog shop trực tiếp |
| `qa/verify-mockup.mjs` | Script hỗ trợ render và kiểm tra mockup | Công cụ tự kiểm tra bản trình bày; không phải test pipeline |
| `qa/observations.json` | Kết quả quan sát/kiểm tra do script thực sự sinh ra | Chỉ kết luận theo dữ liệu chạy có trong file; tổng hợp tại `REVIEW_CHECKLIST.md` |
| `qa/FINISH_REVIEW.md` | Rà soát độc lập nội bộ bằng ảnh và source | Chỉ là preflight do agent, không phải review/phê duyệt của nhóm |
| `DESIGN.md` và sidecar | Token và quy tắc rút từ mockup hiện tại | Chỉ áp dụng phương án Task 9 này, không thay brand book hoặc thiết kế của nhóm Web |

Tên ảnh trong `mockups/png/` theo mẫu `{375,768,1440}-{initial,products,loading,empty,error,clarify,missing}.png`. Danh sách ảnh thực tế đã xuất và bằng chứng quan sát nằm ở `REVIEW_CHECKLIST.md`; không suy ra đã chạy đủ trạng thái chỉ từ quy tắc tên.

**Mở bộ review:** mở [thư viện tĩnh](../ui_mockup/index.html) để xem sơ đồ vị trí và ảnh; không cần chạy mã ứng dụng. Khi muốn thử tương tác mẫu, mở `mockups/index.html` rồi chọn trạng thái ở thanh công cụ bên ngoài chat. Màn hình này độc lập và ghi rõ dùng review. Đổi chiều rộng trình duyệt để so sánh 375px, 768px và 1440px. HTML/CSS/JavaScript là một định dạng trình bày chỉnh sửa được; không cần dựng ứng dụng React mới để hoàn thành hoặc duyệt thiết kế. Nếu trình duyệt hạn chế tài nguyên local, có thể phục vụ riêng thư mục bằng máy chủ static cục bộ sẵn có.

**Thử tương tác:** nhập câu hỏi → gửi → thấy chờ giả lập → xem kết quả được chọn trong thanh review. Bản mockup không phân tích ý nghĩa câu hỏi. Thử whitespace, Shift+Enter, Enter khi IME, thu gọn/mở lại, lỗi/thử lại, đọc tin cũ khi có tin mới và modal thông tin sản phẩm.

**Trạng thái đứng yên để chụp ảnh:** khi chọn trực tiếp `loading` hoặc `retry`, chỉ báo chờ giữ nguyên để review; chọn trạng thái khác để xem kết quả. Để diễn hoạt gửi → chờ → kết quả, chọn `initial`, `products`, `text`, `empty`, `clarify` hoặc `missing` rồi gửi một câu. Sau khoảng 700ms bản mẫu hiển thị nhánh đã chọn, không thực hiện tìm kiếm thật. Tải lại trang đặt lại phiên.

**Chạy lại công cụ tự kiểm tra (tùy chọn):** cần Node.js, module Playwright đã có ở môi trường và Microsoft Edge. Script mặc định dùng dependency cũ của Task 8.2; trên máy khác đặt `PLAYWRIGHT_MODULE` thành đường dẫn tuyệt đối tới `playwright/index.mjs` đã cài, rồi chạy `node qa/verify-mockup.mjs` từ thư mục này. Công cụ ghi lại JSON và 21 PNG; không cần chạy script để xem mockup và không có dependency được đóng gói thành ứng dụng mới. Xem `qa/README.md` về cách đọc bằng chứng và giới hạn.

## 2. Những gì được kế thừa và được đề xuất

- Kế thừa cấu trúc hội thoại và ranh giới UI/dịch vụ từ Task 7–8; tham chiếu package Task 8.2 v0.2.0 về composer, loading, retry và responsive.
- Giữ hướng màu đỏ/trắng/chữ tối của bản thử For Her. Đây là **đề xuất kế thừa**, chưa có tài liệu nhận diện thương hiệu được duyệt kèm theo.
- Sơ đồ vị trí Website kế thừa đề xuất Task 8.2: desktop 1440×1000 dùng launcher right24/bottom24/cao52px, panel rộng440/right24/bottom96/cao tối đa740px; mobile 375×812 dùng launcher52px/right16/bottom88 và panel mở toàn màn hình. Vùng đáy72px trong hình mobile chỉ là khoảng điều khiển giả định để minh họa. Nhóm Web còn phải đối chiếu sticky mua hàng/cookie/navigation/safe area/z-index; đây không phải kiểm chứng Website thật.
- Hai sản phẩm minh họa có truy vết tới bộ mẫu của nhóm. Không lấy ảnh SKU khác, không tạo giá/size/tồn kho/ưu đãi hoặc chính sách để làm đẹp mockup.
- Copy lời chào, câu gợi ý, thông báo và câu trả lời mẫu là **đề xuất UI**, cần Tài/Tiến/Quốc review. Bản ghi có nguồn không đồng nghĩa cách tư vấn đã được nghiệp vụ xác nhận.
- Mockup không tích hợp AI Service, Website, CRM, tài khoản, giỏ hàng, đơn hàng hoặc thanh toán. Thao tác xem sản phẩm chỉ mở dữ liệu mẫu tại chỗ.

## 3. Gợi ý component cho triển khai sau

React.js, TypeScript và Tailwind CSS là định hướng để nhóm kỹ thuật triển khai sau; cây component và type dưới đây là gợi ý thiết kế. Không yêu cầu chuyển HTML/SVG thành một ứng dụng React, viết Frontend hay tích hợp Website để hoàn thành phần việc hiện tại. Nhóm phát triển quyết định cách dùng source Task 8.2 và component Web hiện có khi bước phát triển được giao riêng.

```text
SalesAssistantExperiment
├── ExperimentNotice
├── ChatLauncher / ChatHeader
└── ChatPanel
    ├── ConversationList
    │   └── ChatMessage
    │       └── ProductSuggestionList
    │           └── ProductCard
    ├── ChatStatus
    └── ChatComposer
ProductDetailsDialog
```

Thanh chọn trạng thái review không thuộc giao diện khách hàng, không đi vào cây component sản phẩm. Không tách component chỉ để bọc một dòng chữ.

| Component | Trách nhiệm | Props/callback gợi ý | State/trách nhiệm dùng chung |
|---|---|---|---|
| `SalesAssistantExperiment` | Giữ phiên và nối adapter phản hồi | `adapter`, `onOpenChange?`, `dataMode` | `open`, messages, lượt đang chạy, lỗi; chỉ lưu trong bộ nhớ |
| `ChatHeader` / `ChatLauncher` | Tên, vai trò, mở/thu gọn, điều khiển focus | `open`, `onOpen`, `onClose` | Không quản lý gửi AI; giữ ref focus đúng |
| `ConversationList` | Cuộn tin, chỉ báo mới, nhãn tác giả | `messages`, `pendingPhase`, `onLatest` | Vị trí đọc/near-bottom cục bộ, không kéo người dùng đang đọc cũ |
| `ChatMessage` | Text và block hợp lệ theo thứ tự | `message`, `onViewProduct` | Không fetch API riêng hoặc tự suy nội dung AI |
| `ProductSuggestionList` | Phân biệt có kết quả/rỗng/không tìm kiếm/lỗi dữ liệu | `result`, `onViewProduct` | Không tự đổi mảng rỗng thành “không có hàng” nếu thiếu ngữ nghĩa từ gateway |
| `ProductCard` | Trường thật, fallback thiếu dữ liệu, nút xem mẫu | `product`, `onViewProduct(productId)` | Lỗi ảnh cục bộ; không sửa giá/size nguồn |
| `ChatStatus` | Pending/lỗi/thử lại và thông báo truy cập | `phase`, `displayError`, `onRetry` | Nhận trạng thái đã chuẩn hóa; không hiển thị lỗi kỹ thuật |
| `ChatComposer` | Draft, validation, IME, gửi một lần | `value`, `disabled`, `onChange`, `onSubmit` | Draft cục bộ hoặc dùng chung; submit chung cho nút/phím |
| `ProductDetailsDialog` | Đọc cùng bản ghi nguồn trong modal | `product`, `open`, `onClose` | Focus/modal; không có giỏ hàng hoặc thao tác đặt hàng |

Token màu/chữ/spacing có thể ánh xạ sang Tailwind theme của repo. Tái sử dụng Button/Dialog/ProductImage nếu có và đáp ứng focus/mobile; không đưa global reset hoặc stylesheet làm thay đổi toàn Website. Lucide có thể tái sử dụng theo dependency repo, không phải yêu cầu tải thêm thư viện để xem bộ mockup HTML.

### Kiểu dữ liệu ở mức thiết kế — contract đề xuất

Các type sau mô tả nhu cầu của view model, **không phải hợp đồng Backend đã xác nhận**. Xem mapping chi tiết tại `CONTRACT_MAPPING.md` trước khi đổi tên trường hoặc nối dữ liệu.

```ts
type UiPhase = 'idle' | 'sending' | 'waiting_backend' | 'ready' | 'failed';

type ProductResult =
  | { kind: 'not_requested' }
  | { kind: 'found'; products: ProductViewModel[] }
  | { kind: 'empty' }
  | { kind: 'unavailable'; message: string };

interface ProductViewModel {
  id: string;
  code: string | null;
  name: string | null;
  image: { src: string; alt: string } | null;
  price: { amount: number; currency: 'VND' } | null;
  description: string | null;
  colors: string[];
  sizes: string[];
  stock: 'sample_only' | 'unknown';
  sourceRef: string;
}

interface UiMessage {
  id: string;
  requestId?: string;
  role: 'user' | 'assistant';
  text: string;
  phase: 'pending' | 'complete' | 'failed';
  productResult?: ProductResult;
}

interface DisplayError {
  kind: 'network' | 'timeout' | 'invalid_response' | 'unknown';
  message: string; // Nội dung an toàn dành cho người dùng.
  retryable: boolean;
}

interface ConversationAdapter {
  send(
    request: {
      requestId: string;
      conversationId: string;
      message: string;
      history: { role: 'user' | 'assistant'; content: string }[];
    },
    options: {
      signal: AbortSignal;
      onProgress?: (value: { requestId: string; text: string }) => void;
    },
  ): Promise<{ requestId: string; text: string; productResult: ProductResult }>;
}
```

View model có thể khác payload `reply_text`/`ui_components`; adapter là nơi kiểm tra và ánh xạ, không để từng card tự gọi AI. `stock: sample_only` là provenance cảnh báo dữ liệu mẫu, không thay thế tồn kho định lượng và không khẳng định hàng còn bán. Giá `null` không đổi thành `0`; màu chưa xác định không tạo mảng màu tưởng tượng.

## 4. Đức/Lợi cần tiếp nhận khi phát triển

1. Chốt gateway mà giao diện được phép gọi và schema Task 9 thực tế. Frontend gọi Backend/gateway của dự án; không gọi endpoint AI nội bộ, chạy tool, truy cập Database hoặc chứa khóa nhà cung cấp AI.
2. Xác nhận trạng thái `need_more_info`, `need_backend_data`, fallback và lỗi transport. Không chuyển mọi fallback HTTP 200 thành lỗi mạng; không đồng nhất thiếu dữ liệu với tìm không ra sản phẩm.
3. Chốt ID khi gửi/thử lại, giới hạn 2.000 ký tự và history 6 mục kế thừa Task 8. Ngăn trùng phía UI không tự chứng minh idempotency phía Backend.
4. Chuẩn hóa dữ liệu tại một adapter: field name, null, ảnh hỏng, giá, biến thể và liên kết an toàn. Không render HTML/tool output/error details từ response.
5. Nếu hỗ trợ progress, dùng một tin AI đang chờ rồi thay bằng kết quả cuối trong cùng vị trí. Giữ vị trí đọc và không nhân đôi history; không tự mô phỏng kết quả thành dữ liệu thật.
6. Dữ liệu mockup chỉ là fixture có nguồn. Thay dữ liệu không làm thay đổi layout; trạng thái pending/error do controller quyết định, component chỉ hiển thị và phát callback.
7. Triển khai kiểm thử theo checklist sau khi có source tích hợp. Bằng chứng render của mockup không đủ để tuyên bố gateway, AI/NLU hoặc thiết bị thật đạt.

## 5. Phụ thuộc và câu hỏi gửi đúng vai trò

| Người phối hợp | Nội dung cần nhận/xác nhận |
|---|---|
| Đặng Ngọc Anh Đức, Trần Hữu Lợi | Dữ liệu phản hồi Task 9 thực tế; status/progress/no-result/thiếu dữ liệu; giới hạn và điểm nối UI |
| Dương Minh Tài, Nguyễn Trung Tiến | Tình huống đã duyệt, câu gợi ý, cách hỏi bổ sung và thông báo; xác nhận copy đang đề xuất |
| Ngô Hoàng Thức, Đỗ Thanh Tiến | Ảnh đúng mã, mô tả, mapping trường, giá/đơn vị, ý nghĩa màu mặc định và dữ liệu biến thể/tồn kho mẫu |
| Trần Phú Quốc | Đối chiếu thiết kế với nghiệp vụ và tiêu chí nghiệm thu; ưu tiên lỗi cần sửa trước review/chốt |
| Lê Nguyễn Ánh Nguyên, Trần Đình Thiện Nhân | Tiếp nhận state matrix/test steps; phạm vi kiểm thử UI, thiết bị và cách ghi bằng chứng |
| Nguyễn Thị Hồng Phúc | Tiếp nhận manifest, trạng thái phần UI/UX và các phụ thuộc còn mở; thống nhất lịch review thực tế |

Không tự liên hệ thành viên hoặc điền phản hồi thay họ. Khi có phản hồi thật, ghi ngày/người/nội dung, file và trạng thái sửa trong `REVIEW_CHECKLIST.md`; giữ liên kết tới ảnh/bằng chứng. Chỉ đánh dấu đã sửa khi đã cập nhật và tự kiểm tra lại đúng vấn đề. Quyền chấp nhận/nghiệm thu thuộc nhóm theo phân công.

## 6. Nội dung đề nghị review để Phát tự gửi

> Em gửi bộ UI/UX Task 9 của Nguyễn Đặng Xuân Phát, gồm mockup desktop/mobile, hội thoại và thẻ sản phẩm, các trạng thái chờ/không kết quả/hỏi thêm/lỗi, UI_SPEC và checklist tại `docs/task9/ui-ux/`.
>
> Đây là màn hình thử nghiệm độc lập, không kết nối Website/CRM/thanh toán. Sản phẩm minh họa lấy từ dữ liệu mẫu có truy vết; lời chào/câu gợi ý/lời đáp là copy thiết kế đề xuất. Ảnh chưa có và trường chưa xác nhận được thể hiện rõ, không tự bổ sung dữ liệu bán hàng.
>
> Nhờ anh Đức/anh Lợi kiểm tra mapping phản hồi; anh Tài/anh Trung Tiến kiểm tra luồng và diễn đạt; anh Thức/anh Thanh Tiến kiểm tra trường sản phẩm; anh Quốc đối chiếu nghiệp vụ/tiêu chí; anh/chị Nguyên và Nhân kiểm tra checklist. Nhờ chị Phúc theo dõi các phụ thuộc còn mở. Mong nhận phản hồi có trạng thái/ảnh liên quan để em cập nhật trước mốc chốt 28/11/2026 lúc 22:00. Mốc bàn giao review: 27/11/2026 lúc 18:00, giờ Việt Nam.

## 7. Trạng thái bàn giao

Bộ này cung cấp đầu vào UI/UX để review và triển khai tiếp. Kết quả tự quan sát/render chỉ được ghi theo bằng chứng trong `REVIEW_CHECKLIST.md`. **Chưa tự xác nhận nhóm đã review, nghiệm thu phần UI/UX hoặc hoàn thành toàn Task 9.**

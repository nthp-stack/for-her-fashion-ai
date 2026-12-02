# Đặc tả giao diện — AI Product & Size Consultant

Nguyễn Đặng Xuân Phát · Frontend/UI · Task 10 · 02/12/2026 · UTC+7.

**Bản thiết kế/demo độc lập để review.** Kế thừa giao diện và runtime Task 8.2–9. Giao diện hiển thị dữ liệu mẫu và phản hồi kiểm soát; không kết nối AI thật, Website chính thức, CRM, đặt hàng hoặc thanh toán. Các quyết định thiết kế mới và adapter TypeScript là **đề xuất cần xác nhận**, không phải contract Backend Task 10 đã được duyệt.

Nguồn, hash và phụ thuộc được ghi tại [INPUTS.md](INPUTS.md). Hướng chạy, danh sách file và bằng chứng kiểm tra nằm trong README/tài liệu kiểm tra cùng thư mục; tài liệu này không tự ghi PASS khi chưa chạy.

## 1. Mục tiêu và phạm vi

Màn hình phải trả lời rõ ba câu hỏi: đang tư vấn sản phẩm nào; khách đã cung cấp gì; kết quả áp dụng cho bộ thông tin nào và còn thiếu gì. Phát phụ trách cách trình bày và tương tác. Việc nhận diện nhu cầu, tra cứu nguồn và chọn kích cỡ thuộc AI/Backend của Lợi/Đức.

Thiết kế này giữ cấu trúc dữ liệu Task 8 và dữ liệu mẫu Task 9, không tạo lại pipeline, không sửa source đã bàn giao và không đổi công nghệ. Demo dùng dependency có sẵn của runtime React 19.3.1, TypeScript 6.0.3, Tailwind CSS 4.3.5, Vite 8.3.6; không scaffolding một ứng dụng mới. Source entry mới nằm trong thư mục bàn giao để tránh tác động entry cũ.

Entry chỉnh sửa được là `index.html` + `src/main.tsx`; các file `ConsultationPanel.tsx`, `components.tsx`, `types.ts`, `provider.ts` giữ phần UI/provider độc lập. Cấu hình Vite/TypeScript tham chiếu dependency đã cài tại `Task8.2/ai-sales-assistant/demo`, không tạo `package.json` hoặc cài dịch vụ mới. Demo có hai chế độ `product` và `size`. `ProductCardBlock`, `useChatAutoScroll`, `normalizeTask8Response` được import từ source chatbot hiện có và không sửa.

Không có đăng nhập, giỏ hàng, đơn nháp, giữ hàng, xác nhận đơn, phí vận chuyển, cam kết tồn kho hoặc chuyển nhân viên thật. Chưa yêu cầu nhúng Website. Không tự thêm số đo, giá, size, chính sách hay độ tin cậy tư vấn.

## 2. Hướng giao diện kế thừa

Phương án tiếp nối Task 9: nền trắng/kem nhạt, chữ tối, đỏ nhấn để nhận diện hành động chính. Đây là thiết kế đề xuất hiện có, chưa phải brandbook được nhóm Web phê duyệt.

| Vai trò | Giá trị kế thừa/đề xuất | Cách dùng |
|---|---|---|
| Hành động chính | `#aa1e1e`; hover `#851717` | Nút gửi/xác nhận; không dùng đỏ đặc cho cả đoạn dài |
| Chữ hành động/focus | `#951d1d` | Link tại chỗ, focus-visible rõ |
| Nội dung chính | `#252020` | Tên, dữ liệu và kết quả |
| Chữ phụ | `#6d6169` | Đơn vị, hướng dẫn, nguồn |
| Đường/nền | `#e6dfe3`, `#fcf5f5`, `#fff`, nền review `#f6f4f1` | Phân vùng nhẹ, không tạo hộp lồng hộp quá nhiều |
| Lỗi | Chữ `#88371f` kèm icon và mô tả | Không chỉ đổi màu viền |
| Chữ | `"Open Sans", "Segoe UI", Arial, sans-serif` | Chỉ dùng font cục bộ hoặc fallback; không gọi font ngoài mới |
| Nội dung/form | Tối thiểu 16px, line-height khoảng 1.5–1.6 | Tránh chữ nhỏ và zoom input trên mobile |
| Vùng bấm | Tối thiểu 44×44px | Nút chính, icon, chọn/chỉnh sửa |
| Khoảng cách | Bội số 4px: 8, 12, 16, 20, 24 | Nhất quán giữa sản phẩm, form, summary và kết quả |

Header ghi tên “Tư vấn sản phẩm & kích cỡ”, mô tả vai trò ngắn và nhãn “Bản thử nghiệm · Dữ liệu mẫu”. Bộ chọn tình huống đặt trong khu vực review riêng, phân biệt với thao tác của khách hàng. Không mô tả nó như khả năng AI tự nhận biết mọi tình huống.

## 3. Bố cục ba nhóm thông tin

### A. Sản phẩm đang tư vấn

Hiển thị mã, tên nguồn, ảnh hoặc placeholder, giá VND, mô tả có căn cứ và thuộc tính được cung cấp. Nhãn ngữ cảnh phải rõ “Sản phẩm đang tư vấn”; danh sách gợi ý khác nằm dưới kết quả hoặc bộ chọn, không làm mơ hồ sản phẩm đang áp dụng số đo.

Bộ demo chọn 3 mã QUA0109, DA0831, AO0474 từ fixture. Dù JSON có URL tham chiếu ảnh, chưa có tệp ảnh cục bộ nên demo dùng placeholder “Chưa có ảnh”, không tải ảnh/dịch vụ ngoài mới.

Khi chưa chọn, hiện “Chưa chọn sản phẩm” và hướng dẫn chọn trong catalog mẫu. Luồng form thường của demo yêu cầu chọn một trong ba mã; chưa phải ô tìm kiếm tự do trên toàn catalog. Trường ghi chú giữ nhu cầu/ngân sách/mục đích nếu khách nhập nhưng không tự suy thuộc tính hoặc thực thi tìm kiếm mới. Tình huống tìm không có kết quả được mở bằng preset review phát lại response có nguồn; `ProductContext.searchContext` giữ câu đã tìm, hiện “Chưa tìm được sản phẩm phù hợp” và đổi bộ chọn thành “Tùy chọn để tư vấn tiếp”, `aria-required=false`. Không lẫn trường hợp đã tìm không khớp với validation chưa chọn sản phẩm, không diễn giải mảng rỗng là hết hàng.

Màu và size chỉ đến từ biến thể. Nếu chỉ có danh sách màu và danh sách size, không kết luận mọi tổ hợp tồn tại. Tồn kho, nếu hiển thị, phải ghi là mẫu; null/PENDING là chưa xác nhận. Nút xem thông tin chỉ mở nội dung trong bản thử, không trỏ đường dẫn chết hoặc thương mại.

### B. Thông tin khách đã cung cấp

Hiển thị nhu cầu tự do và các trường cần cho kịch bản/bảng đang chọn. Đơn vị đo nằm trong label; không dùng placeholder thay label. Trường bắt buộc ghi rõ bằng chữ hoặc ký hiệu có giải thích. Trường tùy chọn ghi “không bắt buộc”. Không dựng sẵn chiều cao/cân nặng cho mọi mẫu.

Form của demo bám `missing_fields` trong response phát lại của từng mẫu: QUA0109 minh họa yêu cầu vòng eo; DA0831 minh họa vòng ngực và vòng eo; AO0474 có nhóm `body_measurement` và bảng tham khảo. Không mặc định yêu cầu chiều cao/cân nặng. Với nhóm `body_measurement`, UI phải hướng dẫn rõ nhóm số đo có thể cung cấp hoặc nói cần xác nhận, không hiển thị một ô tên tiếng Anh mơ hồ. Nếu bảng chỉ để tham khảo hoặc chưa rõ dùng số đo cơ thể hay số đo áo, giao diện phải nói chưa đủ căn cứ thay vì ép khách nhập ba vòng. Trường do pipeline yêu cầu nhưng chưa có mapping UI không bị bỏ qua âm thầm; hiển thị cần xác nhận để tránh form nhìn có vẻ hoàn chỉnh.

Khách xem lại trực tiếp các trường trong form rồi bấm **“Xác nhận & nhận tư vấn”** để tạo snapshot; không có bước xác nhận bằng modal riêng. `CustomerInfoSummary` dưới kết quả hiển thị bộ thông tin đã gửi, giữ nhãn/đơn vị và nút sửa. Trường thiếu được liệt kê tại form hoặc phản hồi yêu cầu bổ sung. Dữ liệu minh họa được ghi thử nghiệm, không là thông tin cá nhân thật. Không lưu dài hạn hoặc đồng bộ tài khoản.

Form nhận số nguyên cm, không nhận đơn vị gõ trong ô hoặc dấu thập phân. Ghi chú tối đa 1.200 ký tự để message đã đóng gói không vượt 2.000 ký tự. Các khoảng validation nhập thử nghiệm ngực 60–150, eo 45–150, mông 60–160 là **đề xuất UI cần BA/Backend xác nhận**, không phải ranh giới sinh học hay bảng size. Chúng không chọn size và không thay các giới hạn thực tế của bảng nguồn.

### C. Kết quả tư vấn

Tách phần giải thích ngắn khỏi sản phẩm, size, dữ liệu tham chiếu và yêu cầu bổ sung. Có nhãn nguồn “Phản hồi phát lại từ pipeline mẫu” hoặc “Tình huống UI mô phỏng” theo nguồn thực tế. Gợi ý size chỉ hiện khi provider trả kết quả hợp lệ gắn đúng sản phẩm; UI không tự tính.

Kết quả ghi rõ sản phẩm/mã và thông tin đầu vào đã dùng. Nếu chưa đủ dữ liệu, hiện “Chưa đủ dữ liệu để đề xuất kích cỡ”, liệt kê phần thiếu và hành động bổ sung. Nếu ngoài bảng, hiện ngoài phạm vi dữ liệu; không chọn size gần nhất. Nếu chỉ có thông tin sản phẩm, trình bày sản phẩm và nói rõ chưa có cơ sở chọn size.

Thay sản phẩm, nhu cầu hoặc số đo làm tăng revision cục bộ. Kết quả trước phải bị đánh dấu “Thông tin đã thay đổi — cần tư vấn lại”, không giữ nhãn kết quả hiện hành. Không tô nổi size cũ như vẫn đúng. Có thao tác “Tư vấn lại” sau khi xem/xác nhận bộ thông tin mới.

## 4. Luồng thao tác

1. Mở màn hình thử nghiệm độc lập. Hiện hướng dẫn bắt đầu, catalog mẫu và nhãn phạm vi.
2. Chọn một trong ba sản phẩm mẫu và chọn nhu cầu `product`/`size`; có thể thêm ghi chú. Ngữ cảnh A cập nhật đúng mã; không tự chọn size theo sản phẩm vừa chọn. Ghi chú mới chưa có response chính xác sẽ nhận trạng thái giới hạn dữ liệu phát lại.
3. Điền các trường thực sự cần cho kịch bản. Kiểm tra định dạng, đơn vị và trường thiếu ngay cạnh input. AO0474 chỉ dùng bảng áo tham khảo, cho phép chọn một loại số đo tùy chọn và không tạo kết quả size theo cơ thể.
4. Xem lại các giá trị đang hiển thị trong form, rồi bấm “Xác nhận & nhận tư vấn”. Thao tác này đồng thời xác nhận snapshot và gửi. Summary của bộ thông tin đã gửi xuất hiện dưới kết quả; có thể bấm sửa để focus về form.
5. Khóa yêu cầu lặp, hiển thị trạng thái đang xử lý với chữ rõ. Có thể thay input; nếu thay, request đang chờ bị abort và response cũ không được áp dụng vào revision mới.
6. Xem phản hồi: văn bản, sản phẩm, size có nguồn, yêu cầu bổ sung hoặc lỗi có hướng xử lý. Sau form có nút “Xem trạng thái tư vấn” lúc chờ hoặc “Đến kết quả tư vấn” khi có phản hồi; bấm mới chủ động focus và cuộn trang tới heading kết quả. Việc nhận response không tự cuộn trang.
7. Sửa dữ liệu hoặc sản phẩm → đánh dấu kết quả cũ cần cập nhật → xác nhận/tư vấn lại. Thử lại lỗi dùng đúng bản thông tin của lần lỗi hoặc yêu cầu xác nhận lại nếu bản nháp đã đổi.

Không tự cuộn toàn trang khi response đến. Nếu vùng hội thoại/kết quả có cuộn riêng, chỉ theo cuối khi đang ở cuối hoặc vừa chủ động gửi; đọc tin cũ thì giữ vị trí và có nút đến kết quả mới. Tôn trọng `prefers-reduced-motion`.

## 5. Các thành phần và biên dữ liệu

Cây dưới đây bám các component đã triển khai trong `components.tsx` và `ConsultationPanel.tsx`. Không có component `ResponseArea` riêng: `SizeAdviceResult` nhận cả trạng thái phản hồi để tránh tách vụn. `ProductCardBlock` là phần được tái sử dụng từ chatbot cũ.

```text
ConsultationPanel
├── ProductContext
│   └── ProductCardBlock [tái sử dụng]
├── CustomerInfoForm
├── CustomerInfoSummary
├── SizeAdviceResult
│   └── FeedbackState
└── Conversation
    └── useChatAutoScroll [tái sử dụng]
```

| Thành phần | Trách nhiệm | Dữ liệu đầu vào chính | Sự kiện/callback | Trạng thái |
|---|---|---|---|---|
| ConsultationPanel | Điều phối ba nhóm; giữ revision/generation, snapshot, abort và lịch sử phiên | Catalog, provider import nội bộ, query `scenario` | Hàm cục bộ `changeDraft`, `submit`, `editInformation`, `viewResult`, `loadScenario`; truyền callback xuống con | initial, editing, pending, completed, error, stale |
| ProductContext | Xác định sản phẩm đang tư vấn; hiển thị chi tiết và bảng read-only; phân biệt chưa chọn với đã tìm không khớp | `products`, `product`, `code`, `error`, `fault`, `searchContext?` | `onChange(code)`; mở rộng chi tiết cục bộ | chưa chọn, đã chọn, không tìm thấy, thiếu bảng mô phỏng, thiếu trường mô phỏng |
| ProductCardBlock | Chỉ hiển thị dữ liệu nguồn và fallback; source cũ không sửa | `product: ProductSuggestion` | `onViewProduct` mở rộng chi tiết tại chỗ | đầy đủ, thiếu ảnh, thiếu giá/mô tả, tên dài |
| CustomerInfoForm | Đúng trường theo `activeMeasures`, label/đơn vị, validation, xác nhận/gửi và thao tác tới kết quả | `draft`, `product`, `errors`, `busy`, `hasRequest`, `hasFeedback`, `inputRef` | `onChange(patch)`, `onSubmit()`, `onViewResult()` | trống, hợp lệ, thiếu/sai, pending; không vô hiệu thao tác sửa khi đang chờ |
| CustomerInfoSummary | Hiển thị snapshot đã gửi và đơn vị, phân biệt snapshot cũ | `draft`, `product`, `stale` | `onEdit()` focus về form | đã xác nhận, snapshot không còn hiện hành |
| SizeAdviceResult | Toàn vùng kết quả/loading/lỗi; size có nguồn, văn bản, sản phẩm, thiếu dữ liệu, stale | `completed`, `stale`, `loading`, `error`, `fault`, `headingRef` | `onRetry()`, `onEdit()` | loading, product, size, need-info, no-result, ngoài bảng, lỗi, stale |
| FeedbackState | Khối thông báo dùng icon/chữ/tone; hành động đặt ở component cha | `title`, `children`, `tone='neutral'|'error'` | Không có callback riêng | need-info, thiếu dữ liệu, ngoài bảng, lỗi |
| Conversation | Lịch sử trong phiên, phân biệt người gửi và nút cuối hội thoại | `turns`, `busy` | `useChatAutoScroll`, click xuống cuối; callback scroll nội bộ | pending/sent/failed user turn, AI reply; đang đọc tin cũ |

Các props/callback trên là biên module UI đã triển khai trong bản thử, không phải endpoint hay contract API được Backend xác nhận. Hiển thị tách khỏi provider để thay phát lại bằng gateway của dự án sau này. Bảng nguồn mở bằng `details/summary` read-only trong `ProductContext`; không có modal bảng size hoặc chỉnh sửa dữ liệu bảng.

## 6. Ánh xạ dữ liệu lên giao diện

### 6.1 Sản phẩm

| Trường trên giao diện | Trường nguồn | Cách hiển thị | Khi thiếu/không hợp lệ |
|---|---|---|---|
| Mã | `products.baseCode` → `VerifiedProduct.code`/`product_card.data.code` | Giữ nguyên mã, gắn kết quả đúng sản phẩm | Thiếu mã: không ghép với bản ghi khác; thông báo dữ liệu sản phẩm chưa hợp lệ |
| Tên | `products.name` → `name` | Wrap nhiều dòng, không cắt mất mã khi quan trọng | “Chưa có tên sản phẩm”; vẫn giữ mã hợp lệ |
| Giá | `products.price`; biến thể `price` nếu có; null biến thể kế thừa product theo quy ước nguồn | Format `vi-VN`, VND/đ; ghi là giá mẫu | Thiếu: “Chưa có giá”; không mặc định 0, không lấy giá mẫu khác |
| Ảnh/alt | `productImages` → `files`; tham chiếu gốc từ `dataQuality.sourceImageReferences` | Chỉ tài nguyên đúng mã đã có; alt dựa trên tên/mã thật | “Chưa có ảnh”; lỗi tải chuyển cùng fallback; không đổi ảnh SKU khác |
| Thông tin cơ bản | `products.description` hoặc dữ liệu material được catalog xác minh | Nội dung có nguồn, không suy từ ảnh/tên thành thuộc tính mới | Ẩn phần hoặc “Chưa có mô tả”; DA0837 ghi chưa xác minh |
| Màu | `productVariants.colorId` → `colors.name`; `product_card.data.colors` | Liệt kê giá trị thật; không tạo swatch nếu không có mã màu | Không suy màu cụ thể; “Mặc định” giữ đúng ý nghĩa dữ liệu chưa xác định màu |
| Size biến thể | `productVariants.sizeCode`; `product_card.data.sizes` | Nhãn “Size trong dữ liệu mẫu” | Mảng trống: chưa có thông tin size, không là hết hàng |
| Tồn kho | `inventories.syncStatus/sourceQuantity`; `in_stock` nếu có | Chỉ như dữ liệu thử nghiệm, không là cam kết bán hàng | null/PENDING → “Chưa xác nhận”; không suy quantity 0 khi chưa xác nhận |
| Bảng size | `products.sizeChartId` hoặc kế thừa `categories.sizeChartId`; active `sizeCharts` và `sizeChartRows` | Tên bảng, đơn vị và nguồn; phân biệt body/garment nếu nguồn xác định | Thiếu hoặc nghĩa chưa rõ → chưa đủ cơ sở chọn size; không dùng bảng khác |

### 6.2 Thông tin khách và phản hồi

| Trường trên giao diện | Nguồn/kết cấu | Quy tắc |
|---|---|---|
| Nhu cầu | Message/draft cục bộ | Trim, ngăn rỗng/toàn khoảng trắng; tối đa 2.000 ký tự theo request Task 8; không mất khi lỗi |
| Ngân sách/mục đích | Nội dung khách thực sự nhập trong `note`; demo chưa có input ngân sách/dịp mặc riêng | Summary giữ ghi chú đúng như đã gửi; không tự suy dịp mặc từ danh mục hay coi ghi chú mới đã có phản hồi |
| Số đo | `entities` và `measurement_form.data.prefill`, fields của kịch bản | Label rõ cm/kg; chỉ xin đúng trường cần. Validation cú pháp/đơn vị không phải thuật toán tư vấn |
| Thông tin thiếu | `missing_fields`, `measurement_form.data.missing_fields` | Liệt kê rõ; `body_measurement` là nhóm, không là input mơ hồ. Field lạ phải báo cần xác nhận |
| Văn bản phản hồi | `reply_text` | Giữ lời có nguồn, text thuần; không render HTML không tin cậy |
| Sản phẩm đề xuất | `ui_components[type=product_card]` | Mỗi card xác thực shape, đúng mã/nguồn; không bịa khi payload thiếu |
| Size đề xuất | `size_result.data.recommended_size` | Chỉ hiển thị khi có và gắn đúng `product_code`/snapshot; không chọn từ `sizes[]` |
| Cơ sở tư vấn | `size_result.data.rule_applied` và bản ghi bảng tương ứng nếu đã có | Trích đúng nguồn, không thêm “95% phù hợp”; không cam kết vừa chắc chắn |
| Ngoài bảng | `recommended_size=null` kèm lời/semantics do provider có nguồn; mapping Task 10 cần xác nhận | Nói ngoài phạm vi, không tự gợi size gần nhất. Null riêng lẻ không đủ phân biệt ngoài bảng với thiếu dữ liệu |
| Nguồn lỗi | `error.code/retryable` hoặc lỗi vận chuyển cục bộ | Chỉ ánh xạ nội dung an toàn có hướng xử lý; không hiện stack, raw details, khóa, tool context |

`ui_components[].data` của Task 8 là dictionary, không bảo đảm đủ trường con. `response_model_exclude_none=True` có thể bỏ trường null khỏi JSON. UI phải phân biệt thiếu, null, mảng rỗng và số 0 có nguồn.

## 7. Trạng thái và chuyển trạng thái

Các nhãn `UI-*` là state cục bộ/adapter đề xuất. Không thêm chúng vào enum Backend đã có. `success`, `need_more_info`, `need_backend_data`, `out_of_scope`, `rejected`, `fallback`, `error` là các status đã có trong Task 8; ánh xạ Task 10 mới cần Đức/Lợi xác nhận.

| Trạng thái | Điều kiện | Nội dung hiển thị | Thao tác tiếp theo |
|---|---|---|---|
| UI-INITIAL | Chưa có input/kết quả | Hướng dẫn bắt đầu, nhãn mẫu, ba vùng có thứ bậc | Chọn sản phẩm hoặc nhập nhu cầu → editing |
| UI-NO-PRODUCT | Không có sản phẩm xác định cho tư vấn size | “Chưa chọn sản phẩm”; không hiển thị size vô chủ | Chọn đúng mẫu/đổi tiêu chí; tư vấn sản phẩm có thể tiếp tục nếu có nhu cầu |
| UI-EDITING | Khách đang nhập/chỉnh dữ liệu | Form và label, đơn vị; giữ nháp | Xem lại/validate |
| UI-VALID | Đủ trường theo kịch bản, cú pháp hợp lệ; trước khi bấm xác nhận/gửi | Form rõ mã, số đo, nhu cầu; nút xác nhận sẵn sàng | “Xác nhận & nhận tư vấn” → snapshot/pending; sửa → editing |
| UI-MISSING | Thiếu trường bắt buộc theo kịch bản | Tên từng trường cần bổ sung, link/focus tới input | Bổ sung rồi xác nhận; không yêu cầu vô cớ chiều cao/cân nặng |
| UI-INVALID | Số đo không là số dương, sai kiểu/đơn vị, câu rỗng hoặc vượt giới hạn | Thông báo cụ thể dưới field; không gọi provider | Sửa input; không mất thông tin khác |
| UI-PENDING | Đã gửi snapshot hợp lệ; provider chưa xong | “Đang đối chiếu dữ liệu mẫu…” và chỉ báo chờ; ngăn gửi lặp | Chờ; chỉnh dữ liệu làm response cũ mất hiệu lực |
| UI-SIZE-SUCCESS | Response hợp lệ có sản phẩm, size và lý do nguồn, đúng snapshot | Văn bản + sản phẩm + size + cơ sở tham chiếu; nhãn phát lại nếu demo | Xem bảng nguồn nếu có; sửa/tư vấn lại |
| UI-PRODUCT-ONLY | Có sản phẩm/lời tư vấn nhưng không có size đủ căn cứ | Sản phẩm và “Chưa đủ dữ liệu để đề xuất kích cỡ” khi khách đang xin size | Bổ sung thông tin hoặc chọn mẫu có dữ liệu |
| UI-MISSING-CHART | Không có bảng phù hợp hoặc bảng chỉ tham khảo/chưa rõ nghĩa | Nói thiếu bảng/không đủ căn cứ; vẫn giữ sản phẩm đã biết | Xem thông tin có sẵn, đổi sản phẩm hoặc chờ xác minh |
| UI-NO-RESULTS | Nguồn xác nhận đã tìm xong nhưng không khớp | Giữ câu đã tìm trong ProductContext và kết quả; bộ chọn tùy chọn để tư vấn tiếp, không báo lỗi bắt buộc chọn | Chọn mẫu khác hoặc điều chỉnh tiêu chí; không báo hết hàng |
| UI-NEED-INFO | `need_more_info` và trường thiếu có căn cứ | Câu hỏi lại và thông tin khách đã cung cấp | Bổ sung đúng trường, gửi lại snapshot mới |
| UI-OUT-OF-RANGE | Provider có căn cứ xác nhận số đo ngoài phạm vi bảng | “Thông tin nằm ngoài phạm vi bảng size”; không gợi size gần nhất | Sửa số đo nếu nhập sai, chọn mẫu khác, chờ nhân viên xác nhận ngoài demo |
| UI-MALFORMED | Response thiếu `reply_text`, sai shape/field, mã sản phẩm không khớp hoặc size không hợp lệ | “Phản hồi chưa đủ thông tin để hiển thị”; không hiện dữ liệu lỗi như thành công | Thử lại nếu cho phép; kiểm tra adapter với Đức/Lợi |
| UI-NETWORK/TIMEOUT | Không có response dùng được trong thời gian chờ/lỗi vận chuyển mô phỏng | Thông báo lỗi an toàn, dữ liệu đã nhập còn nguyên | Thử lại bằng snapshot hợp lệ; sửa thông tin nếu muốn |
| UI-RETRY | Khách bấm thử lại sau lỗi có thể retry | Loading ở cùng ngữ cảnh; không nhân đôi yêu cầu đang pending | Thành công/thiếu/lỗi; không tự retry vô hạn |
| UI-STALE | Product/input revision đổi sau xác nhận hoặc trong khi pending | Kết quả cũ ghi cần cập nhật; pending cũ không được thắng request mới | Xác nhận lại rồi tư vấn lại |
| UI-PARTIAL-PRODUCT | Một trường ảnh/giá/mô tả của sản phẩm thiếu | Fallback riêng theo trường; phần có dữ liệu vẫn đọc được | Tiếp tục đọc hoặc chọn mẫu khác; không biến thành lỗi mạng toàn màn |
| UI-TEXT-ONLY | Response có văn bản hợp lệ, không yêu cầu/đề xuất sản phẩm | Chỉ văn bản; không tự gắn trạng thái không tìm thấy | Tiếp tục câu hỏi hoặc chọn sản phẩm |

`need_backend_data` là lời chờ dữ liệu có thể kèm tool calls, không phải lỗi. Browser không thực thi tool. Nếu gateway tương lai chỉ trả response cuối, UI dùng loading cục bộ. Không giả có SSE/progress đã được tích hợp. `fallback` có reply dùng được không tự biến thành mất kết nối.

### Bộ chọn tình huống để review demo

Tên scenario điều khiển việc trình bày/phát lại, không phải trạng thái API mới. Một scenario có thể đi qua nhiều state cục bộ (ví dụ lỗi → thử lại → loading → kết quả). Bộ điều khiển đặt ngoài vùng khách hàng.

| Scenario ID | Mục tiêu quan sát | Nguồn nội dung/kết quả |
|---|---|---|
| `initial` | Hướng dẫn bắt đầu; chưa có kết quả | State UI, copy đề xuất |
| `unselected` | Chưa có ngữ cảnh sản phẩm cho xin size | State UI; không tự chọn sản phẩm thay khách |
| `valid` | Thông tin đủ, xem lại/xác nhận trước tư vấn | Số đo thử nghiệm có nhãn; chưa phải AI đã trả kết quả |
| `missing_required` | Chỉ rõ trường còn thiếu đúng mẫu | `missing_fields` từ response ghi lại |
| `need_info` | Đã gửi thông tin một phần, pipeline hỏi bổ sung | Response ghi lại cho DA0831 ngực 85cm và còn thiếu eo; khác lỗi validation form |
| `invalid` | Số đo/cú pháp sai, thông báo cạnh field | Validation UI; không gọi provider để chọn size |
| `loading` | Chờ có chữ và chỉ báo, khóa gửi lặp | Độ trễ của provider mô phỏng |
| `success` | Sản phẩm và size có nguồn, cơ sở tư vấn | Response pipeline mẫu được ghi lại |
| `product_only` | Sản phẩm có thông tin nhưng chưa có cơ sở size | Response ghi lại; không sinh size |
| `reference_only` | Có số đo nhưng bảng chỉ là thông số áo tham khảo | AO0474 và response ghi lại; không tự suy size phù hợp cơ thể |
| `missing_chart` | Cách trình bày thiếu bảng | UI fault injection ghi nhãn; không khẳng định sản phẩm gốc thật sự thiếu bảng |
| `no_results` | Đã tra nhưng không khớp, giữ tiêu chí | Response ghi lại và provenance; không suy từ mảng rỗng đơn thuần |
| `out_of_range` | Ngoài phạm vi bảng, không chọn cỡ gần nhất | Response ghi lại, không tính trên Frontend |
| `invalid_response` | Payload thiếu/sai trường bị chặn | UI fault injection; thông báo an toàn |
| `network` | Giữ input và hướng thử lại | UI fault injection; không là sự cố Backend thật |
| `timeout` | Quá thời gian chờ, không mất form | UI fault injection; timeout chính thức chưa chốt |
| `retry` | Lỗi rồi thử lại cùng ngữ cảnh | Provider mô phỏng và snapshot UI; không nhân bản yêu cầu pending |
| `edited` | Kết quả cũ cần cập nhật sau sửa | Revision cục bộ; không sử dụng lại size cũ cho đầu vào mới |
| `partial_product` | Thiếu ảnh/giá/mô tả riêng từng field | UI fault injection giữ mã/provenance; không sửa dữ liệu gốc |
| `long_content` | Tên/đoạn phản hồi dài và wrap | Nội dung có nguồn hoặc nhãn thử bố cục; không thêm thuộc tính sản phẩm |

## 8. Tính nhất quán khi sửa thông tin và xử lý bất đồng bộ

State dùng chung giữ `draft`, sản phẩm hiện tại, `submitted` snapshot đã xác nhận/gửi, `completed` kết quả gắn snapshot, `revision`, `busy`, `error`, `turns`, `fault`, `scenario`. Các ref `revisionRef`, `generation`, `active` và `busyRef` giữ kiểm soát đồng bộ; `lastAttempt` giữ draft/message/revision/turnId của lần gửi. Provider không tự ghi state component.

1. Mỗi thay đổi sản phẩm/nhu cầu/số đo tăng revision; xác nhận trước đó mất hiệu lực. Kết quả cũ vẫn có thể giữ để tham khảo nhưng phải hiện stale rõ ràng.
2. Gửi tạo `turnId` và số `generation` cho lần chờ, chụp draft/revision bất biến. Ref khóa đồng bộ chặn double-click trước khi React rerender. Request ID bên trong response phát lại giữ nguyên provenance của lần capture, không được coi là request ID mạng mới của browser.
3. Response chỉ được commit nếu `AbortSignal` chưa hủy, `generation` còn hiện hành và revision vẫn đúng. Abort/cancel hỗ trợ tiết kiệm tài nguyên; kiểm tra generation/revision vẫn bắt buộc vì provider có thể không tuân abort.
4. Sửa dữ liệu lúc pending đánh dấu response cũ không còn áp dụng. Không để response cũ ghi đè input hoặc result mới. Đổi tình huống review cũng hủy hiệu lực request trước.
5. Retry giữ dữ liệu khách và ngữ cảnh lỗi, dùng lại `lastAttempt`/`turnId` khi revision chưa đổi; user turn chuyển failed → pending → sent. Sửa input xóa lỗi, tăng revision và cần gửi bản mới; không gửi lén snapshot cũ dưới label mới. Không thêm hai user turn giống nhau cho cùng lần retry.
6. Không lưu số đo vào localStorage, cookie, tài khoản hoặc đồng bộ ngoài phạm vi. Chỉ giữ trong bộ nhớ phiên demo; tải lại có thể đặt lại dữ liệu.

Đây là thiết kế state của UI. Semantics idempotency Backend, timeout chính thức, history tối đa và retry qua gateway cần Đức/Lợi/Nhân xác nhận khi tích hợp sau.

## 9. Contract và kiểu dữ liệu đề xuất

UI tái sử dụng field của Task 8 ở biên provider. Không đặt `X-Service-Key`, khóa nhà cung cấp, raw tool payload hay context xác thực trong trình duyệt. Backend-to-AI `POST /v1/ai/orchestrate` chưa phải endpoint browser được phép gọi trực tiếp.

Các kiểu bên dưới là trích rút đúng từ `src/types.ts` và `provider.ts`; các type UI/provider này là **contract module UI đề xuất cần xác nhận khi nối Backend**, không phải API Task 10 đã thống nhất. Type `ChatResponse`, `ProductSuggestion` và `normalizeTask8Response` được tái sử dụng từ chatbot cũ.

```ts
type Measure = 'chest' | 'waist' | 'hip';
interface CustomerDraft {
  productCode: string;
  goal: 'product' | 'size';
  note: string;
  chest: string;
  waist: string;
  hip: string;
  referenceMeasure: Measure;
}
type FaultMode = 'none' | 'network' | 'timeout' | 'invalid_response'
  | 'missing_chart' | 'partial_product' | 'loading';
type ResultKind = 'size' | 'product' | 'need_info' | 'no_result'
  | 'out_of_range' | 'insufficient' | 'unrecorded';
interface ConsultationResult {
  normalized: ChatResponse;
  kind: ResultKind;
  productCode: string;
  size: string | null;
  rule: string | null;
  missingFields: string[];
  products: ProductSuggestion[];
  recordId: string;
  message: string;
}
interface CompletedConsultation {
  result: ConsultationResult;
  draft: CustomerDraft;
  revision: number;
  turnId: string;
}
interface DisplayError {
  code: 'network' | 'timeout' | 'invalid_response';
  title: string;
  message: string; // Nội dung an toàn do UI kiểm soát.
}
interface ResponseProvider {
  send(message: string, productCode: string, options: {
    signal: AbortSignal;
    fault: FaultMode;
    retry: boolean;
  }): Promise<ConsultationResult>;
}
```

`SampleProduct` giữ mã/tên/giá nullable, màu/size, chart ID/rows/required fields, ảnh nullable và cờ stock mẫu. `buildMessage` chỉ đóng gói trường đang nhìn thấy thành message Task 8; không chọn size. `activeMeasures` lấy trường từ required fields của mẫu và lựa chọn số đo tham khảo. Giá trị input giữ dạng string để bảo toàn nháp và hiển thị lỗi định dạng.

Response được chuẩn hóa qua `normalizeTask8Response` trước khi render. Provider chờ 650ms bình thường, 30 giây cho case `loading`; mạng/timeout là lỗi được ném có kiểm soát chứ chưa kết nối mạng thật. `retry=true` bỏ lỗi fault của lần đầu rồi thử lookup bản ghi. Provider chỉ tìm record có message khớp chính xác và history rỗng. Message chưa ghi nhận (kể cả thêm ghi chú) trả `kind=unrecorded`, không tự sửa số đo hoặc nội suy size. Các case ngoài dữ liệu được ghi nhãn giới hạn bản thử.

20 response đã capture bằng TestClient offline và 54 assertion được ghi tại `qa/fixture-capture-results.json`; đó là bằng chứng fixture capture, không thay cho kết quả UI hoặc kiểm thử pipeline Task 10 thật. Các mapping `no_result` dựa case đã ghi (“Tìm đầm dưới 1 nghìn”), `out_of_range` dựa size block không có size trong bộ record là quy tắc adapter demo cần Đức/Lợi xác nhận cho contract tổng quát.

## 10. Responsive và khả năng sử dụng

| Kích thước mục tiêu | Bố cục | Quy tắc thao tác |
|---|---|---|
| 1440px | Container tối đa 1248px; từ 1024px grid hai cột tỉ lệ 1:1.1; trái sản phẩm+form, phải kết quả+summary+hội thoại | Cột kết quả sticky top 24px; trang vẫn cuộn tự nhiên; hội thoại có vùng cuộn riêng |
| 768px | Một cột, container tối đa 720px; ưu tiên thứ tự sản phẩm → form → kết quả → summary → hội thoại | Không dồn 3 vùng vào 3 cột hẹp; card đọc được và nút không tràn |
| 375px | Một cột; thứ tự DOM sản phẩm → form → kết quả → summary → hội thoại, bộ review cuối trang | Input tối thiểu 16px, nút 44px; ảnh và giá co theo width; không tràn ngang; safe-area phù hợp |

Không cố định composer/CTA che nội dung khi bàn phím mở. Ưu tiên flow trang tự nhiên; nếu có sticky action thì phải chừa khoảng bù, hỗ trợ `100dvh` và safe area. Danh sách sản phẩm xếp dọc hoặc dùng hàng ngang đủ lớn, không ép nhiều card nhỏ cùng hàng mobile.

Mỗi input có `label` và `id`; label số đo có `(cm)`, đơn vị cm hiện thêm trong ô và hướng dẫn liên kết. Trường bắt buộc có `aria-required=true`; số đo tham khảo AO0474 là tùy chọn; bộ chọn sản phẩm trong kết quả tìm không khớp cũng là tùy chọn để tư vấn tiếp. Validation nối bằng `aria-describedby` tới cả lỗi và hướng dẫn đơn vị, sai trường có `aria-invalid`. Khi gửi lỗi form, focus tới lỗi đầu tiên. Khi kết quả của request hiện hành đến, heading kết quả nhận focus với `preventScroll`; sửa form lúc chờ hủy request nên phản hồi cũ không được chiếm focus. Nút sau form chủ động gọi `onViewResult()` để focus và cuộn tới kết quả khi khách bấm; dùng cuộn `auto` nếu reduced motion, `smooth` trong trường hợp còn lại. Vùng trạng thái dùng `role=status`/`aria-live=polite`, lỗi cần chú ý dùng alert phù hợp; transcript dùng `aria-live=off` để tránh đọc lặp.

Các nút có tên truy cập được, focus-visible rõ và thao tác bàn phím. Đây là form có nút xác nhận/gửi, không phải composer chat tự do: textarea ghi chú dùng Enter xuống dòng tự nhiên, không có handler Enter để gửi nhầm khi IME hoàn tất ký tự. Submit form vẫn qua validation và chặn pending. Có text cùng icon cho pending/lỗi/stale; không chỉ dùng màu. Tên dài/URL dài dùng wrap; không render HTML không tin cậy. Reduced motion tắt nhấp nháy/cuộn động không cần thiết.

## 11. Phương pháp kiểm tra và điều kiện kết luận

Kiểm tra render, hành vi demo và pipeline thật là ba mức khác nhau. Tài liệu kiểm tra phải có tiêu chí, cách thực hiện, quan sát thực tế, bằng chứng và giới hạn. Chỉ ghi PASS khi đã chạy/quan sát đúng ca; ảnh tĩnh không chứng minh logic API hoặc độ đúng size.

Các nhóm cần kiểm tra: 375/768/1440px không tràn; label/focus/bàn phím; gửi rỗng/lặp/IME; thiếu số đo và đơn vị; loading; response có/không size; thiếu bảng; không tìm thấy; ngoài bảng; response lỗi shape; timeout/retry giữ input; đổi product/input làm stale; response cũ đến muộn; thiếu ảnh/giá/mô tả; dữ liệu dài. Kiểm thử Frontend dùng response phát lại không được ghi là kiểm thử AI thật.

## 12. Những điểm còn cần xác nhận trước phát triển/integration

- **Đức/Lợi:** JSON chính thức Task 10, no-results/out-of-range/need-backend mapping, required fields theo từng sản phẩm, kết quả/rule size, giới hạn lỗi và timeout. Xác nhận cách browser gọi gateway, không đưa khóa AI vào UI.
- **Thức/Đỗ Thanh Tiến:** hash fixture chuẩn, mô tả DA0837, quy tắc bảng/body/garment, ảnh, dòng XL ước tính, stock PENDING, size biến thể và màu Mặc định.
- **Tài/Nguyễn Trung Tiến:** nội dung câu hỏi, lời giải thích và cảnh báo; dữ liệu nào bắt buộc cho từng kịch bản; không cam kết vừa chắc chắn.
- **Quốc/Nhân:** mức tương thích module/contract và biên tích hợp dự kiến; giữ thử nghiệm độc lập.
- **Ánh Nguyên:** chạy lại với API Task 10 khi có, kiểm thử thiết bị/IME/bàn phím thật; nhận các ca UI và ghi bằng chứng mới.
- **Nhóm trưởng/Phúc:** tổ chức review và xác nhận tiến độ. Chưa có bằng chứng nghiệm thu trong bộ UI.

Bộ bàn giao chỉ kết luận phần Frontend/UI đã tạo và đã kiểm tra có bằng chứng. Theo yêu cầu cập nhật, lưu source và sản phẩm review riêng trên nhánh `giao-dien-mau-ai`, tại `docs/ui-product-size-consultation/`. Không merge nhánh, không deploy, không sửa pipeline và không tuyên bố toàn Task 10 hoàn thành. Cấu hình đường dẫn hỗ trợ workspace cũ lẫn cấu trúc clone có `chatbot-source/` ở gốc; hook cuộn được sao chép nguyên nội dung trong `src/inherited/` để không sửa module chatbot chung.

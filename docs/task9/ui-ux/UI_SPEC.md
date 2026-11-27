# Đặc tả UI/UX Task 9 — AI Sales Assistant

**Phụ trách:** Nguyễn Đặng Xuân Phát — AI Frontend/UI/UX.

**Ngày chuẩn bị bộ review:** 26/11/2026. **Trạng thái:** bản đề xuất sẵn sàng để nhóm review; chưa ghi nhận phê duyệt.

**Lịch theo yêu cầu hiện tại:** thực hiện 24–28/11/2026; bàn giao review 27/11/2026 lúc 18:00; chốt Task 28/11/2026 lúc 22:00, giờ Việt Nam (UTC+7).

## 1. Phạm vi và căn cứ

Bộ thiết kế hoàn thiện cửa sổ chatbot, hội thoại và thông tin sản phẩm trên **màn hình thử nghiệm độc lập**. Task 9 của Phát chỉ yêu cầu thiết kế mẫu; **không cần lập trình Frontend hoặc tích hợp Website để hoàn thành phần thiết kế**. HTML/CSS/JavaScript trong `mockups/` là định dạng chỉnh sửa được, có tương tác mô phỏng để review; không phải ứng dụng AI, không gọi dịch vụ thật và không thay pipeline.

Không bổ sung giỏ hàng, đặt hàng, đăng nhập, thanh toán, CRM hoặc nhúng Website. Các mẫu đơn nháp/xác nhận đơn và chuyển nhân viên từng có trong bộ Task 8.2 không được đưa vào luồng Task 9 này. Việc tồn tại component ở source cũ không mở rộng phạm vi hiện tại.

| Căn cứ | Phần kế thừa | Giới hạn kết luận |
|---|---|---|
| Task 7 | Phân lớp giao diện — điều phối — dịch vụ AI; lịch sử hội thoại và dữ liệu có nguồn | Không viết lại hoặc kiểm thử lại pipeline trong bộ UI/UX này |
| Task 8 | Phản hồi `reply_text`, `ui_components`, trạng thái hỏi thêm và chờ Backend; giới hạn nội dung/lịch sử đã mô tả trong hợp đồng | Ánh xạ cho Task 9 còn cần Đức/Lợi xác nhận; xem `CONTRACT_MAPPING.md` |
| Task bổ sung 8.2 và package v0.2.0 | Phân biệt người dùng/trợ lý, composer, loading, lỗi/thử lại, giữ phiên trong bộ nhớ, nhịp chữ và màu đỏ đã dùng | Các số kiểm thử ở Task 8.2 không phải kết quả kiểm thử bộ Task 9 này |
| Phân công và quy tắc Task 9 | Mockup, thẻ sản phẩm, chỉ hỏi thông tin cần thiết còn thiếu, dữ liệu mẫu và chuẩn bị review | Không coi dàn ý báo cáo hoặc kế hoạch trong tài liệu là sản phẩm đã triển khai |
| Dữ liệu mẫu nhánh `hoangthuc` | Tên, mã, giá và biến thể của hai sản phẩm minh họa có truy vết | Là dữ liệu mẫu; không chứng minh giá/tồn kho hiện tại của shop |

Bảng đầu vào, vị trí nguồn, bằng chứng đã kiểm tra và người phối hợp được giữ tại [INPUTS.md](INPUTS.md). Chi tiết sản phẩm nằm tại [sources/DATA_TRACEABILITY.md](sources/DATA_TRACEABILITY.md); không sao chép một bảng nguồn thứ hai vào tài liệu này.

**Phân biệt mức độ xác nhận:**

- **Có căn cứ đọc được:** nội dung phân công, hợp đồng/source Task 7–8 và các bản ghi mẫu đã kiểm tra trong bộ nguồn. “Đã kiểm tra nguồn” không có nghĩa nhóm đã duyệt thiết kế.
- **Phương án đề xuất:** màu/font/bố cục Task 9, lời chào, câu gợi ý, thông báo trạng thái, cách nhóm thẻ và ánh xạ trạng thái UI chưa có mã tương ứng.
- **Còn phụ thuộc:** phản hồi/kịch bản Task 9 đã được nghiệp vụ duyệt, trường ảnh và mô tả, ý nghĩa màu mặc định, cách thể hiện tồn kho mẫu, API hướng trình duyệt và các tài liệu kiểm thử/nghiệm thu chưa tìm thấy trong nguồn đã kiểm tra.

## 2. Hướng thiết kế và bố cục

Giữ hướng For Her đã dùng trong Task 8.2: nền trắng, chữ đậm dễ đọc, màu đỏ `#aa1e1e`, đỏ đậm cho chữ/focus `#951d1d`, chữ chính `#252020`. Đây là **phương án đề xuất kế thừa bản thử**, chưa phải bộ nhận diện được nhóm duyệt. Font stack `Open Sans`, `Segoe UI`, Arial, sans-serif; dùng font sẵn có, không tải font ngoài để xem bộ mockup. Nhóm Web cần chốt font khi triển khai.

| Quy tắc | Đặc tả đề xuất |
|---|---|
| Chữ | Nội dung/ô nhập 16px; thông tin phụ 13–14px; header 18–20px; line-height nội dung khoảng 1,5–1,65 |
| Khoảng cách | Nhịp 4/8px; lề trong chính 16–24px; tách tin nhắn 20–24px; thẻ không ép nội dung thành nhiều cột nhỏ |
| Màu trạng thái | Lỗi có icon, nội dung và hướng dẫn; loading có nhãn; không dùng màu làm tín hiệu duy nhất |
| Điều khiển | Vùng bấm tối thiểu 44×44px; focus viền rõ; nút gửi/đóng có tên truy cập |
| Hội thoại | Người dùng căn phải, nền đỏ nhạt; AI căn trái trên nền trắng, có nhãn tác giả; sản phẩm nằm ngay dưới phần giải thích AI |
| Dấu hiệu thử nghiệm | Nhãn thử nghiệm độc lập và dữ liệu mẫu luôn được nhận biết; bộ chọn trạng thái nằm ngoài khung chat và ghi rõ chỉ dùng review |

**Desktop 1440px:** khung chat rộng tối đa khoảng 560px, chiều cao `min(820px, 100dvh - 150px)` và bị giới hạn theo chiều cao cửa sổ. Header/composer đứng yên; chỉ vùng hội thoại cuộn. Màn hình nền là trang review độc lập, không giả làm Website đang được nhúng chatbot.

**Tablet 768px:** giữ một khung tối đa khoảng 560px, căn giữa; không đặt thêm cột sản phẩm cạnh hội thoại. Nhóm sản phẩm xếp dọc để giữ độ rộng đọc.

**Mobile 375px:** khung chiếm phần không gian còn lại dưới thanh công cụ review; trong sản phẩm thật, khung có thể dùng toàn màn hình. Không tràn ngang. Composer bám đáy vùng nhìn, tính safe area; chiều cao dựa trên viewport thực khi có hỗ trợ. Bàn phím ảo thực tế trên thiết bị cần được kiểm thử ở bước triển khai, không suy từ ảnh chụp viewport desktop.

### Sơ đồ vị trí trên Website — chỉ ở mức thiết kế

Xem [thư viện ảnh/mockup](../ui_mockup/index.html), sơ đồ desktop [SVG](../ui_mockup/desktop-placement.svg) / [PNG](../ui_mockup/desktop-placement.png) và mobile [SVG](../ui_mockup/mobile-placement.svg) / [PNG](../ui_mockup/mobile-placement.png). Hai SVG chỉnh sửa được bổ sung cách đặt launcher/cửa sổ theo Task 8.2; màn hình độc lập trong `mockups/` vẫn là bản chính về hội thoại và trạng thái Task 9.

| Khung tham chiếu | Vị trí đề xuất trong sơ đồ | Giới hạn |
|---|---|---|
| Desktop 1440×1000 | Launcher góc phải dưới: cách phải 24px, đáy 24px, cao 52px. Panel rộng 440px, cách phải 24px, đáy 96px, cao tối đa 740px; header/composer cố định, hội thoại cuộn riêng | Thông số kế thừa Task 8.2, khác khung 560px của trang review độc lập; chưa được đối chiếu với mọi trang Website thật |
| Mobile 375×812 — đóng | Launcher 52×52px, cách phải 16px, đáy 88px. Sơ đồ dành vùng đáy 72px để minh họa khoảng tránh điều khiển cố định | Vùng 72px là giả định bố cục có nhãn, không khẳng định Website đang có thanh điều khiển đó; không thêm giỏ hàng/thanh toán |
| Mobile 375×812 — mở | Panel chiếm toàn vùng màn hình, có đóng rõ ràng, composer xét safe area; hội thoại cuộn trong panel | Chỉ mô tả hành vi thiết kế; chưa nhúng vào Website hoặc kiểm chứng bàn phím/điều khiển thật của Website |

Căn cứ kế thừa: `Task8.2/ai-sales-assistant/UI_SPEC.md` và `TASK13_HANDOFF.md` là tài liệu làm việc cục bộ Task 8.2 đã đọc, không kèm bộ bàn giao này. Nguồn chia sẻ được của offset cấu hình là [styles.css](https://github.com/nthp-stack/for-her-fashion-ai/blob/14537c57ab5e68f541a284ba2e3bb35465e46816/chatbot-source/src/styles.css) và [ForHerChatbot.tsx](https://github.com/nthp-stack/for-her-fashion-ai/blob/14537c57ab5e68f541a284ba2e3bb35465e46816/chatbot-source/src/ForHerChatbot.tsx) ở commit Task 8.2 xác định. Nhóm Web cần đối chiếu lại sticky mua hàng, cookie banner, thanh điều hướng, menu/modal, safe area và z-index trước bất kỳ bước tích hợp sau này. Các offset trên là **đề xuất**, không phải bằng chứng không che điều khiển trên Website thật.

Nền Website trong sơ đồ là khung bố cục minh họa, không phải ảnh chụp shop hoặc dữ liệu bán hàng mới. Không có kết nối Website, CRM hoặc thanh toán; không cần triển khai React để xem/duyệt hai sơ đồ này.

## 3. Thành phần giao diện

| Thành phần | Mục đích/nội dung | Hành vi | Dữ liệu cần | Desktop/mobile |
|---|---|---|---|---|
| Mở/thu gọn | Mở màn hình tư vấn; nút thu gọn dễ thấy | Thu gọn không xóa hội thoại trong phiên; mở lại giữ nội dung; focus trở về nút mở khi thu gọn | `open`, phiên bộ nhớ | Màn hình chính độc lập; sơ đồ Website riêng đề xuất vị trí launcher/khoảng tránh. Chưa xác nhận không che nút trên Website thật |
| Header | AI Sales Assistant; mô tả vai trò ngắn; nhãn thử nghiệm | Tên trợ lý không tạo cam kết dữ liệu trực tiếp từ shop | Tên, mô tả UI đề xuất | Không cắt nút đóng khi tiêu đề xuống dòng |
| Transcript | Lịch sử có nhãn Người dùng/AI | Cuộn riêng, wrap chuỗi dài; không giành vị trí đọc tin cũ | Danh sách tin nhắn, phase | Mobile dùng toàn bề ngang còn lại |
| Ban đầu/gợi ý | Hướng dẫn nhập nhu cầu; câu gợi ý tổng quát | Chọn gợi ý điền composer để người dùng xem/sửa trước khi gửi | Chuỗi gợi ý UI đề xuất | Nút đủ lớn; không yêu cầu cung cấp ngân sách/màu trong mọi trường hợp |
| Tin nhắn AI | Giải thích ngắn rồi nhóm sản phẩm nếu có | Văn bản được hiển thị như text, không thực thi HTML | `reply_text`; block hợp lệ | Độ dài được wrap; không ẩn điều kiện quan trọng sau dấu ba chấm |
| Nhóm sản phẩm | Thẻ đọc được, có mã truy vết và nhãn mẫu | “Xem thông tin mẫu” mở hộp thoại đọc dữ liệu cục bộ; không thêm vào giỏ hoặc đi thanh toán | Hai bản ghi trong `selected-products.json` | Thẻ xếp dọc; ảnh/placeholder không bóp phần chữ dưới mức đọc được |
| Composer | Label, textarea, nút gửi, hướng dẫn phím, bộ đếm | Enter gửi; Shift+Enter xuống dòng; bỏ qua Enter khi IME đang composing; giữ nội dung nếu lỗi | `draft`, `pending`, lỗi nhập | Ô nhập 16px; tự tăng đến giới hạn rồi cuộn riêng |
| ChatStatus | Đang xử lý, lỗi/thử lại, thông báo không có kết quả | Có thông báo đọc màn hình phù hợp; lỗi không xóa câu hỏi | Trạng thái UI, lỗi an toàn | Không đẩy nút gửi ra ngoài vùng nhìn |
| Nút “Đến phản hồi mới” | Giúp trở về cuối khi đang đọc đoạn cũ | Chỉ xuất hiện khi có nội dung mới và người dùng không ở gần cuối | Vị trí cuộn, cờ nội dung mới | Vùng bấm 44px; không phủ composer |
| Hộp thoại thông tin mẫu | Đối chiếu sản phẩm ngay trong thử nghiệm | Mở/đóng bàn phím; trả focus đúng nút đã mở; chỉ đọc | Cùng một bản ghi nguồn với thẻ | Không vượt chiều rộng; nội dung dài cuộn trong modal |

Các tên component là gợi ý thiết kế, không phải tuyên bố đã triển khai React mới. Xem cây trách nhiệm và props dự kiến trong [HANDOFF.md](HANDOFF.md).

## 4. Luồng và quy tắc tương tác

**Luồng chính:** mở màn hình thử nghiệm → xem hướng dẫn → nhập câu hỏi → gửi → thấy trạng thái chờ → đọc lời đáp/sản phẩm → xem thông tin mẫu hoặc tiếp tục hội thoại.

1. Trim để kiểm tra rỗng; không gửi chuỗi chỉ có khoảng trắng. Nội dung quá 2.000 Unicode code point hiển thị lỗi và không gửi. Giới hạn này kế thừa Task 8, cần Đức/Lợi xác nhận cho cổng Task 9.
2. Trong khi một yêu cầu đang chạy, khóa gửi tiếp và các thao tác gây gửi lặp. Người dùng vẫn được đọc/cuộn và thu gọn; không xóa nội dung đang gõ tùy tiện.
3. Enter chỉ gửi khi không `isComposing`/IME; Shift+Enter xuống dòng. Luồng phải xử lý cả nút gửi và bàn phím qua cùng một kiểm tra.
4. Giữ văn bản câu hỏi đã lỗi và yêu cầu gốc. “Thử lại” dùng cùng một lượt gửi về mặt UI, không thêm hai bong bóng người dùng. Backend cần chốt quy tắc `request_id`/idempotency riêng.
5. Loading có text “Đang xử lý” và dấu chờ. Chỉ thay tin tạm bằng kết quả cuối trong cùng vị trí nếu gateway hỗ trợ progress; browser không tự chạy tool Backend.
6. Tự cuộn khi đang gần cuối hoặc vừa chủ động gửi; khi đang đọc tin cũ, giữ vị trí và cho phép bấm “Đến phản hồi mới”. Không chỉ dựa vào số tin vì nội dung một tin có thể đổi từ chờ thành kết quả.
7. Nội dung dài dùng `overflow-wrap:anywhere`, chiều rộng co giãn và cuộn transcript; không làm chiều rộng trang tăng.
8. Thu gọn/mở lại giữ hội thoại **trong bộ nhớ của cùng lần mở trang**. Không thêm localStorage, đồng bộ tài khoản hoặc lưu số đo lâu dài; tải lại trang khởi tạo phiên mới của mockup.
9. Lỗi hiển thị diễn đạt an toàn. Không render stack trace, khóa nhà cung cấp, nội dung tool hoặc dữ liệu nhạy cảm.

**Cách hoạt động của bản trình bày:** bộ chọn review quyết định nhánh kết quả; sau khi gửi có khoảng chờ mô phỏng để nhìn rõ loading. Bản này không hiểu ý định câu hỏi, không gọi AI và không chứng minh tính đúng đắn của lời tư vấn. Tất cả lời AI/lời chào/thông báo minh họa đều là copy thiết kế đề xuất, kể cả khi chứa dữ liệu sản phẩm đã truy vết.

## 5. Thẻ sản phẩm và ánh xạ nguồn

Hai sản phẩm chọn để minh họa: **AO0839, ID 2** (350.000đ) và **DA0837, ID 18** (520.000đ). Các tên và giá hiển thị phải được đọc từ `sources/selected-products.json`, không gõ một giá khác trong mockup. Nguồn chính xác, commit và JSON pointer nằm trong `sources/DATA_TRACEABILITY.md`.

| Trường trên giao diện | Trường dữ liệu nguồn | Cách hiển thị | Khi thiếu/chưa rõ |
|---|---|---|---|
| Mã | `products[].baseCode`: `#/data/products/1/baseCode` và `#/data/products/8/baseCode` | Hiển thị **Mã SP**, không gọi là SKU biến thể | Không đoán mã từ tên; bản ghi chưa xác định mang nhãn khung chờ |
| Tên | `products[].name`: `#/data/products/1/name` và `#/data/products/8/name` | Giữ nguyên dấu/tên; wrap toàn bộ tên dài | “Chưa có tên trong dữ liệu mẫu”; không tự đặt tên thời trang |
| Ảnh và alt | `productImages → files`, metadata URL trong `dataQuality.sourceImageReferences`; chưa nhận asset ảnh | Hiển thị placeholder chữ **Chưa có ảnh** | Không gán ảnh trên Website hoặc ảnh của SKU khác; alt ảnh chỉ có ý nghĩa khi nhận được ảnh đã đối chiếu đúng mã |
| Giá | `products[].price` của hai record; thẻ cấp sản phẩm chưa chọn biến thể | Định dạng `vi-VN`; VND căn cứ `#/testScenarios/0/pass_criteria/2`, là ánh xạ đề xuất vì Product không có field currency | “Chưa có giá”; không dùng 0 đồng. Khung kiểm tra thiếu giá không được gắn giả vào hai bản ghi có giá |
| Tóm tắt | `products[].description` | AO0839 trích nguyên văn “- Chất liệu : Lụa, không lót.”; DA0837 hiện “Mô tả đang chờ xác nhận” vì description ghi tên/mã DA0836 | Ẩn mô tả hoặc thông báo chưa có mô tả; không dùng chất liệu/số đo/XL từ mô tả mâu thuẫn |
| Size | `productVariants[].sizeCode`, lọc đúng `productId`, sắp theo `sizes.sortOrder` | S/M/L theo biến thể của từng mẫu; nhãn “size trong dữ liệu”, không phải “size còn hàng” | “Chưa có thông tin size”; không tự suy size theo số đo |
| Màu | Join `productVariants.colorId → colors.id` | AO0839 dùng tên màu thật trong fixture; DA0837 có nguồn “Mặc định”, đề xuất hiển thị **Màu chưa xác định** | Cần Thức/Tiến xác nhận ý nghĩa giá trị mặc định; không suy “xanh” từ tên DA0837 hoặc tạo swatch HEX |
| Tồn kho | `inventories`, cờ `#/dataQuality/inventoryFixture/isSynthetic=true` | **Không hiển thị** trong mockup này; không cam kết còn/hết hàng thật | Khi triển khai, trạng thái chưa xác nhận không được đổi thành “hết hàng” |
| Hành động | ID/mã của chính bản ghi hiển thị | “Xem thông tin mẫu” mở modal cục bộ cùng dữ liệu | Không tạo link chết; không điều hướng tới giỏ hàng/thanh toán |

Không có asset ảnh là tình trạng thật của bộ dữ liệu nhận được; metadata/URL tham chiếu vẫn có nguồn. Màn hình `missing` thể hiện DA0837 có mô tả/màu cần xác nhận và thêm **khung chờ chưa gán sản phẩm** để mô tả trường hợp chưa nhận tên/ảnh/giá; không sửa bản ghi thật nhằm tạo lỗi giả. Quy tắc thiếu size được mô tả trong bảng trên, chưa có một bản ghi mẫu thiếu size để minh họa riêng. Khi Backend gửi một hoặc nhiều sản phẩm, nhóm thẻ lần lượt theo thứ tự kết quả; không ép hai thẻ nhỏ cạnh nhau trên mobile.

Bảng size DA0837 có quan hệ kế thừa Category(id13).sizeChartId=9, dù Product.sizeChartId=null; không kết luận mẫu này thiếu bảng size. Mockup chỉ liệt kê size biến thể, chưa đưa ra tư vấn size. Những mâu thuẫn ghi chú schema/bảng dùng chung được lưu tại `sources/DATA_TRACEABILITY.md` để Thức/Đức/Lợi xác nhận.

Phải phân biệt ba ý nghĩa: **văn bản không đề xuất sản phẩm** (`text`) → không dựng thông báo tìm kiếm; **tìm kiếm không có kết quả** (`empty`) → nêu chưa tìm được kết quả; **không nhận được dữ liệu** (`error`/phụ thuộc dữ liệu) → báo lỗi hoặc chưa có dữ liệu, không khẳng định không có hàng phù hợp.

## 6. Ma trận trạng thái

ID dưới đây trùng bộ chọn review của mockup. Mapping chi tiết với Task 8 giữ tại `CONTRACT_MAPPING.md`. Những ID như `empty`, `typing`, `missing` là trạng thái UI đề xuất, không tự xem là `status` đã được Backend chốt.

| Trạng thái | Điều kiện xuất hiện | Nội dung hiển thị | Thao tác cho phép | Trạng thái tiếp theo |
|---|---|---|---|---|
| `initial` — Ban đầu | Mở lần đầu, chưa có hội thoại | Lời chào/hướng dẫn, câu gợi ý, composer | Nhập, chọn gợi ý, thu gọn | `typing`, `closed` |
| `typing` — Đang nhập | Draft hợp lệ chưa gửi | Draft, bộ đếm, hướng dẫn phím | Sửa, xuống dòng, gửi, thu gọn | `loading`, `invalid`, `closed` |
| `invalid` — Nhập không hợp lệ | Rỗng/whitespace hoặc vượt 2.000 ký tự | Gửi bị chặn; lỗi có chữ khi cần, liên kết với ô nhập | Sửa draft; không phát yêu cầu | `typing`/`initial` |
| `loading` — Đang xử lý | Một lượt đã gửi; chưa có kết quả | Tin người dùng và chỉ báo chờ; không tạo sản phẩm tạm | Đọc, cuộn, thu gọn; chặn gửi trùng | `text`, `products`, `empty`, `clarify`, `error` |
| `text` — Chỉ văn bản | Kết quả hợp lệ, không đề xuất sản phẩm | Lời đáp; không có khối “không tìm thấy” tự động | Tiếp tục hội thoại | `typing`/`loading` |
| `products` — Kèm sản phẩm | Có sản phẩm mẫu đã đối chiếu | Giải thích ngắn và nhóm thẻ dữ liệu mẫu | Xem thông tin mẫu; hỏi tiếp | `typing`, modal rồi trở lại `products` |
| `empty` — Không có kết quả | Kết quả tìm kiếm rỗng được xác nhận theo ngữ nghĩa đã chốt | Thông báo không tìm được; gợi ý chỉnh nhu cầu bằng copy đề xuất | Sửa câu hỏi | `typing`/`loading` |
| `clarify` — Cần thêm thông tin | Thiếu một tiêu chí thực sự cần cho yêu cầu | Câu hỏi bổ sung ngắn; giữ thông tin đã biết | Trả lời tiếp | `typing`/`loading` |
| `error` — Mạng/timeout/pipeline không phản hồi | Lượt gửi không hoàn tất hoặc transport báo lỗi | Thông báo an toàn, câu hỏi được giữ, nút thử lại | Thử lại hoặc sửa nội dung để tạo lượt mới | `retry`, `typing` |
| `retry` — Đang thử lại | Bấm Thử lại cho lượt đã lỗi | Chỉ báo chờ tại cùng lượt; không nhân đôi tin người dùng | Đọc, thu gọn; khóa thử lại trùng | Kết quả hoặc `error` |
| `missing` — Thiếu trường sản phẩm | Bản ghi thiếu dữ liệu hoặc khung chưa nhận dữ liệu | Placeholder có nhãn; không giá 0/ảnh thay thế/size đoán | Đọc; xem chi tiết chỉ khi có bản ghi xác định | Kết quả đầy đủ khi dữ liệu được cung cấp |
| `long` — Nội dung dài/nhiều tin | Tin dài hoặc transcript nhiều | Wrap, cuộn riêng; chỉ báo tin mới nếu đang đọc phía trên | Cuộn/“Đến phản hồi mới”, nhập tiếp | Giữ trạng thái hội thoại hiện tại |
| `closed` — Thu gọn | Người dùng thu gọn | Nút mở lại; không xóa dữ liệu phiên | Mở lại bằng chuột/bàn phím | Trạng thái trước khi đóng |

`need_backend_data` kế thừa Task 8 là một dạng chờ có nội dung tạm, không phải xác nhận truy vấn đã xong. Thiết kế cần giữ cùng vị trí tin nhắn và chỉ thay bằng phản hồi cuối khi gateway thực sự cung cấp. Mockup chỉ mô tả/diễn hoạt chờ; cần Đức/Lợi xác nhận tiến trình mà cổng Task 9 sẽ trả.

## 7. Responsive, bàn phím và khả năng sử dụng

- Phạm vi review tối thiểu: 375px, 768px, 1440px; vừa chiều rộng và chiều cao, kể cả tên dài và placeholder. Bố cục dùng một cột hội thoại ở cả ba mốc.
- Label ô nhập luôn hiện; placeholder chỉ là gợi ý. Thông báo lỗi dùng `aria-describedby`/trạng thái invalid phù hợp; không bắt trình đọc màn hình lặp lại cả transcript mỗi khi một dấu loading đổi.
- Loading/kết quả mới thông báo qua vùng `aria-live="polite"` ngắn; danh sách tin có cấu trúc và nhãn tác giả. Lỗi gửi có text rõ và nút “Thử lại”.
- Nút icon có tên; điều khiển mở/đóng dùng được bằng Enter/Space. Thu gọn đưa focus về nút mở; modal trả focus về nút xem thông tin đã mở modal.
- Tab đi theo thứ tự đọc, không kẹt; Escape đóng modal trước khi thu gọn khung chat. Không cuộn body thay transcript vô tình trên mobile.
- Tôn trọng `prefers-reduced-motion`; hiệu ứng chờ không phải điều kiện duy nhất nhận biết pending. Không dùng hiệu ứng làm thay đổi liên tục chiều cao tin.
- Khi bàn phím mobile mở, vùng transcript co lại còn composer ở trong vùng nhìn; dùng safe area và Visual Viewport khi khả thi. Việc render kích thước viewport chưa thay thế kiểm thử bàn phím thật trên iOS/Android.

## 8. Xác nhận còn mở và review

| Đầu mối | Cần xác nhận |
|---|---|
| Đặng Ngọc Anh Đức, Trần Hữu Lợi | Envelope Task 9, mapping trạng thái/no-result/thiếu dữ liệu, gateway progress, giới hạn message/history, ID khi retry và dữ liệu được phép render |
| Dương Minh Tài, Nguyễn Trung Tiến | Tình huống mẫu được duyệt, câu hỏi gợi ý, lời chào và cách hỏi lại; chưa coi copy thiết kế là lời tư vấn đã duyệt |
| Ngô Hoàng Thức, Đỗ Thanh Tiến | Tên trường chuẩn, ảnh/mô tả/SKU, ý nghĩa màu mặc định, nguồn size/tồn kho mẫu, trường hợp dữ liệu thiếu |
| Trần Phú Quốc | Đối chiếu bố cục, phản hồi sản phẩm, phân biệt không kết quả/thiếu dữ liệu với nghiệp vụ và tiêu chí nghiệm thu |
| Lê Nguyễn Ánh Nguyên, Trần Đình Thiện Nhân | Chuyển ma trận trạng thái thành test case và thực thi kiểm thử UI trên trình duyệt/thiết bị theo phạm vi được thống nhất |
| Nguyễn Thị Hồng Phúc | Danh sách đầu ra, tiến độ thực tế, phụ thuộc và lịch review/chốt |

Kết quả tự quan sát/render của bộ này được ghi riêng trong [REVIEW_CHECKLIST.md](REVIEW_CHECKLIST.md). Mọi mục review nhóm để **chờ review** cho tới khi có phản hồi thực tế. Nội dung đề nghị review để Phát tự gửi và cách tiếp nhận được chuẩn bị trong [HANDOFF.md](HANDOFF.md).

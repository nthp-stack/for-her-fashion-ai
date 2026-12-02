# Bàn giao Frontend/UI — Tư vấn sản phẩm & kích cỡ

Nguyễn Đặng Xuân Phát · Task 10 · 02/12/2026 · giờ Việt Nam UTC+7.

Đây là **demo giao diện độc lập**, kế thừa Task 8.2–9. Màn hình thể hiện sản phẩm đang tư vấn, thông tin khách đã cung cấp và kết quả áp dụng cho bộ thông tin đó. Có form theo từng sản phẩm, yêu cầu bổ sung, lỗi/thử lại, kết quả ngoài bảng size và cảnh báo sau khi sửa dữ liệu.

Luồng thử: chọn sản phẩm → chọn thông tin sản phẩm hoặc tư vấn kích cỡ → nhập đúng trường theo đơn vị cm → bấm **Xác nhận & nhận tư vấn**. Sau form, bấm **Xem trạng thái tư vấn** lúc chờ hoặc **Đến kết quả tư vấn** khi có phản hồi để chủ động tới kết quả; trang không tự cuộn khi response đến. Trên mobile, thứ tự là sản phẩm → form → kết quả → thông tin đã xác nhận → hội thoại. Sửa form sẽ đánh dấu kết quả trước cần cập nhật.

Không kết nối AI trực tiếp, Website chính thức, CRM, đặt hàng hoặc thanh toán. Theo yêu cầu cập nhật của người phụ trách, bộ bàn giao được chuẩn bị để lưu riêng tại `docs/ui-product-size-consultation/` trên nhánh `giao-dien-mau-ai`; không merge vào nhánh AI Service hoặc nhánh chính. Việc bàn giao phần UI không xác nhận hoàn thành hoặc nghiệm thu toàn Task 10.

## 1. Xem ngay

- **Thư viện ảnh:** mở [review.html](review.html) bằng trình duyệt; không cần chạy server hay cài thư viện.
- **Demo đang chạy trên máy thực hiện:** <http://127.0.0.1:5183/>. Server chỉ chạy trên loopback.
- **Ví dụ đủ dữ liệu:** <http://127.0.0.1:5183/?scenario=success>.
- **Hình ảnh:** thư mục [screenshots/](screenshots/), có desktop 1440px, tablet 768px và mobile 375px.

GitHub/file viewer không chạy TSX. Không mở trực tiếp `index.html` hoặc `dist/index.html` bằng `file://` để thử tương tác; dùng server ở mục 2.

## 2. Chạy bản build độc lập

Yêu cầu Node.js có sẵn. Bản `dist/` đã bundle React, dữ liệu và phản hồi mẫu; chỉ cần thư mục bàn giao này để xem bản build, không cần AI Service hoặc API key.

```powershell
Set-Location 'D:\AI FOR HER\docs\ui-product-size-consultation'
node .\serve-demo.mjs
```

Mở <http://127.0.0.1:5183/>. Dừng bằng Ctrl+C. Nếu cổng đang được một bản thử khác sử dụng, dùng terminal riêng:

```powershell
$env:PORT = '5184'
node .\serve-demo.mjs
```

Sau đó mở <http://127.0.0.1:5184/>. Server không tạo API, chỉ phục vụ file tĩnh bên trong `dist/`.

## 3. Chỉnh sửa source trong cấu trúc hiện có

Không tạo package React mới. Cấu hình hỗ trợ hai cấu trúc: workspace hiện tại có `Task8.2/ai-sales-assistant/{demo,chatbot-source}/`, hoặc bản clone nhánh `giao-dien-mau-ai` có `chatbot-source/` ở gốc repository. `runtime.mjs`, `vite.config.mjs`, `run.ps1` và `tsconfig.json` tìm toolchain/module kế thừa tương ứng; alias `@chatbot` không làm thay đổi source chatbot chung.

Sau khi clone nhánh trên máy mới, khôi phục dependency của package chatbot đã có tại gốc repo:

```powershell
Set-Location '<thu-muc-clone>\chatbot-source'
npm ci
Set-Location '..\docs\ui-product-size-consultation'
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode build
node .\serve-demo.mjs
```

Đây là cài dependency từ lockfile của package hiện có, không phải tạo dự án mới. Chỉ xem bản `dist/` đã bàn giao thì không cần `npm ci`.

Đã xác minh các phiên bản trong package hiện có: React 19.3.1, TypeScript 6.0.3, Tailwind CSS 4.3.5, Vite 8.3.6, Lucide React 1.77.0. Node theo `engines` của runtime: từ 22.12.0. Các script được chạy bằng Node có sẵn trên máy; không phụ thuộc khóa AI.

```powershell
Set-Location 'D:\AI FOR HER\docs\ui-product-size-consultation'
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode dev
```

Lệnh chỉ bỏ qua execution policy cho tiến trình chạy script này, không đổi cấu hình PowerShell của máy. Không chạy đồng thời server build và Vite trên cùng cổng 5183.

Kiểm tra TypeScript và tạo bản build mới:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode check
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -Mode build
```

Nếu workspace chưa có dependency Task 8.2, cần khôi phục dependency của **package cũ** theo README của dự án đó; script bàn giao không tự cài hoặc sửa package cũ. Source tái sử dụng `ProductCardBlock`, `normalizeTask8Response`, các kiểu dữ liệu và CSS block qua alias `@chatbot`. Hook cuộn `src/inherited/useChatAutoScroll.ts` là bản sao nguyên nội dung từ source Task 8.2 đã được kiểm tra, để không phải áp dụng patch vào chatbot chung. Bản build độc lập không còn phụ thuộc các đường dẫn source này.

## 4. Cách sử dụng

1. Chọn một trong ba sản phẩm mẫu.
2. Chọn xem thông tin sản phẩm hoặc tư vấn kích cỡ.
3. Nhập những số đo được yêu cầu cho sản phẩm đó; xem đơn vị cm và nhãn bắt buộc/tùy chọn.
4. Bấm **Xác nhận & nhận tư vấn**. Bộ thông tin gửi đi được giữ riêng trong phần tổng hợp.
5. Đọc kết quả, thông tin còn thiếu hoặc hướng thử lại. “Xem sản phẩm” mở thông tin nguồn tại chỗ, không đi tới giỏ hàng.
6. Sửa dữ liệu khi cần. Kết quả cũ được đánh dấu **cần tư vấn lại**, không áp dụng tự động cho dữ liệu mới.

Ví dụ đã có phản hồi ghi nhận:

| Sản phẩm | Thông tin thử nghiệm | Phản hồi ghi nhận |
|---|---|---|
| QUA0109 | Eo 65 cm | Size S tham khảo |
| QUA0109 | Eo 66, 68 hoặc 69 cm | Size M tham khảo |
| QUA0109 | Eo 70 hoặc 73 cm | Size L tham khảo |
| QUA0109 | Eo 74 hoặc 110 cm | Không có size thỏa giới hạn bảng mẫu |
| DA0831 | Ngực 85 cm, thiếu eo | Cần bổ sung vòng eo |
| DA0831 | Ngực 85 cm, eo 69 cm | Size M tham khảo |
| DA0831 | Ngực 90 cm, eo 74 cm | Không có size thỏa giới hạn bảng mẫu |
| AO0474 | Ngực 86 cm | Chỉ số đo áo tham khảo; không đề xuất size theo cơ thể |

Demo **không chạy thuật toán tư vấn size**. Provider chỉ tìm phản hồi đã ghi đúng câu hỏi. Các số đo/ghi chú chưa có bản ghi sẽ hiện thiếu căn cứ, không tự suy ra size. Đây không phải lỗi của dữ liệu người dùng và cũng không chứng minh AI thật không thể trả lời.

## 5. Chuyển tình huống review

Cuối trang có vùng **Chọn tình huống để review**, tách khỏi giao diện khách hàng. Có thể dùng bộ chọn hoặc query `?scenario=...`:

| Giá trị | Nội dung |
|---|---|
| `initial` | Ban đầu, không có dữ liệu |
| `unselected` | Chưa chọn sản phẩm |
| `valid` | QUA0109, eo 68 cm, sẵn sàng xác nhận |
| `missing_required` | Thiếu eo bắt buộc của DA0831; validation cục bộ |
| `need_info` | Phát lại phản hồi pipeline yêu cầu bổ sung eo |
| `invalid` | Nhập `68cm` thay vì số nguyên theo đơn vị cố định cm |
| `loading` | Giữ trạng thái chờ 30 giây để quan sát; sửa thông tin hoặc đặt lại sẽ hủy |
| `success` | Phản hồi size M của QUA0109 |
| `product_only` | Thông tin sản phẩm, không có tư vấn size |
| `reference_only` | AO0474: bảng tham khảo, chưa có quy tắc chọn size cơ thể |
| `missing_chart` | Mô phỏng chưa nhận bảng size; không sửa bản ghi gốc |
| `no_results` | Phản hồi của câu “Tìm đầm dưới 1 nghìn” đã ghi nhận |
| `out_of_range` | QUA0109 eo 74 cm, không chọn size gần nhất |
| `invalid_response` | Mô phỏng response thiếu `reply_text`, adapter từ chối |
| `network` | Lỗi mạng mô phỏng, dữ liệu vẫn giữ, bấm Thử lại |
| `timeout` | Timeout mô phỏng, không phải phép đo chờ mạng thật |
| `retry` | Minh họa lượt thử lại; khi thử thực tế nên dùng `network` rồi bấm Thử lại |
| `edited` | Kết quả theo eo 68 cm, form đã sửa thành 69 cm, có cảnh báo cần cập nhật |
| `partial_product` | Mô phỏng thiếu giá/mô tả của payload; không thay giá nguồn thành 0 |
| `long_content` | Ghi chú thử nghiệm dài, kiểm tra xuống dòng và cuộn hội thoại |

Preset `need_info` cho phép phát lại request thiếu dữ liệu để review phản hồi. Luồng nhập thông thường sẽ chặn trường bắt buộc còn thiếu trước khi gửi. Preset `no_results` dùng câu tìm kiếm nguồn đã ghi; demo chưa có công cụ tìm tự do toàn catalog.

## 6. Dữ liệu và nguồn phản hồi

- `sources/products.json`: ba sản phẩm trích từ fixture v2.10 của nhóm, có con trỏ bản ghi, giá, chất liệu, màu/size, bảng số đo và trường cần hỏi qua probe pipeline.
- `sources/recorded-responses.json`: 20 request/response đã ghi lại bằng **ASGI TestClient cục bộ, LLM mock, fixture bật**. Không mở server AI và không gọi nhà cung cấp AI. Mọi record ghi `meta.llm_called=false`.
- `qa/fixture-capture-results.json`: kết quả 20 request/54 assertions của bước ghi fixture. Đây là chứng cứ tạo đầu vào, tách khỏi kiểm thử Frontend.
- `qa/capture-fixtures.py`: script tái tạo dữ liệu; `qa/reference-manifest.json` ghi hash các file tham chiếu nguyên bản.
- `qa/reference-runtime/`: bản sao app/data gốc được script capture tạo cục bộ khi ghi phản hồi; không chỉnh pipeline và không dùng khi chạy UI. Snapshot này được loại khỏi gói Git để không đưa thêm bản sao AI Service vào phần UI. Muốn tái tạo fixture, cung cấp ZIP nguồn đúng hash trong `INPUTS.md` qua biến `FORHER_SOURCE_ZIP`, rồi chạy script bằng Python có các dependency đã nêu trong `TEST_RESULTS.md`. Các JSON phản hồi và manifest truy vết vẫn được bàn giao.

Ảnh trong ZIP chỉ là liên kết metadata, chưa có file ảnh cục bộ hoặc kết quả xác minh URL. UI dùng “Chưa có ảnh”; không tải ảnh hay font ngoài. Các URL nguồn được giữ trong metadata truy vết, không thực thi khi xem demo.

QUA0109 dùng eo; DA0831 dùng ngực và eo; AO0474 chỉ tham khảo số đo áo. Không yêu cầu mặc định chiều cao/cân nặng/đủ ba vòng. Các giới hạn nhập nguyên theo cm là đề xuất tương thích extractor hiện có, cần Đức/Lợi xác nhận cho Task 10.

## 7. Tài liệu và kiểm tra

- [UI_SPEC.md](UI_SPEC.md): bố cục, component, data mapping, ma trận và hành vi.
- [INPUTS.md](INPUTS.md): nguồn, hash, điểm đã xác minh và phụ thuộc cần nhóm xác nhận.
- [TEST_RESULTS.md](TEST_RESULTS.md): bảng tiêu chí, cách kiểm tra, kết quả thực tế và bằng chứng; tách mock UI, capture pipeline và kết nối thật.
- [review.html](review.html): thư viện ảnh có thể mở offline.

Các script QA trình duyệt cần `@playwright/test` và Microsoft Edge. Chúng tìm package QA có sẵn qua runtime kế thừa; trên máy khác có thể đặt `UI_QA_PACKAGE` thành đường dẫn tuyệt đối tới package `@playwright/test` đã cài. Package chatbot không tự cài công cụ QA khi chạy demo. Kết quả cũ ghi trong báo cáo là kết quả trên môi trường đã mô tả, không tự áp dụng cho máy mới.

Không ghi nhận nhóm đã review hoặc nghiệm thu. Cần xác nhận payload Task 10, quy tắc hỏi số đo, dữ liệu/bảng size được chọn, tín hiệu tìm kiếm rỗng, ảnh đúng mã và các phản hồi nghiệp vụ trước tích hợp. Chi tiết xem INPUTS.

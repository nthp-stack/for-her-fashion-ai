# Kết quả tự kiểm tra Frontend/UI Task 10

Nguyễn Đặng Xuân Phát · 02/12/2026 · UTC+7.

## Phạm vi và cách đọc

Đối tượng kiểm tra là **demo React độc lập dùng phản hồi đã ghi nhận**, chạy tại `http://127.0.0.1:5183/` từ bản build `dist/`. Trình duyệt: Microsoft Edge headless qua Playwright có sẵn. Viewport kiểm tra tương tác: 375×812, 768×1024 và 1440×1000; reduced motion. Khi xuất ảnh, viewport 768px dùng chiều cao 1000px; ảnh được chụp toàn trang. Không dùng dữ liệu cá nhân thật.

Kết quả được tách thành ba lớp:

1. **Chuẩn bị đầu vào:** 20 request ghi phản hồi từ source AI Service được cung cấp, ASGI TestClient nội bộ, fixture bật và LLM mock; 54 assertions đạt, `llm_called=false` trong mọi record. Không có server AI hoặc provider bên ngoài.
2. **UI phát lại:** lượt kiểm tra chuẩn bị Git đã chạy lại đầy đủ **75/75** nhóm UI và **9/9** nhóm hồi quy trên bản build sau cả sửa lỗi phát lại tìm kiếm lẫn cập nhật đường dẫn portable. Các JSON kết quả hiện tại thuộc lượt chạy lại này; 0 pageerror và 0 yêu cầu ngoài localhost. Đây là kiểm tra giao diện với dữ liệu kiểm soát, không phải 84 ca AI thật.
3. **Tích hợp thật:** chưa chạy luồng Frontend → Backend → AI/provider thật, không xác nhận độ chính xác AI, hiệu năng thực tế hoặc nghiệm thu nghiệp vụ.

Hai lần tự rà soát hình: vòng đầu 13 PNG, sau sửa cục bộ xuất lại cùng 13 ảnh và thêm 2 ảnh no-results; **15 PNG cuối**. Các ảnh được mở quan sát trước đợt cập nhật đường dẫn để đưa lên Git. Đợt này không sửa bố cục hoặc logic UI; JavaScript build giữ nguyên SHA256 `d0823b26c4525baaf26919f1ae8faeb5c4b67f679e8edd39cd3245100f3aacc7`, CSS được tái tạo khi hook được đưa vào cây source. Không ghi nhận xuất/chụp lại PNG sau thay đổi đường dẫn. Báo cáo review độc lập tại [qa/FINISH_REVIEW.md](qa/FINISH_REVIEW.md) có phạm vi demo, không phải phản hồi/duyệt của nhóm dự án.

## Bảng kiểm tra thực tế

| Tiêu chí | Cách kiểm tra | Kết quả thực tế | Bằng chứng | Ghi chú |
|---|---|---|---|---|
| TypeScript và build | `run.ps1 -Mode build`, bao gồm `tsc` trước Vite | **PASS**; bản cuối tạo HTML/CSS/JS | `run.ps1`, `dist/` | Runtime kế thừa, không cài dependency mới |
| Source theo cấu trúc nhánh Git | Build tại bản clone có `chatbot-source/` ở gốc, dùng dependency hiện có qua junction tạm; chạy `tsc` và Vite với config loader native | **PASS**; JS/CSS có hash trùng bản build workspace | `qa/publication-check-results.json` | Không phải kiểm chứng một lượt `npm ci` trên máy mới; không commit junction/node_modules |
| Nguồn sản phẩm/kết quả | Hash 20 file tham chiếu, chạy 20 request ASGI và 54 assertions | **PASS** ở lớp capture mẫu | `qa/reference-manifest.json`, `qa/fixture-capture-results.json`, `sources/*.json` | Không kiểm chứng giá/tồn kho hiện tại của cửa hàng |
| Ban đầu/rỗng/khoảng trắng | Thử nhập rỗng, khoảng trắng, chưa chọn mẫu | **PASS**, không tạo request/tin nhắn giả | `qa/ui-test-results.json`: `initial-empty`, `unselected-validation` | Trường hợp query mẫu no-results có luồng replay riêng |
| Form theo sản phẩm | Chuyển QUA0109, DA0831, AO0474 và nhu cầu xem sản phẩm | **PASS**; QUA hỏi eo, DA hỏi ngực+eo, AO một số đo tham khảo tùy chọn | `product-fields`, `per-product-fields` trong JSON UI | Không mặc định yêu cầu cao/cân nặng/đủ ba vòng |
| Bắt buộc/đơn vị/định dạng | Kiểm tra label cm, `aria-required`, lỗi trống, `68cm`, số thập phân và số ngoài phạm vi nhập | **PASS**, thông tin lỗi cụ thể và không gửi | Các nhóm required/unit/focus trong JSON UI | Kiểm tra nhập nguyên/cm là đề xuất tương thích extractor, cần nhóm xác nhận |
| Loading và chống gửi trùng | Gửi hai lần đồng bộ trước khi React cập nhật UI | **PASS**, một request và một tin người dùng; nút chờ rõ | `success-busy-duplicate` | Không phải đo tốc độ mạng thật |
| Kết quả size có nguồn | QUA0109 eo 68; DA0831 ngực85/eo69; QUA biên66/70 | **PASS**; M, M, M/L đúng record tương ứng | JSON UI và `sources/recorded-responses.json` | UI không tính hoặc chọn size |
| Cần thêm số đo | Phát lại DA0831 đã có ngực85, thiếu eo, sau đó bổ sung eo69 | **PASS**; hỏi eo, giữ ngực85, cập nhật M sau xác nhận | JSON UI; `screenshots/*-need_info.png` | Preset thiếu thông tin cho phép phát request thiếu để review; nhập thông thường có validation |
| Chỉ sản phẩm/bảng tham khảo | Product-only và AO0474 ngực86 | **PASS**, không dựng đề xuất size cơ thể | JSON UI `product-fields`, `reference-only` | Phân biệt size đang bán với size vừa cơ thể |
| Thiếu bảng size | Chọn `missing_chart` | **PASS**, báo chưa đủ căn cứ; không tạo size | JSON UI `missing-chart` | Fault injection UI, không sửa dữ liệu nguồn |
| Không tìm được sản phẩm | Phát lại query “Tìm đầm dưới 1 nghìn” | **PASS**, khác với phản hồi văn bản hoặc chưa chọn mẫu | JSON UI; `screenshots/{375,1440}-no_results.png` | Không suy no-result chỉ từ mảng sản phẩm rỗng |
| Gửi lại tìm kiếm rỗng sau sửa cuối | Lặp query không đổi; sửa ghi chú; chuyển sang QUA0109 | **PASS 9/9**; replay không đòi mã SP; sửa query khôi phục validation; chọn mẫu mới có ngữ cảnh mới | `qa/no-results-regression-results.json` | Case chuyển mẫu xóa ghi chú tìm kiếm cũ để khớp record sản phẩm đã có |
| Ngoài bảng size | QUA0109 eo74 | **PASS**, không tự chọn size gần nhất | JSON UI; `screenshots/*-out_of_range.png` | Khác với nhập số sai định dạng hoặc ngoài khoảng kiểm tra nhập |
| Tổ hợp chưa có record | Nhập QUA0109 eo67 | **PASS**, thông báo chưa có phản hồi mẫu, không suy size | JSON UI nhóm unrecorded | Không kết luận AI thật không thể tư vấn giá trị này |
| Mạng/timeout/response sai | Ba lỗi kiểm soát rồi bấm Thử lại | **PASS**, giữ dữ liệu, hai lần gửi nhưng chỉ một tin người dùng cho retry | JSON UI các nhóm network/timeout/invalid-response | Không phải lỗi mạng phát sinh thật hoặc chờ hết thời gian provider thật |
| Sửa dữ liệu sau kết quả | Sửa eo hoặc đổi sản phẩm | **PASS**, nhãn cần cập nhật và snapshot cũ giữ đúng bộ thông tin | JSON UI; `screenshots/*-edited.png` | Sửa số đo không âm thầm tái áp dụng kết quả trước |
| Phản hồi cũ đến muộn | Đổi dữ liệu trong lúc chờ; kiểm tra thêm transport giả lập không thực hiện abort | **PASS**, không ghi đè/nhấp nháy kết quả M cũ, không thêm phản hồi cũ | JSON UI nhóm cancel/race | Kiểm tra thêm generation/revision guard, không chỉ AbortSignal |
| Thiếu ảnh/giá/mô tả, nội dung dài | Placeholder ảnh thật sự chưa có, payload thiếu trường mô phỏng, ghi chú dài | **PASS**, không dùng giá0 mặc định; không tràn ngang | JSON UI nhóm partial/long; PNG | Không tải ảnh ngoài hoặc dùng ảnh SKU khác |
| Bàn phím và tiếp cận kết quả | Focus lỗi, nhãn, button keyboard, nút chuyển đến kết quả | **PASS** trong phạm vi DOM/Edge; heading kết quả có focus và nằm trong viewport | JSON UI nhóm semantics/result-jump | Chưa thay thế kiểm thử trình đọc màn hình thực |
| Responsive | Render, đo scroll width và kiểm tra PNG tại 375/768/1440px | **PASS** trong trình duyệt mô phỏng | `qa/ui-test-results.json`, `qa/screenshot-manifest.json`, `screenshots/` | Chưa kiểm thử điện thoại/tablet vật lý |
| File bàn giao và gallery độc lập | Đối chiếu 18 tham chiếu, kích thước 15 PNG; ép tải đầy đủ ảnh và mở gallery bằng file cục bộ tại ba chiều rộng | **PASS** cho tham chiếu, kích thước, đủ 15 ảnh và bố cục không tràn ngang | `qa/artifact-check-results.json`; `qa/FINISH_REVIEW.md` xác nhận quan sát cả 15 PNG | Lượt kiểm tra bổ sung đã chạy thành công trong đợt chuẩn bị Git |
| Tương phản và vùng bấm đại diện | Đo màu foreground/background tính toán trên 7 mẫu; đo chiều cao 5 điều khiển | **PASS** ở các mẫu đã đo: tương phản từ 5,36:1; điều khiển từ 44px | `qa/artifact-check-results.json`: `contrast`, `targets` | Không phải kiểm toán toàn bộ WCAG hoặc mọi tổ hợp trạng thái |
| Lỗi JS/kết nối ngoài | Thu thập `pageerror`, chặn request ngoài localhost | **PASS**; 0 pageerror và 0 yêu cầu ngoài localhost trong các lượt UI/hồi quy | Hai JSON kết quả UI | Phản hồi JSON đã bundle cục bộ |

## Hình ảnh bàn giao

- Thành công: `375-success.png`, `768-success.png`, `1440-success.png`.
- Cần bổ sung: `375-need_info.png`, `768-need_info.png`, `1440-need_info.png`.
- Lỗi mạng: `375-network.png`, `768-network.png`, `1440-network.png`.
- Ngoài bảng: `375-out_of_range.png`, `1440-out_of_range.png`.
- Thông tin đã sửa: `375-edited.png`, `1440-edited.png`.
- Không có sản phẩm: `375-no_results.png`, `1440-no_results.png`.

Mở [review.html](review.html) để xem ảnh và bấm vào từng ảnh để đọc toàn bộ PNG. Các ảnh đã được mở quan sát; không dùng thumbnail gallery để kết luận toàn bộ trang đọc được.

### Cập nhật kiểm tra trước khi đưa lên Git

Lượt ép tải đủ 15 ảnh gallery từng bị dừng trước thực thi do bộ duyệt tự động hết hạn mức. Khi chuẩn bị push theo yêu cầu mới, lượt kiểm tra đã được xét duyệt và chạy thành công; JSON artifact hiện tại là kết quả mới. Các kiểm tra trình duyệt hiện tại cũng đã truy cập bản build trên loopback thành công, thay cho việc suy đoán từ lượt HTTP PowerShell từng bị chặn quyền socket. Không ghi nhận lượt bị chặn trước đó là PASS.

Để phù hợp cấu trúc repository mà không sửa chatbot chung, alias `@chatbot` tìm module ở `chatbot-source/` gốc hoặc workspace Task8.2 cũ; hook cuộn được sao chép nguyên byte vào `src/inherited/`. Bảy module kế thừa được đối chiếu bằng Git blob hash và trùng source đã kiểm tra. Chỉ thư mục `docs/ui-product-size-consultation/` được đưa vào commit; cache, dependency, checkout tạm và bản sao pipeline capture bị loại.

## Chạy lại khi có thay đổi

```powershell
Set-Location 'D:\AI FOR HER\docs\ui-product-size-consultation'
node .\qa\verify-ui.mjs
node .\qa\no-results-regression.mjs
node .\qa\capture-ui.mjs
```

Cần server bản build đang chạy trên cổng5183, Edge và dependency Playwright của runtime Task8.2. Các script QA không gọi API ngoài. Có thể phải cấp quyền cho tiến trình trình duyệt/loopback trên môi trường Windows bị giới hạn.

Để tái tạo đầu vào có kiểm soát, dùng `qa/capture-fixtures.py` với môi trường Python đã có FastAPI/httpx/pydantic-settings và đường dẫn ZIP được cung cấp; script không cài thư viện hoặc sửa pipeline gốc. Đây là thao tác tùy chọn phục vụ truy vết, không cần khi chạy demo.

## Giới hạn chưa được kiểm chứng

| Nội dung | Trạng thái | Lý do |
|---|---|---|
| Frontend → Backend → AI/provider thật | **CHƯA THỰC HIỆN** | Demo phát lại cục bộ, chưa có contract thử nghiệm Task10 được xác nhận |
| Độ chính xác tư vấn trên người thật | **KHÔNG ĐÁNH GIÁ** | Chỉ minh họa kết quả mẫu, không có thử nghiệm độ vừa thực tế |
| Giá/tồn kho/chính sách cửa hàng hiện tại | **KHÔNG XÁC MINH** | Fixture là dữ liệu mẫu, không kết nối kinh doanh thật |
| Trình đọc màn hình, bàn phím ảo, bộ gõ và safe area trên thiết bị thật | **CHƯA THỰC HIỆN** | Mới kiểm tra DOM, keyboard và viewport bằng Edge desktop |
| WCAG đầy đủ, zoom và nhiều trình duyệt | **CHƯA KẾT LUẬN** | Detector chạy regex suy giảm; cảnh báo Open Sans được giữ vì kế thừa thiết kế, không phải chứng nhận accessibility |
| Nhóm dự án review/nghiệm thu | **CHỜ PHẢN HỒI** | Báo cáo tự kiểm tra và review độc lập không thay xác nhận của nhóm |

# Truy vết dữ liệu minh họa TASK 9 — UI/UX

**Người phụ trách UI/UX:** Nguyễn Đặng Xuân Phát. **Ngày đối chiếu:** 26/11/2026, UTC+7.

Tài liệu này ghi nhận dữ liệu đã đọc trực tiếp trong Git và quy tắc trình bày đề xuất. Việc dữ liệu tồn tại trên nhánh của Thức không đồng nghĩa nhóm đã duyệt nghiệp vụ, đã import Backend hoặc đã nghiệm thu. Không sửa dữ liệu nguồn. Bản repository thiết kế chỉ kèm trường hiển thị cần cho hai thẻ, không kèm dataset đầy đủ, bản ghi biến thể/tồn kho hoặc bản trích tài liệu nguồn.

## 1. Nguồn đã kiểm tra

| Mục | Giá trị xác minh |
|---|---|
| Repository | `https://github.com/nthp-stack/for-her-fashion-ai` |
| Nhánh nguồn dữ liệu | `hoangthuc` |
| Commit cố định | `eddeea78fb9dc0ee8ddbe0ae456e825f709222bb` |
| Đường dẫn trong repository | `data/forher_15_products_prisma_test_with_shared_size_charts.json` |
| Phiên bản dataset | `2.7` |
| generatedAt do nguồn khai báo | `2026-11-23T14:20:00+07:00` |
| SHA-256 của byte JSON gốc | `3073c4eb9a8558f70db778104795a404fcbb08ba89c13447b7949e3409b36905` |
| Kích thước snapshot | `537060` byte |
| Số lượng đã đọc | 15 products; 169 productVariants; 169 inventories; 110 files; 110 productImages; 169 aiCatalog; 12 sizeCharts; 30 sizeChartRows |
| Nguồn dataset đầy đủ | [File đã có tại nhánh dữ liệu của cùng repository](https://github.com/nthp-stack/for-her-fashion-ai/blob/eddeea78fb9dc0ee8ddbe0ae456e825f709222bb/data/forher_15_products_prisma_test_with_shared_size_charts.json); không sao chép dataset đầy đủ vào nhánh thiết kế |
| Dữ liệu rút gọn để dựng mockup | [selected-products.json](./selected-products.json) |

Đã kiểm tra cây file của `origin/hoangthuc`: bộ nguồn chứa metadata ảnh trong JSON, không chứa tệp ảnh sản phẩm tương ứng. `files[].uploadedBy` đều là `null`; các bản ghi sao chép là sản phẩm, biến thể, kịch bản thử và metadata, không chứa hồ sơ khách hàng. Không tải ảnh từ URL tham chiếu.

`origin/main` tại thời điểm đọc có source pipeline nhưng không có file dataset này. Do đó nguồn minh họa được chỉ rõ là snapshot nhánh dữ liệu `hoangthuc`; không tuyên bố đã hợp nhất vào nhánh chính.

## 2. Hai bản ghi được chọn

### AO0839 — bản ghi sản phẩm có giá, mô tả và danh mục biến thể

| Trường UI | Giá trị đưa vào mockup | JSON Pointer / căn cứ |
|---|---|---|
| Mã SP | `AO0839` | `#/data/products/1/baseCode` |
| Tên | Áo cổ V đắp chéo AO0839 | `#/data/products/1/name` |
| Giá | `350.000 ₫` | Giá trị số `350000` tại `#/data/products/1/price` |
| Tiền tệ | VND | Tiêu chí dataset `#/testScenarios/0/pass_criteria/2`; Product không có field currency |
| Thông tin cơ bản | `- Chất liệu : Lụa, không lót.` | Chuỗi con nguyên văn của `#/data/products/1/description`, không phải nội dung AI đã duyệt |
| Màu trong dữ liệu | trắng; nâu nhạt; Đen; Kem; hồng; nâu | Join `productVariants.productId=2` → `colors.id`; pointers đầy đủ trong selected-products |
| Size trong dữ liệu | S; M; L | `productVariants.productId=2` → `sizeCode`; 18 biến thể |
| Hình ảnh | `Chưa có ảnh` | `#/data/productImages/5` đến `/8`; metadata files và sourceImageReferences, không có ảnh binary |
| Danh mục | Áo Kiểu | `#/data/categories/2/name` |
| Tồn kho | Không hiển thị | Tồn kho synthetic, không phải live |

Các tên màu/size là tập giá trị có trong bản ghi mẫu, **không phải danh sách đang còn hàng**. Không dùng nhãn “màu có sẵn” hoặc “size còn hàng”. Giá hiển thị lấy từ Product.price; tất cả biến thể liên quan có price=null và dùng giá sản phẩm theo `#/dataQuality/schemaNotes/6`.

### DA0837 — bản ghi có dữ liệu cần xác nhận

| Trường UI | Giá trị đưa vào mockup | JSON Pointer / căn cứ |
|---|---|---|
| Mã SP | `DA0837` | `#/data/products/8/baseCode` |
| Tên | Váy cổ vuông hoa giấy xanh | `#/data/products/8/name` |
| Giá | `520.000 ₫` | Giá trị số `520000` tại `#/data/products/8/price` |
| Tiền tệ | VND | Quy tắc hiển thị dataset như trên; không có field currency |
| Mô tả | `Mô tả đang chờ xác nhận` | Description mở đầu “– Đầm Hương Xuân hoa tulip DA0836”, khác name/baseCode của chính bản ghi |
| Màu | `Màu chưa xác định` | Các biến thể nối `colorId=54`; `#/data/colors/19/name` là “Mặc định”; xem pointer máy trong selected-products nếu chỉ mục thay đổi |
| Size trong dữ liệu | S; M; L | Ba biến thể id516,517,518 (productId18); không suy từ mô tả |
| Hình ảnh | `Chưa có ảnh` | `#/data/productImages/43` đến `/45`; metadata, không có ảnh binary |
| Danh mục | Đầm thiết kế | `#/data/categories/8/name` |
| Tồn kho | Không hiển thị | Không đưa fixture thành tình trạng cửa hàng |

Không lấy chất liệu Cotton, số đo hoặc XL trong description này để tư vấn vì mô tả có tên/mã lệch. Không suy ra màu biến thể “xanh” từ chữ “xanh” trong tên sản phẩm. `colors=[]`, `originalColors=["Mặc định"]` trong dữ liệu trình bày giữ rõ sự khác biệt giữa nguồn và cách hiển thị đề xuất.

## 3. Ánh xạ dữ liệu và xử lý thiếu

Các quy tắc dưới đây là **đề xuất UI**, cần Thức/Đỗ Thanh Tiến và Đức/Lợi xác nhận khi phát triển adapter. Không coi tên trường của selected-products là contract Backend mới.

| Trường trên giao diện | Trường dữ liệu nguồn | Cách hiển thị đề xuất | Khi thiếu/chưa xác minh |
|---|---|---|---|
| Mã SP | `products[].baseCode` | Chuỗi nguyên văn | Ẩn mã, dùng id nội bộ trong log kiểm thử nếu cần; không tự tạo mã |
| SKU biến thể | `productVariants[].sku` | Chỉ hiện khi đã chọn đúng một biến thể | Không gán baseCode vào SKU; thẻ cấp sản phẩm có `sku:null` |
| Tên | `products[].name` | Xuống dòng tự nhiên, giữ tên đầy đủ trong chi tiết | “Tên sản phẩm chưa được cung cấp”; cần xác nhận nghiệp vụ |
| Giá | `productVariants[].price ?? products[].price` | Theo đúng ngữ cảnh biến thể; VND theo quy tắc fixture | “Chưa có giá”; không thay null bằng 0 |
| Mô tả ngắn | `products[].description` | Trích dòng thông tin cơ bản có căn cứ; không tự tóm thành tính năng mới | “Chưa có mô tả” hoặc “Mô tả đang chờ xác nhận” khi nguồn mâu thuẫn |
| Màu | Join `productVariants.colorId → colors.id` | Tên màu dạng chữ; không có HEX nên không tạo swatch màu suy đoán | “Màu chưa xác định” nếu nhãn nguồn là Mặc định; không suy từ ảnh/tên |
| Size | `productVariants[].sizeCode` | Tập giá trị của đúng sản phẩm, sắp theo `sizes.sortOrder` | “Chưa có thông tin size”; không tự thêm size chuẩn |
| Ảnh | `productImages → files`; nguồn URL ở `dataQuality.sourceImageReferences` | Chỉ hiện khi nhận được asset đúng sản phẩm đã xác minh | “Chưa có ảnh”; không dùng ảnh sản phẩm khác hoặc ảnh tạo |
| Tồn kho | `inventories.syncStatus/sourceQuantity/quantity` | Bản mockup này chủ động không hiển thị; nếu mở rộng phải ghi rõ fixture | PENDING hoặc sourceQuantity=null: chưa xác nhận, không diễn giải quantity0 là hết |
| Bảng size | Product.sizeChartId, nếu null thì Category.sizeChartId | Theo đúng quan hệ đã có; không suy ra size phù hợp chỉ từ danh mục | Không có cả hai liên kết: chưa có bảng để tư vấn; báo phụ thuộc |
| Xem thông tin | Mở chi tiết trong màn hình mockup | Chỉ là tương tác thiết kế với dữ liệu mẫu | Không nối giỏ hàng/thanh toán hoặc route thật |

### Quy tắc giá đã kiểm tra

- Cả 15 products hiện có price dạng số; không có Product.price=null trong snapshot này.
- Cả 169 ProductVariant.price đều null; chưa có override giá để minh họa bằng một bản ghi thật.
- Vì vậy mockup thiếu giá là **khung chờ dữ liệu không gắn mã/tên sản phẩm**, không phải AO0839/DA0837 bị sửa giá thành null.
- Thẻ cấp sản phẩm không chọn biến thể: dùng Product.price. Nếu kỹ thuật chọn một biến thể tương lai có price khác null, phải dùng giá biến thể và mô tả rõ biến thể đó.

### Quy tắc ảnh

Tất cả hình minh họa sản phẩm trong bộ mockup dùng khung “Chưa có ảnh” vì bản bàn giao nhận được metadata chứ không nhận asset ảnh. URL ảnh chỉ được đối chiếu ở nguồn nhánh dữ liệu; bản thiết kế không kèm bảng imageReferences. Không được hiểu là đã tải, đã kiểm tra hiển thị hoặc đã đối chiếu đúng hình.

## 4. Các điểm chất lượng nguồn cần phối hợp

| Phát hiện thật | Căn cứ | Cách xử lý trong thiết kế | Người cần xác nhận |
|---|---|---|---|
| DA0837 có mô tả mở đầu tên/mã DA0836 | `#/data/products/8/description` | Ẩn excerpt, hiện chờ xác nhận; không dùng chất liệu/số đo để tư vấn | Ngô Hoàng Thức, Đỗ Thanh Tiến; Trần Phú Quốc về nghiệp vụ |
| Nhãn màu Mặc định không cho biết màu thực | `colors.id=54`, variants productId18 | Hiện “Màu chưa xác định”; không tạo swatch | Ngô Hoàng Thức, Đỗ Thanh Tiến |
| JSON có bảng size dùng chung dù một ghi chú cũ nói Category.sizeChartId=null | `#/dataQuality/schemaNotes/8` mâu thuẫn dữ liệu thật và schemaNotes/9 | Ưu tiên ghi nhận quan hệ thực tế, chờ xác nhận quy tắc dùng bảng; chưa tư vấn size trong mockup | Ngô Hoàng Thức, Đặng Ngọc Anh Đức, Trần Hữu Lợi |
| Không có file ảnh binary | Cây Git + notes/2 + files.sizeBytes=0 | Khung “Chưa có ảnh”, giữ nguồn metadata | Ngô Hoàng Thức, Đỗ Thanh Tiến |
| Không có field currency ở Product | products records; tiêu chí test ghi VND | VND là ánh xạ hiển thị đề xuất theo fixture | Ngô Hoàng Thức, Đặng Ngọc Anh Đức, Trần Hữu Lợi |
| Tồn kho synthetic | `#/dataQuality/inventoryFixture/isSynthetic=true` và warning | Không hiển thị stock trong mockup cơ sở | Ngô Hoàng Thức; Đức/Lợi khi ánh xạ kết quả |

### Bảng size: quan hệ thực tế trong snapshot v2.7

- AO0839: Product.sizeChartId=2, có các row S/M/L.
- DA0837: Product.sizeChartId=null nhưng Category(id13).sizeChartId=9; bảng9 có S/M/L. **Không kết luận DA0837 thiếu bảng size chỉ vì Product.sizeChartId=null.**
- Category(id12, Áo yếm - Áo bà ba) có sizeChartId=7; Category(id13, Đầm thiết kế) có sizeChartId=9.
- Bảng7 có S/M/L/XL. Bảng9 chỉ có S/M/L, không có XL. Không thêm row XL hoặc số đo còn thiếu.
- JSON không có quy tắc ánh xạ trọn vẹn các số đo cơ thể sang size tư vấn đã được UI xác nhận; thiết kế không đưa ra kết luận size cho khách.

## 5. Kiểm tra tự thực hiện và giới hạn

| Kiểm tra | Kết quả quan sát thật |
|---|---|
| Đọc dữ liệu bằng `git show` tại commit cố định | Đã thực hiện; không đổi branch/file nguồn |
| Snapshot giống nguyên byte nguồn | Đã so SHA-256, khớp |
| id/name/baseCode/price của 2 sản phẩm | Đã đối chiếu record trực tiếp |
| Màu và size | Đã join đúng productId qua variants, colors, sizes |
| Excerpt AO0839 là substring nguyên văn | Đã kiểm tra bằng assert |
| Dữ liệu DA0837 mâu thuẫn | Đã phát hiện và không dùng description để mô tả/tư vấn |
| Giá biến thể khác giá sản phẩm | Không có case thật trong fixture, không tự tạo |
| Kết nối Website/CRM/thanh toán | Không thực hiện |
| Kiểm tra URL ảnh hoặc tải ảnh | Không thực hiện; asset còn thiếu |
| Nhóm xác nhận dữ liệu hoặc review UI | Chưa có bằng chứng; trạng thái chờ review |

Tài liệu này chỉ chứng minh khả năng truy vết dữ liệu được dùng cho mockup của Phát. Không xác nhận toàn Task 9 hoàn thành hoặc dữ liệu đã sẵn sàng dùng thực tế.

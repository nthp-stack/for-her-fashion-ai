# 03. BÁO CÁO KIỂM TRA CHẤT LƯỢNG DỮ LIỆU

**Dự án:** AI For Her Fashion  
**Bộ dữ liệu chuẩn:** `forher_dataset_v2.10.json`  
**Phiên bản:** 2.10  
**Ngày đánh giá:** 26/11/2026  
**Phạm vi:** Bộ dữ liệu mẫu phục vụ thử nghiệm nội bộ AI Sales Assistant (PoC).  
**Kết luận:** ĐẠT CÓ ĐIỀU KIỆN – được sử dụng cho thử nghiệm có kiểm soát; chưa nghiệm thu để triển khai bán hàng thực tế.

## I. Mục đích và phương pháp kiểm tra

- Phát hiện trường thiếu thông tin, mã trùng, sai kiểu dữ liệu và giá trị không hợp lệ.
- Kiểm tra liên kết giữa sản phẩm, màu, size, biến thể, tồn kho, ảnh và bảng số đo.
- Đối chiếu dữ liệu phẳng `aiCatalog` với các bảng quan hệ trong bộ dữ liệu chuẩn; kiểm tra tham chiếu của các kịch bản thử nghiệm.
- Ghi nhận lỗi, hạn chế, trạng thái xử lý và điều kiện đưa dữ liệu vào PoC.

**Nguồn và nguyên tắc:** File v2.10 vừa được cung cấp là chuẩn duy nhất để đánh giá cấu trúc và quy ước dữ liệu. File `forher_products_v2(1).json` (131 sản phẩm thu thập, đã cung cấp ở bước trước) chỉ được sử dụng làm nguồn đối chiếu bổ trợ; khác biệt không tự động được coi là lỗi của v2.10. Không ghi đè file chuẩn, không bổ sung dữ liệu giả làm dữ liệu thực.

**Phương pháp:** Đọc toàn bộ JSON bằng Python; đếm bản ghi, kiểm tra khóa, quan hệ tham chiếu, giá trị, so sánh từng dòng AI Catalog với nguồn quan hệ và kiểm tra các trường hợp nghiệp vụ. Chưa chạy seed Prisma, hệ thống AI hoặc kiểm tra tải ảnh trực tiếp; chưa có phê duyệt của doanh nghiệp.

**Dấu vết phiên bản kiểm định (SHA-256):**  
`0bce96e34bad874c25879379c4751e3b00d9dcd09de3098eefed96f55e3eedf3`

## II. Báo cáo kiểm tra chất lượng dữ liệu

### 1. Quy mô bộ dữ liệu

| Nhóm dữ liệu                     | Trường JSON       | Số bản ghi |
| -------------------------------- | ----------------- | ---------: |
| Danh mục                         | `categories`      |         11 |
| Nhóm màu                         | `colorGroups`     |          1 |
| Màu sắc                          | `colors`          |         61 |
| Kích cỡ                          | `sizes`           |          5 |
| Sản phẩm                         | `products`        |         15 |
| Biến thể                         | `productVariants` |        169 |
| Tồn kho mẫu                      | `inventories`     |        169 |
| Tệp ảnh                          | `files`           |        110 |
| Liên kết ảnh                     | `productImages`   |        110 |
| Danh mục dữ liệu phẳng cho AI    | `aiCatalog`       |        169 |
| Bảng size                        | `sizeCharts`      |         12 |
| Dòng bảng size                   | `sizeChartRows`   |         33 |
| **Tổng số bản ghi trong `data`** |                   |    **865** |

Ngoài ra có 13 kịch bản trong `testScenarios` và nhóm `dataQuality` ghi nhận dữ liệu giả lập, xung đột biến thể, nguồn ảnh và quy ước schema. Tổng 865 là tổng số dòng qua các bảng, không phải số sản phẩm độc lập.

### 2. Tính đầy đủ (Completeness)

| Nội dung                                                           | Kết quả          | Đánh giá                                     |
| ------------------------------------------------------------------ | ---------------- | -------------------------------------------- |
| ID, tên, BaseCode, slug, mô tả, giá, danh mục, trạng thái sản phẩm | 15/15 có giá trị | Đạt                                          |
| Sản phẩm có ảnh liên kết                                           | 15/15            | Đạt về liên kết                              |
| Bảng size trực tiếp                                                | 10/15            | Hợp lệ                                       |
| Bảng size kế thừa từ danh mục                                      | 5/15             | Hợp lệ theo quy ước                          |
| Sản phẩm có bảng size áp dụng                                      | 15/15 (100%)     | Đạt                                          |
| Biến thể có bản ghi tồn kho và AI Catalog                          | 169/169 (100%)   | Đạt về cấu trúc                              |
| Màu có mã HEX                                                      | 0/61             | Hạn chế, không bắt buộc cho tra cứu bằng tên |
| Ảnh có kích thước tệp khác 0                                       | 0/110            | Metadata chưa đầy đủ                         |
| Ảnh có colorId                                                     | 0/110            | Chưa hỗ trợ gắn ảnh theo màu                 |
| Giá riêng của biến thể                                             | 0/169            | Hợp lệ: kế thừa giá sản phẩm                 |
| Tồn kho có sourceQuantity và lastConfirmedAt                       | 160/169          | 9 dòng PENDING theo thiết kế fixture         |

Các giá trị null trong `Product.sizeChartId` và `ProductVariant.price` không được tính là lỗi nếu cơ chế kế thừa được áp dụng. `files.uploadedBy` null ở 110 dòng là quy ước được ghi trong `dataQuality.schemaNotes`, không tự gán người tải lên.

### 3. Tính hợp lệ, duy nhất và toàn vẹn tham chiếu

| Kiểm tra                                                       | Phạm vi                                | Kết quả                                  |
| -------------------------------------------------------------- | -------------------------------------- | ---------------------------------------- |
| Đọc JSON                                                       | Toàn bộ file                           | Hợp lệ                                   |
| Khóa chính/khóa định danh                                      | 12 nhóm trong `data`                   | Không trùng, không null                  |
| ID dạng số nguyên                                              | Các khóa định danh dạng số đã kiểm tra | Đạt                                      |
| BaseCode và slug sản phẩm                                      | 15 sản phẩm                            | 0 trùng                                  |
| SKU biến thể                                                   | 169 biến thể                           | 0 trùng                                  |
| Tổ hợp productId–colorId–sizeCode                              | 169 biến thể                           | 0 trùng                                  |
| Tổ hợp chartId–sizeCode                                        | 33 dòng số đo                          | 0 trùng                                  |
| SKU theo BaseCode + hậu tố màu + hậu tố size                   | 169/169                                | Khớp quy ước fixture                     |
| Giá sản phẩm nguyên dương                                      | 15/15                                  | Đạt; 320.000–750.000 VND                 |
| Số lượng tồn kho nguyên không âm và đúng quy ước trạng thái    | 169/169                                | Đạt đối với fixture                      |
| Số đo kiểu số, lớn hơn 0                                       | 33 dòng bảng size                      | Không phát hiện giá trị không hợp lệ     |
| Khóa ngoại                                                     | 16 quan hệ kiểm tra                    | 0 tham chiếu mồ côi                      |
| Tham chiếu nguồn ảnh                                           | 110 ảnh                                | Đầy đủ tham chiếu; chưa kiểm tra tải ảnh |
| Tham chiếu sản phẩm, SKU/biến thể, bảng size của testScenarios | 13/13                                  | Đạt về tham chiếu                        |

Các kiểm tra trên đánh giá dữ liệu JSON theo quy ước trong file, không thay thế kiểm thử ràng buộc Prisma/DB. ID không liên tục không được coi là lỗi.

### 4. Kiểm tra tính nhất quán (Consistency)

#### 4.1. Màu, size và bảng size

169/169 biến thể có mã màu, mã size hợp lệ và dòng bảng size tương ứng. Quy tắc chọn bảng size: ưu tiên `Product.sizeChartId`, nếu null sử dụng `Category.sizeChartId`.

| Mã sản phẩm | Size trong biến thể | Size có trong bảng nhưng chưa có biến thể |
| ----------- | ------------------- | ----------------------------------------- |
| QUA0115     | S, M, L             | XL                                        |
| AO0998      | S, M, L             | XL                                        |
| DA0831      | S, M, L             | XL                                        |
| DA0837      | S, M, L             | XL                                        |
| AO1076      | M, L, XL            | S                                         |
| DA0844      | S, M, L             | XL                                        |
| DA0839      | S, M, L             | XL                                        |

Đây là 7 trường hợp chênh lệch phạm vi bảng tham khảo và biến thể, không phải lỗi khóa ngoại. AI phải kiểm tra biến thể màu–size thực sự tồn tại trước khi trả lời về khả năng mua hàng.

4/33 dòng size (12,12%) là XL ước tính tại chartId 6, 8, 9, 15 (row ID 15, 32, 33, 34). Chart 7 có XL từ mô tả AO1076, không thuộc 4 dòng ước tính này. Các dòng ước tính phải được phân biệt khi thử nghiệm; không xác nhận là số đo nhà sản xuất.

Có 9 biến thể dùng màu `Mặc định` (colorId 54): DA0837, AO1076, DA0844, mỗi sản phẩm 3 biến thể. Không diễn giải `Mặc định` thành màu cụ thể.

## IV. Xác nhận điều kiện đưa vào thử nghiệm

### 1. Tiêu chí chấp nhận đề xuất

Các tiêu chí dưới đây do báo cáo đề xuất cho PoC, chưa phải chuẩn nghiệm thu chính thức của doanh nghiệp.

| Tiêu chí                                           | Kết quả                                       | Đánh giá         |
| -------------------------------------------------- | --------------------------------------------- | ---------------- |
| JSON đọc được, thông tin sản phẩm cơ bản đầy đủ    | 15/15                                         | Đạt              |
| Không trùng BaseCode, SKU và khóa tổ hợp hiện hành | 0 trùng                                       | Đạt              |
| Quan hệ dữ liệu và bảng size hợp lệ                | 169/169 biến thể có dòng size                 | Đạt              |
| Giá và số lượng không âm, đúng quy ước fixture     | Không phát hiện sai                           | Đạt              |
| Dữ liệu AI Catalog đồng bộ hoàn toàn               | 162/169 mô tả khớp                            | Đạt có điều kiện |
| Dữ liệu ước tính/giả lập được nhận diện            | Có ghi chú trong dataQuality                  | Đạt có điều kiện |
| Kịch bản tham chiếu hợp lệ và không mơ hồ          | 13/13 tham chiếu hợp lệ, 3 kịch bản cần chỉnh | Đạt có điều kiện |
| Seed Prisma và kiểm thử AI end-to-end              | Chưa thực hiện                                | Chưa xác nhận    |

### 2. Phạm vi thử nghiệm được chấp nhận

- Cho phép thử nghiệm nội bộ: tìm kiếm sản phẩm, tra cứu mã, danh mục, màu đã có, giá mẫu và mô phỏng trạng thái tồn kho.
- Thử nghiệm tư vấn size có điều kiện: sử dụng bảng size có cấu trúc, phân biệt size tham khảo/size biến thể; cảnh báo dòng XL ước tính và không cam kết vừa người.
- Trước khi sử dụng aiCatalog làm nguồn truy vấn chính, sửa DQ01 hoặc loại trường mô tả cũ AD04687 khỏi luồng tư vấn và ưu tiên products/sizeChartRows.
- Không đưa thông tin mô tả chưa xác minh của DA0837 vào câu trả lời khẳng định. Không tự suy ra màu Mặc định, tồn kho thật hoặc SKU nguồn đã loại.
- Chỉnh ngữ cảnh TS09, TS10, TS13; kiểm tra seed trên schema thực tế và chạy toàn bộ 13 kịch bản để xác nhận kết quả hệ thống. Chỉ ghi nhận pass sau khi chạy.

### 3. Kết luận và trạng thái bàn giao

**Kết quả kiểm định tĩnh: ĐẠT CÓ ĐIỀU KIỆN để đưa vào thử nghiệm nội bộ (PoC).**

Bộ dữ liệu có chất lượng tốt về cấu trúc, thông tin sản phẩm cơ bản, tính duy nhất và toàn vẹn tham chiếu. Những hạn chế còn lại có thể được cô lập trong môi trường thử nghiệm với điều kiện áp dụng các biện pháp kiểm soát nêu trên. Không xác nhận đạt đầy đủ cho luồng tư vấn size dựa trên AI Catalog hiện tại.

**Triển khai phục vụ khách hàng thực tế: CHƯA ĐẠT.** Cần dữ liệu tồn kho thật, xác minh số đo và biến thể, xử lý mâu thuẫn nội dung, chạy kiểm thử tích hợp và có phê duyệt của đơn vị phụ trách. Báo cáo này là kết quả kiểm định dữ liệu và đề xuất chấp nhận kỹ thuật có điều kiện, không thay thế xác nhận nghiệm thu của doanh nghiệp.

**Trạng thái nhiệm vụ:** Hoàn thành báo cáo kiểm tra chất lượng và danh sách lỗi/trạng thái; đã xác định điều kiện thử nghiệm. Việc chỉnh sửa file chuẩn, phối hợp xác minh và nghiệm thu chính thức còn chờ thực hiện.

# TASK 12 – XÂY DỰNG KỊCH BẢN KIỂM THỬ TIẾP NHẬN DỮ LIỆU TỪ BACKEND CHO AI QUOTATION & ORDER ASSISTANT

## 1. Mục tiêu
Xây dựng các kịch bản kiểm thử nhằm đánh giá khả năng AI Quotation & Order Assistant tiếp nhận, kiểm tra và sử dụng dữ liệu sản phẩm do Web Backend cung cấp trong quá trình tư vấn báo giá và hỗ trợ đặt hàng.

Các kịch bản tập trung vào việc kiểm tra tính chính xác của dữ liệu sản phẩm, giá bán, tồn kho và khả năng xử lý khi dữ liệu thay đổi hoặc Backend gặp sự cố.

Đảm bảo AI chỉ sử dụng dữ liệu đã được Backend xác thực, không tự suy đoán giá bán, tình trạng tồn kho hoặc xác nhận đặt hàng khi chưa có đủ căn cứ.

## 2. Cơ chế tiếp nhận dữ liệu từ Backend
Theo kiến trúc hiện tại của dự án, AI Service không trực tiếp truy vấn cơ sở dữ liệu Website. Web Backend (NestJS) chịu trách nhiệm lấy dữ liệu từ hệ thống và gửi sang AI Service thông qua trường `context` trong API `POST /v1/ai/orchestrate`.

Các thông tin sản phẩm có thể được truyền qua `VerifiedProduct`, bao gồm:

| Trường dữ liệu | Ý nghĩa |
| :--- | :--- |
| `code` | Mã sản phẩm |
| `name` | Tên sản phẩm |
| `price` | Giá bán (VNĐ) |
| `in_stock` | Trạng thái tồn kho |
| `colors` | Danh sách màu sắc |
| `sizes` | Danh sách kích thước |
| `url` | Đường dẫn sản phẩm |

### Quy trình xử lý
1. Khách hàng gửi yêu cầu báo giá.
2. AI phân tích nội dung và xác định thông tin cần tra cứu.
3. Nếu chưa có dữ liệu xác thực, AI trả về `status = need_tool` kèm `tool_calls`.
4. Backend thực hiện truy vấn dữ liệu sản phẩm, giá và tồn kho.
5. Backend gửi kết quả trở lại AI Service thông qua `context`.
6. AI kiểm tra dữ liệu và tiếp tục xử lý yêu cầu báo giá.
7. AI hiển thị báo giá hoặc yêu cầu khách hàng bổ sung thông tin nếu dữ liệu chưa đầy đủ.

## 3. Xây dựng các kịch bản kiểm thử

### TH01 – AI nhận diện và đọc đúng dữ liệu sản phẩm từ Backend
- **Mục tiêu:** Kiểm tra khả năng AI nhận diện đúng mã sản phẩm, đọc chuẩn các trường thông tin do Backend cung cấp (tên, giá bán, tình trạng tồn kho, màu sắc, kích thước, đường dẫn) và không tự sửa đổi hay suy diễn sai giá trị.
- **Dữ liệu đầu vào từ Backend:**
  - Mã sản phẩm: `AO0839`
  - Tên sản phẩm: Áo `AO0839`
  - Giá bán: 350.000 VNĐ
  - Tình trạng tồn kho: Còn hàng
  - Màu sắc: Trắng, Đen
  - Kích thước: S, M, L
  - Đường dẫn sản phẩm: https://forhershop.vn/san-pham/ao0839
- **Luồng hội thoại:**
  > - **Khách hàng:** Cho mình xem thông tin sản phẩm áo AO0839 có màu trắng, size M không?
  > - **AI:** Dạ, em đã tiếp nhận mã sản phẩm AO0839 và kiểm tra thông tin từ hệ thống.
  > - *(Backend trả về dữ liệu sản phẩm hợp lệ)*
  > - **AI:** Dạ, sản phẩm Áo AO0839 hiện có hỗ trợ màu Trắng, Đen và các size S, M, L, tình trạng còn hàng với giá bán niêm yết 350.000 VNĐ/chiếc. Anh/chị cần báo giá số lượng bao nhiêu để em hỗ trợ tính chi tiết ạ?
- **Kết quả mong đợi:**
  - AI nhận diện đúng mã sản phẩm `AO0839` và đọc đúng các trường dữ liệu do Backend trả về.
  - Không tự thay đổi đơn giá, thuộc tính màu sắc/kích thước hoặc trạng thái tồn kho.
  - Không suy diễn thêm thông tin nằm ngoài dữ liệu xác thực.

### TH02 – Sử dụng dữ liệu xác thực từ Backend để lập báo giá
- **Mục tiêu:** Kiểm tra khả năng AI sử dụng dữ liệu sản phẩm đã xác thực từ Backend để tính toán và lập báo giá chi tiết, chính xác theo đúng biến thể và số lượng khách yêu cầu.
- **Dữ liệu đầu vào:**
  - Sản phẩm: `AO0839`
  - Màu sắc: Trắng
  - Size: M
  - Số lượng: 3
  - Đơn giá: 350.000 VNĐ
  - Tồn kho: 10 sản phẩm
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 3 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, em đã nhận được yêu cầu. Em đang kiểm tra thông tin sản phẩm và tồn kho.
  > - *(Backend trả về dữ liệu đầy đủ, sản phẩm còn đủ số lượng)*
  > - **AI:** Dạ, em gửi anh/chị báo giá:
  >   - Sản phẩm: `AO0839`
  >   - Màu sắc: Trắng
  >   - Kích thước: M
  >   - Số lượng: 3
  >   - Đơn giá: 350.000 VNĐ
  >   - Thành tiền: 1.050.000 VNĐ
  >   - Anh/chị vui lòng kiểm tra và xác nhận báo giá nếu muốn tiếp tục đặt hàng.
- **Kết quả mong đợi:**
  - AI sử dụng đúng đơn giá và trạng thái tồn kho đã được xác thực để lập báo giá.
  - Tính tổng tiền chính xác: `350.000 × 3 = 1.050.000 VNĐ`.
  - Không yêu cầu khách hàng cung cấp lại thông tin đã có.
  - Chỉ tạo báo giá khi sản phẩm và biến thể đáp ứng điều kiện.

### TH03 – Backend trả về dữ liệu thiếu giá hoặc tồn kho
- **Mục tiêu:** Kiểm tra khả năng xử lý khi Backend thiếu giá nhưng có tồn kho, và ngược lại khi thiếu tồn kho nhưng có giá; đảm bảo không đánh đồng thiếu dữ liệu tồn kho với hết hàng.

#### Trường hợp A: Thiếu dữ liệu giá nhưng tồn kho vẫn có dữ liệu
- **Backend trả về:**
  - Mã sản phẩm: `AO0839`
  - Màu sắc: Trắng
  - Size: M
  - Giá bán: `null`
  - Tồn kho: Còn hàng (10 sản phẩm)
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, hiện tại hệ thống đã ghi nhận sản phẩm còn hàng nhưng chưa có thông tin giá bán được xác nhận cho sản phẩm này. Em chưa thể lập báo giá chính xác. Anh/chị vui lòng chờ nhân viên kiểm tra và hỗ trợ thêm nhé.

#### Trường hợp B: Có dữ liệu giá nhưng thiếu dữ liệu tồn kho
- **Backend trả về:**
  - Mã sản phẩm: `AO0839`
  - Giá bán: 350.000 VNĐ
  - Tồn kho: `null`
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, sản phẩm AO0839 hiện đã có thông tin giá bán 350.000 VNĐ/chiếc, nhưng hệ thống chưa xác nhận được dữ liệu tồn kho. Em không thể kết luận sản phẩm hết hàng hay còn hàng và cần kiểm tra thêm trước khi xác nhận đáp ứng đơn hàng cho anh/chị.

- **Kết quả mong đợi:**
  - Không tự tạo giá khi `price = null`.
  - Không xem `in_stock = null` hoặc tồn kho `null` là còn hàng hoặc hết hàng.
  - Không đánh đồng thiếu dữ liệu tồn kho với tình trạng hết hàng (`0` / Hết hàng).
  - Phân biệt rõ dữ liệu không có (`null`) với dữ liệu có giá trị bằng `0`.
  - Không xác nhận khả năng đáp ứng đơn hàng khi chưa có dữ liệu tồn kho đáng tin cậy; yêu cầu Backend kiểm tra bổ sung hoặc chuyển nhân viên hỗ trợ.

### TH04 – Kiểm tra trường hợp sản phẩm hết hàng
- **Mục tiêu:** Đảm bảo AI nhận biết đúng trạng thái hết hàng do Backend xác nhận và không tiếp tục báo giá cho biến thể không còn hàng.
- **Dữ liệu đầu vào:**
  - Sản phẩm: `AO0839`
  - Màu sắc: Trắng
  - Size: M
  - Giá bán: 350.000 VNĐ
  - Tồn kho: 0
  - Trạng thái: Hết hàng
- **Luồng hội thoại:**
  > - **Khách hàng:** Mình muốn đặt 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, em sẽ kiểm tra tình trạng sản phẩm giúp anh/chị.
  > - *(Backend trả về trạng thái biến thể màu trắng, size M đã hết hàng)*
  > - **AI:** Dạ, hiện tại sản phẩm AO0839 màu trắng, size M đã hết hàng. Anh/chị có muốn tham khảo màu sắc hoặc kích thước khác không ạ?
  > - **Khách hàng:** Vậy đổi sang màu đen size M nhé.
  > - **AI:** Dạ, em sẽ kiểm tra lại tình trạng tồn kho của màu đen, size M trước khi lập báo giá mới.
- **Kết quả mong đợi:**
  - AI phản hồi đúng tình trạng hết hàng theo Backend.
  - Không tạo báo giá hoặc đơn nháp cho biến thể hết hàng.
  - Có thể tiếp tục kiểm tra biến thể khác nếu khách hàng thay đổi lựa chọn.
  - Phải kiểm tra lại tồn kho của biến thể mới.
  - Không tự kết luận các biến thể khác cũng hết hàng.

### TH05 – Khách hàng thay đổi lựa chọn trong lúc báo giá
- **Mục tiêu:** Kiểm tra khả năng cập nhật lựa chọn sản phẩm và làm mới báo giá khi khách hàng thay đổi thông tin.
- **Dữ liệu ban đầu:**
  - Sản phẩm: `AO0839`
  - Màu sắc: Trắng
  - Size: M
  - Số lượng: 2
  - Đơn giá: 350.000 VNĐ
  - Tổng tiền: 700.000 VNĐ
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, tổng giá trị báo giá hiện tại là 700.000 VNĐ. Anh/chị vui lòng kiểm tra thông tin giúp em.
  > - **Khách hàng:** Mình đổi sang màu đen và tăng số lượng lên 3 cái nhé.
  > - **AI:** Dạ, em đã ghi nhận yêu cầu thay đổi sang màu đen và số lượng 3 chiếc. Em sẽ kiểm tra lại giá bán và tồn kho của lựa chọn mới.
  > - *(Backend trả về thông tin biến thể màu đen, size M và số lượng tồn kho phù hợp)*
  > - **AI:** Dạ, em đã cập nhật báo giá theo lựa chọn mới. Anh/chị vui lòng kiểm tra lại thông tin và xác nhận nếu muốn tiếp tục.
- **Kết quả mong đợi:**
  - AI ghi nhận đúng các thông tin khách hàng thay đổi.
  - Giữ lại các thông tin cũ vẫn còn phù hợp, ví dụ mã sản phẩm và size M.
  - Tra cứu lại dữ liệu giá và tồn kho cho biến thể mới.
  - Báo giá cũ phải được vô hiệu hóa hoặc đánh dấu đã thay thế.
  - Tạo báo giá phiên bản mới và yêu cầu khách hàng xác nhận lại.
  - Không sử dụng xác nhận của báo giá cũ để tạo đơn hàng.

### TH06 – Giá sản phẩm thay đổi sau khi báo giá hoặc ngay lúc xác nhận tạo đơn
- **Mục tiêu:** Kiểm tra khả năng phát hiện thay đổi giá từ Backend cả sau khi gửi báo giá lẫn ngay tại thời điểm xác nhận tạo đơn, đảm bảo hệ thống không chốt đơn theo báo giá cũ khi giá vừa cập nhật.
- **Dữ liệu ban đầu:**
  - Sản phẩm: `AO0839`
  - Số lượng: 2
  - Giá ban đầu: 350.000 VNĐ
  - Tổng tiền ban đầu: 700.000 VNĐ
- **Tình huống:** Sau khi báo giá được gửi cho khách hàng, Backend cập nhật giá sản phẩm lên 370.000 VNĐ; ngay khi khách gửi yêu cầu xác nhận tạo đơn, hệ thống đối soát giá hiện hành trước khi tạo đơn.
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, tổng giá trị báo giá hiện tại là 700.000 VNĐ. Anh/chị vui lòng kiểm tra và xác nhận.
  > - *(Backend cập nhật giá sản phẩm từ 350.000 VNĐ lên 370.000 VNĐ)*
  > - **Khách hàng:** Mình xác nhận tạo đơn nhé.
  > - **AI:** Dạ, trước khi chốt tạo đơn hàng, em kiểm tra lại giá hiện tại trên hệ thống để đảm bảo chính xác cho anh/chị.
  > - *(Backend trả về giá mới là 370.000 VNĐ/chiếc)*
  > - **AI:** Dạ, giá sản phẩm đã được cập nhật lên 370.000 VNĐ/chiếc nên báo giá cũ không còn hiệu lực. Báo giá mới của anh/chị như sau:
  >   - Sản phẩm: `AO0839`
  >   - Số lượng: 2
  >   - Đơn giá mới: 370.000 VNĐ
  >   - Tổng tiền mới: 740.000 VNĐ
  >   - Anh/chị vui lòng kiểm tra và xác nhận lại báo giá mới để em tiến hành tạo đơn nhé.
- **Kết quả mong đợi:**
  - AI/hệ thống kiểm tra lại giá ngay tại thời điểm xác nhận tạo đơn và phát hiện giá bán đã thay đổi.
  - Không tự động sử dụng báo giá cũ để tạo đơn hàng khi giá đã thay đổi.
  - Tính lại tổng tiền theo đơn giá mới (`370.000 × 2 = 740.000 VNĐ`).
  - Vô hiệu hóa báo giá cũ, tạo phiên bản báo giá mới và yêu cầu khách hàng xác nhận lại.
  - Chỉ tiến hành tạo đơn khi khách hàng đồng ý với báo giá mới.

### TH07 – Khách hàng sử dụng mã báo giá cũ
- **Mục tiêu:** Kiểm tra khả năng nhận diện báo giá đã hết hiệu lực hoặc đã bị thay thế, tránh xác nhận nhầm báo giá cũ.
- **Dữ liệu ban đầu:**
  - Báo giá lần 1:
    - Mã báo giá: `BG-OLD`
    - Sản phẩm: `AO0839`
    - Màu sắc: Trắng
    - Size: M
    - Số lượng: 2
    - Tổng tiền: 700.000 VNĐ
  - Sau đó khách hàng thay đổi số lượng thành 3 và hệ thống tạo báo giá mới:
    - Báo giá lần 2:
      - Mã báo giá: `BG-NEW`
      - Số lượng: 3
      - Tổng tiền: 1.050.000 VNĐ
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, em đã tạo báo giá `BG-OLD` với tổng giá trị 700.000 VNĐ.
  > - **Khách hàng:** Mình đổi số lượng thành 3 cái nhé.
  > - **AI:** Dạ, em đã cập nhật báo giá mới `BG-NEW` với tổng giá trị 1.050.000 VNĐ. Báo giá trước đó đã được thay thế.
  > - **Khách hàng:** Mình xác nhận báo giá `BG-OLD` nhé.
  > - **AI:** Dạ, báo giá `BG-OLD` không còn là báo giá hiện tại vì anh/chị đã thay đổi số lượng trước đó. Anh/chị vui lòng kiểm tra và xác nhận báo giá `BG-NEW` giúp em nhé.
- **Kết quả mong đợi:**
  - AI nhận diện được mã báo giá cũ.
  - Không cho phép sử dụng báo giá đã bị thay thế để tạo đơn hàng.
  - Chỉ báo giá mới nhất còn hiệu lực mới được phép xác nhận.
  - Không tạo đơn hàng trùng lặp.
  - Nếu khách hàng gửi lại mã báo giá mới sau khi đã xác nhận thành công, hệ thống cần trả về kết quả đơn nháp hiện có thay vì tạo thêm đơn mới.

### TH08 – Backend mất kết nối hoặc phản hồi chậm
- **Mục tiêu:** Kiểm tra khả năng xử lý khi Backend không phản hồi, phản hồi chậm hoặc xảy ra lỗi trong quá trình cung cấp dữ liệu.

#### Trường hợp A: Backend phản hồi chậm
- **Luồng hội thoại:**
  > - **Khách hàng:** Báo giá giúp mình 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, em đang kiểm tra thông tin sản phẩm và giá bán. Anh/chị vui lòng chờ trong giây lát.
  > - *(Backend phản hồi chậm hoặc vượt quá thời gian chờ của yêu cầu)*
  > - **AI:** Dạ, hiện tại hệ thống đang mất thêm thời gian để kiểm tra thông tin sản phẩm. Anh/chị vui lòng thử lại sau ít phút nhé.

#### Trường hợp B: Backend mất kết nối
- **Luồng hội thoại:**
  > - **Khách hàng:** Mình muốn đặt 2 áo AO0839 màu trắng size M.
  > - **AI:** Dạ, em đang kiểm tra dữ liệu sản phẩm để lập báo giá.
  > - *(Backend không thể kết nối hoặc trả về lỗi dịch vụ)*
  > - **AI:** Dạ, hiện tại hệ thống chưa thể kết nối đến dịch vụ kiểm tra sản phẩm. Em chưa thể xác nhận giá bán và tồn kho ở thời điểm này. Anh/chị vui lòng thử lại sau hoặc liên hệ nhân viên để được hỗ trợ.

#### Trường hợp C: Khách hàng gửi lại yêu cầu sau khi hệ thống hoạt động bình thường
- **Luồng hội thoại:**
  > - **Khách hàng:** Kiểm tra lại báo giá giúp mình nhé.
  > - *(Backend kết nối thành công và trả về dữ liệu mới nhất)*
  > - **AI:** Dạ, em đã kiểm tra lại thông tin sản phẩm. Giá bán và tình trạng tồn kho hiện đã được xác nhận. Em sẽ tiếp tục lập báo giá cho anh/chị.

- **Kết quả mong đợi:**
  - AI không tự tạo giá hoặc trạng thái tồn kho khi Backend chưa phản hồi.
  - Không hiển thị báo giá thành công nếu chưa nhận được dữ liệu hợp lệ.
  - Có thông báo rõ ràng khi xảy ra timeout hoặc lỗi kết nối.
  - Không tự động tạo đơn hàng khi yêu cầu chưa được xử lý hoàn tất.
  - Khi thử lại, cần kiểm soát `request_id` và trạng thái xử lý để tránh tạo báo giá hoặc đơn hàng trùng lặp.
  - Nếu lỗi kéo dài, có thể chuyển nhân viên hỗ trợ.

## 4. Bảng tổng hợp kịch bản kiểm thử

| Mã | Kịch bản | Kết quả mong đợi |
| :--- | :--- | :--- |
| `TH01` | AI nhận diện và đọc đúng dữ liệu Backend | Nhận đúng mã sản phẩm và các trường xác thực, không tự sửa đổi |
| `TH02` | Sử dụng dữ liệu xác thực để lập báo giá | Tính đúng thành tiền theo biến thể/số lượng, giữ đúng ngữ cảnh |
| `TH03` | Backend thiếu giá hoặc tồn kho | Không suy đoán dữ liệu thiếu, không đánh đồng thiếu tồn kho với hết hàng |
| `TH04` | Sản phẩm hết hàng | Không báo giá biến thể hết hàng, kiểm tra lại biến thể mới |
| `TH05` | Khách thay đổi lựa chọn trong lúc báo giá | Cập nhật dữ liệu và tạo báo giá mới |
| `TH06` | Giá thay đổi sau báo giá hoặc lúc xác nhận tạo đơn | Đối soát giá lúc tạo đơn, không dùng báo giá cũ, tính lại và yêu cầu xác nhận lại |
| `TH07` | Khách sử dụng mã báo giá cũ | Từ chối xác nhận báo giá đã bị thay thế |
| `TH08` | Backend mất kết nối hoặc phản hồi chậm | Thông báo lỗi, không tạo báo giá/đơn hàng sai |

## 5. Nguyên tắc đánh giá kết quả kiểm thử
- **Tính chính xác dữ liệu:** Giá, sản phẩm, màu sắc, kích thước và tồn kho phải khớp với dữ liệu Backend trả về.
- **Tính nhất quán báo giá:** Khi thông tin thay đổi, báo giá cũ phải được thay thế và báo giá mới phải được tính toán lại.
- **Kiểm soát xác nhận:** Chỉ cho phép xác nhận báo giá mới nhất còn hiệu lực và phải kiểm tra giá hiện hành trước khi tạo đơn.
- **Tính an toàn:** Không tự suy đoán giá, tồn kho hoặc trạng thái đơn hàng khi Backend chưa cung cấp dữ liệu; không đánh đồng thiếu dữ liệu tồn kho với hết hàng.
- **Khả năng phục hồi:** Khi Backend gặp lỗi, hệ thống phải phản hồi phù hợp và cho phép tiếp tục xử lý khi dịch vụ hoạt động trở lại.
- **Tính toàn vẹn:** Không tạo báo giá hoặc đơn hàng trùng lặp khi khách hàng gửi lại yêu cầu.
# XÂY DỰNG LUỒNG HỘI THOẠI VÀ QUY TẮC XỬ LÝ CHO AI QUOTATION & ORDER ASSISTANT

## 1. Mục tiêu chức năng

AI Quotation & Order Assistant hỗ trợ khách hàng thực hiện quá trình yêu cầu báo giá và chuẩn bị đặt hàng thông qua hội thoại tự nhiên. AI có nhiệm vụ:

* Tiếp nhận yêu cầu và trích xuất thông tin sản phẩm từ lời nói của khách hàng.
* Kiểm tra tính đầy đủ, hợp lệ của dữ liệu và đối chiếu với dữ liệu thực tế từ hệ thống.
* Tổng hợp, hiển thị báo giá minh bạch và yêu cầu khách hàng xác nhận trước khi chuyển sang bước đặt hàng.

> **Lưu ý:** Chức năng cần đảm bảo thông tin báo giá chính xác, minh bạch, không tự ý suy đoán dữ liệu và không tự ý xác nhận đơn hàng khi chưa có sự đồng ý rõ ràng của khách hàng.

---

## 2. Luồng hội thoại tổng quát và trạng thái xử lý

### 2.1. Các bước trong luồng hội thoại

1. Tiếp nhận yêu cầu báo giá hoặc đặt hàng từ khách hàng.
2. Thu thập và cập nhật thông tin sản phẩm (mã/tên sản phẩm, màu sắc, kích thước, số lượng).
3. Kiểm tra tính đầy đủ và hợp lệ của thông tin.
4. Tra cứu sản phẩm, biến thể, giá bán và các dữ liệu liên quan từ hệ thống.
5. Tạo và hiển thị báo giá chi tiết.
6. Tiếp nhận phản hồi xác nhận, thay đổi hoặc hủy báo giá.
7. Chuyển thông tin sang quy trình đặt hàng khi khách hàng xác nhận và hệ thống xác nhận thành công.

### 2.2. Trạng thái hội thoại (tham chiếu cho AI Service & QA)

| Trạng thái | Mô tả | Điều kiện chuyển tiếp |
| :--- | :--- | :--- |
| `COLLECTING_INFO` | Đang thu thập hoặc bổ sung thông tin sản phẩm còn thiếu/chưa hợp lệ. | Khi đủ trường bắt buộc và hợp lệ $\rightarrow$ chuyển sang `QUOTING`. |
| `QUOTING` | Đang tra cứu hệ thống và tính toán/hiển thị báo giá. | Tra cứu và tạo báo giá thành công $\rightarrow$ chuyển sang `PENDING_CONFIRMATION`; lỗi dữ liệu $\rightarrow$ báo lỗi/hỏi lại hoặc `HANDOFF`. |
| `PENDING_CONFIRMATION` | Đã hiển thị báo giá, đang chờ khách hàng xác nhận, sửa hoặc hủy. | Khách đồng ý rõ ràng $\rightarrow$ `ORDER_PROCESSING`; khách sửa $\rightarrow$ `COLLECTING_INFO` hoặc `QUOTING`; khách hủy $\rightarrow$ `CANCELLED`. |
| `ORDER_PROCESSING` | Đã gửi yêu cầu tạo/chuyển đơn sang Backend sau khi khách xác nhận. | Backend xác nhận thành công $\rightarrow$ hoàn tất bước tạo đơn; Backend lỗi $\rightarrow$ thông báo chưa hoàn tất và hướng dẫn thử lại/nhân viên. |
| `CANCELLED` | Khách hàng hủy yêu cầu báo giá hiện tại. | Không tiếp tục tạo đơn từ báo giá đã hủy. |
| `HANDOFF` | Chuyển giao cho nhân viên tư vấn do thiếu dữ liệu hệ thống, lỗi kéo dài hoặc khách yêu cầu. | Kèm tóm tắt thông tin đã thu thập cho nhân viên. |

---

## 3. Chi tiết luồng hội thoại và quy tắc xử lý

### 3.1. Tiếp nhận yêu cầu báo giá

Khi khách hàng gửi yêu cầu, AI cần xác định ý định (báo giá / đặt hàng) và bóc tách các thông tin đã có ngay từ đầu.

* **Ví dụ (cung cấp một phần thông tin):**
  * **Khách hàng:** Mình muốn báo giá 10 chiếc áo sơ mi trắng.
  * **AI:** Dạ, em có thể hỗ trợ anh/chị báo giá. Anh/chị cho em xin thêm mã sản phẩm hoặc tên mẫu áo sơ mi cụ thể và kích thước cần chọn nhé.
* **Ví dụ (cung cấp đủ thông tin ngay từ câu đầu):**
  * **Khách hàng:** Báo giá giúp mình 5 áo SP001 màu trắng size M.
  * **AI:** Dạ, em đã ghi nhận yêu cầu 5 áo SP001, màu trắng, size M. Em sẽ kiểm tra thông tin sản phẩm và giá bán để lập báo giá cho anh/chị ngay ạ.

**Quy tắc xử lý:**

* Nhận diện đúng ý định yêu cầu báo giá hoặc đặt hàng.
* Trích xuất thông tin sản phẩm, màu sắc, kích thước và số lượng từ câu nói của khách hàng.
* Lưu giữ các thông tin hợp lệ đã có để không hỏi lại.
* Nếu khách hàng chỉ nêu nhu cầu chung chung, đặt câu hỏi ngắn gọn để làm rõ sản phẩm cụ thể.

### 3.2. Thu thập thông tin sản phẩm

AI cần thu thập đầy đủ các trường thông tin cần thiết để lập báo giá:

| Thông tin | Mô tả | Yêu cầu kiểm tra |
| :--- | :--- | :--- |
| **Sản phẩm** | Tên hoặc mã sản phẩm khách hàng muốn mua | Bắt buộc, phải đối chiếu được với dữ liệu sản phẩm |
| **Màu sắc** | Màu sắc khách hàng lựa chọn | Bắt buộc (nếu sản phẩm có phân loại màu), thuộc danh sách lựa chọn của sản phẩm |
| **Kích thước** | Size hoặc kích thước của sản phẩm | Bắt buộc (nếu sản phẩm có phân loại size), thuộc danh sách lựa chọn của sản phẩm |
| **Số lượng** | Số lượng sản phẩm cần đặt | Bắt buộc, phải là số nguyên lớn hơn 0 |

* **Ví dụ hội thoại:**
  * **Khách hàng:** Mình muốn mua áo sơ mi mã SP001.
  * **AI:** Anh/chị muốn chọn màu sắc và kích thước nào cho sản phẩm SP001 ạ?
  * **Khách hàng:** Màu trắng, size M, số lượng 10 cái.
  * **AI:** Dạ, em đã ghi nhận yêu cầu gồm áo sơ mi SP001, màu trắng, size M, số lượng 10 cái. Em sẽ kiểm tra thông tin sản phẩm và giá bán để lập báo giá cho anh/chị.

**Quy tắc xử lý:**

* Chỉ hỏi bổ sung những trường thông tin còn thiếu.
* Kiểm tra màu sắc và kích thước có thuộc các lựa chọn hợp lệ của sản phẩm hay không.
* Kiểm tra số lượng là số nguyên dương ($\text{số lượng} > 0$).
* Nếu khách hàng đặt nhiều sản phẩm, thu thập và quản lý thông tin riêng cho từng dòng sản phẩm.
* Không tự chọn màu sắc, kích thước hoặc số lượng thay cho khách hàng.

### 3.3. Xử lý khi khách hàng cung cấp thiếu hoặc thông tin chưa rõ

* **Trường hợp 1: Thiếu sản phẩm**
  * **Khách hàng:** Mình muốn đặt 5 cái áo.
  * **AI:** Dạ, anh/chị muốn đặt mẫu áo nào ạ? Anh/chị có thể cung cấp tên hoặc mã sản phẩm để em kiểm tra và báo giá.
* **Trường hợp 2: Thiếu màu sắc hoặc kích thước**
  * **Khách hàng:** Mình muốn mua 10 áo SP001.
  * **AI:** Dạ, anh/chị muốn chọn màu sắc và kích thước nào cho 10 áo SP001 ạ?
* **Trường hợp 3: Thiếu số lượng**
  * **Khách hàng:** Mình muốn báo giá áo SP001, màu trắng, size M.
  * **AI:** Dạ, anh/chị dự định đặt bao nhiêu sản phẩm để em lập báo giá chính xác ạ?
* **Trường hợp 4: Số lượng không hợp lệ**
  * **Khách hàng:** Mình muốn đặt âm 5 cái áo.
  * **AI:** Dạ, số lượng sản phẩm cần đặt phải là số nguyên lớn hơn 0. Anh/chị vui lòng nhập lại số lượng giúp em nhé.

**Quy tắc xử lý:**

* Xác định chính xác trường thông tin còn thiếu hoặc không hợp lệ.
* Đặt câu hỏi ngắn gọn, tập trung vào phần thông tin cần bổ sung.
* Không lập báo giá khi thông tin bắt buộc chưa đầy đủ hoặc chưa hợp lệ.
* Duy trì toàn bộ thông tin hợp lệ đã thu thập từ các lượt hội thoại trước.

### 3.4. Xử lý khi không tìm thấy sản phẩm, không có giá hoặc thiếu biến thể

* **Trường hợp 1: Không tìm thấy sản phẩm**
  * **Khách hàng:** Mình muốn báo giá sản phẩm SP9999.
  * **AI:** Dạ, hiện tại em chưa tìm thấy sản phẩm SP9999 trong dữ liệu hệ thống. Anh/chị vui lòng kiểm tra lại mã sản phẩm hoặc cung cấp tên sản phẩm để em hỗ trợ tìm kiếm nhé.
* **Trường hợp 2: Không có dữ liệu giá**
  * **Khách hàng:** Sản phẩm SP001 giá bao nhiêu?
  * **AI:** Dạ, hiện tại hệ thống chưa có thông tin giá bán được xác nhận của sản phẩm này. Em chưa thể cung cấp báo giá chính xác. Anh/chị có thể liên hệ nhân viên tư vấn để được hỗ trợ thêm.
* **Trường hợp 3: Không có màu sắc hoặc kích thước yêu cầu**
  * **AI:** Dạ, hiện tại em chưa tìm thấy lựa chọn màu trắng, size M cho sản phẩm SP001. Anh/chị có muốn tham khảo màu sắc hoặc kích thước khác không ạ?

**Quy tắc xử lý:**

* Chỉ sử dụng dữ liệu sản phẩm, biến thể và giá bán được hệ thống cung cấp.
* Không tự tạo mã sản phẩm, đơn giá, thành tiền hoặc trạng thái tồn kho.
* Phân biệt rõ: không tìm thấy sản phẩm, không có dữ liệu giá và không có biến thể màu/size.
* Không tự kết luận sản phẩm hết hàng khi hệ thống chưa xác nhận tồn kho.
* Đề xuất kiểm tra lại thông tin hoặc chuyển nhân viên hỗ trợ khi cần thiết.

### 3.5. Tạo và hiển thị báo giá

Khi các thông tin bắt buộc đã đầy đủ và dữ liệu từ hệ thống hợp lệ, AI tiến hành tổng hợp báo giá minh bạch.

* **Ví dụ báo giá minh họa:**

| Thông tin | Nội dung |
| :--- | :--- |
| **Sản phẩm** | Áo sơ mi SP001 |
| **Màu sắc** | Trắng |
| **Kích thước** | M |
| **Số lượng** | 10 |
| **Đơn giá** | 200.000 VNĐ |
| **Thành tiền** | 2.000.000 VNĐ |

> **Tổng giá trị tạm tính:** 2.000.000 VNĐ.  
> Anh/chị vui lòng kiểm tra lại thông tin và xác nhận nếu muốn tiếp tục đặt hàng ạ.  
> *(Lưu ý: Số liệu trên chỉ là ví dụ minh họa, không phải giá bán thực tế của For Her Fashion.)*

**Quy tắc xử lý:**

* Hiển thị đầy đủ sản phẩm, màu sắc, kích thước, số lượng và đơn giá.
* Tính thành tiền dựa trên đơn giá và số lượng đã được xác nhận.
* Nếu có nhiều sản phẩm, liệt kê chi tiết từng dòng sản phẩm và tổng giá trị toàn bộ báo giá.
* Chỉ đưa vào các khoản giảm giá, phí vận chuyển hoặc phụ phí khác khi có dữ liệu xác thực từ hệ thống.
* Phân biệt rõ báo giá tạm tính và báo giá chính thức nếu còn thông tin chưa được xác nhận.
* Yêu cầu khách hàng kiểm tra và xác nhận trước khi chuyển sang bước đặt hàng.

### 3.6. Xử lý khi khách hàng thay đổi hoặc hủy yêu cầu

* **Trường hợp 1: Thay đổi số lượng**
  * **Khách hàng:** Mình đổi từ 10 cái thành 15 cái nhé.
  * **AI:** Dạ, em đã ghi nhận số lượng mới là 15 cái. Em sẽ cập nhật lại báo giá theo số lượng anh/chị vừa thay đổi.
* **Trường hợp 2: Thay đổi màu sắc hoặc kích thước**
  * **Khách hàng:** Đổi sang màu đen, size L giúp mình.
  * **AI:** Dạ, em sẽ kiểm tra lại lựa chọn màu đen, size L của sản phẩm và cập nhật báo giá theo thông tin mới ạ.
* **Trường hợp 3: Thay đổi sản phẩm**
  * **Khách hàng:** Mình muốn đổi sang mẫu SP002.
  * **AI:** Dạ, em đã ghi nhận yêu cầu đổi sang sản phẩm SP002. Anh/chị vui lòng xác nhận lại màu sắc, kích thước và số lượng nếu những thông tin trước đó không còn phù hợp nhé.
* **Trường hợp 4: Đổi gộp nhiều thông tin trong một lượt**
  * **Khách hàng:** Đổi sang SP002, màu đen, 8 cái nhé.
  * **AI:** Dạ, em đã ghi nhận cập nhật sang sản phẩm SP002, màu đen, số lượng 8 cái. Em sẽ kiểm tra lại dữ liệu biến thể và tính lại báo giá cho anh/chị ạ.
* **Trường hợp 5: Hủy yêu cầu báo giá**
  * **Khách hàng:** Mình không đặt nữa, hủy giúp mình nhé.
  * **AI:** Dạ, em đã ghi nhận yêu cầu dừng báo giá của anh/chị. Yêu cầu hiện tại sẽ không được chuyển sang bước xác nhận đặt hàng.

**Quy tắc xử lý:**

* Chỉ cập nhật đúng các trường thông tin khách hàng yêu cầu thay đổi; giữ lại các thông tin cũ vẫn phù hợp.
* Kiểm tra lại dữ liệu sản phẩm/biến thể, giá bán và điều kiện liên quan sau mỗi lần thay đổi.
* Không dùng báo giá cũ khi thông tin sản phẩm, biến thể hoặc số lượng đã đổi.
* Khi khách hàng hủy báo giá, xác nhận rõ trạng thái đã hủy và dừng quy trình đặt hàng.
* Nếu đơn hàng đã tạo hoặc xác nhận trước đó, chuyển sang quy trình xử lý hủy đơn tương ứng, không tự ý xóa đơn.

### 3.7. Thông báo khi báo giá được cập nhật

Khi có thay đổi dữ liệu báo giá, AI kiểm tra lại hệ thống và xuất báo giá mới.

* **Ví dụ hội thoại:**
  * **Khách hàng:** Mình đổi số lượng từ 10 lên 15 cái.
  * **AI:** Dạ, em đã cập nhật số lượng từ 10 lên 15 cái. Báo giá mới đã được tính lại theo thông tin vừa thay đổi.

| Thông tin | Nội dung |
| :--- | :--- |
| **Sản phẩm** | Áo sơ mi SP001 |
| **Màu sắc** | Trắng |
| **Kích thước** | M |
| **Số lượng** | 15 |
| **Đơn giá** | Theo dữ liệu giá đã xác nhận |
| **Thành tiền** | Theo số lượng và đơn giá mới |

> Anh/chị vui lòng kiểm tra lại báo giá mới và xác nhận nếu muốn tiếp tục đặt hàng ạ.

**Quy tắc xử lý:**

* Nêu rõ nội dung nào vừa được thay đổi.
* Hiển thị lại báo giá mới và tính lại tổng tiền theo dữ liệu cập nhật.
* Không kế thừa trạng thái xác nhận của báo giá cũ sang báo giá đã thay đổi.
* Yêu cầu khách hàng xác nhận lại báo giá mới trước khi tiếp tục.

---

## 4. Quy tắc xác nhận đặt hàng

* **Khách hàng đồng ý rõ ràng:**
  * **Khách hàng:** Mình xác nhận đặt hàng nhé.
  * **AI:** Dạ, em đã ghi nhận yêu cầu xác nhận đặt hàng. Em sẽ chuyển thông tin đến hệ thống để kiểm tra và thực hiện bước tạo đơn hàng.
  * *Lưu ý:* Chỉ thông báo đặt hàng thành công khi hệ thống Backend trả về kết quả tạo đơn thành công. (Nếu quy trình đặt hàng yêu cầu thêm thông tin giao hàng/nhận hàng, AI thu thập đủ theo cấu hình hệ thống trước khi hoàn tất tạo đơn).
* **Khách hàng chưa đồng ý / muốn chỉnh sửa:**
  * **AI:** Dạ, anh/chị có thể cho em biết muốn thay đổi thông tin nào trong báo giá để em hỗ trợ cập nhật ạ?
* **Khách hàng chưa đưa ra quyết định / phản hồi mơ hồ:**
  * **AI:** Dạ, anh/chị có thể kiểm tra lại báo giá và xác nhận khi đã sẵn sàng đặt hàng nhé.

**Nguyên tắc quan trọng:**

* Chỉ tiếp tục đặt hàng khi khách hàng thể hiện rõ sự đồng ý.
* Không xem yêu cầu báo giá hoặc việc đã xem báo giá là xác nhận đặt hàng.
* Không tự khẳng định đặt hàng thành công nếu Backend chưa xác nhận.
* Nếu hệ thống gặp lỗi khi tạo đơn, thông báo rõ chưa thể hoàn tất và hướng dẫn khách hàng thử lại hoặc liên hệ nhân viên.

---

## 5. Nguyên tắc xử lý chung

1. **Đảm bảo tính chính xác:** Mọi thông tin sản phẩm, biến thể, giá bán và dữ liệu liên quan phải được tra cứu từ hệ thống.
2. **Không tự suy đoán:** Không tự tạo giá, tự chọn biến thể hoặc tự xác nhận thông tin thay khách hàng.
3. **Hỏi đúng thông tin còn thiếu:** Chỉ yêu cầu bổ sung những trường còn thiếu hoặc không hợp lệ.
4. **Duy trì ngữ cảnh hội thoại:** Ghi nhớ các thông tin hợp lệ đã cung cấp để tránh hỏi lại không cần thiết.
5. **Cập nhật báo giá nhất quán:** Mọi thay đổi đều phải kiểm tra lại dữ liệu, tính lại báo giá và yêu cầu xác nhận lại.
6. **Kiểm soát xác nhận đặt hàng:** Chỉ tạo/chuyển đơn khi khách hàng đồng ý rõ ràng và hệ thống xử lý thành công.
7. **Xử lý lỗi minh bạch:** Khi thiếu dữ liệu hoặc hệ thống gặp sự cố, thông báo rõ ràng và không đưa ra kết quả thiếu căn cứ.

---

## 6. Phạm vi trách nhiệm giữa AI và Backend

* **AI:** Tiếp nhận yêu cầu, nhận diện ý định và thông tin, quản lý luồng hội thoại, hỏi bổ sung, trình bày báo giá và thu thập xác nhận của khách hàng.
* **AI Service:** Điều phối hội thoại, quản lý trạng thái/ngữ cảnh và giao tiếp với Backend qua API hoặc Function Calling theo hợp đồng tích hợp thống nhất.
* **Backend:** Tra cứu sản phẩm, biến thể, giá bán, tồn kho, khuyến mãi và thực hiện nghiệp vụ tạo hoặc xác nhận đơn hàng.


# 01. Luồng hội thoại AI Sales Assistant

Dự án: For Her Fashion AI  
Task: Task 13 – Hoàn thiện AI Sales Assistant và CRM Lite  
Người phụ trách: Phúc  
Người hỗ trợ: Đặng Ngọc Anh Đức  
Người review: Trần Hữu Lợi  

## 1. Mục đích

Tài liệu mô tả luồng hội thoại của AI Sales Assistant trong quá trình hỗ trợ khách hàng mua sản phẩm tại For Her Fashion.

Mục tiêu là xây dựng luồng hội thoại liền mạch, giúp khách hàng có thể thực hiện nhiều yêu cầu trong cùng một phiên trò chuyện, bao gồm:

- Tìm kiếm và tư vấn sản phẩm.
- Tư vấn size theo thông tin và bảng size đã xác nhận.
- Tra cứu giá và lập báo giá.
- Tạo đơn hàng nháp.
- Tiếp tục hội thoại dựa trên thông tin đã cung cấp trước đó.
- Lưu trữ và sử dụng thông tin khách hàng thông qua CRM Lite.

Hệ thống cần hạn chế việc hỏi lại những thông tin khách hàng đã cung cấp, đồng thời xử lý được trường hợp khách thay đổi lựa chọn trong quá trình tư vấn.

## 2. Các thành phần tham gia

### 2.1. AI Orchestrator

Là thành phần điều phối chính của AI Service.

Nhiệm vụ:
- Tiếp nhận yêu cầu từ người dùng.
- Làm sạch và xử lý nội dung đầu vào.
- Nhận diện intent và trích xuất entity.
- Kiểm tra thông tin còn thiếu hoặc không hợp lệ.
- Điều phối yêu cầu đến module nghiệp vụ tương ứng.
- Tổng hợp kết quả và tạo phản hồi cuối cùng.

### 2.2. NLU – Natural Language Understanding

Xử lý ngôn ngữ tự nhiên đầu vào.

Nhiệm vụ:
- Nhận diện ý định của khách hàng.
- Trích xuất mã sản phẩm, loại sản phẩm, màu sắc, size_code, số lượng và số đo.
- Hỗ trợ xử lý cách viết không dấu, viết tắt và một số lỗi chính tả.
- Kết hợp thông tin từ lịch sử hội thoại khi phù hợp.

### 2.3. Sales Assistant

Hỗ trợ tìm kiếm và tư vấn sản phẩm.

Nhiệm vụ:
- Tìm sản phẩm theo mã hoặc thông tin khách cung cấp.
- Lọc sản phẩm theo loại, màu sắc và các tiêu chí phù hợp.
- Trả về thông tin sản phẩm.
- Hỗ trợ khách lựa chọn sản phẩm.

### 2.4. Size Consultant

Hỗ trợ tư vấn size.

Nhiệm vụ:
- Tiếp nhận thông tin số đo khách hàng.
- Kiểm tra bảng size tương ứng với sản phẩm.
- Chỉ đề xuất size khi có quy tắc và dữ liệu đủ điều kiện xác nhận.
- Yêu cầu bổ sung thông tin khi cần thiết.
- Chuyển nhân viên hỗ trợ khi không đủ dữ liệu để tư vấn chính xác.

Không được tự suy đoán size dựa trên chiều cao, cân nặng hoặc bảng size chưa được xác nhận.

### 2.5. Quotation & Order Assistant

Hỗ trợ báo giá và tạo đơn hàng nháp.

Nhiệm vụ:
- Thu thập thông tin sản phẩm, màu sắc, size và số lượng.
- Kiểm tra thông tin cần thiết trước khi lập báo giá.
- Tính tổng tiền dựa trên dữ liệu giá có sẵn.
- Tạo báo giá và xử lý yêu cầu xác nhận.
- Tạo đơn hàng nháp sau khi khách xác nhận báo giá phù hợp.

Đơn hàng nháp không đồng nghĩa với đơn hàng chính thức đã được tạo trên hệ thống bán hàng.

### 2.6. Conversation Context và CRM Lite

Hai thành phần có vai trò khác nhau:

Conversation Context:
- Lưu thông tin tạm thời theo conversation_id trong phiên trò chuyện.
- Theo dõi intent hiện tại.
- Ghi nhận sản phẩm đang được tư vấn.
- Ghi nhận thông tin màu sắc, size_code, số lượng.
- Theo dõi thông tin còn thiếu và trạng thái báo giá, đơn hàng nháp.

CRM Lite:
- Lưu thông tin cơ bản của khách hàng.
- Lưu nhu cầu và sở thích đã được xác nhận.
- Lưu lịch sử tương tác.
- Liên kết khách hàng với các phiên hội thoại thông qua customer_id và conversation_id.
- Hỗ trợ truy xuất thông tin trong những lần tương tác tiếp theo.

CRM Lite trong Task 13 chỉ phục vụ thử nghiệm và hỗ trợ nghiệp vụ AI, chưa thay thế hệ thống CRM chính thức.

## 3. Luồng hội thoại tổng quát

Luồng xử lý dự kiến:

1. Khách hàng gửi tin nhắn.
2. AI Service tiếp nhận yêu cầu.
3. NLU phân tích intent và trích xuất entity.
4. Conversation Context sử dụng conversation_id để truy xuất và bổ sung thông tin từ các lượt hội thoại trước đó nếu phù hợp.
5. Orchestrator xác định module nghiệp vụ cần xử lý.
6. Module tương ứng thực hiện nghiệp vụ.
7. Kiểm tra kết quả và các thông tin còn thiếu.
8. Cập nhật Conversation Context và CRM Lite khi có thông tin phù hợp, đồng thời phân biệt dữ liệu tạm thời của phiên hội thoại với dữ liệu khách hàng được lưu trữ lâu dài.
9. Trả kết quả về cho khách hàng.
10. Tiếp tục tiếp nhận yêu cầu tiếp theo trong cùng phiên hội thoại.

Nếu thông tin chưa đủ, hệ thống cần hỏi lại đúng nội dung còn thiếu thay vì yêu cầu khách hàng cung cấp lại toàn bộ thông tin.

## 4. Các luồng nghiệp vụ chính

### 4.1. Luồng chào hỏi và xác định nhu cầu

Mục tiêu: Giúp khách hàng bắt đầu hội thoại và xác định nhu cầu cần hỗ trợ.

Luồng xử lý:

1. Khách hàng gửi lời chào hoặc yêu cầu chưa rõ ràng.
2. NLU nhận diện intent.
3. Nếu chưa xác định được nhu cầu, AI hỏi lại khách hàng.
4. Khách hàng lựa chọn hoặc mô tả nhu cầu.
5. Orchestrator chuyển yêu cầu đến module phù hợp.

Ví dụ:

Khách hàng: Chào shop.

AI: Dạ em chào chị ạ. Chị đang muốn tìm sản phẩm, tư vấn size hay cần hỗ trợ báo giá ạ?

Khách hàng: Mình muốn tìm đầm đi làm.

AI: Dạ, em sẽ hỗ trợ chị tìm các mẫu đầm phù hợp ạ.

Sau đó yêu cầu được chuyển sang Sales Assistant.

### 4.2. Luồng tư vấn sản phẩm

Mục tiêu: Giúp khách hàng tìm được sản phẩm phù hợp với nhu cầu.

Luồng xử lý:

1. Khách hàng cung cấp nhu cầu tìm kiếm.
2. NLU trích xuất các thông tin như:
   - Loại sản phẩm.
   - Mã sản phẩm nếu có.
   - Màu sắc.
   - Kiểu dáng hoặc nhu cầu sử dụng.
   - Khoảng giá nếu có.
3. Sales Assistant tìm kiếm trong danh mục sản phẩm.
4. Hệ thống trả về các sản phẩm phù hợp.
5. Khách hàng có thể chọn sản phẩm hoặc tiếp tục bổ sung điều kiện tìm kiếm.

Ví dụ:

Khách hàng: Tìm giúp mình đầm công sở màu đen.

AI: Dạ, em tìm các mẫu đầm công sở màu đen để chị tham khảo nhé.

Hệ thống trả về danh sách sản phẩm phù hợp.

Khách hàng: Có mẫu nào dưới 500k không?

AI sử dụng thông tin loại sản phẩm và màu sắc đã có trong ngữ cảnh để tiếp tục lọc theo giá.

Quy tắc:
- Không tự tạo mã hoặc tên sản phẩm.
- Không tự suy đoán giá bán.
- Không khẳng định còn hàng nếu chưa có dữ liệu tồn kho phù hợp.
- Nếu không tìm thấy sản phẩm, thông báo rõ và đề xuất khách thử điều chỉnh điều kiện tìm kiếm.

### 4.3. Luồng tư vấn size

Mục tiêu: Hỗ trợ khách hàng lựa chọn size dựa trên bảng size và thông tin được cung cấp.

Luồng xử lý:

1. Khách hàng yêu cầu tư vấn size.
2. NLU nhận diện mã sản phẩm và các số đo.
3. Hệ thống kiểm tra bảng size của sản phẩm.
4. Nếu thiếu thông tin cần thiết, yêu cầu khách bổ sung.
5. Nếu có dữ liệu và quy tắc xác nhận phù hợp, Size Consultant thực hiện tư vấn.
6. Nếu bảng size chỉ mang tính tham khảo hoặc không có quy tắc xác nhận, không đưa ra kết luận size chắc chắn.
7. Trả kết quả và lưu thông tin đã xác nhận vào ngữ cảnh phù hợp.

Ví dụ:

Khách hàng: Mình muốn tư vấn size mẫu AO0839.

AI: Dạ chị cho em xin số đo vòng ngực và vòng eo để em kiểm tra size phù hợp nhé.

Khách hàng: Ngực 85, eo 69.

Hệ thống: Kiểm tra bảng size đã xác nhận của mẫu AO0839 và đối chiếu số đo khách hàng với quy tắc tư vấn tương ứng.

AI: Dạ, theo bảng size đã xác nhận của mẫu AO0839, size phù hợp với chị là size M ạ.

Lưu ý: Size M trong ví dụ chỉ là kết quả minh họa khi bảng size và quy tắc tư vấn thực tế xác nhận phù hợp. Nếu dữ liệu không đủ điều kiện kết luận, hệ thống cần hỏi thêm hoặc chuyển nhân viên hỗ trợ.

Quy tắc:
- Không tự suy đoán size khi thiếu dữ liệu.
- Không sử dụng chiều cao và cân nặng thay thế cho số đo cơ thể nếu quy tắc tư vấn không cho phép.
- Không sử dụng dòng size nội suy hoặc chưa được xác nhận để đưa ra kết luận chính thức.
- Phân biệt rõ size được đề xuất và size chỉ mang tính tham khảo.
- Chuyển nhân viên hỗ trợ khi không đủ cơ sở tư vấn.

### 4.4. Luồng báo giá

Mục tiêu: Hỗ trợ khách hàng lập báo giá cho các sản phẩm đã lựa chọn.

Luồng xử lý:

1. Khách hàng yêu cầu báo giá.
2. Hệ thống kiểm tra thông tin sản phẩm.
3. Thu thập các thông tin còn thiếu:
   - Mã sản phẩm.
   - Màu sắc.
   - Size.
   - Số lượng.
4. Quotation & Order Assistant kiểm tra dữ liệu giá.
5. Tính tổng tiền.
6. Trả thông tin báo giá cho khách hàng.
7. Lưu trạng thái báo giá vào Conversation Context.

Ví dụ:

Khách hàng: Báo giá giúp mình 2 áo AO0839 màu trắng size M.

AI: Dạ, em kiểm tra thông tin và lập báo giá cho chị nhé.

Hệ thống trả về báo giá dựa trên dữ liệu sản phẩm và giá hiện có.

Quy tắc:
- Không tự đặt giá khi không có dữ liệu.
- Không tự tính giá dựa trên giá trị suy đoán.
- Nếu thiếu thông tin, phải hỏi lại.
- Khi khách thay đổi sản phẩm, màu sắc, size hoặc số lượng, cần cập nhật và tính lại báo giá.
- Báo giá cũ không được tiếp tục sử dụng để xác nhận sau khi đã có báo giá mới thay thế.

### 4.5. Luồng tạo đơn hàng nháp

Mục tiêu: Hỗ trợ khách hàng xác nhận thông tin mua hàng và tạo đơn hàng nháp.

Luồng xử lý:

1. Khách hàng xem báo giá.
2. AI hỏi khách có muốn xác nhận thông tin báo giá không.
3. Khách hàng xác nhận.
4. Hệ thống kiểm tra báo giá mới nhất.
5. Kiểm tra lại thông tin sản phẩm, màu sắc, size và số lượng.
6. Kiểm tra dữ liệu tồn kho nếu có.
7. Tạo đơn hàng nháp.
8. Trả kết quả cho khách hàng.

Ví dụ:

AI: Dạ, chị kiểm tra lại báo giá giúp em. Chị có muốn xác nhận thông tin này để tạo đơn hàng nháp không ạ?

Khách hàng: Đúng rồi, tạo đơn giúp mình.

AI: Dạ, em đã tạo thông tin đơn hàng nháp để chị kiểm tra lại ạ.

Quy tắc:
- Chỉ xác nhận báo giá mới nhất còn hiệu lực.
- Không xác nhận báo giá cũ đã bị thay thế.
- Không tự tạo đơn hàng chính thức.
- Không thực hiện thanh toán hoặc xác nhận giao hàng.
- Nếu thông tin thay đổi, cần cập nhật và lập lại báo giá trước khi tạo đơn nháp.

## 5. Xử lý yêu cầu thay đổi trong hội thoại

Khách hàng có thể thay đổi lựa chọn trong quá trình tư vấn. Hệ thống cần xác định thông tin nào được giữ lại và thông tin nào phải cập nhật.

| Trường hợp | Cách xử lý |
|---|---|
| Đổi màu sản phẩm | Cập nhật màu mới và kiểm tra lại dữ liệu liên quan |
| Đổi size | Cập nhật size và kiểm tra lại thông tin |
| Đổi số lượng | Tính lại tổng tiền |
| Đổi sản phẩm | Cập nhật sản phẩm và kiểm tra lại các thông tin phụ thuộc |
| Yêu cầu báo giá mới | Tạo báo giá mới, thay thế báo giá cũ |
| Hủy yêu cầu đang thực hiện | Dừng luồng hiện tại và tiếp nhận yêu cầu mới |
| Quay lại yêu cầu trước | Chỉ sử dụng thông tin cũ nếu vẫn còn phù hợp và xác định được ngữ cảnh |

Ví dụ:

Khách hàng: Mình lấy 2 áo AO0839 màu trắng size M.

AI: Dạ, em lập báo giá cho chị nhé.

Khách hàng: Đổi sang màu đen giúp mình.

AI: Dạ, em cập nhật sang màu đen và kiểm tra lại thông tin sản phẩm cho chị ạ.

Sau khi khách đổi màu, hệ thống cần kiểm tra lại dữ liệu liên quan đến màu đen, bao gồm tình trạng tồn kho và size còn áp dụng nếu có dữ liệu riêng theo từng màu. Chỉ tiếp tục lập hoặc xác nhận báo giá khi các thông tin cần thiết đã được kiểm tra.

Hệ thống phải sử dụng màu đen trong báo giá mới, không tiếp tục sử dụng thông tin màu trắng của báo giá cũ.

## 6. Quản lý ngữ cảnh hội thoại

### 6.1. Thông tin cần theo dõi

Conversation Context cần hỗ trợ lưu và quản lý các thông tin sau:

- conversation_id: Mã phiên hội thoại, dùng để liên kết các lượt trao đổi trong cùng một cuộc hội thoại.
- customer_id: Mã khách hàng nếu đã xác định.
- current_intent: Nhu cầu hiện tại của khách hàng.
- product_code: Mã sản phẩm đang được tư vấn. Khi mapping với dữ liệu Backend cần xác định tương ứng với mã sản phẩm hoặc mã biến thể.
- color: Màu sắc khách hàng lựa chọn.
- size_code: Mã size khách hàng lựa chọn hoặc đã được tư vấn.
- quantity: Số lượng sản phẩm.
- measurements: Thông tin số đo khách hàng cung cấp.
- missing_fields: Các thông tin còn thiếu để tiếp tục xử lý nghiệp vụ.
- quote_id: Mã báo giá hiện tại.
- draft_order_id: Mã đơn hàng nháp được tạo trong phạm vi AI Service thử nghiệm.
- history: Lịch sử tin nhắn được sử dụng để duy trì ngữ cảnh hội thoại.
- context: Các thông tin nghiệp vụ đang được lưu tạm trong phiên hội thoại.

### 6.2. Nguyên tắc sử dụng ngữ cảnh

1. Chỉ sử dụng thông tin có trong phiên hội thoại hoặc hồ sơ khách hàng đã được lưu.
2. Không tự tạo thông tin khi khách chưa cung cấp.
3. Không hỏi lại thông tin đã có và vẫn còn phù hợp.
4. Nếu khách thay đổi thông tin, cập nhật giá trị mới.
5. Phân biệt thông tin tạm thời của phiên chat với thông tin lâu dài của khách hàng.
6. Không sử dụng dữ liệu của khách hàng khác cho phiên hội thoại hiện tại.
7. Khi không xác định được thông tin trong ngữ cảnh, cần hỏi lại khách hàng.

### 6.3. Phân biệt Conversation Context và Customer Profile

| Nội dung | Conversation Context | Customer Profile |
|---|---|---|
| Phạm vi | Theo conversation_id | Theo customer_id |
| Intent hiện tại | Có | Không bắt buộc |
| Sản phẩm đang tư vấn | Có | Có thể lưu lịch sử |
| Thông tin size vừa cung cấp | Có | Chỉ lưu khi phù hợp |
| Sở thích đã xác nhận | Có thể sử dụng | Có |
| Lịch sử tương tác | Trong phiên hội thoại | Nhiều phiên hội thoại |
| Trạng thái báo giá | Có | Có thể lưu lịch sử |
| Trạng thái đơn nháp | Có | Có thể lưu lịch sử |

Không tự động xem mọi thông tin khách nói là sở thích lâu dài. Chỉ lưu vào hồ sơ khách hàng khi thông tin có ý nghĩa và đủ cơ sở sử dụng.

Conversation Context được sử dụng để duy trì thông tin trong phiên hội thoại hiện tại. Customer Profile thuộc CRM Lite, dùng để lưu thông tin khách hàng và các dữ liệu tương tác có thể sử dụng trong những lần trò chuyện tiếp theo.

Khi chưa xác định được customer_id hoặc chưa có liên kết khách hàng hợp lệ, hệ thống chỉ sử dụng thông tin trong Conversation Context, không tự tạo hoặc gán thông tin vào hồ sơ của khách hàng khác.

## 7. Quy tắc phản hồi của AI

AI Sales Assistant cần tuân thủ các nguyên tắc sau:

- Trả lời ngắn gọn, tự nhiên và thân thiện.
- Sử dụng cách xưng hô phù hợp với phong cách tư vấn của For Her Fashion.
- Ưu tiên trả lời đúng nhu cầu hiện tại của khách hàng.
- Không hỏi nhiều thông tin không cần thiết trong cùng một lượt.
- Nếu thiếu thông tin, nêu rõ cần bổ sung nội dung nào.
- Không khẳng định thông tin sản phẩm, giá, tồn kho hoặc size khi chưa có dữ liệu xác nhận.
- Phân biệt dữ liệu mẫu với dữ liệu thực tế.
- Không thông báo đã tạo đơn hàng chính thức khi hệ thống chỉ tạo đơn nháp.
- Khi không thể xử lý, giải thích ngắn gọn và đề xuất chuyển nhân viên hỗ trợ.

## 8. Phạm vi triển khai trong Task 13

Task 13 tập trung hoàn thiện và kết nối các thành phần hiện có của AI Service.

Các nội dung chính:

1. Hoàn thiện luồng hội thoại nhiều lượt.
2. Cải thiện khả năng nhận diện intent và trích xuất thông tin.
3. Bổ sung xử lý ngữ cảnh giữa các lượt chat.
4. Kết nối luồng Sales Assistant, Size Consultant và Quotation & Order Assistant.
5. Xây dựng CRM Lite để lưu thông tin khách hàng và lịch sử tương tác cơ bản.
6. Xử lý trường hợp khách thay đổi yêu cầu.
7. Kiểm thử luồng nghiệp vụ liên tục từ tư vấn sản phẩm đến báo giá và đơn hàng nháp.

Giới hạn:

- Không xây dựng lại các module đã có nếu có thể tái sử dụng.
- Không huấn luyện mô hình AI riêng trong phạm vi Task 13.
- Không tự tạo dữ liệu nghiệp vụ khi chưa có nguồn xác nhận.
- Không thay thế CRM chính thức của doanh nghiệp.
- Không thực hiện thanh toán hoặc tạo đơn hàng chính thức.
- Dữ liệu mẫu chỉ dùng để phát triển và kiểm thử, không đại diện cho dữ liệu kinh doanh thực tế.

## 9. Các trường hợp cần kiểm thử

| STT | Trường hợp | Kết quả mong đợi |
|---|---|---|
| 1 | Khách gửi lời chào | AI phản hồi và gợi ý nhu cầu |
| 2 | Khách tìm sản phẩm theo loại | Trả về sản phẩm phù hợp |
| 3 | Khách bổ sung điều kiện tìm kiếm | Giữ thông tin cũ còn phù hợp và áp dụng điều kiện mới |
| 4 | Khách yêu cầu tư vấn size nhưng thiếu số đo | Hỏi đúng thông tin còn thiếu |
| 5 | Khách yêu cầu size với bảng chỉ tham khảo | Không tự kết luận size |
| 6 | Khách cung cấp đủ thông tin size | Tư vấn theo quy tắc đã xác nhận |
| 7 | Khách yêu cầu báo giá nhưng thiếu thông tin | Hỏi bổ sung |
| 8 | Khách thay đổi số lượng | Tính lại báo giá |
| 9 | Khách thay đổi sản phẩm hoặc màu sắc | Cập nhật thông tin và kiểm tra lại dữ liệu liên quan trước khi lập báo giá |
| 10 | Khách xác nhận báo giá cũ | Từ chối xác nhận báo giá đã bị thay thế |
| 11 | Khách xác nhận báo giá mới nhất | Cho phép tiếp tục tạo đơn nháp |
| 12 | Khách tiếp tục hội thoại sau khi đã có thông tin | Sử dụng ngữ cảnh phù hợp, không hỏi lại không cần thiết |
| 13 | Khách quay lại sau phiên trước | Truy xuất hồ sơ CRM Lite nếu có liên kết hợp lệ |
| 14 | Dịch vụ khởi động lại | Kiểm tra khả năng giữ dữ liệu CRM Lite đã lưu |
| 15 | Khách thay đổi nhu cầu giữa chừng | Cập nhật intent và chuyển sang luồng phù hợp |

## 10. Kết quả mong đợi

Sau khi hoàn thành Task 13, AI Sales Assistant có thể hỗ trợ khách hàng qua một luồng hội thoại thống nhất thay vì xử lý từng yêu cầu độc lập.

Khách hàng có thể bắt đầu từ việc tìm kiếm sản phẩm, tiếp tục tư vấn size, yêu cầu báo giá và tạo đơn hàng nháp mà không cần cung cấp lại toàn bộ thông tin ở mỗi bước.

Hệ thống có thể lưu trữ thông tin khách hàng cơ bản thông qua CRM Lite, sử dụng ngữ cảnh phù hợp giữa các lượt trò chuyện và xử lý được những thay đổi trong quá trình tư vấn.

Các chức năng phải được kiểm thử bằng dữ liệu mẫu và có kết quả rõ ràng trước khi xem xét tích hợp với dữ liệu nghiệp vụ thực tế.
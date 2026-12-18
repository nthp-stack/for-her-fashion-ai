TASK 12.7 – RÀ SOÁT YÊU CẦU DỮ LIỆU NGHIỆP VỤ
1. Phạm vi và nguồn dữ liệu
Khách có thể hỏi về một mẫu áo khi chưa chọn màu hoặc size. Để báo giá, hệ thống phải xác định đúng biến thể và số lượng. Để tạo đơn nháp, hệ thống còn phải kiểm tra báo giá mà khách vừa xác nhận có còn hiệu lực và đúng với lựa chọn hiện tại hay không.
Phạm vi kế thừa Task 11 gồm một dòng hàng, một biến thể, số lượng nguyên dương và tiền tệ VND. Đơn nháp thử nghiệm chưa phát sinh thanh toán, giữ hàng hay trừ kho. Các quy tắc tích hợp dưới đây là đề xuất để nhóm Web đối chiếu với hợp đồng API.
1.1. Dữ liệu bắt buộc lấy từ Web Backend
Danh mục và biến thể. Web cung cấp mã và tên sản phẩm, trạng thái kinh doanh, các tổ hợp màu và size thực sự tồn tại, mã biến thể và SKU tương ứng. Khi tư vấn theo số đo, cần có bảng size được phép áp dụng cho mẫu hoặc nhóm hàng đó.
Điều kiện bán. Web xác nhận đơn giá áp dụng, đơn vị tiền, tình trạng bán và khả năng đáp ứng số lượng của đúng biến thể. Muốn công bố tổng thanh toán, cần thêm kết quả tính ưu đãi, phí giao hàng, các khoản điều chỉnh và tổng cuối cùng của cùng một lần tính.
Khách hàng và đơn nháp. Khi giá phụ thuộc tài khoản, Web xác định khách đủ điều kiện từ phiên đã xác thực. Nếu Web lưu đơn nháp, mã đơn, trạng thái và nội dung trả về từ Web là căn cứ để thông báo kết quả.
1.2. Dữ liệu khách cung cấp và trạng thái hội thoại
Khách nêu nhu cầu, ngân sách, số đo, lựa chọn, số lượng, mã ưu đãi và khu vực nhận hàng khi cần tính phí. AI giữ các giá trị đã xác nhận trong phiên, ghi nhận thay đổi và hỏi riêng phần còn thiếu. Giá khách nhớ hoặc số lượng còn hàng trong tin nhắn cũ chỉ dùng để đối chiếu.
Trong Task 11, AI quản lý mã báo giá và phiên bản trong phiên thử nghiệm. Khi tích hợp, cần thống nhất bên phát hành mã, nơi lưu trạng thái và cách tra cứu lại sau khi dịch vụ khởi động lại. Nếu không xác minh được mã, yêu cầu lập lại báo giá trước khi tạo nháp.
2. Dữ liệu theo từng chức năng
2.1. Sales Assistant – Tra cứu và tư vấn sản phẩm
Tìm sản phẩm. Khách có thể cung cấp mã, tên, loại trang phục, dịp mặc, màu hoặc ngân sách. Khi có nhiều mẫu cùng tên, hiển thị mã và đặc điểm phân biệt để khách chọn. Nếu không tìm thấy mã, xin lại mã hoặc tên thay vì tự sửa sang mã gần giống.
Mô tả và so sánh. Cần tên, loại, chất liệu, kiểu dáng và các thuộc tính liên quan đến câu hỏi. Chỉ so sánh những tiêu chí cả hai mẫu đều có dữ liệu. Nếu một mẫu thiếu chất liệu, vẫn có thể so sánh giá và nêu rõ phần chất liệu chưa xác định.
Lọc giá và màu. Với yêu cầu “áo đen tối đa 400.000 đồng”, chỉ xét biến thể đen đang bán có giá áp dụng không vượt ngưỡng. Giá thấp nhất của màu trắng chưa đủ để kết luận màu đen nằm trong ngân sách. Khi chưa chọn size và các size có giá khác nhau, hiển thị khoảng giá có căn cứ hoặc hỏi size.
2.2. Product & Size Consultant – Tư vấn kích cỡ
Bảng size cần ghi phạm vi áp dụng, loại số đo cơ thể hoặc số đo thành phẩm, đơn vị, tên cỡ, giới hạn từng số đo và quy tắc tại điểm biên. Ưu tiên bảng riêng của sản phẩm. Chỉ dùng bảng nhóm khi được xác nhận phù hợp. Dòng ước tính chỉ dùng để tham khảo.
Với từng mẫu, lấy đúng số đo mà bảng yêu cầu, chẳng hạn vòng ngực cho áo hoặc vòng eo và mông cho quần. Nếu khách đã cung cấp vòng eo 68 cm và nhập sai vòng ngực, giữ số đo eo, chỉ yêu cầu sửa trường sai khi cần dùng. Không quy đổi cân nặng thành vòng eo khi thiếu quy tắc.
Nếu hai cỡ cùng phù hợp, trình bày khoảng đo của từng cỡ và hỏi khách thích mặc ôm hay rộng. Nếu số đo nằm ngoài bảng hoặc các số đo chỉ về các cỡ khác nhau, nêu điểm chưa khớp và xin thêm thông tin. Khi khách đã chọn size S, cần hỏi ý kiến trước khi đổi sang cỡ khác.
Tách kết quả vừa vặn và khả năng mua. Trong ví dụ Task 10, AO0839 đen M có in_stock=false. Dù M phù hợp với số đo, AI cần báo đúng tình trạng màu đen và chỉ đề xuất màu khác sau khi kiểm tra biến thể đó.
2.3. Quotation & Order Assistant – Báo giá và tạo đơn nháp
Đầu vào báo giá gồm mã sản phẩm, biến thể đã xác định, số lượng, phiên hội thoại và điều kiện tính giá liên quan. Với mẫu một cỡ FREESIZE, dùng cỡ này khi danh mục xác nhận. Nếu còn nhiều biến thể phù hợp, hỏi màu hoặc size còn thiếu.
Thẻ báo giá cần hiển thị tên, màu, size, số lượng, đơn giá, tiền hàng, các khoản đã xác định và phạm vi số tiền đang hiển thị. Lưu kèm mã, phiên bản, thời điểm phát hành và hạn hiệu lực nếu có. Nội dung trả lời và thẻ phải dùng cùng một kết quả tính giá.
Khi khách xác nhận, đối chiếu mã với phiên và lựa chọn hiện hành, kiểm tra lại giá và khả năng đáp ứng. Nếu có thay đổi, trình bày chênh lệch và chờ khách xác nhận lại. Chỉ thông báo tạo nháp thành công khi có mã đơn và trạng thái DRAFT. Gửi lại cùng xác nhận phải trả về cùng đơn nháp.
3. Quy tắc giá, tồn kho, phí và ưu đãi
3.1. Đơn giá và tiền hàng
Task 11 dùng giá riêng của biến thể khi có, sau đó mới xét giá gốc của sản phẩm. Khi tích hợp, Web cần xác nhận trường giá bán áp dụng và điều kiện được dùng giá gốc. Nếu giá biến thể bị thiếu mà chưa có quy tắc thay thế, tạm dừng báo giá và cho khách biết đang thiếu đơn giá.
Với VND, kiểm tra giá trị nguyên, không âm và cùng đơn vị. Giá bằng 0 cần có căn cứ từ Web, chẳng hạn hàng tặng được duyệt. Chặn giá âm, sai kiểu hoặc thiếu tiền tệ chưa có quy ước. Không lấy giá từ báo giá hết hạn để bù trường trống.
Tiền hàng của một dòng bằng đơn giá áp dụng nhân số lượng. Nếu đơn giá đã bao gồm ưu đãi sản phẩm, chỉ trừ tiếp khoản giảm bổ sung được Web xác nhận. Khi số tiền tính đối chiếu lệch với kết quả Web, yêu cầu tính lại trước khi khách xác nhận.
3.2. Kiểm tra tồn theo số lượng
Đủ hàng khi Web xác nhận đáp ứng số lượng yêu cầu hoặc số lượng khả dụng lớn hơn hay bằng số lượng khách chọn và biến thể còn được phép bán. Trạng thái còn hàng dạng đúng/sai chỉ cho biết có hàng, chưa chứng minh đủ cho một đơn nhiều chiếc.
Nếu tồn khả dụng bằng 0, dừng báo giá biến thể đó. Nếu khách muốn 5 chiếc nhưng Web chỉ cho mua 2, hỏi “Mẫu này hiện còn 2 chiếc. Bạn muốn lấy 2 chiếc hay xem màu khác?”. Chỉ sửa số lượng sau khi khách đồng ý.
Nếu tồn chưa xác định, có thể nêu đơn giá tham khảo khi giá còn hợp lệ. Đề xuất chặn xác nhận tạo nháp cho đến khi Web kiểm tra được số lượng. Đây là điểm cần thống nhất vì bản thử nghiệm Task 11 vẫn cho lập báo giá thử khi tồn chưa được xác nhận.
3.3. Phí giao hàng và ưu đãi
Để tính phí, hỏi khu vực nhận hàng ở mức Web yêu cầu và phương thức giao nếu có nhiều lựa chọn. Web xác định phí theo địa chỉ, dịch vụ và giỏ hàng hiện tại. Khi thiếu địa chỉ, hiển thị tiền hàng kèm ghi chú “Chưa tính phí giao hàng”. Chỉ ghi miễn phí khi có kết quả xác nhận.
Khi khách nhập mã ưu đãi, Web kiểm tra thời hạn, đối tượng, sản phẩm, ngưỡng chi tiêu, giới hạn giảm và khả năng cộng dồn. Nếu mã bị từ chối, nêu lý do Web cho phép hiển thị và hỏi khách muốn đổi mã hay tiếp tục với mức giá đã cập nhật.
Nếu Web tách riêng các khoản, tổng đối chiếu bằng tiền hàng trừ giảm giá bổ sung cộng phí giao sau ưu đãi và các khoản khác được xác nhận. Chỉ hiển thị tổng thanh toán khi Web đã trả đủ các thành phần áp dụng và tổng cuối. Trường trống khác với khoản đã xác nhận bằng 0.
Ví dụ giả định. Hai áo giá 350.000 đồng/chiếc có tiền hàng 700.000 đồng. Nếu Web xác nhận giảm thêm 50.000 đồng và phí giao sau ưu đãi là 25.000 đồng, tổng là 675.000 đồng. Nếu chưa biết phí, chỉ hiển thị 650.000 đồng sau giảm, kèm ghi chú chưa tính phí giao.
4. Xử lý khi khách thay đổi lựa chọn
Khi khách yêu cầu sửa một báo giá, tạm khóa xác nhận cũ trong lúc tra lại. Nếu khách chỉ hỏi so sánh, giữ lựa chọn hiện tại và hỏi khách có muốn đổi hay không. Khi thay đổi đã được xác nhận, cấp mã mới và vô hiệu hóa mã cũ ngay cả khi tổng tiền giữ nguyên.
4.1. Đổi sản phẩm
“Đổi áo này sang quần QUA0109 giúp mình.” Xóa liên kết với SKU, bảng size, giá và tồn của áo. Giữ số đo còn phù hợp, tra bảng quần rồi hỏi màu, cỡ và số lượng nếu chưa rõ. Không chuyển mặc định size M của áo sang quần.
4.2. Đổi màu
“Vẫn M, đổi trắng sang đen.” Giữ mã sản phẩm, cỡ và số lượng. Từ mã sản phẩm cơ sở, tìm lại SKU đen M rồi kiểm tra giá và tồn. Trong dữ liệu Task 11, AO0839 trắng M là AO0839C063M, biến thể 40. Đen M là AO0839C131M, biến thể 35. Không dùng tồn của biến thể 40 để xác nhận biến thể 35.
4.3. Đổi kích cỡ
“Áo trắng lấy L thay M nhé.” Giữ mẫu, màu trắng và số lượng, tra tổ hợp trắng L. Nếu danh mục không có tổ hợp này, thông báo rõ và hỏi khách muốn xem màu khác có L hay giữ lựa chọn trước. Nếu khách quay lại M, kiểm tra lại điều kiện bán trước khi báo giá.
4.4. Đổi số lượng
“Lấy 3 cái nhé” thay số lượng hiện tại bằng 3. “Thêm 3 cái” khi đang có 2 làm số lượng mới thành 5. Nếu ý khách chưa rõ, hỏi lại tổng số muốn mua. Số lượng phải là số nguyên dương. Khi khách nhập 0, hỏi có muốn hủy dòng hàng hay không.
Ví dụ Task 11. Hai áo AO0839 trắng M có tiền hàng 700.000 đồng. Đổi lên ba áo với cùng đơn giá 350.000 đồng cho tiền hàng 1.050.000 đồng. Kiểm tra đủ ba áo, tính lại ưu đãi và phí rồi phát hành báo giá mới. Mã của hai áo không còn dùng để tạo nháp.
4.5. Đổi địa chỉ, ưu đãi hoặc nhiều thông tin cùng lúc
Đổi địa chỉ làm mất hiệu lực phí giao cũ. Đổi mã ưu đãi yêu cầu kiểm tra lại điều kiện giảm. Với câu “Đổi sang đen L, lấy 2, giao về Đà Nẵng”, cập nhật toàn bộ thay đổi trước khi tra cứu. Chỉ phát hành một báo giá mới cho lựa chọn cuối cùng.
5. Xử lý dữ liệu thiếu, lỗi và xác nhận trùng
Thiếu thông tin từ khách. Trả need_more_info, đưa đúng trường cần bổ sung vào missing_fields và giữ giá trị hợp lệ đã có. Ví dụ, khi đã biết mẫu và màu nhưng còn nhiều cỡ, chỉ hỏi size. Đồng bộ nội dung reply_text với các trường và thẻ trong ui_components.
Thiếu thông tin từ Web. Nếu đã xác định SKU nhưng thiếu giá hoặc tồn, thông báo phần chưa kiểm tra được. Không yêu cầu khách tự cung cấp giá bán hoặc số tồn. Nếu SKU trả về thuộc sản phẩm khác, dừng xử lý dòng hàng và ghi nhận sai lệch để đối chiếu.
Giá thay đổi trước xác nhận. Nếu đơn giá tăng từ 350.000 lên 370.000 đồng cho hai áo, thông báo tiền hàng tăng từ 700.000 lên 740.000 đồng, tính lại các khoản liên quan và xin xác nhận mã mới. Áp dụng cùng nguyên tắc khi giá giảm.
Mã cũ, hết hạn, đã hủy hoặc sai phiên. Từ chối tạo nháp bằng mã này. Nếu có báo giá hiện hành trong đúng phiên, hiển thị lại để khách kiểm tra. Nếu không còn trạng thái hợp lệ, yêu cầu lập lại báo giá. Không tiết lộ nội dung của phiên khác.
Web chậm hoặc mất kết nối. Khi tra cứu thất bại, giữ lựa chọn và cho khách thử lại. Nếu đã gửi yêu cầu tạo nháp nhưng chưa nhận phản hồi, tra trạng thái theo mã yêu cầu trước khi gửi lại. Khi chưa biết kết quả, hiển thị “Đang kiểm tra trạng thái đơn nháp” để tránh tạo trùng.
6. Các điểm cần nhóm Web xác nhận
Tên trường dưới đây là gợi ý ánh xạ cho Task 12.6. Cần đối chiếu tên, kiểu dữ liệu, giá trị rỗng và ví dụ phản hồi với Swagger trước khi chốt tích hợp.
6.1. Danh mục, biến thể và bảng size
W01. productId, variantId hay SKU là khóa dùng để báo giá và tạo nháp? SKU có duy nhất và ổn định khi đổi tên màu hay ngừng bán không? Cần một phản hồi mẫu chứa hai màu cùng size để kiểm tra liên kết.
W02. Web phân biệt tổ hợp chưa từng tồn tại, tạm hết hàng và ngừng kinh doanh bằng trạng thái nào? Trường nào cho phép xác định khách còn được đặt mua?
W03. Bảng size nào được phép dùng khi sản phẩm thiếu bảng riêng? Cần quy ước đơn vị, số đo cơ thể hay thành phẩm, giới hạn bao gồm hay loại trừ và cách nhận biết dòng ước tính.
6.2. Giá, tồn kho và giao hàng
W04. Trường nào là đơn giá cuối của biến thể? Khi nào được dùng giá gốc, giá 0 và giá theo hạng khách? Web có giữ giá trong thời hạn báo giá hay kiểm tra lại tại thời điểm xác nhận?
W05. Web trả số lượng có thể bán hay kết quả kiểm tra theo số lượng yêu cầu? Số khả dụng đã trừ hàng giữ chỗ chưa? Cần phân biệt rõ trường hợp đủ, thiếu, hết và chưa xác định.
W06. Web cần mã khu vực nào và phương thức giao nào để tính phí? Phản hồi phân biệt miễn phí, chưa tính được và ngoài vùng giao bằng cách nào?
W07. Ngưỡng ưu đãi tính trước hay sau giảm giá sản phẩm? Có thể dùng đồng thời mã giảm tiền hàng và mã miễn phí giao không? Đề nghị cung cấp ví dụ có cả hai khoản.
W08. Các trường subtotal, discount, shippingFee và total đã bao gồm những khoản nào? Ai chịu trách nhiệm làm tròn và xử lý chênh lệch? Cần một ví dụ đủ thành phần và một ví dụ chưa có phí giao.
6.3. Hiệu lực báo giá và đơn nháp
W09. Bên nào phát hành quote_id, quản lý quote_version và thời hạn? Khi khách sửa lựa chọn hoặc báo giá hết hạn, Web trả trạng thái nào để giao diện khóa nút xác nhận cũ?
W10. Bước nào cần mã khách, thông tin người nhận và địa chỉ chi tiết? Khách chưa đăng nhập có được xin báo giá hoặc tạo nháp không? Cần xác định dữ liệu tối thiểu cho từng bước.
W11. Đơn nháp có giữ hàng hay không? Web có hỗ trợ khóa chống tạo trùng, tra cứu lại order_id khi mất phản hồi và khôi phục trạng thái sau khi đổi phiên làm việc không?
W12. Khi giá và tồn cùng thay đổi lúc xác nhận, Web có trả cả hai thay đổi trong một phản hồi không? Đề xuất chặn tạo nháp, thông báo số lượng có thể mua rồi tính lại giá theo lựa chọn mới.
7. Điều kiện để chuyển sang kiểm thử tích hợp
Nhóm dữ liệu đối chiếu ít nhất một sản phẩm có hai SKU cùng cỡ khác màu, một mẫu thiếu bảng size và một biến thể chưa xác định tồn. Với mỗi bản ghi, ghi rõ trường nguồn, trường đích, đơn vị, khả năng nhận giá trị rỗng và cách xử lý khi thiếu.
Nhóm kiểm thử dùng cùng một phiên để kiểm tra chuỗi chọn biến thể, báo giá, sửa số lượng, gửi mã cũ, xác nhận mã mới và gửi lại xác nhận. Kết quả mong đợi là đúng SKU, đúng số lượng, đúng tiền hàng và chỉ một đơn nháp cho lần xác nhận hợp lệ.
Các ví dụ AO0839 và QUA0109 lấy từ tài liệu Task 10–11. Giá, tồn kho và mã biến thể trong các ví dụ phục vụ đối chiếu dữ liệu mẫu. Các quyết định W01–W12 cần được xác nhận bằng hợp đồng API và phản hồi mẫu của Web trước khi dùng làm quy tắc vận hành.


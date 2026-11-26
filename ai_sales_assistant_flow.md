XÂY DỰNG LUỒNG HỘI THOẠI VÀ QUY TẮC XỬ LÝ KHI KHÁCH HÀNG THIẾU THÔNG TIN HOẶC CHƯA RÕ NHU CẦU
1. Mục tiêu
Xây dựng luồng hội thoại giúp AI Sales Assistant tiếp nhận, phân tích và xử lý yêu cầu của khách hàng một cách tự nhiên. Khi khách hàng cung cấp thông tin chưa đầy đủ hoặc diễn đạt chưa rõ nhu cầu, AI cần chủ động đặt câu hỏi để làm rõ trước khi tìm kiếm và đề xuất sản phẩm.
Các mục tiêu chính:
Hiểu ý định và nhu cầu mua sắm của khách hàng.
Thu thập những thông tin cần thiết để tìm kiếm sản phẩm.
Hạn chế hỏi lại những thông tin khách hàng đã cung cấp.
Không tự suy đoán giá bán, kích cỡ hoặc tình trạng tồn kho khi chưa có dữ liệu xác nhận.
Đảm bảo phản hồi phù hợp với dữ liệu sản phẩm mẫu và khả năng xử lý của AI Service.
2. Luồng hội thoại tổng quát
Quy trình hội thoại được xây dựng theo các bước sau:
Bước 1: Tiếp nhận yêu cầu
Khách hàng nhập câu hỏi hoặc nhu cầu mua sắm bằng ngôn ngữ tự nhiên. AI tiếp nhận nội dung, hỗ trợ nhận diện cách viết có dấu, không dấu, viết tắt và cách diễn đạt thông thường.
Bước 2: Phân tích ý định và trích xuất thông tin
AI phân tích nội dung để xác định nhu cầu của khách hàng, đồng thời trích xuất các thông tin nếu có:
Loại sản phẩm: áo, váy, đầm, quần...
Mục đích sử dụng: đi chơi, đi làm, dự tiệc...
Màu sắc mong muốn.
Kích cỡ.
Khoảng giá hoặc ngân sách.
Tên hoặc mã sản phẩm cụ thể.
Bước 3: Kiểm tra thông tin còn thiếu
AI đối chiếu thông tin đã nhận được với yêu cầu tìm kiếm. Nếu thiếu thông tin quan trọng hoặc chưa xác định được sản phẩm cần tìm, AI đặt câu hỏi để khách hàng bổ sung.
Bước 4: Tìm kiếm và kiểm tra dữ liệu
Khi đã có đủ thông tin cần thiết, AI Service thực hiện xử lý yêu cầu và sử dụng dữ liệu sản phẩm được cung cấp để tìm kiếm. Các thông tin như giá bán, màu sắc, kích cỡ và tồn kho phải dựa trên dữ liệu nguồn, không tự tạo ra kết quả.
Bước 5: Trả kết quả và tiếp tục hội thoại
AI hiển thị sản phẩm phù hợp, giải thích ngắn gọn và cho phép khách hàng tiếp tục hỏi về sản phẩm, thay đổi tiêu chí tìm kiếm hoặc yêu cầu tư vấn thêm.
3. Quy tắc xử lý khi khách hàng thiếu thông tin
3.1. Khách hàng chưa xác định loại sản phẩm
Ví dụ: "Shop tư vấn cho mình một bộ đồ đẹp."
Cách xử lý:
AI nhận diện nhu cầu chung nhưng chưa xác định được loại sản phẩm.
Đặt câu hỏi để khách hàng lựa chọn nhu cầu cụ thể.
Không tự ý chọn một loại sản phẩm khi chưa có căn cứ.
Phản hồi mẫu:
"Shop có thể tư vấn cho chị ạ. Chị đang muốn tìm váy, đầm, áo hay quần để shop gợi ý phù hợp hơn ạ?"
3.2. Khách hàng chưa cung cấp màu sắc
Ví dụ: "Tìm giúp mình một chiếc áo sơ mi."
Cách xử lý:
AI có thể tìm kiếm sản phẩm theo loại sản phẩm đã xác định.
Không bắt buộc khách hàng phải chọn màu sắc trước khi tìm kiếm.
Có thể hỏi thêm màu sắc nếu cần thu hẹp kết quả.
Phản hồi mẫu:
"Dạ, chị muốn xem áo sơ mi màu nào ạ? Nếu chưa có màu cụ thể, shop có thể gợi ý một số mẫu đang có."
3.3. Khách hàng chưa cung cấp kích cỡ
Ví dụ: "Mình muốn mua chiếc đầm này."
Cách xử lý:
Nếu khách hàng chỉ muốn xem sản phẩm, AI có thể giới thiệu sản phẩm trước.
Nếu khách hàng cần tư vấn kích cỡ, AI hỏi thêm thông tin cần thiết.
Không tự kết luận size khi chưa có đủ dữ liệu và bảng size phù hợp.
Phản hồi mẫu:
"Dạ, chị muốn shop tư vấn kích cỡ phù hợp không ạ? Nếu có, chị vui lòng cung cấp chiều cao, cân nặng và số đo cần thiết để shop hỗ trợ."
3.4. Khách hàng chưa cung cấp ngân sách
Ví dụ: "Tìm giúp mình một chiếc váy đẹp."
Cách xử lý:
AI không bắt buộc khách hàng phải cung cấp ngân sách.
Có thể tìm kiếm theo những tiêu chí đã có.
Nếu kết quả quá rộng, AI hỏi thêm khoảng giá để lọc sản phẩm.
Phản hồi mẫu:
"Dạ, chị có muốn giới hạn khoảng giá không ạ? Shop có thể tìm theo ngân sách chị mong muốn hoặc gợi ý các mẫu phù hợp trước."
4. Quy tắc xử lý khi nhu cầu khách hàng chưa rõ ràng
Tình huống
Cách xử lý của AI
Khách hàng hỏi quá chung chung
Hỏi thêm loại sản phẩm hoặc mục đích sử dụng.
Khách hàng đưa ra nhiều tiêu chí chưa rõ
Xác nhận lại tiêu chí quan trọng nhất trước khi tìm kiếm.
Khách hàng thay đổi nhu cầu
Cập nhật tiêu chí mới, giữ lại những thông tin trước đó vẫn còn phù hợp.
Khách hàng chưa biết muốn chọn sản phẩm nào
Đưa ra một số lựa chọn để khách hàng dễ xác định nhu cầu.
Không tìm thấy sản phẩm phù hợp
Thông báo rõ và đề xuất thay đổi một tiêu chí tìm kiếm.
Dữ liệu sản phẩm không đầy đủ
Thông báo thông tin chưa được xác nhận, không tự suy đoán.

5. Các tình huống hội thoại minh họa
Tình huống 1: Khách hàng chưa rõ loại sản phẩm
Khách hàng: "Mình muốn tìm đồ đi chơi."
AI: "Dạ, chị muốn tìm váy, đầm hay áo quần để đi chơi ạ?"
Khách hàng: "Mình muốn tìm váy."
AI: "Dạ, chị thích váy kiểu đơn giản hay nữ tính ạ? Shop sẽ tìm những mẫu phù hợp để chị tham khảo."
Tình huống 2: Khách hàng cung cấp thiếu tiêu chí tìm kiếm
Khách hàng: "Tìm cho mình một chiếc đầm trắng."
AI: "Dạ, shop sẽ tìm các mẫu đầm màu trắng cho chị. Chị có muốn giới hạn khoảng giá không ạ?"
Khách hàng: "Dưới 500 nghìn."
AI: "Dạ, shop sẽ lọc các mẫu đầm trắng có giá dưới 500 nghìn dựa trên dữ liệu sản phẩm hiện có."
Tình huống 3: Không tìm thấy sản phẩm phù hợp
Khách hàng: "Tìm đầm xanh size XXL dưới 300 nghìn."
AI: "Dạ, hiện chưa tìm thấy sản phẩm đáp ứng đồng thời các tiêu chí chị đưa ra. Chị có thể cân nhắc tăng khoảng giá hoặc thay đổi kích cỡ để shop tìm thêm sản phẩm phù hợp ạ."
6. Quy tắc phản hồi và kiểm soát của AI
Để đảm bảo hội thoại chính xác và nhất quán, AI cần tuân thủ các nguyên tắc:
Hỏi đúng thông tin cần thiết: Chỉ hỏi những thông tin còn thiếu hoặc chưa rõ, tránh đặt quá nhiều câu hỏi trong một lần.
Không hỏi lại thông tin đã có: Ghi nhớ các tiêu chí khách hàng đã cung cấp trong lịch sử hội thoại và sử dụng chúng cho những lượt tiếp theo.
Không tự suy đoán: Không tự tạo thông tin về sản phẩm, giá bán, kích cỡ hoặc tồn kho.
Xử lý dữ liệu chưa xác định: Nếu dữ liệu tồn kho chưa được xác nhận, AI phải thông báo chưa thể xác nhận thay vì kết luận sản phẩm hết hàng.
Cho phép khách hàng thay đổi yêu cầu: Khi khách hàng thay đổi màu sắc, kích cỡ hoặc ngân sách, AI cập nhật tiêu chí tương ứng và thực hiện tìm kiếm lại.
Xử lý ngoài phạm vi: Nếu AI không hiểu yêu cầu sau khi đã hỏi lại hoặc gặp trường hợp vượt quá khả năng xử lý, cần đưa ra hướng hỗ trợ tiếp theo. Việc chuyển nhân viên chỉ thực hiện khi cơ chế Handoff đã được tích hợp.
7. Kết quả mong đợi
Sau khi xây dựng luồng hội thoại và quy tắc xử lý, AI Sales Assistant có thể:
Tiếp nhận và phân tích yêu cầu mua sắm bằng ngôn ngữ tự nhiên.
Nhận diện các thông tin khách hàng đã cung cấp và xác định phần còn thiếu.
Chủ động hỏi lại để làm rõ nhu cầu.
Tìm kiếm và đề xuất sản phẩm dựa trên dữ liệu được cung cấp.
Xử lý trường hợp không có kết quả hoặc dữ liệu chưa được xác nhận.
Duy trì hội thoại tự nhiên, hạn chế hỏi lặp và tránh đưa ra thông tin không có căn cứ.
Kết luận: Luồng hội thoại được xây dựng nhằm giúp AI Sales Assistant hiểu đúng nhu cầu khách hàng trước khi thực hiện tìm kiếm và tư vấn sản phẩm. Các quy tắc xử lý tập trung vào việc hỏi lại đúng trọng tâm, sử dụng thông tin đã có và đảm bảo mọi kết quả tư vấn đều dựa trên dữ liệu được cung cấp.


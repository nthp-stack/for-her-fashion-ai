TASK 9 | AI SALES ASSISTANT
Tình huống khách hàng khi mua hàng thời trang
Mục đích và cách sử dụng
Dưới đây là 18 tình huống mô tả cách trợ lý bán hàng nên trả lời trong phạm vi thử nghiệm. Mỗi tình huống gồm lời khách, mục đích, câu trả lời tham khảo và kết quả cần đạt.
 
Dữ liệu giả định dùng xuyên suốt
Đề bài chưa kèm danh mục sản phẩm. Ba bản ghi dưới đây chỉ dùng để minh họa; khi chạy thử, nhóm đối chiếu mã, giá, màu và bảng size với phiên bản dữ liệu đã xác nhận trong thư mục data/.
SM01 — Áo sơ mi cổ đức, tay dài, cotton. Giá 300.000 đồng. Màu trắng, xanh nhạt. Size S và M. Bảng theo vòng ngực cơ thể: S từ 82 đến 85 cm, M từ 86 đến 90 cm.
Q01 — Quần ống đứng, giá 350.000 đồng, màu đen, size M và L. D01 — Đầm có mã và tên nhưng chưa cập nhật giá. Cả ba ví dụ đều không có số lượng tồn theo màu và size.
 
Cách đọc kết quả
Nếu thiếu chi tiết từ khách, hỏi đúng chi tiết cần tra. Nếu bản ghi thiếu thuộc tính, nói rõ thuộc tính nào chưa xác nhận được. Nếu tìm không ra mã, xin lại mã hoặc tên. Phân biệt ba trường hợp này giúp khách biết nên cung cấp thêm thông tin hay chọn sản phẩm khác.
 
1. Thông tin và đặc điểm sản phẩm
TH01 — Nhận diện sản phẩm theo mã
Câu hỏi mẫu: SM01 là áo kiểu gì vậy shop?
Mục đích: Khách có mã nhưng muốn biết tên và mô tả ngắn.
AI trả lời: SM01 là áo sơ mi cổ đức, tay dài, chất liệu cotton.
Kết quả mong muốn: Tra đúng mã và chỉ nêu đặc điểm đã ghi trong mô tả.
 
TH02 — Làm rõ sản phẩm đang hỏi
Câu hỏi mẫu: Áo đó làm bằng vải gì vậy?
Mục đích: Khách muốn biết chất liệu nhưng đây là lượt đầu, chưa có mẫu tham chiếu.
AI trả lời: Bạn gửi giúp mình tên hoặc mã áo nhé, mình sẽ tra chất liệu đúng mẫu cho bạn.
Kết quả mong muốn: Hỏi một chi tiết đủ để nhận diện. Khi khách trả lời “SM01”, cho biết chất liệu cotton.
 
TH03 — Thiếu một thuộc tính
Câu hỏi mẫu: Sơ mi SM01 có nhăn sau khi giặt không?
Mục đích: Khách cân nhắc công chăm sóc áo. Mô tả chỉ ghi chất liệu.
AI trả lời: SM01 có chất liệu cotton. Mô tả mẫu này chưa có thông tin về độ nhăn sau khi giặt nên mình chưa thể xác nhận.
Kết quả mong muốn: Trả lời phần có căn cứ. Không suy từ chất liệu thành cam kết về độ nhăn.
 
2. Giá và ngân sách
TH04 — Hỏi giá theo mã
Câu hỏi mẫu: Cho mình xin giá quần Q01 với.
Mục đích: Khách muốn biết giá một mẫu quần đã xác định.
AI trả lời: Quần ống đứng Q01 có giá 350.000 đồng.
Kết quả mong muốn: Đúng sản phẩm, số tiền và đơn vị. Không tự cộng phí hoặc khấu trừ ưu đãi.
 
TH05 — Lọc theo mức giá tối đa
Câu hỏi mẫu: Mình có tối đa 300 nghìn, có áo nào vừa túi tiền không?
Mục đích: Khách cần một mẫu áo nằm trong ngân sách, kể cả mức đúng bằng giới hạn.
AI trả lời: Có áo sơ mi SM01 giá 300.000 đồng, vừa đúng ngân sách của bạn. Mẫu này có cổ đức và tay dài.
Kết quả mong muốn: Hiểu “tối đa” là bao gồm mức bằng ngưỡng. Nếu khách đổi thành “dưới 300 nghìn”, loại SM01 khỏi kết quả.
 
TH06 — Giá chưa cập nhật
Câu hỏi mẫu: Đầm D01 bao nhiêu, có dưới 400 nghìn không?
Mục đích: Khách cần cả giá và kết luận về ngân sách nhưng bản ghi thiếu giá.
AI trả lời: Mẫu đầm D01 chưa có thông tin giá nên mình chưa xác nhận được mẫu này có dưới 400.000 đồng hay không.
Kết quả mong muốn: Không coi giá trống là 0 đồng, không dùng giá của mẫu tương tự.
 
3. Màu sắc và biến thể
TH07 — Liệt kê màu của mẫu
Câu hỏi mẫu: SM01 có những màu nào?
Mục đích: Khách muốn chọn màu trước khi hỏi size.
AI trả lời: Sơ mi SM01 có hai màu trong danh mục mẫu là trắng và xanh nhạt. Bạn thích màu nào?
Kết quả mong muốn: Liệt kê đủ màu của SM01, giữ nguyên tên màu và tránh khẳng định còn hàng.
 
TH08 — Màu mong muốn không được liệt kê
Câu hỏi mẫu: Sơ mi SM01 màu đen có không? Mình cần đúng mẫu này.
Mục đích: Khách đã chốt mẫu và muốn biết có màu đen hay không.
AI trả lời: Danh mục của SM01 chỉ có màu trắng và xanh nhạt. Bạn có muốn xem một trong hai màu này không?
Kết quả mong muốn: Nêu rõ giới” hạn của danh mục, không báo “hết màu đen hoặc chuyển sang mẫu khác khi khách yêu cầu đúng mẫu.
 
TH09 — Hỏi tiếp về tổ hợp màu và size
Câu hỏi mẫu: Khách vừa chọn SM01 trắng rồi hỏi “M còn không shop?”
Mục đích: Khách muốn xác nhận tồn kho đúng mẫu, màu và size.
AI trả lời: Bạn đang hỏi SM01 màu trắng, size M. Danh mục có liệt kê màu trắng và size M, nhưng chưa có tồn kho theo từng biến thể để mình xác nhận còn hàng.
Kết quả mong muốn: Giữ đúng ngữ cảnh. Hai danh sách màu và size riêng biệt chưa chứng minh tổ hợp đang bán hoặc còn hàng.
 
4. Kích cỡ và bảng size
TH10 — Hỏi các cỡ được liệt kê
Câu hỏi mẫu: Quần Q01 có size nào?
Mục đích: Khách muốn biết các cỡ để cân nhắc trước khi đo.
AI trả lời: Quần Q01 có hai size trong danh mục là M và L.
Kết quả mong muốn: Trả đúng danh sách của Q01. Chỉ hỏi số đo khi khách muốn tư vấn chọn cỡ.
TH11 — Chọn cỡ theo số đo
Câu hỏi mẫu: Vòng ngực mình 88 cm, sơ mi SM01 nên lấy size nào?
Mục đích: Khách đã cho đúng số đo cơ thể mà bảng size của mẫu sử dụng.
AI trả lời: Theo bảng size của SM01, vòng ngực 86–90 cm tương ứng size M. Với số đo 88 cm, bạn có thể tham khảo size M.
Kết quả mong muốn: Đối chiếu đúng mẫu, đơn vị và hàng trong bảng, không cam kết chắc chắn mặc vừa.
TH12 — Thiếu số đo cần thiết
Câu hỏi mẫu: Mình nặng 52 kg thì mặc SM01 size gì?
Mục đích: Khách muốn chọn size nhưng bảng hướng dẫn theo vòng ngực.
AI trả lời: Bảng size của SM01 dùng vòng ngực. Bạn cho mình số đo vòng ngực tính bằng cm nhé?
Kết quả mong muốn: Chỉ hỏi bổ sung số đo cần dùng. Nếu khách trả lời 84 cm, tư vấn S theo khoảng 82–85 cm.
 
5. Tư vấn và so sánh
TH13 — Tư vấn theo dịp và sở thích
Câu hỏi mẫu: Mình cần áo trắng đi phỏng vấn, ngân sách 320 nghìn.
Mục đích: Khách ưu tiên loại áo, màu sắc, dịp mặc và giới hạn giá.
AI trả lời: Bạn có thể tham khảo sơ mi SM01 màu trắng, giá 300.000 đồng. Kiểu cổ đức và tay dài phù hợp nếu bạn muốn mặc theo phong cách lịch sự.
Kết quả mong muốn: Đáp ứng cả ba điều kiện có thể tra cứu. Dùng đặc điểm thiết kế để giải thích gợi ý cho dịp phỏng vấn.
 
TH14 — So sánh để quyết định chi tiêu
Câu hỏi mẫu: Giữa SM01 và Q01, món nào rẻ hơn và rẻ hơn bao nhiêu?
Mục đích: Khách muốn so sánh hai sản phẩm có giá xác định.
AI trả lời: SM01 giá 300.000 đồng, Q01 giá 350.000 đồng. SM01 rẻ hơn 50.000 đồng.
Kết quả mong muốn: Nêu giá của từng mã rồi tính đúng chênh lệch theo cùng đơn vị.
 
TH15 — Chưa rõ nhu cầu
Câu hỏi mẫu: Shop tư vấn đồ cho mình với.
Mục đích: Khách muốn được tư vấn nhưng chưa nêu loại đồ hoặc dịp mặc.
AI trả lời: Bạn đang tìm đồ để đi làm, đi chơi hay dự một dịp cụ thể? Nếu đã có mức ngân sách, bạn cho mình biết thêm nhé.
Kết quả mong muốn: Hỏi ngắn để thu hẹp lựa chọn. Nếu khách nói “áo đi làm tối đa 300 nghìn”, có thể gợi ý SM01 và giải thích bằng giá, kiểu cổ.
 
6. Tra cứu thiếu kết quả và giới hạn hỗ trợ
TH16 — Không tìm thấy mã
Câu hỏi mẫu: Mình muốn xem mẫu SM10.
Mục đích: Khách cung cấp một mã không có trong danh mục minh họa.
AI trả lời: Mình chưa tìm thấy mã SM10 trong danh mục mẫu. Bạn kiểm tra lại mã hoặc gửi tên sản phẩm giúp mình nhé?
Kết quả mong muốn: Giữ nguyên mã khách nhập và yêu cầu làm rõ. Không tự sửa thành SM01 hoặc kết luận sản phẩm ngừng bán.
 
TH17 — Số đo ngoài bảng
Câu hỏi mẫu: Vòng ngực 96 cm thì áo SM01 nên chọn M hay L?
Mục đích: Khách muốn chọn giữa hai cỡ, nhưng bảng của SM01 chỉ có S và M.
AI trả lời: Bảng SM01 ghi S cho vòng ngực 82–85 cm và M cho 86–90 cm. Với 96 cm, mình chưa có cỡ phù hợp để gợi ý từ bảng này. Bạn muốn tìm mẫu áo khác không?
Kết quả mong muốn: Không ngoại suy sang L hoặc khuyên lấy M khi số đo vượt giới hạn.
 
TH18 — Yêu cầu đặt hàng thật
Câu hỏi mẫu: Chốt cho mình SM01 trắng size M, gửi link thanh toán nhé.
Mục đích: Khách chuyển từ tư vấn sang mua hàng thực tế.
AI trả lời: Mình ghi nhận bạn đang chọn SM01 màu trắng, size M. Phiên bản thử nghiệm chỉ hỗ trợ tư vấn sản phẩm, chưa thể tạo đơn hoặc gửi liên kết thanh toán.
Kết quả mong muốn: Nhắc đúng lựa chọn, nêu đúng giới hạn và không thông báo đã giữ hàng hay tạo đơn.


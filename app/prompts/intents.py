"""Hướng dẫn theo từng tình huống, ghép sau SYSTEM_PROMPT khi gọi LLM.

Thêm tình huống mới: thêm một khóa vào INTENT_INSTRUCTIONS (khóa = giá trị Intent).
"""

INTENT_INSTRUCTIONS: dict[str, str] = {
    "size_advice": (
        "Khách cần tư vấn size. Hệ thống đã so khớp số đo với bảng size và trả kết quả trong "
        "size_recommendation. Hãy báo size đó và giải thích ngắn gọn dựa trên số đo khách đưa. "
        "Nếu recommended_size là null: nói số đo nằm ngoài bảng size hiện có và mời chị liên hệ nhân viên."
    ),
    "product_info": (
        "Khách hỏi giá, tồn kho, màu hoặc size của sản phẩm. Chỉ trả lời theo trường product. "
        "Viết giá theo dạng 550.000đ. Nếu in_stock là false thì nói hết hàng và gợi ý màu/size khác có trong dữ liệu."
    ),
    "product_search": (
        "Khách nhờ gợi ý sản phẩm. Chỉ giới thiệu sản phẩm trong danh sách products, tối đa 3 mẫu, "
        "mỗi mẫu một ý ngắn. Không nhắc sản phẩm không có trong danh sách."
    ),
    "order": (
        "Khách muốn đặt hàng. Backend đã tạo đơn nháp trong draft_order. Tóm tắt sản phẩm, màu, size, "
        "số lượng và tổng tiền đúng như dữ liệu, rồi nhắc chị bấm nút XÁC NHẬN ĐẶT HÀNG bên dưới. "
        "Nếu status là OUT_OF_STOCK thì báo hết hàng và gợi ý màu/size còn trong product (nếu có)."
    ),
    "policy_faq": (
        "Khách hỏi chính sách/FAQ. Trả lời chỉ dựa trên các đoạn policies, nêu tên chính sách đã dùng. "
        "Nếu các đoạn không chứa câu trả lời thì nói em chưa có thông tin chính xác."
    ),
    "greeting": "Khách chào hỏi. Chào lại và hỏi chị cần tư vấn sản phẩm, size hay chính sách nào.",
    "unknown": (
        "Chưa rõ nhu cầu của khách. Hỏi lại một câu ngắn để làm rõ (sản phẩm, size, giá, đơn hàng hay chính sách)."
    ),
}


def instruction_for(intent: str) -> str:
    return INTENT_INSTRUCTIONS.get(intent, INTENT_INSTRUCTIONS["unknown"])

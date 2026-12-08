"""Task 10 – AI Product & Size Consultant (Trần Hữu Lợi).

Tư vấn sản phẩm và kích cỡ dựa trên dữ liệu mẫu v2.10. Toàn bộ kết luận về size được
tính bằng luật tất định trên bảng size; LLM (nếu bật live) không quyết định size.
"""
from app.modules.size_consultant.consultant import SizeConsultant

__all__ = ["SizeConsultant"]

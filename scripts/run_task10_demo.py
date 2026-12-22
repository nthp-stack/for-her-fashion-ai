"""Chạy các hội thoại mẫu Task 10 (mock, dữ liệu mẫu) và ghi kết quả ra docs/task10/demo_results.md.

    python -m scripts.run_task10_demo
"""
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.config import Settings

CASES = [
    ("Đề xuất size theo bảng sản phẩm", [], "QUA0109 eo 68 mặc size gì?"),
    ("Kế thừa bảng size danh mục", [], "DA0837 ngực 84 eo 68 mặc size gì?"),
    ("Chỉ có bảng tham khảo", [], "AO1076 ngực 88 eo 72 size nào?"),
    ("Chỉ có chiều cao/cân nặng", [], "AO0839 cao 1m60 nặng 50kg mặc size gì?"),
    ("Số đo sai miền giá trị", [], "AO0839 vòng 1 300 mặc size gì?"),
    ("Thiếu một số đo", [], "DA0831 ngực 85 cm mặc size gì?"),
    ("Bổ sung số đo ở lượt sau", ["DA0831 ngực 85 cm mặc size gì?"], "Eo 69"),
    ("Ngoài bảng size", [], "DA0831 ngực 92 eo 76 size gì?"),
    ("Mã không tồn tại", [], "XYZ999 eo 68 size gì?"),
    ("Chưa nêu sản phẩm", [], "Tôi muốn được tư vấn size phù hợp với cơ thể"),
    ("Tư vấn sản phẩm theo số đo", [], "Tư vấn đầm cho mình, ngực 85 eo 69"),
    ("Loại SP lấy từ lượt trước", ["Tìm đầm đi làm giúp mình"], "Ngực 85 eo 69"),
    ("Tư vấn SP + ngân sách", [], "Quần eo 68 dưới 420k"),
    ("Không mẫu nào vừa", [], "Mình ngực 99 eo 85 tìm đầm"),
]


def main():
    settings = Settings(_env_file=None, sales_fixture_enabled=True, llm_mode="mock")
    lines = ["# Kết quả chạy hội thoại mẫu Task 10", "",
             "Chế độ mock, dữ liệu mẫu v2.10, không gọi LLM. Sinh bằng `python -m scripts.run_task10_demo`.", "",
             "| # | Tình huống | Lịch sử | Khách hỏi | status | Kết quả size / thẻ | Trả lời |",
             "|---|---|---|---|---|---|---|"]
    with TestClient(create_app(settings)) as client:
        for i, (name, history, message) in enumerate(CASES, 1):
            payload = {"request_id": f"t10-{i}", "conversation_id": "task10", "message": message,
                       "history": [{"role": "user", "content": h} for h in history]}
            r = client.post("/v1/ai/orchestrate", json=payload, headers={"X-Request-ID": f"t10-{i}"}).json()
            ui = []
            for c in r["ui_components"]:
                d = c["data"]
                if c["type"] == "size_result":
                    ui.append(f"size_result={d.get('recommended_size')}")
                elif c["type"] == "product_card":
                    ui.append(f"{d['code']}→{d.get('suggested_size')}")
                elif c["type"] == "measurement_form":
                    ui.append("form:" + ",".join(d["missing_fields"]))
            cell = lambda s: s.replace("|", "\\|")
            lines.append(f"| {i} | {name} | {cell(' / '.join(history)) or '–'} | {cell(message)} | {r['status']} | "
                         f"{'; '.join(ui) or '–'} | {cell(r['reply_text'])} |")
    out = Path(__file__).resolve().parents[1] / "docs" / "task10" / "demo_results.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Đã ghi {len(CASES)} hội thoại vào {out}")


if __name__ == "__main__":
    main()

"""Chạy bộ hội thoại mẫu qua API và xuất bảng kết quả Markdown.

Dùng:  python -m scripts.run_scenarios                 (mock, TestClient trong tiến trình)
       python -m scripts.run_scenarios --url http://127.0.0.1:8000   (gọi service đang chạy, mock hoặc live)
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tests.test_scenarios import check  # noqa: E402

SCENARIOS = json.loads((ROOT / "tests" / "scenarios.json").read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url")
    ap.add_argument("--service-key", default="")
    ap.add_argument("--out", default=str(ROOT / "docs" / "scenario_results.md"))
    a = ap.parse_args()
    if a.url:
        import httpx
        client = httpx.Client(base_url=a.url, timeout=30)
    else:
        from fastapi.testclient import TestClient
        from app.main import app
        client = TestClient(app).__enter__()
    rows, passed = [], 0
    for sc in SCENARIOS:
        payload = {"request_id": sc["id"].lower(), "conversation_id": "demo", "message": sc["message"],
                   "history": sc.get("history", []), "context": sc.get("context", {})}
        r = client.post("/v1/ai/orchestrate", json=payload, headers={"X-Service-Key": a.service_key} if a.service_key else {})
        d = r.json()
        errs = check(d, sc["expect"]) if r.status_code == 200 else [f"HTTP {r.status_code}"]
        passed += not errs
        tools = ", ".join(t["name"] for t in d.get("tool_calls", [])) or "–"
        rows.append(f"| {sc['id']} | {sc['title']} | {sc['message']} | {d.get('status')} / {d.get('intent')} | {tools} "
                    f"| {d.get('reply_text', '').replace('|', '/')} | {'Đạt' if not errs else 'KHÔNG ĐẠT: ' + '; '.join(errs)} |")
    mode = d.get("meta", {}).get("mode", "?")
    out = [f"# Kết quả hội thoại mẫu ({mode}) – {passed}/{len(SCENARIOS)} đạt", "",
           "| Mã | Tình huống | Tin nhắn khách | status / intent | tool_calls | Phản hồi AI | Kết quả |",
           "|---|---|---|---|---|---|---|", *rows]
    Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    return 0 if passed == len(SCENARIOS) else 1


if __name__ == "__main__":
    raise SystemExit(main())

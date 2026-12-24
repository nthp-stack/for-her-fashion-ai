"""Chạy dữ liệu mẫu trong thư mục tạm. Không đụng đến kho của dịch vụ."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app.schemas import OrchestrateRequest, OrchestrateResponse

from . import CRMService, ConfirmedUpdate, Identity


def main():
    src = Path(__file__).resolve().parents[3] / "data" / "task13" / "crm_lite_samples.json"
    sample = json.loads(src.read_text(encoding="utf-8"))
    if sample.get("is_test_data") is not True:
        raise ValueError("Chỉ chạy với dữ liệu mẫu")
    with TemporaryDirectory() as folder:
        path = Path(folder) / "demo.json"
        crm = CRMService(path)
        for row in sample["turns"]:
            identity = Identity(**row["identity"])
            crm.record(identity, OrchestrateRequest(**row["request"]),
                       OrchestrateResponse(**row["response"]), summary=row.get("summary"),
                       update=ConfirmedUpdate(**row["update"]) if "update" in row else None)
            print(row["request"]["request_id"], row["summary"])
            print("   Sở thích đã lưu", crm.resume(identity)["confirmed_preferences"])
        crm = CRMService(path)
        print("Mở lại kho và xem dữ liệu cho phiên mới của khách thử 1306")
        new = Identity(customer_id=1306, session_id="ss-new", conversation_id="cv-new")
        print(json.dumps(crm.resume(new), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

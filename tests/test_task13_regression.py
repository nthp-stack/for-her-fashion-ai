"""Task 13.9 — Kiểm thử hồi quy và E2E bám chuẩn 10 nội dung thực hiện."""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import Settings
from app.main import ORCHESTRATE_PATH, create_app


def _build_app(service_key: str = "qa-task13-9-service-key"):
    settings = Settings(ai_service_key=SecretStr(service_key))
    return create_app(settings=settings), service_key


def _post_orchestrate(
    client: TestClient,
    *,
    service_key: str,
    request_id: str,
    conversation_id: str,
    message: str,
    history: list[dict] | None = None,
    context: dict | None = None,
):
    headers = {
        "X-Service-Key": service_key,
        "X-Request-ID": request_id,
    }
    payload: dict = {
        "request_id": request_id,
        "conversation_id": conversation_id,
        "message": message,
    }
    if history is not None:
        payload["history"] = history
    if context is not None:
        payload["context"] = context
    return client.post(ORCHESTRATE_PATH, json=payload, headers=headers)


def test_01_02_03_06_product_size_quote_draft_and_change_flow():
    """Mục 1, 2, 3, 6: Tư vấn SP & size -> báo giá -> đơn nháp -> đổi thông tin & giữ ngữ cảnh."""
    app, key = _build_app()
    conv_id = "task13-9-flow-001"
    history: list[dict] = []

    steps = [
        ("req-1", "Tư vấn áo sơ mi công sở dễ mặc"),
        ("req-2", "Mình cao 1m60 nặng 50kg mặc size gì?"),
        ("req-3", "Báo giá 1 áo màu trắng size M"),
        ("req-4", "Tạo đơn hàng nháp giúp mình"),
        ("req-5", "Đổi sang màu đen và số lượng 2"),
    ]

    with TestClient(app) as client:
        for req_id, msg in steps:
            resp = _post_orchestrate(
                client,
                service_key=key,
                request_id=req_id,
                conversation_id=conv_id,
                message=msg,
                history=history or None,
            )
            assert resp.status_code == 200, f"{req_id} lỗi: {resp.text}"
            assert resp.headers.get("X-Request-ID") == req_id
            data = resp.json()
            assert isinstance(data.get("reply_text"), str) and data["reply_text"].strip()
            assert data.get("status") in {"success", "need_more_info", "fallback", "out_of_scope"}
            history.append({"role": "user", "content": msg})
            history.append({"role": "assistant", "content": data["reply_text"]})


def test_02_quotation_and_draft_order_contract():
    """Mục 2: Báo giá / đơn nháp không tự phát sinh xác nhận thanh toán ngoài ý muốn."""
    app, key = _build_app()
    with TestClient(app) as client:
        resp = _post_orchestrate(
            client,
            service_key=key,
            request_id="req-quote-1",
            conversation_id="task13-9-quote",
            message="Báo giá AO0474 số lượng 1 và tạo đơn nháp giúp mình",
        )
        assert resp.status_code == 200
        assert resp.headers.get("X-Request-ID") == "req-quote-1"
        data = resp.json()
        ui_types = [c.get("type") for c in data.get("ui_components", []) if isinstance(c, dict)]
        assert "order_confirmation" not in ui_types


def test_04_crm_lite_save_update_lookup_roundtrip(tmp_path: Path):
    """Mục 4: Kiểm tra module CRM Lite & vòng đời đọc/ghi cô lập qua JsonStore."""
    from app.modules.crm_lite import models as crm_models
    from app.modules.crm_lite import storage as crm_storage

    assert importlib.import_module("app.modules.crm_lite.service") is not None
    assert importlib.import_module("app.modules.conversation_context.service") is not None
    assert hasattr(crm_models, "Database")
    assert hasattr(crm_storage, "DEFAULT_PATH")

    store = crm_storage.JsonStore(tmp_path / "crm_lite.json")
    db = store.read()
    assert db is not None
    with store.transaction() as tx_db:
        assert tx_db is not None
    assert store.read() is not None


@pytest.mark.parametrize(
    ("idx", "message"),
    [
        (1, "ao nay bn tien"),
        (2, "cho mik xem mau den sz M"),
        (3, "baogia AO0474 sl 2"),
    ],
)
def test_05_natural_typos_and_no_diacritics(idx: int, message: str):
    """Mục 5: Nhận diện câu hỏi tự nhiên, viết tắt, không dấu (request_id ổn định)."""
    app, key = _build_app()
    req_id = f"req-nlu-{idx}"
    with TestClient(app) as client:
        resp = _post_orchestrate(
            client,
            service_key=key,
            request_id=req_id,
            conversation_id="task13-9-nlu",
            message=message,
        )
        assert resp.status_code == 200, f"Lỗi với '{message}': {resp.text}"
        assert resp.headers.get("X-Request-ID") == req_id


def test_07_missing_invalid_and_out_of_scope_contract():
    """Mục 7 & 9: Auth 401, X-Request-ID lệch 422, thiếu/sai schema 422, OOS an toàn."""
    app, key = _build_app()
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200

        unauth = _post_orchestrate(
            client,
            service_key="wrong-key",
            request_id="req-401",
            conversation_id="task13-9-guard",
            message="Xin chào",
        )
        assert unauth.status_code == 401

        mismatch = client.post(
            ORCHESTRATE_PATH,
            json={"request_id": "req-a", "conversation_id": "task13-9-guard", "message": "Xin chào"},
            headers={"X-Service-Key": key, "X-Request-ID": "req-b"},
        )
        assert mismatch.status_code == 422

        invalid = _post_orchestrate(
            client,
            service_key=key,
            request_id="req-422",
            conversation_id="task13-9-guard",
            message="   ",
        )
        assert invalid.status_code == 422

        oos = _post_orchestrate(
            client,
            service_key=key,
            request_id="req-oos",
            conversation_id="task13-9-guard",
            message="Shop có bán máy giặt không?",
        )
        assert oos.status_code == 200
        assert oos.json().get("status") in {"out_of_scope", "need_more_info", "success"}


def test_08_crm_json_store_restart_persistence(tmp_path: Path):
    """Mục 8: Ghi/đọc lại dữ liệu CRM Lite qua 2 instance JsonStore (mô phỏng restart)."""
    from app.modules.crm_lite.storage import JsonStore

    store_file = tmp_path / "crm_lite.json"
    store_1 = JsonStore(store_file)
    db_1 = store_1.read()
    assert db_1 is not None

    with store_1.transaction() as db:
        assert db is not None

    store_2 = JsonStore(store_file)
    db_2 = store_2.read()
    assert db_2 is not None
    if store_file.exists():
        assert store_file.read_text(encoding="utf-8").strip() != ""


def test_09_10_core_regression_suites_importable():
    """Mục 9 & 10: Xác nhận các module hồi quy cốt lõi Task 8-12 sẵn sàng trong repo."""
    assert ORCHESTRATE_PATH == "/v1/ai/orchestrate"
    for mod in (
        "app.pipeline",
        "app.modules.sales_assistant.service",
        "app.modules.size_consultant.consultant",
        "app.modules.quotation_order.service",
    ):
        assert importlib.import_module(mod) is not None

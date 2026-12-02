"""Capture offline UI review fixtures from the supplied Task 9 archive.

Run with the existing project review virtual environment. No service, provider,
network, algorithm changes, or customer data are involved. The reference runtime
is copied byte-for-byte from the archive and is not an application deployment.
"""
from __future__ import annotations

import hashlib
import faulthandler
import json
import os
from pathlib import Path, PurePosixPath
import socket
import sys
from datetime import datetime, timedelta, timezone
import zipfile


ZIP_PATH = Path(os.environ.get("FORHER_SOURCE_ZIP", r"D:\Download\for-her-fashion-ai-main (1).zip"))
ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "qa"
SOURCES = ROOT / "sources"
RUNTIME = QA / "reference-runtime"
ARCHIVE_ROOT = "for-her-fashion-ai-main/"
DATASET_PATH = "data/forher_dataset_v2.10.json"
CODES = ("QUA0109", "DA0831", "AO0474")
ESTIMATED_ROWS = {15, 32, 33, 34}
ORIGINAL_SOCKET_CONNECT = socket.socket.connect
ORIGINAL_SOCKET_CONNECT_EX = socket.socket.connect_ex


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def block_network(*args, **kwargs):
    raise RuntimeError("This fixture capture is offline; network connections are disabled.")


def local_event_loop_connect(sock, address):
    # Windows asyncio implements its internal wake-up socketpair on loopback.
    # ASGI TestClient itself uses an in-process transport, not this socket.
    if isinstance(address, tuple) and address[0] in {"127.0.0.1", "::1"}:
        return ORIGINAL_SOCKET_CONNECT(sock, address)
    return block_network()


def local_event_loop_connect_ex(sock, address):
    if isinstance(address, tuple) and address[0] in {"127.0.0.1", "::1"}:
        return ORIGINAL_SOCKET_CONNECT_EX(sock, address)
    return block_network()


def size_message(code: str, **measurements: int) -> str:
    base = f"Tư vấn size {code}"
    labels = {"chest": "Vòng ngực", "waist": "Vòng eo", "hip": "Vòng mông"}
    parts = [f"{labels[key]} {measurements[key]} cm." for key in labels if key in measurements]
    return base + (". " + " ".join(parts) if parts else "")


def main() -> None:
    faulthandler.dump_traceback_later(25, repeat=False)
    SOURCES.mkdir(parents=True, exist_ok=True)
    RUNTIME.mkdir(parents=True, exist_ok=True)
    manifest = []
    with zipfile.ZipFile(ZIP_PATH) as archive:
        for entry in archive.infolist():
            if entry.is_dir() or not entry.filename.startswith(ARCHIVE_ROOT):
                continue
            relative = entry.filename[len(ARCHIVE_ROOT):]
            if not ((relative.startswith("app/") and relative.endswith(".py")) or relative == DATASET_PATH):
                continue
            parts = PurePosixPath(relative).parts
            if not parts or ".." in parts or PurePosixPath(relative).is_absolute():
                raise ValueError("Unsafe archive path")
            target = RUNTIME.joinpath(*parts)
            if not target.resolve().is_relative_to(RUNTIME.resolve()):
                raise ValueError("Archive destination outside reference runtime")
            payload = archive.read(entry)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != payload:
                raise RuntimeError(f"Existing reference source differs: {relative}")
            target.write_bytes(payload)
            assert target.read_bytes() == payload
            manifest.append({"archivePath": entry.filename, "referencePath": relative,
                             "bytes": len(payload), "sha256": digest(payload)})
        dataset_bytes = archive.read(ARCHIVE_ROOT + DATASET_PATH)
    dataset = json.loads(dataset_bytes.decode("utf-8-sig"))
    raw = dataset["data"]
    source = {
        "zip": str(ZIP_PATH), "zipSha256": digest(ZIP_PATH.read_bytes()),
        "archiveRoot": ARCHIVE_ROOT, "datasetPath": DATASET_PATH,
        "datasetVersion": dataset["version"], "datasetSha256": digest(dataset_bytes),
        "datasetGeneratedAt": dataset.get("generatedAt"),
        "referenceManifest": "../qa/reference-manifest.json",
        "note": "Supplied Task 9 code and v2.10 fixture; not an approved Task 10 API revision.",
    }
    write_json(QA / "reference-manifest.json", {"source": source, "files": manifest})

    # Force explicit mock settings below. Block sockets as an additional proof
    # that capture cannot reach an AI provider or any external service.
    socket.create_connection = block_network
    socket.socket.connect = local_event_loop_connect
    socket.socket.connect_ex = local_event_loop_connect_ex
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(RUNTIME))
    os.chdir(RUNTIME)
    from fastapi.testclient import TestClient
    from app.config import Settings
    from app.main import create_app
    from app.modules.sales_assistant.catalog import Catalog

    settings = Settings(
        _env_file=None, llm_mode="mock", sales_fixture_enabled=True,
        llm_api_key="", llm_base_url="", llm_model="", ai_service_key="",
        llm_fallback_api_key="", llm_fallback_base_url="", llm_fallback_model="",
    )
    catalog = Catalog()
    cases = []
    for code in CODES:
        cases.extend([(f"product-{code}", f"Cho mình xem {code}", []),
                      (f"missing-{code}", size_message(code), [])])
    for waist in (65, 66, 68, 69, 70, 73, 74, 110):
        cases.append((f"size-QUA0109-waist-{waist}", size_message("QUA0109", waist=waist), []))
    cases.extend([
        ("size-DA0831-chest-85", size_message("DA0831", chest=85), []),
        ("size-DA0831-chest-85-waist-69", size_message("DA0831", chest=85, waist=69), []),
        ("size-DA0831-chest-90-waist-74", size_message("DA0831", chest=90, waist=74), []),
        ("size-AO0474-chest-86", size_message("AO0474", chest=86), []),
        ("no-results", "Tìm đầm dưới 1 nghìn", []),
        ("no-product", "Tư vấn size giúp mình", []),
    ])
    records = []
    print("Starting in-process ASGI fixture capture", flush=True)
    with TestClient(create_app(settings)) as client:
        print("ASGI lifespan started", flush=True)
        for number, (case_id, message, history) in enumerate(cases, start=1):
            request = {"request_id": f"ui-task10-{number}",
                       "conversation_id": f"ui-review-{case_id}",
                       "message": message, "history": history}
            response = client.post("/v1/ai/orchestrate", json=request)
            records.append({"id": case_id, "request": request,
                            "response": response.json(), "httpStatus": response.status_code})
            print(f"Captured {case_id}: HTTP {response.status_code}", flush=True)
    by_id = {record["id"]: record for record in records}
    assertions = []

    def check(case_id: str, condition: bool, detail: str) -> None:
        assertions.append({"id": case_id, "passed": bool(condition), "detail": detail})
        assert condition, f"{case_id}: {detail}"

    def size_result(case_id: str):
        return next((block["data"] for block in by_id[case_id]["response"]["ui_components"]
                     if block["type"] == "size_result"), None)

    for record in records:
        check(record["id"] + "-http", record["httpStatus"] == 200, "Offline TestClient HTTP 200")
        check(record["id"] + "-provider", record["response"].get("meta", {}).get("llm_called") is False,
              "No LLM provider called")
    for waist, expected in ((65, "S"), (66, "M"), (68, "M"), (69, "M"),
                            (70, "L"), (73, "L"), (74, None), (110, None)):
        key = f"size-QUA0109-waist-{waist}"
        result = size_result(key)
        check(key, result is not None and result.get("recommended_size") == expected,
              f"Source module recommendation equals {expected!r}")
    check("DA0831-complete", size_result("size-DA0831-chest-85-waist-69")["recommended_size"] == "M",
          "Source module returns M for chest 85 cm / waist 69 cm")
    check("DA0831-missing", by_id["size-DA0831-chest-85"]["response"]["missing_fields"] == ["waist"],
          "Only waist is missing after chest 85 cm")
    check("DA0831-outside", size_result("size-DA0831-chest-90-waist-74").get("recommended_size") is None,
          "No size extrapolated beyond strict source limits")
    check("AO0474-reference", size_result("size-AO0474-chest-86") is None,
          "Garment measurements do not become a body fit recommendation")
    check("no-product", by_id["no-product"]["response"]["missing_fields"] == ["product_code"],
          "A product must be identified before size consultation")
    check("no-results", not by_id["no-results"]["response"]["ui_components"],
          "No matching products are represented by an empty component list")

    products = []
    for code in CODES:
        product = catalog.products[code]
        product_index, original = next((index, value) for index, value in enumerate(raw["products"])
                                       if value["baseCode"] == code)
        category = next(row for row in raw["categories"] if row["id"] == original["categoryId"])
        chart_id = original["sizeChartId"] if original["sizeChartId"] is not None else category["sizeChartId"]
        chart_rows = [{**row, "sourcePointer": f"#/data/sizeChartRows/{index}"}
                      for index, row in enumerate(raw["sizeChartRows"])
                      if row["chartId"] == chart_id and row["id"] not in ESTIMATED_ROWS]
        image_refs = []
        for image_index, image in enumerate(raw["productImages"]):
            if image["productId"] != original["id"]:
                continue
            reference = next((value for value in dataset["dataQuality"]["sourceImageReferences"]
                              if value["productImageId"] == image["id"]), {})
            file = next(value for value in raw["files"] if value["id"] == image["fileId"])
            image_refs.append({**image, "sourceUrl": reference.get("sourceUrl"), "file": file,
                               "sourcePointer": f"#/data/productImages/{image_index}",
                               "assetVerified": False})
        product_response = by_id[f"product-{code}"]["response"]
        card = next(block["data"] for block in product_response["ui_components"] if block["type"] == "product_card")
        excerpt = original["description"].split("Chính sách", 1)[0].strip()
        products.append({
            "productId": original["id"], "code": code, "name": product.name,
            "price": product.price, "currency": "VND", "material": product.material,
            "descriptionExcerpt": excerpt, "colors": card["colors"], "sizes": card["sizes"],
            "chartId": chart_id, "chartRows": chart_rows,
            "chartUnit": next(row["unit"] for row in raw["sizeCharts"] if row["id"] == chart_id),
            "strictSizeLimits": product.strict_size_limits,
            "requiredFields": by_id[f"missing-{code}"]["response"]["missing_fields"],
            "imageUrl": None, "imageAlt": f"Chưa có ảnh của {product.name}",
            "imageReferences": image_refs,
            "imageNote": "Archive contains metadata, not product image files; source URLs were not fetched.",
            "inStock": card["in_stock"], "stockIsSample": True,
            "stockLabel": "Tồn kho mô phỏng; không phải tồn kho cửa hàng hiện tại",
            "sources": {"datasetPath": DATASET_PATH, "datasetSha256": source["datasetSha256"],
                        "jsonPointer": f"#/data/products/{product_index}",
                        "productRecordId": f"product-{code}", "missingRecordId": f"missing-{code}",
                        "estimatedRowsExcluded": sorted(ESTIMATED_ROWS)},
        })

    captured_at = datetime.now(timezone(timedelta(hours=7), name="Asia/Saigon")).isoformat()
    capture = {"mode": "offline_testclient_fixture", "capturedAt": captured_at,
               "endpoint": "POST /v1/ai/orchestrate", "externalNetworkBlocked": True,
               "aiProviderConnected": False, "codeModified": False,
               "note": "Recorded Task 9 module responses for controlled UI review, not live AI or Task 10 acceptance."}
    write_json(SOURCES / "products.json", {"source": source, "capture": capture, "products": products})
    write_json(SOURCES / "recorded-responses.json", {"source": source, "capture": capture,
                                                   "records": records, "assertions": assertions})
    write_json(QA / "fixture-capture-results.json", {"capture": capture,
        "recordsCaptured": len(records), "assertionsPassed": len(assertions),
        "allAssertionsPassed": all(item["passed"] for item in assertions),
        "products": list(CODES), "referenceFilesVerified": len(manifest)})
    print(json.dumps({"records": len(records), "assertionsPassed": len(assertions),
                      "products": list(CODES), "output": str(SOURCES)}, ensure_ascii=False))
    faulthandler.cancel_dump_traceback_later()


if __name__ == "__main__":
    main()

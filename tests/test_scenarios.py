"""Bộ hội thoại mẫu (tests/scenarios.json) chạy ở chế độ mock."""
import pytest

from .conftest import SCENARIOS, body


def check(resp: dict, exp: dict) -> list[str]:
    errs = []
    if resp["status"] != exp["status"]:
        errs.append(f"status={resp['status']} (cần {exp['status']})")
    if "intent" in exp and resp["intent"] != exp["intent"]:
        errs.append(f"intent={resp['intent']} (cần {exp['intent']})")
    if "tool" in exp and [t["name"] for t in resp.get("tool_calls", [])] != [exp["tool"]]:
        errs.append(f"tool_calls={resp.get('tool_calls')}")
    for f in exp.get("missing", []):
        if f not in resp.get("missing_fields", []):
            errs.append(f"thiếu missing_field {f}")
    if "ui" in exp and [u["type"] for u in resp["ui_components"]] != exp["ui"]:
        errs.append(f"ui={[u['type'] for u in resp['ui_components']]}")
    for s in exp.get("reply_contains", []):
        if s not in resp["reply_text"]:
            errs.append(f"reply thiếu '{s}'")
    for s in exp.get("reply_not_contains", []):
        if s in resp["reply_text"]:
            errs.append(f"reply không được chứa '{s}'")
    if "handoff" in exp and resp["handoff"] != exp["handoff"]:
        errs.append(f"handoff={resp['handoff']}")
    if "llm_called" in exp and resp["meta"]["llm_called"] != exp["llm_called"]:
        errs.append("llm_called sai")
    for k, v in exp.get("entities", {}).items():
        if resp["entities"].get(k) != v:
            errs.append(f"entity {k}={resp['entities'].get(k)} (cần {v})")
    return errs


@pytest.mark.parametrize("sc", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_scenario(client, sc):
    payload = body(sc["message"], rid=sc["id"].lower(), history=sc.get("history", []), context=sc.get("context", {}))
    r = client.post("/v1/ai/orchestrate", json=payload)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["request_id"] == payload["request_id"]
    assert check(data, sc["expect"]) == []

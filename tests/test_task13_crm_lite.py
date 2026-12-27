"""Task 13.6. Chạy bằng unittest hoặc pytest, không cần catalog đầy đủ, API key hay Web DB."""
import json
import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from pydantic import ValidationError

from app.modules.crm_lite import CRMService, ConfirmedUpdate, Identity, IdentityConflict, StorageError
from app.modules.crm_lite.adapter import prepare_task13
from app.schemas import Intent, OrchestrateRequest, OrchestrateResponse

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "task13" / "crm_lite_samples.json"


def who(customer=1306, session="s1", conversation="c1"):
    return Identity(customer_id=customer, session_id=session, conversation_id=conversation)


def confirmed(**fields):
    return ConfirmedUpdate(confirmed=True, source="customer", **fields)


def send(service, ref, rid="r1", update=None, summary=None, **response):
    request = OrchestrateRequest(conversation_id=ref.conversation_id if ref else "guest",
                                 request_id=rid, message="Nội dung gốc không được lưu")
    reply = OrchestrateResponse(request_id=rid, reply_text="Trả lời gốc không được lưu", **response)
    return service.record(ref, request, reply, update=update, summary=summary)


def run_app_once(path, phase):
    """Cầu nối chỉ trong test. Mỗi lượt chạy khởi tạo một ứng dụng FastAPI mới."""
    import httpx
    from fastapi.testclient import TestClient
    from app.config import Settings
    from app.main import create_app

    settings = Settings(_env_file=None, llm_mode="mock", ai_service_key="test-service-key", sales_fixture_enabled=False)
    # App vẫn mở AsyncClient khi khởi động. Cô lập mọi kết nối ngoài ở chế độ mock.
    def no_network(request):
        raise AssertionError("Không được gọi dịch vụ ngoài trong bài test")

    http = httpx.AsyncClient(transport=httpx.MockTransport(no_network), trust_env=False)
    with patch("app.main.httpx.AsyncClient", return_value=http), TestClient(create_app(settings), headers={"X-Service-Key": "test-service-key"},) as client:
        crm = CRMService(path)
        ref = who(1306, "s" + phase, "c" + phase)
        before = crm.resume(ref)
        request = OrchestrateRequest(request_id="r" + phase, conversation_id=ref.conversation_id,
                                     message="Xin chào shop")
        result = client.post("/v1/ai/orchestrate", json=request.model_dump())
        result.raise_for_status()
        # Giả lập dữ liệu đã được 13.5 xác nhận, tách khỏi lời chào.
        update = confirmed(interests=["AO0474"]) if phase == "1" else None
        reply = OrchestrateResponse.model_validate(result.json())
        saved = crm.record(ref, request, reply, update=update)
        print(json.dumps({"before": before, "saved": saved, "mode": reply.meta.mode}))


class TestCRMLite(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "store.json"
        self.crm = CRMService(self.file)
        self.ref = who()

    def profile(self):
        return self.crm.get_profile(self.ref)

    def test_unknown_customer_has_no_profile(self):
        self.assertIsNone(self.profile())
        self.assertIsNone(self.crm.resume(self.ref))
        self.assertFalse(self.file.exists())

    def test_no_identity_skips_storage(self):
        self.assertFalse(send(self.crm, None, update=confirmed(interests=["AO0474"])))
        self.assertFalse(self.file.exists())

    def test_invalid_identity(self):
        for bad in (None, True, 0, -1, 1.2, "", "   ", " a"):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                who(bad)
        for kwargs in ({"conversation": " "}, {"session": " "}):
            with self.assertRaises(ValidationError):
                who(**kwargs)

    def test_add_confirmed_profile(self):
        data = confirmed(customer_name="Khách thử", interests=["AO0474"],
                         purchase_needs=["áo công sở"], confirmed_preferences={"preferred_colors": ["trắng"]})
        self.assertTrue(send(self.crm, self.ref, update=data))
        p = self.profile()
        self.assertEqual(p.customer_name, "Khách thử")
        self.assertEqual(p.purchase_needs, ["áo công sở"])
        self.assertEqual(p.confirmed_preferences.preferred_colors, ["trắng"])
        turn = p.conversation_history[0]
        self.assertEqual((turn.session_id, turn.conversation_id, turn.source), ("s1", "c1", "customer"))
        self.assertIn("confirmed_preferences.preferred_colors", turn.changed_fields)
        self.assertEqual(turn.at, p.last_interaction_at)
        self.assertTrue(json.loads(self.file.read_text(encoding="utf-8"))["is_test_data"])

    def test_requires_explicit_confirmation(self):
        for value in (False, "true", 1, None):
            with self.assertRaises(ValidationError):
                ConfirmedUpdate(confirmed=value, source="customer", interests=["AO0474"])
        for invalid in ({"source": "nlu", "confirmed": True}, {"source": "customer"},
                        {"source": "customer", "confirmed": True, "in_stock": True}):
            with self.assertRaises(ValidationError):
                ConfirmedUpdate(**invalid)

    def test_temporary_entities_do_not_become_preferences(self):
        send(self.crm, self.ref, status="need_more_info", intent="size_advice",
             entities={"size": "GIA", "color": "sac", "product_code": "AO0474", "confirmed": True})
        self.assertEqual(self.crm.resume(self.ref)["confirmed_preferences"], {})
        self.assertEqual(self.profile().interests, [])
        self.assertNotIn("GIA", self.file.read_text(encoding="utf-8"))

    def test_merge_and_correct_preferences(self):
        send(self.crm, self.ref, update=confirmed(customer_name="Khách A", interests=["AO0474"],
             confirmed_preferences={"preferred_colors": ["trắng"], "styles": ["suông"]}))
        send(self.crm, self.ref, "r2", confirmed(customer_name=None, email="demo@example.invalid",
             interests=["AO0474", "AO0839"], confirmed_preferences={"preferred_colors": ["đen"]}))
        p = self.profile()
        self.assertEqual(p.customer_name, "Khách A")
        self.assertEqual(p.email, "demo@example.invalid")
        self.assertEqual(p.interests, ["AO0474", "AO0839"])
        self.assertEqual(p.confirmed_preferences.styles, ["suông"])
        self.assertEqual(p.confirmed_preferences.preferred_colors, ["đen"])
        self.assertEqual(len(p.conversation_history), 2)
        send(self.crm, self.ref, "r3", confirmed(interests=[]))
        self.assertEqual(self.profile().interests, [])

    def test_explicit_contact_not_in_resume_and_summary_masked(self):
        send(self.crm, self.ref, update=confirmed(customer_name="Khách thử", email="test@example.invalid",
             phone="0900000000"), summary="0900000000 test@example.invalid")
        p = self.profile()
        self.assertEqual(p.phone, "0900000000")
        self.assertEqual(p.conversation_history[0].conversation_summary, "[PHONE] [EMAIL]")
        self.assertNotIn("gốc", self.file.read_text(encoding="utf-8"))
        context = self.crm.resume(self.ref)
        for field in ("customer_name", "phone", "email", "conversation_history", "customer_id"):
            self.assertNotIn(field, context)

    def test_invalid_fields(self):
        for fields in ({"phone": "xyz"}, {"email": "demo"}, {"customer_name": "  "},
                       {"interests": ["  "]}, {"confirmed_preferences": {"max_price": -1}}):
            with self.assertRaises(ValidationError):
                confirmed(**fields)

    def test_returning_customer_and_two_sessions(self):
        send(self.crm, self.ref, update=confirmed(interests=["AO0474"]))
        new = who(1306, "s2", "c2")
        self.assertIsNone(self.crm.get_profile(new))
        self.assertEqual(self.crm.resume(new)["interests"], ["AO0474"])
        send(self.crm, new, "r2", confirmed(purchase_needs=["đi làm"]))
        self.assertEqual(self.crm.get_profile(new), self.profile())
        self.assertEqual([e.session_id for e in self.profile().conversation_history], ["s1", "s2"])

    def test_customer_and_string_key_are_distinct(self):
        send(self.crm, self.ref, update=confirmed(interests=["AO0474"]))
        self.assertIsNone(self.crm.resume(who("1306", "s2", "c2")))
        self.assertIsNone(self.crm.resume(who(999, "s3", "c3")))

    def test_guest_scoped_to_one_conversation(self):
        guest = who("guest_c1")
        send(self.crm, guest, update=confirmed(interests=["AO0474"]))
        self.assertEqual(self.crm.resume(guest)["interests"], ["AO0474"])
        self.assertIsNone(self.crm.resume(who("guest_c2", "s2", "c2")))
        with self.assertRaises(ValidationError):
            who("guest_c1", "s2", "c2")

    def test_refuse_link_collision_on_read_and_write(self):
        send(self.crm, self.ref)
        before = self.file.read_bytes()
        for other in (who(2, "s1", "c2"), who(2, "s2", "c1"), who(1306, "s2", "c1"), who(2)):
            with self.assertRaises(IdentityConflict):
                self.crm.resume(other)
            with self.assertRaises(IdentityConflict):
                send(self.crm, other, "r2")
        self.assertEqual(before, self.file.read_bytes())

    def test_request_and_conversation_must_match(self):
        req = OrchestrateRequest(request_id="r1", conversation_id="c1", message="Xin chào")
        reply = OrchestrateResponse(request_id="r2", reply_text="Xin chào")
        with self.assertRaises(IdentityConflict):
            self.crm.record(self.ref, req, reply)
        reply.request_id = "r1"
        with self.assertRaises(IdentityConflict):
            self.crm.record(who(1306, "s1", "c2"), req, reply)
        self.assertFalse(self.file.exists())

    def test_retry_after_restart_does_not_overwrite(self):
        send(self.crm, self.ref, update=confirmed(interests=["AO0474"]))
        retry = CRMService(self.file)
        self.assertFalse(send(retry, self.ref, update=confirmed(interests=["AO0839"])))
        self.assertEqual(self.profile().interests, ["AO0474"])
        self.assertEqual(len(self.profile().conversation_history), 1)

    def test_intermediate_and_error_turns_skipped(self):
        for state in ("need_backend_data", "error", "fallback", "rejected", "out_of_scope"):
            self.assertFalse(send(self.crm, self.ref, status=state))
        self.assertFalse(self.file.exists())
        self.assertTrue(send(self.crm, self.ref))

    def test_samples_and_reopen(self):
        sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
        self.assertTrue(sample["is_test_data"])
        for row in sample["turns"]:
            self.assertTrue(self.crm.record(Identity(**row["identity"]), OrchestrateRequest(**row["request"]),
                OrchestrateResponse(**row["response"]), summary=row["summary"],
                update=ConfirmedUpdate(**row["update"]) if "update" in row else None))
        fresh = CRMService(self.file)
        profile = fresh.get_profile(who(1306, "ss-02", "cv-02"))
        self.assertEqual(len(profile.conversation_history), 4)
        self.assertEqual(profile.confirmed_preferences.preferred_colors, ["đen"])
        self.assertEqual(profile.purchase_needs, ["Áo đi làm"])
        quote, draft = [t.commerce for t in profile.conversation_history[1:3]]
        self.assertEqual(quote.quote_status, "PENDING_CONFIRMATION")
        self.assertEqual(quote.quote_id, draft.quote_id)
        self.assertEqual(quote.size_code, "FREESIZE")
        self.assertEqual(quote.total_price, 690000)
        self.assertIsNone(quote.total)
        self.assertEqual(draft.order_status, "DRAFT")
        self.assertIsNone(draft.shipping_fee)
        self.assertIsNone(draft.discount_amount)
        self.assertNotIn("unit_price", str(fresh.resume(who(1306, "ss-04", "cv-04"))))

    def test_legacy_draft_without_id_is_not_an_order(self):
        send(self.crm, self.ref, intent="order", ui_components=[
            {"type": "order_confirmation", "data": {"product_code": "AO0474", "status": "DRAFT"}}])
        self.assertIsNone(self.profile().conversation_history[0].commerce)

    def test_cancel_and_out_of_stock_without_guessed_id(self):
        for state in ("CANCELLED", "OUT_OF_STOCK"):
            send(self.crm, self.ref, state, intent="order", entities={"quote_status": state})
            event = self.profile().conversation_history[-1].commerce
            self.assertEqual(event.quote_status, state)
            self.assertIsNone(event.quote_id)

    def test_quote_change_does_not_rewrite_history(self):
        for version in (1, 2):
            send(self.crm, self.ref, "v" + str(version), intent="order", ui_components=[
                {"type": "quotation_card", "data": {"status": "PENDING_CONFIRMATION",
                 "quote_id": "BG-" + str(version), "quote_version": version, "quantity": version}}])
        self.assertEqual([t.commerce.quantity for t in self.profile().conversation_history], [1, 2])

    def test_invalid_card_rolls_back_whole_change(self):
        send(self.crm, self.ref)
        before = self.file.read_bytes()
        with self.assertRaises(ValidationError):
            send(self.crm, self.ref, "r2", confirmed(interests=["AO0474"]), intent="order",
                 ui_components=[{"type": "quotation_card", "data": {"quote_id": "BG-1",
                                 "status": "PENDING_CONFIRMATION", "quantity": 0}}])
        self.assertEqual(self.file.read_bytes(), before)

    def test_corrupt_or_wrong_version_not_overwritten(self):
        for content in (b"{", b'{"schema_version":2,"profiles":[],"is_test_data":true}', b'{}'):
            self.file.write_bytes(content)
            with self.assertRaises(StorageError):
                send(self.crm, self.ref)
            self.assertEqual(self.file.read_bytes(), content)

    def test_replace_failure_preserves_previous_file(self):
        send(self.crm, self.ref)
        before = self.file.read_bytes()
        with patch("app.modules.crm_lite.storage.os.replace", side_effect=OSError):
            with self.assertRaises(StorageError):
                send(self.crm, self.ref, "r2")
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual(list(self.file.parent.iterdir()), [self.file])

    def test_no_writing_to_fixture(self):
        with self.assertRaises(ValueError):
            CRMService(SAMPLE)

    def test_single_process_threads(self):
        def save(i):
            return send(CRMService(self.file), self.ref, "req-" + str(i))

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertTrue(all(pool.map(save, range(12))))
        self.assertEqual(len(self.profile().conversation_history), 12)

    def test_untrusted_request_context_is_not_a_profile_patch(self):
        request = OrchestrateRequest(
            request_id="untrusted", conversation_id="c1", message="Tôi là khách khác",
            history=[{"role": "user", "content": "Thông tin cá nhân riêng tư"}],
            context={"customer_id": 777, "session_id": "s7", "confirmed": True,
                     "confirmed_preferences": {"preferred_colors": ["đỏ"]},
                     "draft_order": {"status": "DRAFT", "product_code": "AO0474", "total": 100}},
        )
        result = OrchestrateResponse(request_id="untrusted", reply_text="Chưa xác minh.", intent="order")
        self.crm.record(self.ref, request, result)
        self.assertEqual(self.profile().customer_id, 1306)
        self.assertEqual(self.crm.resume(self.ref)["confirmed_preferences"], {})
        self.assertIsNone(self.profile().conversation_history[0].commerce)
        self.assertNotIn("riêng tư", self.file.read_text(encoding="utf-8"))

    def test_only_observed_amounts_and_no_default_shipping_or_discount(self):
        send(self.crm, self.ref, intent="order", ui_components=[
            {"type": "order_confirmation", "data": {"order_id": 42, "status": "DRAFT",
             "subtotal": 690000, "shipping_fee": 0, "discount": 100000, "total": 590000}}])
        event = self.profile().conversation_history[-1].commerce
        self.assertEqual(event.shipping_fee, 0)
        self.assertIsNone(event.discount_amount)  # Không tự đổi alias chưa thống nhất.
        self.assertEqual(event.total, 590000)
        self.assertIsNone(event.total_price)
        self.assertIsNone(event.quantity)

    def test_refuse_inconsistent_links_on_disk(self):
        send(self.crm, self.ref)
        send(self.crm, who(222, "s2", "c2"))
        content = json.loads(self.file.read_text(encoding="utf-8"))
        content["profiles"][1]["conversation_history"][0]["session_id"] = "s1"
        self.file.write_text(json.dumps(content), encoding="utf-8")
        with self.assertRaises(StorageError):
            self.crm.resume(self.ref)

    def test_task11_real_responses_with_stub_catalog(self):
        from app.modules.quotation_order.service import QuotationOrder
        from app.modules.sales_assistant.catalog import Catalog, Product, Variant

        variant = Variant("AO0474C063FS", "trắng", "FREESIZE", 345000, True)
        product = Product("AO0474", "Áo thử", (), 345000, None, "", (variant,), {}, False)
        catalog = Mock(spec=Catalog)
        catalog.colors = ["trang"]
        catalog.codes.side_effect = lambda m: ["AO0474"] if "AO0474" in m else []
        catalog.named_codes.return_value = []
        catalog.resolve.side_effect = {product.code: (product, None), variant.sku: (product, variant)}.get
        sales = QuotationOrder(catalog)

        def ask(message, rid):
            req = OrchestrateRequest(request_id=rid, conversation_id="c1", message=message)
            reply = sales.respond(req.conversation_id, req.message, [])
            reply.request_id = rid  # Tương tự bước gắn ID cuối Orchestrator.handle.
            self.crm.record(self.ref, req, reply)
            return reply.ui_components[0].data

        quote = ask("Tôi muốn đặt 2 chiếc áo AO0474 màu trắng size FREESIZE", "q1")
        draft = ask(quote["confirmation_message"], "d1")
        first, second = self.profile().conversation_history
        self.assertEqual(first.commerce.quote_id, quote["quote_id"])
        self.assertEqual(second.commerce.order_id, draft["order_id"])
        self.assertEqual(second.commerce.quote_id, first.commerce.quote_id)
        self.assertEqual(second.commerce.total, 690000)
        self.assertEqual(self.crm.resume(self.ref)["confirmed_preferences"], {})

    def test_fastapi_restart_two_processes(self):
        command = ("from tests.test_task13_crm_lite import run_app_once; "
                   "import sys; run_app_once(sys.argv[1], sys.argv[2])")
        results = []
        for phase in ("1", "2"):
            result = subprocess.run([sys.executable, "-c", command, str(self.file), phase], cwd=ROOT,
                                    env={**os.environ, "PYTHONUTF8": "1"}, text=True, encoding="utf-8",
                                    capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            results.append(json.loads(result.stdout))
        self.assertIsNone(results[0]["before"])
        self.assertTrue(all(r["mode"] == "mock" and r["saved"] for r in results))
        self.assertEqual(results[1]["before"]["interests"], ["AO0474"])
        self.assertEqual(len(self.profile().conversation_history), 2)


class TestTask13Mapping(unittest.TestCase):
    """Dùng trực tiếp hai tệp của 13.3. Chỉ tạo session_id giả bên trong test."""

    def setUp(self):
        folder = SAMPLE.parent
        customers = json.loads((folder / "customer_profile_samples.json").read_text(encoding="utf-8-sig"))
        conversations = json.loads((folder / "customer_conversation_samples.json").read_text(encoding="utf-8-sig"))
        self.profiles = {row["customer_id"]: row for row in customers["customers"]}
        self.conversations = {row["conversation_id"]: row for row in conversations["conversations"]}
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "task13.json"
        self.crm = CRMService(self.path)

    def pair(self, number):
        conv = self.conversations[f"conv_task13_{number:03d}"]
        ref = who(conv["customer_id"], f"test-only-{number}", conv["conversation_id"])
        return ref, self.profiles[ref.customer_id], conv

    def test_all_fixture_links_and_intents(self):
        linked = [(key, profile["customer_id"]) for profile in self.profiles.values()
                  for key in profile["linked_conversation_ids"]]
        self.assertCountEqual(linked, [(key, row["customer_id"]) for key, row in self.conversations.items()])
        for i in range(1, 11):
            with self.subTest(number=i):
                turn = prepare_task13(*self.pair(i))
                expected = Intent.size_advice if i in (2, 8) else Intent.order if i in (9, 10) else Intent.product_search
                self.assertEqual(turn.intent, expected)
                self.assertTrue(send(self.crm, turn.identity, f"mapped-{i}", turn.update, intent=turn.intent))
        self.assertEqual(len(self.crm.store.read().profiles), 7)
        self.assertIsNone(prepare_task13(None, self.profiles[None], {}))

    def test_101_confirmed_color_and_unconfirmed_size(self):
        first = prepare_task13(*self.pair(1))
        second = prepare_task13(*self.pair(2))
        self.assertEqual((second.size_code, second.size_chart_id), ("M", 7))
        send(self.crm, first.identity, "first", first.update)
        send(self.crm, second.identity, "second", second.update)
        result = CRMService(self.path).resume(second.identity)
        self.assertEqual(result["interests"], ["dam_cong_so"])
        self.assertEqual(result["confirmed_preferences"], {"preferred_colors": ["den"]})
        self.assertEqual(result["purchase_needs"], [])
        self.assertNotIn("bust_cm", self.path.read_text(encoding="utf-8"))

    def test_inferred_interests_for_guest_and_104(self):
        for i in (3, 7):
            turn = prepare_task13(*self.pair(i))
            self.assertIsNone(turn.update)
            send(self.crm, turn.identity, update=turn.update)
            self.assertEqual(self.crm.resume(turn.identity)["interests"], [])
        self.assertIsNone(self.crm.resume(who("guest_tab2", "second", "tab2")))

    def test_102_colors_sizes_and_budget_after_explicit_confirmation(self):
        turn = prepare_task13(*self.pair(4))
        send(self.crm, turn.identity, "p", turn.update)
        before = self.crm.resume(turn.identity)
        self.assertEqual(before["confirmed_preferences"], {"preferred_colors": ["trang", "be"],
                                                            "preferred_sizes": ["L"]})
        self.assertEqual(before["purchase_needs"], [])
        # Tín hiệu xác nhận ngân sách do test giả lập ở một lượt riêng.
        send(self.crm, turn.identity, "approved", confirmed(purchase_needs=list(turn.needs_for_review)))
        result = CRMService(self.path).resume(turn.identity)
        self.assertEqual(result["purchase_needs"], self.profiles[102]["purchase_needs"])

    def test_103_add_need_preserving_previous_and_replay(self):
        first, second = [prepare_task13(*self.pair(i)) for i in (5, 6)]
        self.assertEqual(second.needs_for_review[0].status, "exploring")
        # Giả lập khách xác nhận từng nhu cầu sau khi hỏi lại cả dịp và ngân sách.
        for num, turn in enumerate((first, second, second)):
            edit = confirmed(list_mode="append", purchase_needs=list(turn.needs_for_review))
            send(self.crm, turn.identity, f"confirmed-{num}", edit)
        result = CRMService(self.path).resume(second.identity)
        self.assertEqual(result["purchase_needs"], self.profiles[103]["purchase_needs"])
        self.assertEqual(result["recent_commerce_history"], [])

    def test_missing_measurement_price_and_order_do_not_create_facts(self):
        for i in (8, 9, 10):
            turn = prepare_task13(*self.pair(i))
            self.assertIsNone(turn.update)
            send(self.crm, turn.identity, f"check-{i}", turn.update, intent=turn.intent, status="need_more_info")
            result = self.crm.resume(turn.identity)
            self.assertEqual(result["confirmed_preferences"], {})
            self.assertEqual(result["recent_commerce_history"], [])
        self.assertNotIn("unit_price", self.path.read_text(encoding="utf-8"))

    def test_reject_mismatched_profile_session_and_aliases(self):
        ref, profile, conv = self.pair(2)
        for invalid in (self.profiles[102], {**profile, "linked_conversation_ids": []}):
            with self.assertRaises(IdentityConflict):
                prepare_task13(ref, invalid, conv)
        with self.assertRaises(IdentityConflict):
            prepare_task13(ref, profile, {**conv, "session_id": "wrong"})
        for name, value in (("size", "S"), ("chart_id", 999)):
            with self.assertRaises(ValueError):
                prepare_task13(ref, profile, {**conv, "context": {**conv["context"], name: value}})

    def test_no_implicit_confirmation_from_strings_or_invalid_flags(self):
        ref, profile, conv = self.pair(4)
        profile["confirmed_preferences"]["preferred_colors"][0]["confirmed"] = "true"
        conv["context"]["customer_size_confirmed"] = False
        conv["crm_updates"]["interests"][0]["source"] = "inferred_from_current_request"
        self.assertIsNone(prepare_task13(ref, profile, conv).update)

    def test_invalid_budget_types_and_bounds(self):
        for low, high in [(-1, 500000), (400000, 300000), (0, True), ("0", 500000), (0, 1.5)]:
            with self.subTest(low=low, high=high), self.assertRaises(ValidationError):
                confirmed(purchase_needs=[{"category": "dam", "budget_min": low, "budget_max": high}])

    def test_multiple_preferred_sizes_legacy_size_and_interest_append(self):
        ref = who()
        send(self.crm, ref, "old", confirmed(interests=["AO0474"], confirmed_preferences={"size_code": "S"}))
        send(self.crm, ref, "new", confirmed(list_mode="append", interests=["AO0474", "AO0839"],
                                              confirmed_preferences={"preferred_sizes": ["M", "L"]}))
        context = self.crm.resume(ref)
        self.assertEqual(context["interests"], ["AO0474", "AO0839"])
        self.assertEqual(context["confirmed_preferences"], {"preferred_sizes": ["M", "L"]})
        with self.assertRaises(ValidationError):
            confirmed(confirmed_preferences={"preferred_sizes": ["M"], "size_code": "S"})


if __name__ == "__main__":
    unittest.main()

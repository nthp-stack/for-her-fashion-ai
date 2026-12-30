"""Cơ chế xử lý yêu cầu AI (Task 8).

Luồng: che PII → NLU (ý định + thực thể) → chặn tiêm lệnh / ngoài phạm vi → kiểm tra thông tin
bắt buộc → kiểm tra dữ liệu xác thực → sinh câu trả lời (mock: câu mẫu, live: LLM) →
kiểm duyệt đầu ra → dự phòng nếu LLM lỗi hoặc đầu ra vi phạm.

Nguyên tắc: AI không tự quyết giá, tồn kho, size, chính sách. Khi thiếu dữ liệu xác thực,
AI trả status=need_backend_data kèm tool_calls để NestJS gọi Rule Engine/DB rồi gọi lại
endpoint với context đã bổ sung.
"""
from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass, replace

from app import guard
from app.config import Settings
from app.llm import LLMClient, LLMContextTooLong, LLMUnavailable
from app.modules.conversation_context import ConversationContextStore
from app.modules.quotation_order.service import QUOTATION_FIXTURE, QuotationOrder
from app.modules.sales_assistant.catalog import Catalog
from app.modules.sales_assistant import prompt as sales_prompt
from app.modules.sales_assistant.service import OCCASION_NOTE, SalesAssistant, search_reply
from app.nlu import analyze, extract_entities, normalize
from app.nlu_sales import expand
from app.pii import PIIMasker, RegexPIIMasker, mask_obj
from app.prompts import PROMPT_VERSION, build_system, compact_verified
from app.sanitize import sanitize
from app.tokens import fit_messages
from app.prompts import templates as T
from app.schemas import (ErrorInfo, Intent, OrchestrateRequest, OrchestrateResponse, RequestContext,
                      ResponseMeta, Status, ToolCall, UIComponent)
from app.modules.crm_lite import CRMService, Identity, IdentityConflict, StorageError

log = logging.getLogger("ai_service.pipeline")

MEASURE_KEYS = ("chest", "waist", "hip")
NO_LLM_INTENTS = {Intent.greeting, Intent.out_of_scope, Intent.prompt_injection}


@dataclass
class Plan:
    """Kết quả bước kiểm tra: hoặc trả lời ngay (final), hoặc cần sinh câu trả lời từ dữ liệu xác thực."""
    final: OrchestrateResponse | None = None
    verified: dict | None = None
    template_reply: str = ""
    ui: list[UIComponent] | None = None
    tools_used: list[str] | None = None


class Orchestrator:
    def __init__(self, settings: Settings, llm: LLMClient, masker: PIIMasker | None = None,
                 sales: SalesAssistant | None = None,
                 crm_service: CRMService | None = None):
        self.s = settings
        self.llm = llm
        self.masker = masker if masker is not None else RegexPIIMasker()
        self.sales = sales
        self.crm_service = crm_service
        self.quotation = QuotationOrder(Catalog(QUOTATION_FIXTURE)) if sales is not None else None
        self.conversation_context = ConversationContextStore()

    # ------------------------------------------------------------ public ---
    async def handle(self, req: OrchestrateRequest) -> OrchestrateResponse:
        crm_identity = None
        crm_context = None
        if self.crm_service is not None:
            try:
                crm_identity = Identity(
                    customer_id=f"guest_{req.conversation_id}",
                    session_id=req.conversation_id,
                    conversation_id=req.conversation_id,
                )
                crm_context = await asyncio.to_thread(self.crm_service.resume, crm_identity)
            except (IdentityConflict, StorageError, ValueError) as exc:
                log.warning("crm_resume_skipped reason=%s", type(exc).__name__)
                crm_identity = None
                crm_context = None

        clean, flags = sanitize(req.message)
        message = self.masker.mask(clean)
        history = []
        for t in req.history:
            h_clean, h_flags = sanitize(t.content)
            flags += [f"history_{f}" for f in h_flags]
            history.append({"role": t.role, "content": self.masker.mask(h_clean)})
        nlu = analyze(message, [h["content"] for h in history if h["role"] == "user"])
        if "model_control_tokens" in flags:  # chèn token điều khiển mô hình = tiêm lệnh
            nlu.intent = Intent.prompt_injection
        ctx = req.context
        current_entities, _ = extract_entities(message)
        clear_selection = nlu.action == "cancel" and "chua muon dat" not in expand(normalize(message))
        prev_state = self.conversation_context.get(req.conversation_id)
        if (
            prev_state is not None
            and prev_state.current_intent == Intent.order
            and nlu.intent == Intent.size_advice
            and nlu.action == "new"
            and "tu van size" in normalize(message)
        ):
            self.conversation_context.clear(req.conversation_id)
        resolution = self.conversation_context.resolve(
            req.conversation_id,
            intent=nlu.intent,
            action=nlu.action,
            nlu_entities=({**nlu.entities, "quantity": nlu.history_quantity}
                          if nlu.history_quantity is not None else nlu.entities),
            current_entities=current_entities,
            invalid_fields=nlu.invalid,
            quantity_delta=nlu.quantity_delta,
            stated_quantity=nlu.stated_quantity,
            clear_selection=clear_selection,
        )
        nlu.intent = resolution.intent
        ent = resolution.entities
        invalid = resolution.invalid_fields
        if ctx.product and not clear_selection and "product_code" not in ent and "product_code" not in invalid:
            ent["product_code"] = ctx.product.code

        resp = None
        active = bool(message) and nlu.intent not in NO_LLM_INTENTS
        previous = resolution.previous
        if active and nlu.action == "discount_request":
            requested = nlu.requested_discount_percent
            resp = OrchestrateResponse(
                reply_text="Em chưa có chính sách giảm giá đã xác nhận. Chị liên hệ nhân viên để kiểm tra ưu đãi nhé.",
                intent=Intent.policy_faq, status=Status.need_backend_data, handoff=True,
                entities={"requested_discount_percent": requested} if requested is not None else {},
            )
        elif active and self.quotation and nlu.action != "compare" and not (
            nlu.intent == Intent.size_advice and nlu.action == "new" and "tu van size" in normalize(message)
        ):
            # A cancelled or revised session must not recover superseded client selections.
            replay = [] if previous else history
            resp = self.quotation.respond(
                req.conversation_id, message, replay,
                nlu=replace(nlu, entities=current_entities), selection=ent if previous else current_entities,
            )
            if resp and resp.entities.get("quote_status") == "CANCELLED":
                clear_selection = "chua muon dat" not in expand(normalize(message))

        if resp is None and resolution.missing_quantity_baseline and active:
            resp = OrchestrateResponse(
                reply_text="Chị cho em biết số lượng hiện tại trước khi điều chỉnh nhé.",
                intent=nlu.intent, status=Status.need_more_info, entities=ent,
                missing_fields=["quantity"],
            )
        if resp is None and active and nlu.action in {"update", "follow_up", "select", "compare"}:
            missing = [key for key in nlu.clarify if key in invalid or key not in ent]
            if "product_code" in ent and nlu.action != "compare":
                missing = [key for key in missing if key not in {"target", "conversation"}]
            if "color" in nlu.clarify and "color" not in current_entities and nlu.action == "update":
                ent.pop("color", None)
                if "color" not in missing:
                    missing.append("color")
            if missing:
                resp = OrchestrateResponse(
                    reply_text=replace(nlu, clarify=missing).clarification,
                    intent=nlu.intent, status=Status.need_more_info, entities=ent, missing_fields=missing,
                )
            elif nlu.action in {"update", "follow_up"} and ent.get("product_code") and (
                nlu.action == "update" or "tiep tuc" in normalize(message)
            ):
                resp = OrchestrateResponse(
                    reply_text=f"Em đang ghi nhận lựa chọn {ent['product_code']}. Chị muốn em kiểm tra báo giá không ạ?",
                    intent=Intent.product_info, status=Status.need_more_info, entities=ent,
                    missing_fields=["quote_request"],
                )

        if resp is None and self.sales and active:
            if not ctx.has_verified_data():
                resp = self.sales.respond(message, history, nlu.intent, ent, invalid)
            if resp is None and self.quotation and nlu.intent == Intent.order:
                # Never fall through to the legacy propose_draft_order tool in fixture mode.
                resp = OrchestrateResponse(
                    reply_text="Chị gửi yêu cầu báo giá và xác nhận báo giá mới nhất để tạo đơn nháp ạ.",
                    intent=Intent.order, status=Status.need_more_info, entities=ent,
                )
        if resp is not None:
            nlu.intent = resp.intent
            ent = resp.entities
            if self.llm.is_live and resp.intent == Intent.product_search and len(resp.ui_components) > 1:
                await self._rank_sales_results(resp, message)
        if resp is None:
            plan = self._plan(nlu.intent, ent, invalid, ctx, message) if message else Plan(
                final=self._resp(T.CLARIFY, Status.need_more_info, missing=["query"]))
            resp = plan.final
            if resp is None:
                resp = await self._generate(nlu.intent, ent, plan, history, message, crm_context)
        resp.request_id = req.request_id
        resp.intent = nlu.intent
        resp.entities = ent
        if resp.meta is None:
            resp.meta = self._meta()
        resp.meta.sanitized = sorted(set(flags))
        if active and not (nlu.action in {"confirm_request", "clarify_confirmation"} and not ent):
            saved = dict(ent)
            if resp.intent == Intent.order and previous:
                saved = {**{k: v for k, v in previous.entities.items()
                            if k not in {"product_code", "size", "quantity", "color"}}, **saved}
            if ent.get("quote_status") == "CANCELLED" and not clear_selection:
                saved = resolution.entities
            self.conversation_context.record(
                req.conversation_id, intent=resp.intent, action=nlu.action, entities=saved, response=resp,
                clear_selection=clear_selection,
            )
        if self.crm_service is not None and crm_identity is not None:
            try:
                await asyncio.to_thread(
                    self.crm_service.record, crm_identity, req, resp
                )
            except (IdentityConflict, StorageError, ValueError) as exc:
                log.warning("crm_record_skipped reason=%s", type(exc).__name__)
        return resp

    async def _rank_sales_results(self, response: OrchestrateResponse, message: str) -> None:
        cards = response.ui_components
        payload = sales_prompt.ranking_input(message, cards)
        trim = fit_messages(sales_prompt.SYSTEM_PROMPT, [], {"role": "user", "content": payload},
                            self.s.llm_max_input_tokens)
        if not trim.within_budget:
            response.meta = self._meta(fallback_reason="sales_ranking_token_budget", trim=trim)
        else:
            try:
                result = await self.llm.complete(trim.messages)
            except LLMUnavailable as exc:
                response.meta = self._meta(llm_called=True, fallback_reason=exc.code.lower(), trim=trim)
            else:
                ranked = sales_prompt.validate_ranking(result.text, cards)
                reason = None if ranked else "invalid_sales_ranking"
                response.meta = self._meta(llm_called=True, tokens=result.tokens, fallback_reason=reason,
                                           trim=trim, provider=result.provider)
                if ranked:
                    response.ui_components = ranked
                    response.reply_text = search_reply(ranked, response.reply_text.endswith(OCCASION_NOTE))
        response.meta.prompt_version = sales_prompt.PROMPT_VERSION

    # -------------------------------------------------------------- plan ---
    def _plan(self, intent: Intent, ent: dict, invalid: list[str], ctx: RequestContext, message: str) -> Plan:
        if intent == Intent.prompt_injection:
            return Plan(final=self._resp(T.REJECTED, Status.rejected))
        if intent == Intent.out_of_scope:
            return Plan(final=self._resp(T.OUT_OF_SCOPE, Status.out_of_scope, ui=[self._quick_replies()]))
        if intent == Intent.greeting:
            return Plan(final=self._resp(T.GREETING, Status.success, ui=[self._quick_replies()]))
        if intent == Intent.unknown and not self.llm.is_live:
            return Plan(final=self._resp(T.CLARIFY, Status.need_more_info, missing=["query"],
                                         ui=[self._quick_replies()]))
        handler = {
            Intent.size_advice: self._plan_size,
            Intent.product_info: self._plan_product,
            Intent.product_search: self._plan_search,
            Intent.order: self._plan_order,
            Intent.policy_faq: self._plan_policy,
        }.get(intent)
        if handler is None:  # unknown ở chế độ live → để LLM hỏi lại, vẫn bị guard kiểm duyệt
            return Plan(verified={}, template_reply=T.CLARIFY, ui=[self._quick_replies()], tools_used=[])
        return handler(ent, invalid, ctx, message)

    def _plan_size(self, ent, invalid, ctx, message) -> Plan:
        missing = [f for f in ("product_code", "height", "weight") if f not in ent]
        if not any(k in ent for k in MEASURE_KEYS):
            missing.append("body_measurement")
        bad = [f for f in invalid if f in ent]
        if missing or bad:
            prefill = {k: ent[k] for k in ("product_code", "height", "weight", *MEASURE_KEYS) if k in ent}
            form = UIComponent(type="measurement_form",
                               data={"missing_fields": missing, "invalid_fields": bad, "prefill": prefill})
            return Plan(final=self._resp(T.ask_missing("size_advice", missing, bad), Status.need_more_info,
                                         missing=missing + bad, ui=[form]))
        rec = ctx.size_recommendation
        if rec is None or rec.product_code.upper() != ent["product_code"].upper():
            params = {"product_code": ent["product_code"],
                      "measurements": {k: ent[k] for k in ("height", "weight", *MEASURE_KEYS) if k in ent}}
            return self._need_tool("get_size_recommendation", params)
        product = ctx.product.model_dump() if ctx.product else None
        r = rec.model_dump()
        ui = [UIComponent(type="size_result", data={**r, "show_size_chart": True})]
        if product:
            ui.append(UIComponent(type="product_card", data=product))
        handoff = not rec.recommended_size
        if handoff:
            ui.append(self._handoff_button())
        verified = {"size_recommendation": r, "product": product,
                    "customer_measurements": {k: ent[k] for k in ("height", "weight", *MEASURE_KEYS) if k in ent}}
        plan = Plan(verified=verified, template_reply=T.size_answer(r, product, ent), ui=ui,
                    tools_used=["get_size_recommendation"])
        if handoff:  # ngoài bảng size → trả lời xác định, không cần LLM
            plan.final = self._resp(plan.template_reply, Status.success, ui=ui, handoff=True,
                                    tools=plan.tools_used)
        return plan

    def _plan_product(self, ent, invalid, ctx, message) -> Plan:
        if "product_code" not in ent:
            return Plan(final=self._resp(T.ask_missing("product_info", ["product_code"]), Status.need_more_info,
                                         missing=["product_code"]))
        p = ctx.product
        if p is None or p.code.upper() != ent["product_code"].upper():
            return self._need_tool("get_product_info", {"product_code": ent["product_code"]})
        d = p.model_dump()
        return Plan(verified={"product": d}, template_reply=T.product_answer(d),
                    ui=[UIComponent(type="product_card", data=d)], tools_used=["get_product_info"])

    def _plan_search(self, ent, invalid, ctx, message) -> Plan:
        if not ctx.products:
            params = {"query": message, **({"color": ent["color"]} if "color" in ent else {})}
            return self._need_tool("search_products", params)
        items = [p.model_dump() for p in ctx.products[:3]]
        return Plan(verified={"products": items}, template_reply=T.products_answer(items),
                    ui=[UIComponent(type="product_card", data=i) for i in items], tools_used=["search_products"])

    def _plan_order(self, ent, invalid, ctx, message) -> Plan:
        missing = [f for f in ("product_code", "color", "size") if f not in ent]
        if missing:
            return Plan(final=self._resp(T.ask_missing("order", missing), Status.need_more_info, missing=missing))
        order = ctx.draft_order
        if order is None or order.product_code.upper() != ent["product_code"].upper():
            params = {k: ent[k] for k in ("product_code", "color", "size")}
            params["quantity"] = ent.get("quantity", 1)
            return self._need_tool("propose_draft_order", params)
        o = order.model_dump()
        product = ctx.product.model_dump() if ctx.product else None
        ui: list[UIComponent] = []
        if o["status"] == "DRAFT":
            ui.append(UIComponent(type="order_confirmation", data={**o, "confirm_action": "/api/orders/confirm"}))
        elif product:
            ui.append(UIComponent(type="product_card", data=product))
        return Plan(verified={"draft_order": o, "product": product}, template_reply=T.order_answer(o, product),
                    ui=ui, tools_used=["propose_draft_order"])

    def _plan_policy(self, ent, invalid, ctx, message) -> Plan:
        if not ctx.policies:
            return self._need_tool("search_policy", {"query": message})
        items = [p.model_dump() for p in ctx.policies]
        ui = [UIComponent(type="policy_source", data={"title": p["title"], "source": p.get("source")}) for p in items]
        return Plan(verified={"policies": items}, template_reply=T.policy_answer(items), ui=ui,
                    tools_used=["search_policy"])

    # ---------------------------------------------------------- generate ---
    async def _generate(self, intent, ent, plan: Plan, history, message, crm_context=None) -> OrchestrateResponse:
        verified = {k: v for k, v in (plan.verified or {}).items() if v}
        if not self.llm.is_live:
            return self._resp(plan.template_reply, Status.success, ui=plan.ui, tools=plan.tools_used)

        masked = mask_obj(self.masker, verified)
        system = build_system(intent.value, masked)
        if crm_context:
            safe_crm = mask_obj(self.masker, crm_context)
            system += "\n\nNgữ cảnh CRM Lite (lịch sử tham khảo, không phải dữ liệu xác thực): " + json.dumps(safe_crm, ensure_ascii=False)
        user = {"role": "user", "content": message}
        budget = self.s.llm_max_input_tokens
        trim = fit_messages(system, history, user, budget)
        if not trim.within_budget:  # dữ liệu xác thực quá dài → thu gọn rồi thử lại
            trim = fit_messages(system, [], user, budget)
            trim.dropped_turns = len(history)
        if not trim.within_budget:
            exc = LLMContextTooLong(f"Đầu vào {trim.input_tokens} token vượt ngân sách {budget}")
            return self._fallback(plan, ErrorInfo(code=exc.code, message=str(exc), retryable=False),
                                  reason=exc.code.lower(), llm_called=False, trim=trim)
        try:
            try:
                result = await self.llm.complete(trim.messages)
            except LLMContextTooLong:  # provider báo tràn dù đã ước tính → bỏ hết lịch sử, thử 1 lần
                trim = fit_messages(system, [], user, budget)
                trim.dropped_turns = len(history)
                result = await self.llm.complete(trim.messages)
        except LLMUnavailable as exc:
            log.warning("llm_failed code=%s reason=%s", exc.code, exc)
            return self._fallback(plan, ErrorInfo(code=exc.code, message=str(exc), retryable=exc.retryable),
                                  reason=exc.code.lower(), llm_called=True, trim=trim)
        reply = self.masker.mask(result.text)
        if self.s.output_guard_enabled:
            issues = guard.check_output(reply, verified)
            if issues:
                log.warning("output_guard_blocked issues=%s", issues)
                return self._fallback(plan, None, reason="output_guard:" + ",".join(issues),
                                      llm_called=True, tokens=result.tokens, trim=trim,
                                      provider=result.provider)
        resp = self._resp(reply, Status.success, ui=plan.ui, tools=plan.tools_used)
        resp.meta = self._meta(llm_called=True, tokens=result.tokens, trim=trim, provider=result.provider)
        return resp

    def _fallback(self, plan: Plan, error: ErrorInfo | None, reason: str, llm_called: bool,
                  tokens: int | None = None, trim=None, provider: str | None = None) -> OrchestrateResponse:
        """Dự phòng: dùng câu mẫu từ dữ liệu xác thực; nếu không có thì chuyển nhân viên."""
        if plan.template_reply:
            ui = list(plan.ui or [])
            if self.s.handoff_enabled and error is not None:
                ui.append(self._handoff_button())  # LLM lỗi: vẫn trả lời đúng dữ liệu, cho khách chọn gặp nhân viên
            resp = self._resp(plan.template_reply, Status.fallback, ui=ui, tools=plan.tools_used)
        else:
            handoff = self.s.handoff_enabled
            resp = self._resp(T.HANDOFF if handoff else T.NO_VERIFIED_INFO, Status.fallback,
                              ui=[self._handoff_button()] if handoff else [], handoff=handoff)
        resp.error = error
        resp.meta = self._meta(llm_called=llm_called, tokens=tokens, fallback_reason=reason, trim=trim,
                               provider=provider)
        return resp

    # ----------------------------------------------------------- helpers ---
    def _need_tool(self, name: str, params: dict) -> Plan:
        reply = T.CHECKING[name].format(product_code=params.get("product_code", ""))
        return Plan(final=self._resp(reply, Status.need_backend_data,
                                     tool_calls=[ToolCall(name=name, parameters=params)]))

    def _resp(self, text, status, *, ui=None, missing=None, tool_calls=None, handoff=False, tools=None):
        return OrchestrateResponse(reply_text=text, status=status, ui_components=list(ui or []),
                                   missing_fields=list(missing or []), tool_calls=list(tool_calls or []),
                                   handoff=handoff, tools_used=list(tools or []))

    def _meta(self, llm_called=False, tokens=None, fallback_reason=None, trim=None, provider=None) -> ResponseMeta:
        return ResponseMeta(mode=self.s.llm_mode, prompt_version=PROMPT_VERSION, llm_called=llm_called,
                            tokens=0 if not self.llm.is_live else tokens, fallback_reason=fallback_reason,
                            provider=provider, input_tokens=trim.input_tokens if trim else None,
                            history_trimmed=trim.dropped_turns if trim else 0)

    @staticmethod
    def _quick_replies() -> UIComponent:
        return UIComponent(type="quick_replies",
                           data={"options": ["Tư vấn size", "Xem mẫu mới", "Chính sách đổi trả", "Phí vận chuyển"]})

    @staticmethod
    def _handoff_button() -> UIComponent:
        return UIComponent(type="handoff_button", data={"label": "Liên hệ nhân viên"})












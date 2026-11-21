"""Cơ chế xử lý yêu cầu AI (Task 8).

Luồng: che PII → NLU (ý định + thực thể) → chặn tiêm lệnh / ngoài phạm vi → kiểm tra thông tin
bắt buộc → kiểm tra dữ liệu xác thực → sinh câu trả lời (mock: câu mẫu, live: LLM) →
kiểm duyệt đầu ra → dự phòng nếu LLM lỗi hoặc đầu ra vi phạm.

Nguyên tắc: AI không tự quyết giá, tồn kho, size, chính sách. Khi thiếu dữ liệu xác thực,
AI trả status=need_backend_data kèm tool_calls để NestJS gọi Rule Engine/DB rồi gọi lại
endpoint với context đã bổ sung.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from . import guard
from .config import Settings
from .llm import LLMClient, LLMError
from .nlu import analyze
from .pii import mask_pii
from .prompts import PROMPT_VERSION, build_messages
from .prompts import templates as T
from .schemas import (ErrorInfo, Intent, OrchestrateRequest, OrchestrateResponse, RequestContext,
                      ResponseMeta, Status, ToolCall, UIComponent)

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
    def __init__(self, settings: Settings, llm: LLMClient):
        self.s = settings
        self.llm = llm

    # ------------------------------------------------------------ public ---
    async def handle(self, req: OrchestrateRequest) -> OrchestrateResponse:
        message = mask_pii(req.message)
        history = [{"role": t.role, "content": mask_pii(t.content)} for t in req.history]
        nlu = analyze(message, [h["content"] for h in history if h["role"] == "user"])
        ctx = req.context
        ent = dict(nlu.entities)
        if ctx.product and "product_code" not in ent:
            ent["product_code"] = ctx.product.code

        plan = self._plan(nlu.intent, ent, nlu.invalid, ctx, message)
        if plan.final is not None:
            resp = plan.final
        else:
            resp = await self._generate(nlu.intent, ent, plan, history, message)
        resp.request_id = req.request_id
        resp.intent = nlu.intent
        resp.entities = ent
        if resp.meta is None:
            resp.meta = self._meta()
        return resp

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
    async def _generate(self, intent, ent, plan: Plan, history, message) -> OrchestrateResponse:
        verified = {k: v for k, v in (plan.verified or {}).items() if v}
        if not self.llm.is_live:
            return self._resp(plan.template_reply, Status.success, ui=plan.ui, tools=plan.tools_used)

        messages = build_messages(intent.value, _mask_obj(verified), history, message)
        try:
            result = await self.llm.complete(messages)
        except LLMError as exc:
            log.warning("llm_failed code=%s reason=%s", exc.code, exc)
            return self._fallback(plan, ErrorInfo(code=exc.code, message=str(exc), retryable=exc.retryable),
                                  reason=exc.code.lower(), llm_called=True)
        reply = mask_pii(result.text)
        if self.s.output_guard_enabled:
            issues = guard.check_output(reply, verified)
            if issues:
                log.warning("output_guard_blocked issues=%s", issues)
                return self._fallback(plan, None, reason="output_guard:" + ",".join(issues),
                                      llm_called=True, tokens=result.total_tokens)
        resp = self._resp(reply, Status.success, ui=plan.ui, tools=plan.tools_used)
        resp.meta = self._meta(llm_called=True, tokens=result.total_tokens)
        return resp

    def _fallback(self, plan: Plan, error: ErrorInfo | None, reason: str, llm_called: bool,
                  tokens: int | None = None) -> OrchestrateResponse:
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
        resp.meta = self._meta(llm_called=llm_called, tokens=tokens, fallback_reason=reason)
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

    def _meta(self, llm_called=False, tokens=None, fallback_reason=None) -> ResponseMeta:
        return ResponseMeta(mode=self.s.llm_mode, prompt_version=PROMPT_VERSION, llm_called=llm_called,
                            tokens=0 if not self.llm.is_live else tokens, fallback_reason=fallback_reason)

    @staticmethod
    def _quick_replies() -> UIComponent:
        return UIComponent(type="quick_replies",
                           data={"options": ["Tư vấn size", "Xem mẫu mới", "Chính sách đổi trả", "Phí vận chuyển"]})

    @staticmethod
    def _handoff_button() -> UIComponent:
        return UIComponent(type="handoff_button", data={"label": "Liên hệ nhân viên"})


def _mask_obj(obj):
    if isinstance(obj, str):
        return mask_pii(obj)
    if isinstance(obj, dict):
        return {k: _mask_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_mask_obj(v) for v in obj]
    return obj

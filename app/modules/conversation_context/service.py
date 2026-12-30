"""Temporary, process-local context for an active AI conversation."""

from __future__ import annotations

from collections import OrderedDict
from copy import deepcopy
from dataclasses import dataclass, field
from threading import RLock
from typing import Any

from app.schemas import Intent, OrchestrateResponse, Status

_CONTEXT_FIELDS = frozenset({
    "product_code", "color", "size", "quantity",
    "height", "weight", "chest", "waist", "hip",
    "budget_min", "budget_max",
})
_SELECTION_FIELDS = frozenset({"product_code", "color", "size", "quantity"})
_SALES_INTENTS = frozenset({
    Intent.product_info, Intent.product_search, Intent.size_advice, Intent.order,
})
_RESUME_ACTIONS = frozenset({
    "follow_up", "update", "quote", "select", "confirm_request", "clarify_confirmation", "defer",
})
_MAX_QUANTITY = 999_999_999


@dataclass
class ConversationContext:
    """Session-only customer selections; this is not a CRM profile."""

    entities: dict[str, Any] = field(default_factory=dict)
    recent_product_codes: list[str] = field(default_factory=list)
    current_intent: Intent = Intent.unknown
    missing_fields: list[str] = field(default_factory=list)
    status: Status = Status.success
    stage: str = "new"


@dataclass
class ContextResolution:
    intent: Intent
    entities: dict[str, Any]
    invalid_fields: list[str]
    missing_quantity_baseline: bool = False
    previous: ConversationContext | None = None


class ConversationContextStore:
    """Bounded in-memory context store isolated by conversation ID."""

    def __init__(self, max_conversations: int = 1024):
        if max_conversations < 1:
            raise ValueError("max_conversations must be positive")
        self.max_conversations = max_conversations
        self._states: OrderedDict[str, ConversationContext] = OrderedDict()
        self._lock = RLock()

    def clear(self, conversation_id: str) -> None:
        with self._lock:
            self._states.pop(conversation_id, None)

    def get(self, conversation_id: str) -> ConversationContext | None:
        with self._lock:
            state = self._states.get(conversation_id)
            if state is None:
                return None
            self._states.move_to_end(conversation_id)
            return deepcopy(state)

    def resolve(
        self,
        conversation_id: str,
        *,
        intent: Intent,
        action: str,
        nlu_entities: dict[str, Any],
        current_entities: dict[str, Any],
        invalid_fields: list[str],
        quantity_delta: int | None = None,
        stated_quantity: int | None = None,
        clear_selection: bool = False,
    ) -> ContextResolution:
        state = self.get(conversation_id)
        current = self._filter(current_entities)
        history = self._filter(nlu_entities)
        invalid = list(dict.fromkeys(invalid_fields))
        if (
            state and action != "cancel" and intent == Intent.unknown
            and state.current_intent in _SALES_INTENTS
            and (action in _RESUME_ACTIONS or state.missing_fields)
        ):
            intent = state.current_intent

        if clear_selection:
            base = self._filter(state.entities if state else nlu_entities)
            base = {key: value for key, value in base.items() if key not in _SELECTION_FIELDS}
        elif state and (action == "cancel" or self._should_resume(state, intent, action)):
            # A removed field must stay removed even if the client replays older turns.
            base = state.entities.copy()
        elif state:
            base = {}
        else:
            base = history.copy()

        old_product = state.entities.get("product_code") if state else None
        new_product = current.get("product_code")
        if new_product and old_product and new_product != old_product:
            for key in ("color", "size", "quantity"):
                base.pop(key, None)

        if action not in {"defer", "cancel"}:
            if current.keys() & {"budget_min", "budget_max"}:
                self._remove_invalid(base, ["budget"])
            base.update(current)
        self._remove_invalid(base, invalid)
        if "product_code" in invalid:
            for key in _SELECTION_FIELDS:
                base.pop(key, None)

        unresolved_delta = False
        if quantity_delta is not None and not clear_selection:
            baseline = state.entities.get("quantity") if state else history.get("quantity")
            if new_product and old_product and new_product != old_product:
                baseline = None
            elif baseline is None:
                baseline = stated_quantity
            elif stated_quantity is not None and stated_quantity != baseline:
                baseline = None
            updated_quantity = baseline + quantity_delta if baseline is not None else None
            if updated_quantity is None or not 1 <= updated_quantity <= _MAX_QUANTITY:
                base.pop("quantity", None)
                if "quantity" not in invalid:
                    invalid.append("quantity")
                unresolved_delta = True
            else:
                base["quantity"] = updated_quantity
                invalid = [field for field in invalid if field != "quantity"]

        if "quantity" in invalid:
            base.pop("quantity", None)
        return ContextResolution(intent, self._filter(base), invalid, unresolved_delta, state)

    def record(
        self,
        conversation_id: str,
        *,
        intent: Intent,
        action: str,
        entities: dict[str, Any],
        response: OrchestrateResponse,
        clear_selection: bool = False,
    ) -> None:
        with self._lock:
            previous = self._states.get(conversation_id)
            workflow_turn = intent in _SALES_INTENTS or action in _RESUME_ACTIONS or action == "cancel"
            if not workflow_turn:
                return
            state = deepcopy(previous) if previous else ConversationContext()

            if clear_selection:
                state.entities = {
                    key: value for key, value in state.entities.items()
                    if key not in _SELECTION_FIELDS
                }
            elif action not in {"compare", "discount_request"}:
                state.entities = self._filter(entities)

            if clear_selection:
                state.current_intent = Intent.unknown
            elif intent in _SALES_INTENTS and action not in {"compare", "discount_request"}:
                state.current_intent = intent
            if intent == Intent.product_search:
                codes = [
                    component.data.get("code")
                    for component in response.ui_components
                    if component.type == "product_card"
                    and isinstance(component.data.get("code"), str)
                    and component.data.get("code").strip()
                ]
                state.recent_product_codes = list(dict.fromkeys(
                    code.strip().upper() for code in codes
                ))[:3]


            state.missing_fields = list(response.missing_fields)
            state.status = response.status
            state.stage = self._stage(intent, response, clear_selection)
            self._states[conversation_id] = state
            self._states.move_to_end(conversation_id)
            while len(self._states) > self.max_conversations:
                self._states.popitem(last=False)

    @staticmethod
    def _filter(entities: dict[str, Any]) -> dict[str, Any]:
        return {key: value for key, value in entities.items() if key in _CONTEXT_FIELDS}

    @staticmethod
    def _remove_invalid(entities: dict, invalid_fields: list[str]) -> None:
        for field in invalid_fields:
            if field == "budget":
                entities.pop("budget_min", None)
                entities.pop("budget_max", None)
            else:
                entities.pop(field, None)

    @staticmethod
    def _should_resume(state: ConversationContext, intent: Intent, action: str) -> bool:
        return action in _RESUME_ACTIONS or (
            intent in _SALES_INTENTS and state.current_intent in _SALES_INTENTS
        )

    @staticmethod
    def _stage(intent: Intent, response: OrchestrateResponse, clear_selection: bool) -> str:
        if clear_selection:
            return "cancelled"
        if any(component.type == "quotation_card" for component in response.ui_components):
            return "quotation"
        if any(component.type == "order_confirmation" for component in response.ui_components):
            return "draft_order"
        if response.status == Status.need_more_info:
            return "collecting_information"
        if response.status == Status.need_backend_data:
            return "waiting_for_backend"
        return intent.value

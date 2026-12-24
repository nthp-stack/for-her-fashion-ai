"""Dịch vụ đồng bộ, chỉ dùng với định danh do phía tích hợp xác minh."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from app.pii import RegexPIIMasker, mask_obj
from app.sanitize import sanitize
from app.schemas import OrchestrateRequest, OrchestrateResponse, Status

from .adapter import commerce_event
from .models import ConfirmedUpdate, Identity, Interaction, Profile
from .storage import DEFAULT_PATH, IdentityConflict, JsonStore


def _apply(profile: Profile, changes: ConfirmedUpdate) -> list[str]:
    # Giữ nguyên model PurchaseNeed lồng nhau và tách dữ liệu khỏi đối tượng của bên gọi.
    changes = changes.model_copy(deep=True)
    patch = {k: v for k, v in changes if v is not None and k not in {"source", "confirmed", "list_mode"}}
    prefs = patch.pop("confirmed_preferences", None)
    prefs = prefs.model_dump(exclude_none=True) if prefs is not None else {}
    for name, value in patch.items():
        if changes.list_mode == "append" and name in ("interests", "purchase_needs"):
            combined = list(getattr(profile, name))
            for item in value:
                if item not in combined:
                    combined.append(item)
            value = combined
        setattr(profile, name, value)
    # Chuyển giữa hai định dạng size mà không giữ lại giá trị cũ gây mâu thuẫn.
    if "preferred_sizes" in prefs:
        profile.confirmed_preferences.size_code = None
    if "size_code" in prefs:
        profile.confirmed_preferences.preferred_sizes = None
    for name, value in prefs.items():
        setattr(profile.confirmed_preferences, name, value)
    return [*patch, *("confirmed_preferences." + name for name in prefs)]


class CRMService:
    def __init__(self, path: Path | str = DEFAULT_PATH):
        self.store = JsonStore(path)

    def get_profile(self, identity: Identity) -> Profile | None:
        """Đọc hồ sơ nội bộ chỉ với liên kết đã ghi nhận."""
        identity = Identity.model_validate(identity)
        profile = self.store.read().lookup(identity)
        if profile and any(t.conversation_id == identity.conversation_id
                           for t in profile.conversation_history):
            return profile
        return None

    def resume(self, identity: Identity) -> dict | None:
        """Phần thông tin cho Context sau khi đã xác thực chủ phiên, kể cả phiên mới."""
        identity = Identity.model_validate(identity)
        profile = self.store.read().lookup(identity)
        if profile is None:
            return None
        last = profile.conversation_history[-1]
        # Chỉ là lịch sử cho Context. Phải kiểm tra lại trước khi báo giá hoặc tạo đơn.
        previous = [t.commerce.model_dump(
            include={"product_code", "sku", "size_code", "color", "quantity", "quote_status", "order_status"},
            exclude_none=True,
        ) for t in profile.conversation_history if t.commerce]
        return mask_obj(RegexPIIMasker(), {
            "recent_commerce_history": previous[-3:],
            "interests": profile.interests,
            "purchase_needs": profile.model_dump(include={"purchase_needs"})["purchase_needs"],
            "confirmed_preferences": profile.confirmed_preferences.model_dump(exclude_none=True),
            "last_intent": last.current_intent.value,
            "last_interaction_at": profile.last_interaction_at.isoformat(),
        })

    def record(self, identity: Identity | None, request: OrchestrateRequest,
               response: OrchestrateResponse, *, update: ConfirmedUpdate | None = None,
               summary: str | None = None) -> bool:
        """Gọi một lần khi chốt lượt. True khi đã ghi, False khi bỏ qua hoặc gửi lại."""
        if identity is None:
            return False
        identity = Identity.model_validate(identity)
        if identity.conversation_id != request.conversation_id or request.request_id != response.request_id:
            raise IdentityConflict("Lượt tư vấn không khớp hội thoại hoặc request_id")
        if response.status not in (Status.success, Status.need_more_info) or response.error is not None:
            return False
        if update is not None:
            update = ConfirmedUpdate.model_validate(update)
        text = RegexPIIMasker().mask(sanitize(summary)[0])[:200] if summary else None
        with self.store.transaction() as db:
            profile = db.lookup(identity)
            if profile and any(t.conversation_id == identity.conversation_id and
                               t.request_id == request.request_id for t in profile.conversation_history):
                return False
            now = datetime.now(timezone.utc)
            if profile is None:
                profile = Profile(customer_id=identity.customer_id, last_interaction_at=now)
                db.profiles.append(profile)
            fields = _apply(profile, update) if update else []
            profile.conversation_history.append(Interaction(
                request_id=request.request_id, conversation_id=identity.conversation_id,
                session_id=identity.session_id, at=now, current_intent=response.intent,
                status=response.status, conversation_summary=text or None,
                commerce=commerce_event(response), changed_fields=fields,
                source=update.source if fields else None,
            ))
            profile.last_interaction_at = now
        return True

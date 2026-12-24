"""JSON Store cho dữ liệu thử nghiệm nhỏ, một process ghi."""
from __future__ import annotations

import os
from contextlib import contextmanager, suppress
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock
from typing import Literal

from pydantic import ValidationError, model_validator

from .models import Identity, Model, Profile

_LOCK = RLock()  # Bao trọn đọc – sửa – ghi, kể cả khi có nhiều instance trong một process.
DEFAULT_PATH = Path.home() / ".for_her_fashion_ai" / "task13" / "crm_lite.json"


class StorageError(RuntimeError):
    """Lỗi lưu trữ. Không ghi đè kho lỗi bằng một kho rỗng."""


class IdentityConflict(ValueError):
    """Session hoặc cuộc hội thoại đã được liên kết khác."""


class Database(Model):
    schema_version: Literal[1]
    is_test_data: Literal[True]
    profiles: list[Profile]

    @model_validator(mode="after")
    def validate_links(self):
        owners, conversations, customers = {}, {}, set()
        for profile in self.profiles:
            cid = profile.customer_id
            if cid in customers or not profile.conversation_history:
                raise ValueError("Hồ sơ trùng hoặc không có liên kết")
            customers.add(cid)
            seen = set()
            for turn in profile.conversation_history:
                sid, conv = turn.session_id, turn.conversation_id
                Identity(customer_id=cid, session_id=sid, conversation_id=conv)
                if owners.setdefault(sid, cid) != cid or conversations.setdefault(conv, sid) != sid:
                    raise ValueError("Kho có liên kết không nhất quán")
                key = (conv, turn.request_id)
                if key in seen:
                    raise ValueError("Lượt tư vấn trùng")
                seen.add(key)
        return self

    def lookup(self, identity: Identity) -> Profile | None:
        result = None
        for profile in self.profiles:
            if profile.customer_id == identity.customer_id:
                result = profile
            for turn in profile.conversation_history:
                if (turn.session_id == identity.session_id and profile.customer_id != identity.customer_id
                        or turn.conversation_id == identity.conversation_id and turn.session_id != identity.session_id):
                    raise IdentityConflict("Sai liên kết khách hàng, phiên hoặc hội thoại")
        return result


class JsonStore:
    def __init__(self, path: Path | str = DEFAULT_PATH):
        self.path = Path(path)
        if self.path.name.casefold() == "crm_lite_samples.json":
            raise ValueError("Tách dữ liệu chạy khỏi fixture")

    def read(self) -> Database:
        with _LOCK:
            try:
                return Database.model_validate_json(self.path.read_bytes())
            except FileNotFoundError:
                return Database(schema_version=1, is_test_data=True, profiles=[])
            except (ValidationError, OSError):
                raise StorageError("Không đọc được kho CRM, kiểm tra tệp và phiên bản") from None

    @contextmanager
    def transaction(self):
        with _LOCK:
            db = self.read()
            before = db.model_dump_json()
            yield db
            if db.model_dump_json() == before:
                return
            # Chỉ thay file đích sau khi kiểm tra và ghi thành công toàn bộ nội dung.
            data = Database.model_validate(db).model_dump_json(indent=2, exclude_none=True)
            tmp = None
            try:
                self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                with NamedTemporaryFile("w", encoding="utf-8", dir=self.path.parent, delete=False) as f:
                    tmp = Path(f.name)
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp, self.path)
            except OSError:
                raise StorageError("Không ghi được kho CRM") from None
            finally:
                if tmp is not None:
                    with suppress(OSError):
                        tmp.unlink(missing_ok=True)

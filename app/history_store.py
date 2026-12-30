"""Lưu trữ lịch sử hội thoại cục bộ bằng SQLite để giữ phiên chat khi tải lại trang."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class ChatHistoryStore:
    """Kho lưu trữ SQLite nhẹ cho các lượt hội thoại theo conversation_id."""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    intent TEXT,
                    ui_components TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_chat_conv ON chat_messages(conversation_id, id)"
            )

    def append_turn(self, conversation_id: str, user_message: str, assistant_payload: dict) -> None:
        now = datetime.now(timezone.utc).isoformat()
        ui_json = json.dumps(assistant_payload.get("ui_components") or [], ensure_ascii=False)
        intent = assistant_payload.get("intent")
        reply_text = assistant_payload.get("reply_text") or ""
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO chat_messages (conversation_id, role, content, intent, ui_components, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (conversation_id, "user", user_message, None, None, now),
            )
            conn.execute(
                "INSERT INTO chat_messages (conversation_id, role, content, intent, ui_components, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (conversation_id, "assistant", reply_text, intent, ui_json, now),
            )

    def get_history(self, conversation_id: str, limit: int = 100) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT role, content, intent, ui_components, created_at
                FROM chat_messages
                WHERE conversation_id = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (conversation_id, limit),
            ).fetchall()
        items = []
        for row in rows:
            ui = []
            if row["ui_components"]:
                try:
                    ui = json.loads(row["ui_components"])
                except json.JSONDecodeError:
                    ui = []
            items.append(
                {
                    "role": row["role"],
                    "content": row["content"],
                    "intent": row["intent"],
                    "ui_components": ui,
                    "created_at": row["created_at"],
                }
            )
        return items

    def clear_history(self, conversation_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM chat_messages WHERE conversation_id = ?", (conversation_id,))

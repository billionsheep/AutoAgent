from __future__ import annotations

import sqlite3
import time
from pathlib import Path
from typing import Any

from .models import ControlMode, EdgeHeartbeat, MessageEvent


class MemoryStore:
    def __init__(self, sqlite_path: str) -> None:
        self.sqlite_path = sqlite_path
        Path(sqlite_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.sqlite_path)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS message_events (
                  message_id TEXT PRIMARY KEY,
                  conversation_id TEXT NOT NULL,
                  conversation_title TEXT NOT NULL,
                  sender_id TEXT NOT NULL,
                  text TEXT NOT NULL,
                  timestamp_ms INTEGER NOT NULL,
                  ingested_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                  conversation_id TEXT PRIMARY KEY,
                  conversation_title TEXT NOT NULL,
                  last_message_ts_ms INTEGER NOT NULL,
                  last_message_preview TEXT NOT NULL,
                  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS customer_profiles (
                  sender_id TEXT PRIMARY KEY,
                  tags TEXT NOT NULL DEFAULT '[]',
                  intent_level TEXT NOT NULL DEFAULT 'unknown',
                  last_project TEXT NOT NULL DEFAULT '',
                  last_contact_ts_ms INTEGER NOT NULL,
                  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reply_logs (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  message_id TEXT NOT NULL,
                  edge_id TEXT NOT NULL DEFAULT '',
                  reply_text TEXT NOT NULL,
                  status TEXT NOT NULL,
                  detail TEXT NOT NULL DEFAULT '',
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS control_state (
                  id INTEGER PRIMARY KEY CHECK(id = 1),
                  mode TEXT NOT NULL,
                  updated_at_ms INTEGER NOT NULL,
                  updated_by TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS control_events (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  command TEXT NOT NULL,
                  issued_by TEXT NOT NULL,
                  detail TEXT NOT NULL DEFAULT '',
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS edge_heartbeats (
                  edge_id TEXT PRIMARY KEY,
                  timestamp_ms INTEGER NOT NULL,
                  rss_mb REAL NOT NULL,
                  queue_depth INTEGER NOT NULL,
                  mode TEXT NOT NULL,
                  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_msg_conv_ts ON message_events(conversation_id, timestamp_ms);")

    def ensure_default_control_mode(self, mode: ControlMode, updated_by: str = "bootstrap") -> None:
        with self._connect() as conn:
            row = conn.execute("SELECT mode FROM control_state WHERE id = 1").fetchone()
            if row:
                return
            now_ms = int(time.time() * 1000)
            conn.execute(
                "INSERT INTO control_state(id, mode, updated_at_ms, updated_by) VALUES(1,?,?,?)",
                (mode.value, now_ms, updated_by),
            )

    def save_message(self, event: MessageEvent) -> bool:
        with self._connect() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO message_events(message_id, conversation_id, conversation_title, sender_id, text, timestamp_ms)
                    VALUES(?,?,?,?,?,?)
                    """,
                    (
                        event.message_id,
                        event.conversation_id,
                        event.conversation_title,
                        event.sender_id,
                        event.text,
                        event.timestamp_ms,
                    ),
                )
            except sqlite3.IntegrityError:
                return False

            conn.execute(
                """
                INSERT INTO conversations(conversation_id, conversation_title, last_message_ts_ms, last_message_preview)
                VALUES(?,?,?,?)
                ON CONFLICT(conversation_id)
                DO UPDATE SET
                  conversation_title = excluded.conversation_title,
                  last_message_ts_ms = excluded.last_message_ts_ms,
                  last_message_preview = excluded.last_message_preview,
                  updated_at = CURRENT_TIMESTAMP
                """,
                (
                    event.conversation_id,
                    event.conversation_title,
                    event.timestamp_ms,
                    event.text[:120],
                ),
            )
            conn.execute(
                """
                INSERT INTO customer_profiles(sender_id, last_contact_ts_ms)
                VALUES(?,?)
                ON CONFLICT(sender_id)
                DO UPDATE SET
                  last_contact_ts_ms = excluded.last_contact_ts_ms,
                  updated_at = CURRENT_TIMESTAMP
                """,
                (event.sender_id, event.timestamp_ms),
            )
            return True

    def get_recent_messages(self, conversation_id: str, limit: int) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT sender_id, text, timestamp_ms
                FROM message_events
                WHERE conversation_id = ?
                ORDER BY timestamp_ms DESC
                LIMIT ?
                """,
                (conversation_id, limit),
            ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def log_reply(self, message_id: str, status: str, reply_text: str = "", edge_id: str = "", detail: str = "") -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO reply_logs(message_id, edge_id, reply_text, status, detail) VALUES(?,?,?,?,?)",
                (message_id, edge_id, reply_text, status, detail),
            )

    def get_control_mode(self) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT mode, updated_at_ms, updated_by FROM control_state WHERE id = 1"
            ).fetchone()
            if not row:
                now_ms = int(time.time() * 1000)
                return {
                    "mode": ControlMode.MANUAL.value,
                    "updated_at_ms": now_ms,
                    "updated_by": "fallback",
                }
            return dict(row)

    def set_control_mode(self, mode: ControlMode, updated_by: str) -> dict[str, Any]:
        now_ms = int(time.time() * 1000)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO control_state(id, mode, updated_at_ms, updated_by)
                VALUES(1,?,?,?)
                ON CONFLICT(id)
                DO UPDATE SET
                  mode = excluded.mode,
                  updated_at_ms = excluded.updated_at_ms,
                  updated_by = excluded.updated_by
                """,
                (mode.value, now_ms, updated_by),
            )
        return {"mode": mode.value, "updated_at_ms": now_ms, "updated_by": updated_by}

    def log_control_event(self, command: str, issued_by: str, detail: str = "") -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO control_events(command, issued_by, detail) VALUES(?,?,?)",
                (command, issued_by, detail),
            )

    def upsert_heartbeat(self, hb: EdgeHeartbeat) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO edge_heartbeats(edge_id, timestamp_ms, rss_mb, queue_depth, mode)
                VALUES(?,?,?,?,?)
                ON CONFLICT(edge_id)
                DO UPDATE SET
                  timestamp_ms = excluded.timestamp_ms,
                  rss_mb = excluded.rss_mb,
                  queue_depth = excluded.queue_depth,
                  mode = excluded.mode,
                  updated_at = CURRENT_TIMESTAMP
                """,
                (hb.edge_id, hb.timestamp_ms, hb.rss_mb, hb.queue_depth, hb.mode.value),
            )

    def get_edge_statuses(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT edge_id, timestamp_ms, rss_mb, queue_depth, mode FROM edge_heartbeats ORDER BY updated_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_summary(self) -> dict[str, int]:
        with self._connect() as conn:
            msg_count = conn.execute("SELECT COUNT(*) AS c FROM message_events").fetchone()["c"]
            reply_count = conn.execute("SELECT COUNT(*) AS c FROM reply_logs").fetchone()["c"]
            conv_count = conn.execute("SELECT COUNT(*) AS c FROM conversations").fetchone()["c"]
        return {
            "message_count": int(msg_count),
            "reply_count": int(reply_count),
            "conversation_count": int(conv_count),
        }

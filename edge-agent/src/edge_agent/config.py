from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class EdgeConfig:
    cloud_brain_url: str = os.getenv("CLOUD_BRAIN_URL", "http://100.64.0.10:8080")
    cloud_auth_token: str = os.getenv("CLOUD_AUTH_TOKEN", "")
    edge_id: str = os.getenv("EDGE_ID", "mac-air-m1")
    min_reply_interval_sec: int = int(os.getenv("MIN_REPLY_INTERVAL_SEC", "30"))
    jitter_min_sec: int = int(os.getenv("JITTER_MIN_SEC", "8"))
    jitter_max_sec: int = int(os.getenv("JITTER_MAX_SEC", "25"))
    heartbeat_interval_sec: int = int(os.getenv("HEARTBEAT_INTERVAL_SEC", "60"))
    control_poll_interval_sec: int = int(os.getenv("CONTROL_POLL_INTERVAL_SEC", "5"))
    poll_interval_sec: float = float(os.getenv("POLL_INTERVAL_SEC", "1.5"))
    manual_mode: bool = os.getenv("MANUAL_MODE", "false").lower() == "true"
    message_source: str = os.getenv("MESSAGE_SOURCE", "file")
    inbox_file: str = os.getenv("INBOX_FILE", "./logs/edge_inbox.jsonl")

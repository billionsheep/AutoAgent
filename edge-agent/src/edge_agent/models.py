from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ControlMode(str, Enum):
    AUTO = "auto"
    MANUAL = "manual"
    STOPPED = "stopped"


class MessageEvent(BaseModel):
    message_id: str = Field(min_length=6)
    conversation_id: str
    conversation_title: str
    sender_id: str
    text: str = Field(min_length=1)
    timestamp_ms: int = Field(ge=0)


class ReplyPayload(BaseModel):
    message_id: str
    should_send: bool
    reply_text: str
    strategy: str = "auto"


class ReplyResult(BaseModel):
    message_id: str
    status: str
    edge_id: str
    detail: Optional[str] = None


class ControlModeState(BaseModel):
    mode: ControlMode
    updated_at_ms: int
    updated_by: str


class EdgeHeartbeat(BaseModel):
    edge_id: str
    timestamp_ms: int
    rss_mb: float
    queue_depth: int
    mode: ControlMode

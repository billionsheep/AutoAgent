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
    text: str = Field(min_length=1, max_length=4000)
    timestamp_ms: int = Field(ge=0)


class ReplyPayload(BaseModel):
    message_id: str
    should_send: bool = True
    reply_text: str
    strategy: str = "auto"


class ReplyResult(BaseModel):
    message_id: str
    status: str
    edge_id: Optional[str] = None
    detail: Optional[str] = None


class ControlModeState(BaseModel):
    mode: ControlMode
    updated_at_ms: int = Field(ge=0)
    updated_by: str


class ControlModeUpdate(BaseModel):
    mode: ControlMode
    issued_by: str = "api"


class ControlCommand(BaseModel):
    command: str
    issued_by: str = "telegram"
    args: dict[str, str] = Field(default_factory=dict)


class EdgeHeartbeat(BaseModel):
    edge_id: str
    timestamp_ms: int = Field(ge=0)
    rss_mb: float = Field(ge=0)
    queue_depth: int = Field(ge=0)
    mode: ControlMode


class EdgeStatus(BaseModel):
    edge_id: str
    timestamp_ms: int
    rss_mb: float
    queue_depth: int
    mode: ControlMode


class ReplyRequestContext(BaseModel):
    system_prompt: str
    recent_messages: list[str]

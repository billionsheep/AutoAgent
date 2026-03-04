from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, Header, HTTPException, status

from .config import BrainConfig
from .memory_store import MemoryStore
from .models import (
    ControlCommand,
    ControlMode,
    ControlModeState,
    ControlModeUpdate,
    EdgeHeartbeat,
    MessageEvent,
    ReplyPayload,
    ReplyResult,
)
from .reply_engine import ReplyEngine

app = FastAPI(title="cloud-brain")
_cfg = BrainConfig()
_store = MemoryStore(_cfg.sqlite_path)
_store.ensure_default_control_mode(ControlMode(_cfg.default_control_mode), updated_by="bootstrap")
_engine = ReplyEngine(_cfg)


def _verify_auth(x_auth_token: Optional[str]) -> None:
    if not _cfg.control_auth_token:
        return
    if x_auth_token != _cfg.control_auth_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid auth token")


@app.get("/health")
def health() -> dict[str, object]:
    control = _store.get_control_mode()
    return {"status": "ok", "mode": control["mode"]}


@app.get("/v1/control/mode", response_model=ControlModeState)
def get_control_mode(x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token")) -> ControlModeState:
    _verify_auth(x_auth_token)
    control = _store.get_control_mode()
    return ControlModeState.model_validate(control)


@app.post("/v1/control/mode", response_model=ControlModeState)
def update_control_mode(
    payload: ControlModeUpdate,
    x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token"),
) -> ControlModeState:
    _verify_auth(x_auth_token)
    state = _store.set_control_mode(payload.mode, payload.issued_by)
    _store.log_control_event(payload.mode.value, payload.issued_by, "mode_updated")
    return ControlModeState.model_validate(state)


@app.post("/v1/control/command")
def run_control_command(
    payload: ControlCommand,
    x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token"),
) -> dict[str, object]:
    _verify_auth(x_auth_token)

    command = payload.command.strip().lower()
    if command == "status":
        return {
            "mode": _store.get_control_mode(),
            "summary": _store.get_summary(),
            "edges": _store.get_edge_statuses(),
        }

    if command in {"stop", "manual", "start"}:
        next_mode = {
            "stop": ControlMode.STOPPED,
            "manual": ControlMode.MANUAL,
            "start": ControlMode.AUTO,
        }[command]
        mode = _store.set_control_mode(next_mode, payload.issued_by)
        _store.log_control_event(command, payload.issued_by)
        return {"ok": True, "mode": mode}

    if command == "push_price_sheet":
        _store.log_control_event(command, payload.issued_by, str(payload.args))
        return {"ok": True, "queued": True, "detail": "push_price_sheet logged"}

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="unknown command")


@app.post("/v1/reply", response_model=ReplyPayload)
def reply(
    event: MessageEvent,
    x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token"),
) -> ReplyPayload:
    _verify_auth(x_auth_token)
    inserted = _store.save_message(event)
    if not inserted:
        return ReplyPayload(
            message_id=event.message_id,
            should_send=False,
            reply_text="",
            strategy="duplicate_skip",
        )

    control = ControlMode(_store.get_control_mode()["mode"])
    if control == ControlMode.STOPPED:
        _store.log_reply(event.message_id, status="stopped_skip")
        return ReplyPayload(
            message_id=event.message_id,
            should_send=False,
            reply_text="",
            strategy="stopped_skip",
        )

    recent_messages = _store.get_recent_messages(event.conversation_id, _cfg.max_context_messages)
    reply_text = _engine.build_reply(event, recent_messages)
    _store.log_reply(event.message_id, status="generated", reply_text=reply_text)

    should_send = control == ControlMode.AUTO
    return ReplyPayload(
        message_id=event.message_id,
        should_send=should_send,
        reply_text=reply_text,
        strategy="auto" if should_send else "manual_suggest",
    )


@app.post("/v1/reply/result")
def reply_result(
    result: ReplyResult,
    x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token"),
) -> dict[str, str]:
    _verify_auth(x_auth_token)
    _store.log_reply(
        message_id=result.message_id,
        status=result.status,
        edge_id=result.edge_id or "",
        detail=result.detail or "",
    )
    return {"status": "ack"}


@app.post("/v1/edge/heartbeat")
def edge_heartbeat(
    heartbeat: EdgeHeartbeat,
    x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token"),
) -> dict[str, str]:
    _verify_auth(x_auth_token)
    _store.upsert_heartbeat(heartbeat)
    return {"status": "ok"}


@app.get("/v1/edge/status")
def edge_status(x_auth_token: Optional[str] = Header(default=None, alias="X-Auth-Token")) -> dict[str, object]:
    _verify_auth(x_auth_token)
    return {
        "mode": _store.get_control_mode(),
        "edges": _store.get_edge_statuses(),
        "summary": _store.get_summary(),
    }

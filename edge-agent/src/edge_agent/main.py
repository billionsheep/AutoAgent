from __future__ import annotations

import random
import resource
import sys
import time
from typing import Optional

from .config import EdgeConfig
from .idempotency import IdempotencyCache
from .message_source import build_message_source
from .models import ControlMode, EdgeHeartbeat, MessageEvent, ReplyResult
from .rate_limiter import ConversationLimiter
from .vps_client import CloudBrainClient
from .wechat_gateway import activate_wechat, get_active_chat_title, send_text_message


def current_rss_mb() -> float:
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return float(rss) / (1024 * 1024)
    return float(rss) / 1024


def run() -> None:
    cfg = EdgeConfig()
    idem = IdempotencyCache(ttl_sec=3600)
    limiter = ConversationLimiter(min_interval_sec=cfg.min_reply_interval_sec)
    client = CloudBrainClient(cfg.cloud_brain_url, cfg.cloud_auth_token)
    source = build_message_source(cfg.message_source, cfg.inbox_file)

    cloud_mode = ControlMode.MANUAL if cfg.manual_mode else ControlMode.AUTO
    last_heartbeat = 0.0
    last_mode_poll = 0.0

    print(f"[edge] started edge_id={cfg.edge_id} source={cfg.message_source}")
    while True:
        now = time.time()

        if now - last_mode_poll >= cfg.control_poll_interval_sec:
            mode_state = client.fetch_control_mode()
            if mode_state:
                cloud_mode = mode_state.mode
            last_mode_poll = now

        events = source.poll_events()
        queue_depth = len(events)

        if now - last_heartbeat >= cfg.heartbeat_interval_sec:
            hb = EdgeHeartbeat(
                edge_id=cfg.edge_id,
                timestamp_ms=int(now * 1000),
                rss_mb=round(current_rss_mb(), 2),
                queue_depth=queue_depth,
                mode=cloud_mode,
            )
            try:
                client.send_heartbeat(hb)
            except Exception:
                pass
            last_heartbeat = now

        for event in events:
            _handle_event(
                event=event,
                cfg=cfg,
                client=client,
                limiter=limiter,
                idem=idem,
                cloud_mode=cloud_mode,
            )

        time.sleep(cfg.poll_interval_sec)


def _handle_event(
    event: MessageEvent,
    cfg: EdgeConfig,
    client: CloudBrainClient,
    limiter: ConversationLimiter,
    idem: IdempotencyCache,
    cloud_mode: ControlMode,
) -> None:
    if idem.seen(event.message_id):
        return
    idem.mark(event.message_id)

    if not limiter.allow(event.conversation_id):
        return

    try:
        reply = client.request_reply(event)
    except Exception:
        return

    if cloud_mode in {ControlMode.MANUAL, ControlMode.STOPPED}:
        _report(client, event.message_id, cfg.edge_id, "manual_skip")
        return

    if cfg.manual_mode or not reply.should_send:
        _report(client, event.message_id, cfg.edge_id, "manual_skip")
        return

    activate_wechat()
    active_title = get_active_chat_title()
    if active_title and active_title != event.conversation_title:
        _report(client, event.message_id, cfg.edge_id, "title_mismatch", f"active={active_title}")
        return

    time.sleep(random.randint(cfg.jitter_min_sec, cfg.jitter_max_sec))
    sent = send_text_message(reply.reply_text)
    _report(client, event.message_id, cfg.edge_id, "sent" if sent else "send_failed")


def _report(client: CloudBrainClient, message_id: str, edge_id: str, status: str, detail: Optional[str] = None) -> None:
    result = ReplyResult(message_id=message_id, status=status, edge_id=edge_id, detail=detail)
    try:
        client.report_result(result)
    except Exception:
        pass


def main() -> None:
    run()


if __name__ == "__main__":
    main()

from __future__ import annotations

import httpx
from typing import Optional

from .models import ControlModeState, EdgeHeartbeat, MessageEvent, ReplyPayload, ReplyResult


class CloudBrainClient:
    def __init__(self, base_url: str, auth_token: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.auth_token = auth_token

    def _headers(self) -> dict[str, str]:
        if not self.auth_token:
            return {}
        return {"X-Auth-Token": self.auth_token}

    def request_reply(self, event: MessageEvent) -> ReplyPayload:
        with httpx.Client(timeout=15) as client:
            response = client.post(
                f"{self.base_url}/v1/reply",
                headers=self._headers(),
                json=event.model_dump(),
            )
            response.raise_for_status()
            return ReplyPayload.model_validate(response.json())

    def report_result(self, result: ReplyResult) -> None:
        with httpx.Client(timeout=10) as client:
            client.post(
                f"{self.base_url}/v1/reply/result",
                headers=self._headers(),
                json=result.model_dump(),
            )

    def fetch_control_mode(self) -> Optional[ControlModeState]:
        try:
            with httpx.Client(timeout=8) as client:
                response = client.get(
                    f"{self.base_url}/v1/control/mode",
                    headers=self._headers(),
                )
                response.raise_for_status()
                return ControlModeState.model_validate(response.json())
        except Exception:
            return None

    def send_heartbeat(self, heartbeat: EdgeHeartbeat) -> None:
        with httpx.Client(timeout=8) as client:
            client.post(
                f"{self.base_url}/v1/edge/heartbeat",
                headers=self._headers(),
                json=heartbeat.model_dump(),
            )

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx

from .config import BrainConfig


@dataclass
class TelegramBotRunner:
    token: str
    admin_chat_id: str
    cloud_brain_url: str
    auth_token: str
    poll_interval_sec: float = 1.5

    def _tg_api(self, method: str) -> str:
        return f"https://api.telegram.org/bot{self.token}/{method}"

    def _send_message(self, text: str) -> None:
        payload = {"chat_id": self.admin_chat_id, "text": text}
        with httpx.Client(timeout=10) as client:
            client.post(self._tg_api("sendMessage"), json=payload)

    def _command(self, cmd: str) -> dict[str, object]:
        headers = {"X-Auth-Token": self.auth_token} if self.auth_token else {}
        with httpx.Client(timeout=15) as client:
            resp = client.post(
                f"{self.cloud_brain_url.rstrip('/')}/v1/control/command",
                headers=headers,
                json={"command": cmd, "issued_by": "telegram_bot", "args": {}},
            )
            resp.raise_for_status()
            return resp.json()

    def _render_status(self, payload: dict[str, object]) -> str:
        mode = payload.get("mode", {})
        summary = payload.get("summary", {})
        edges = payload.get("edges", [])
        lines = [
            f"mode: {mode.get('mode', '-')}",
            f"messages: {summary.get('message_count', 0)}",
            f"replies: {summary.get('reply_count', 0)}",
            f"conversations: {summary.get('conversation_count', 0)}",
            f"edges: {len(edges)}",
        ]
        return "\n".join(lines)

    def _handle_command(self, text: str) -> None:
        cmd = text.strip().split()[0].lower()
        if cmd == "/status":
            status_data = self._command("status")
            self._send_message(self._render_status(status_data))
            return

        mapping = {
            "/stop": "stop",
            "/start": "start",
            "/manual": "manual",
        }
        if cmd in mapping:
            resp = self._command(mapping[cmd])
            mode = resp.get("mode", {}).get("mode", "unknown")
            self._send_message(f"ok: mode={mode}")
            return

        self._send_message("unknown command")

    def run(self) -> None:
        offset = 0
        self._send_message("telegram bot online")
        while True:
            try:
                with httpx.Client(timeout=20) as client:
                    resp = client.get(
                        self._tg_api("getUpdates"),
                        params={"timeout": 15, "offset": offset},
                    )
                    resp.raise_for_status()
                    data = resp.json()
            except Exception:
                time.sleep(3)
                continue

            for update in data.get("result", []):
                offset = max(offset, int(update["update_id"]) + 1)
                message = update.get("message") or {}
                chat = message.get("chat") or {}
                chat_id = str(chat.get("id", ""))
                text = message.get("text", "")
                if not text or chat_id != self.admin_chat_id:
                    continue
                self._handle_command(text)

            time.sleep(self.poll_interval_sec)


def main() -> None:
    cfg = BrainConfig()
    token = cfg.telegram_bot_token
    admin_chat_id = cfg.telegram_admin_chat_id
    if not token or not admin_chat_id:
        raise RuntimeError("TELEGRAM_BOT_TOKEN and TELEGRAM_ADMIN_CHAT_ID are required")

    runner = TelegramBotRunner(
        token=token,
        admin_chat_id=admin_chat_id,
        cloud_brain_url=cfg.cloud_brain_url,
        auth_token=cfg.control_auth_token,
    )
    runner.run()


if __name__ == "__main__":
    main()

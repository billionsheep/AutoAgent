from __future__ import annotations

import time
from typing import Dict


class IdempotencyCache:
    def __init__(self, ttl_sec: int = 3600) -> None:
        self.ttl_sec = ttl_sec
        self._seen: Dict[str, float] = {}

    def seen(self, message_id: str) -> bool:
        now = time.time()
        self._gc(now)
        return message_id in self._seen

    def mark(self, message_id: str) -> None:
        self._seen[message_id] = time.time()

    def _gc(self, now: float) -> None:
        expired = [k for k, ts in self._seen.items() if now - ts > self.ttl_sec]
        for key in expired:
            self._seen.pop(key, None)

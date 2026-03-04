from __future__ import annotations

import time
from collections import defaultdict


class ConversationLimiter:
    def __init__(self, min_interval_sec: int) -> None:
        self.min_interval_sec = min_interval_sec
        self._last_sent = defaultdict(float)

    def allow(self, conversation_id: str) -> bool:
        now = time.time()
        last = self._last_sent[conversation_id]
        if now - last < self.min_interval_sec:
            return False
        self._last_sent[conversation_id] = now
        return True

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from .models import MessageEvent


class MessageSource(Protocol):
    def poll_events(self) -> list[MessageEvent]:
        raise NotImplementedError


class FileMessageSource:
    def __init__(self, inbox_file: str) -> None:
        self.path = Path(inbox_file)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)
        self._offset = 0

    def poll_events(self) -> list[MessageEvent]:
        size = self.path.stat().st_size
        if size < self._offset:
            self._offset = 0

        events: list[MessageEvent] = []
        with self.path.open("r", encoding="utf-8") as f:
            f.seek(self._offset)
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    raw = json.loads(line)
                    events.append(MessageEvent.model_validate(raw))
                except Exception:
                    continue
            self._offset = f.tell()
        return events


class NullMessageSource:
    def poll_events(self) -> list[MessageEvent]:
        return []


def build_message_source(source_name: str, inbox_file: str) -> MessageSource:
    name = source_name.strip().lower()
    if name == "file":
        return FileMessageSource(inbox_file)
    return NullMessageSource()

from __future__ import annotations

import json
import sys
import time
import uuid
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit("usage: send_test_event.py <inbox_file> <text> [conversation_title]")

    inbox_file = Path(sys.argv[1])
    text = sys.argv[2]
    title = sys.argv[3] if len(sys.argv) > 3 else "demo-chat"

    event = {
        "message_id": f"m-{uuid.uuid4().hex[:10]}",
        "conversation_id": "c-demo",
        "conversation_title": title,
        "sender_id": "u-demo",
        "text": text,
        "timestamp_ms": int(time.time() * 1000),
    }

    inbox_file.parent.mkdir(parents=True, exist_ok=True)
    with inbox_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

    print(f"queued event: {event['message_id']}")


if __name__ == "__main__":
    main()

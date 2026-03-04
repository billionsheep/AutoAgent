import json

from edge_agent.message_source import FileMessageSource


def test_file_message_source_reads_new_lines(tmp_path) -> None:
    inbox = tmp_path / "events.jsonl"
    source = FileMessageSource(str(inbox))

    payload = {
        "message_id": "m-000001",
        "conversation_id": "c-1",
        "conversation_title": "chat",
        "sender_id": "u-1",
        "text": "hello",
        "timestamp_ms": 1,
    }

    with inbox.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload) + "\n")

    events = source.poll_events()
    assert len(events) == 1
    assert events[0].message_id == "m-000001"
    assert source.poll_events() == []

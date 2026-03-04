from cloud_brain.memory_store import MemoryStore
from cloud_brain.models import ControlMode, EdgeHeartbeat, MessageEvent


def test_save_message_idempotent(tmp_path) -> None:
    db = tmp_path / "test.db"
    store = MemoryStore(str(db))
    event = MessageEvent(
        message_id="m1-0001",
        conversation_id="c1",
        conversation_title="chat-1",
        sender_id="u1",
        text="hello",
        timestamp_ms=1,
    )
    assert store.save_message(event)
    assert not store.save_message(event)


def test_control_mode_roundtrip(tmp_path) -> None:
    db = tmp_path / "test.db"
    store = MemoryStore(str(db))
    store.ensure_default_control_mode(ControlMode.MANUAL)
    mode = store.get_control_mode()
    assert mode["mode"] == "manual"

    updated = store.set_control_mode(ControlMode.AUTO, "tester")
    assert updated["mode"] == "auto"


def test_heartbeat_upsert(tmp_path) -> None:
    db = tmp_path / "test.db"
    store = MemoryStore(str(db))
    hb = EdgeHeartbeat(edge_id="edge-a", timestamp_ms=10, rss_mb=128.5, queue_depth=2, mode=ControlMode.AUTO)
    store.upsert_heartbeat(hb)
    rows = store.get_edge_statuses()
    assert rows[0]["edge_id"] == "edge-a"

from edge_agent.idempotency import IdempotencyCache


def test_idempotency_mark_and_seen() -> None:
    cache = IdempotencyCache(ttl_sec=10)
    assert not cache.seen("m1")
    cache.mark("m1")
    assert cache.seen("m1")

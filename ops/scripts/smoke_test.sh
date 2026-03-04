#!/usr/bin/env bash
set -euo pipefail

BRAIN_URL="${1:-http://127.0.0.1:8080}"
TOKEN="${2:-}"

curl -fsS "$BRAIN_URL/health"

echo
if [[ -n "$TOKEN" ]]; then
  curl -fsS -X POST "$BRAIN_URL/v1/reply" \
    -H "X-Auth-Token: $TOKEN" \
    -H 'content-type: application/json' \
    -d '{
    "message_id":"test-001",
    "conversation_id":"conv-01",
    "conversation_title":"demo-chat",
    "sender_id":"user-01",
    "text":"你好，价格多少",
    "timestamp_ms":1730000000000
  }'
else
  curl -fsS -X POST "$BRAIN_URL/v1/reply" \
    -H 'content-type: application/json' \
    -d '{
    "message_id":"test-001",
    "conversation_id":"conv-01",
    "conversation_title":"demo-chat",
    "sender_id":"user-01",
    "text":"你好，价格多少",
    "timestamp_ms":1730000000000
  }'
fi

echo
if [[ -n "$TOKEN" ]]; then
  curl -fsS -X GET "$BRAIN_URL/v1/edge/status" -H "X-Auth-Token: $TOKEN"
else
  curl -fsS -X GET "$BRAIN_URL/v1/edge/status"
fi

echo
echo "[ok] smoke test passed"

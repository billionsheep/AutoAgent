#!/usr/bin/env bash
set -euo pipefail

BRAIN_URL="${1:-http://127.0.0.1:8080}"
STATUS="$(curl -fsS "$BRAIN_URL/health" | tr -d '\n')"

echo "cloud-brain health: $STATUS"

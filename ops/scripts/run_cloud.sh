#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR"

PYTHONPATH=cloud-brain/src uvicorn cloud_brain.main:app --host 0.0.0.0 --port 8080

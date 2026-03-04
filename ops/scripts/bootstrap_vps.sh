#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT_DIR"

python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e cloud-brain

echo "[ok] cloud-brain dependencies installed"
echo "[next] configure env from ops/env/cloud.env.example"

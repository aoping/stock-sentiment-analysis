#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "构建前端..."
cd "$ROOT/frontend"
pnpm build

echo "启动后端..."
cd "$ROOT/backend"
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1

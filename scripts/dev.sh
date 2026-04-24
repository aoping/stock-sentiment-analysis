#!/usr/bin/env bash
set -e

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "启动后端开发服务器..."
cd "$ROOT/backend"
uv run uvicorn app.main:app --reload --port 8000 --log-level info &
BACKEND_PID=$!

echo "启动前端开发服务器..."
cd "$ROOT/frontend"
pnpm dev &
FRONTEND_PID=$!

echo ""
echo "后端: http://localhost:8000"
echo "前端: http://localhost:5173"
echo ""
echo "按 Ctrl+C 停止所有服务"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" SIGINT SIGTERM
wait

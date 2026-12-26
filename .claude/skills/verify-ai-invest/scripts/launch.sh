#!/usr/bin/env bash
# Launch one hermetic AI-Invest instance (backend + Vite frontend) on free ports with a fresh SQLite DB,
# seed personas, and block until both are usable. Prints the URLs on success.
set -euo pipefail
. "$(dirname "$0")/env.sh"

if [ -f "$STATE_FILE" ]; then
  echo "[launch] $STATE_FILE exists. Run doctor.sh to reuse it, or cleanup.sh first." >&2
  exit 1
fi

# One-time tooling, idempotent.
# greenlet is listed on its own: on Apple Silicon a bare sqlalchemy install leaves it out.
if ! "$VERIFY_PY" -c "import fastapi, aiosqlite, uvicorn, greenlet" 2>/dev/null; then
  echo "[launch] $VERIFY_PY lacks backend deps. Set VERIFY_PY to a python with backend/requirements.txt installed." >&2
  exit 1
fi
if [ ! -d "$REPO_ROOT/frontend/node_modules" ]; then
  echo "[launch] installing frontend deps (npm ci)"
  (cd "$REPO_ROOT/frontend" && npm ci --no-audit --no-fund >/dev/null)
fi
if ! "$TOOLS_PY" -c "import playwright" 2>/dev/null; then
  echo "[launch] creating Playwright tools venv at $TOOLS_VENV"
  if command -v uv >/dev/null; then
    uv venv -q "$TOOLS_VENV" && uv pip install -q --python "$TOOLS_PY" playwright
  else
    python3 -m venv "$TOOLS_VENV" && "$TOOLS_PY" -m pip install -q playwright
  fi
  "$TOOLS_PY" -m playwright install chromium >/dev/null
fi

free_port() { "$VERIFY_PY" -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])'; }

mkdir -p "$RUN_DIR" "$EVIDENCE_ROOT"
RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)-$$"
BACKEND_PORT="$(free_port)"
FRONTEND_PORT="$(free_port)"
while [ "$FRONTEND_PORT" = "$BACKEND_PORT" ]; do FRONTEND_PORT="$(free_port)"; done
"$VERIFY_PY" -c 'import secrets; print(secrets.token_urlsafe(48))' > "$RUN_DIR/secret_key"
chmod 600 "$RUN_DIR/secret_key"

cat > "$STATE_FILE" <<EOF
export RUN_ID=$RUN_ID
export BACKEND_PORT=$BACKEND_PORT
export FRONTEND_PORT=$FRONTEND_PORT
export RUN_DIR=$RUN_DIR
EOF
. "$(dirname "$0")/env.sh"

cd "$REPO_ROOT/backend"
nohup "$VERIFY_PY" "$SKILL_DIR/scripts/serve_backend.py" > "$RUN_DIR/backend.log" 2>&1 &
echo "export BACKEND_PID=$!" >> "$STATE_FILE"

cd "$REPO_ROOT/frontend"
VITE_API_BASE_URL="$BACKEND_URL" nohup node node_modules/vite/bin/vite.js \
  --host 127.0.0.1 --port "$FRONTEND_PORT" --strictPort > "$RUN_DIR/frontend.log" 2>&1 &
echo "export FRONTEND_PID=$!" >> "$STATE_FILE"
. "$STATE_FILE"

give_up() {  # name, reason: show why, stop what was started, keep the logs
  echo "[launch] $1 $2. Last lines of ${1}.log:" >&2
  tail -n 15 "$RUN_DIR/${1}.log" >&2
  "$(dirname "$0")/cleanup.sh" >&2
  exit 1
}

wait_for() {  # name, pid, seconds, command...
  local name="$1" pid="$2" secs="$3"; shift 3
  for _ in $(seq 1 "$((secs * 2))"); do
    if "$@" >/dev/null 2>&1; then return 0; fi
    kill -0 "$pid" 2>/dev/null || give_up "$name" "exited before it was ready"
    sleep 0.5
  done
  give_up "$name" "not ready after ${secs}s"
}

backend_ready() {
  curl -fsS "$BACKEND_URL/health" | grep -q "\"project\":\"$PROJECT_NAME\"" &&
    curl -fsS "$BACKEND_URL/db-check" >/dev/null &&
    curl -fsS "$BACKEND_URL/api/market/prices" | grep -q '"005930.KS"'
}
frontend_ready() {
  curl -fsS "$FRONTEND_URL/" | grep -q 'id="root"' &&
    curl -fsS "$FRONTEND_URL/src/main.jsx" >/dev/null
}

wait_for backend "$BACKEND_PID" 60 backend_ready
"$VERIFY_PY" "$SKILL_DIR/scripts/seed.py" || give_up backend "seeding failed"
wait_for frontend "$FRONTEND_PID" 60 frontend_ready

echo "[launch] ready run=$RUN_ID"
echo "[launch] backend  $BACKEND_URL  (pid $BACKEND_PID, log $RUN_DIR/backend.log)"
echo "[launch] frontend $FRONTEND_URL  (pid $FRONTEND_PID, log $RUN_DIR/frontend.log)"
echo "[launch] personas: free plus pro buyer nonick  (tokens in $RUN_DIR/tokens.json)"

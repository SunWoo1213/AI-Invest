#!/usr/bin/env bash
# Read-only: is the instance in $VERIFY_ROOT worth driving? Exits non-zero on the first failed check.
set -uo pipefail
. "$(dirname "$0")/env.sh"

fail() { echo "[doctor] FAIL $*"; exit 1; }
ok() { echo "[doctor] ok   $*"; }

[ -f "$STATE_FILE" ] || fail "no instance: $STATE_FILE missing. Run launch.sh."
ok "state $STATE_FILE run=$RUN_ID"

owned() {  # pid, expected substring of its command line
  ps -p "$1" -o command= 2>/dev/null | grep -q -- "$2"
}
owned "$BACKEND_PID" "serve_backend.py" || fail "backend pid $BACKEND_PID is not our serve_backend.py"
owned "$FRONTEND_PID" "--port $FRONTEND_PORT" || fail "frontend pid $FRONTEND_PID is not our vite on $FRONTEND_PORT"
ok "processes backend=$BACKEND_PID frontend=$FRONTEND_PID are ours"

listener() { lsof -nP -iTCP:"$1" -sTCP:LISTEN -t 2>/dev/null | head -1; }
[ "$(listener "$BACKEND_PORT")" = "$BACKEND_PID" ] || fail "port $BACKEND_PORT not owned by backend pid $BACKEND_PID"
[ -n "$(listener "$FRONTEND_PORT")" ] || fail "nothing listening on frontend port $FRONTEND_PORT"
ok "ports backend=$BACKEND_PORT frontend=$FRONTEND_PORT"

curl -fsS "$BACKEND_URL/health" | grep -q "\"project\":\"$PROJECT_NAME\"" || fail "/health does not report $PROJECT_NAME"
curl -fsS "$BACKEND_URL/db-check" >/dev/null || fail "/db-check failed"
curl -fsS "$BACKEND_URL/api/market/prices" | grep -q '"005930.KS"' || fail "price cache empty (demo warm-up not done)"
ok "backend health, DB ($RUN_DIR/app.db), demo price cache"

grep -q "hermetic backend" "$RUN_DIR/backend.log" || fail "backend did not pass the hermetic guard; see $RUN_DIR/backend.log"
ok "hermetic guard passed (LLM, schedulers, Telegram, Gmail, Toss off; PAYMENT_PROVIDER=mock)"

curl -fsS "$FRONTEND_URL/" | grep -q 'id="root"' || fail "frontend index missing #root"
curl -fsS "$FRONTEND_URL/src/utils/apiClient.js" | grep -q "$BACKEND_URL" \
  || fail "frontend is not pointed at $BACKEND_URL (VITE_API_BASE_URL)"
ok "frontend $FRONTEND_URL -> $BACKEND_URL"

for persona in free plus pro buyer nonick; do
  tier="$("$VERIFY_PY" "$SKILL_DIR/scripts/api.py" --as "$persona" --quiet GET /api/billing/me \
    | "$VERIFY_PY" -c 'import json,sys; print(json.load(sys.stdin)["tier"])' 2>/dev/null)" \
    || fail "token for $persona rejected"
  ok "auth $persona -> tier $tier"
done
echo "[doctor] healthy"

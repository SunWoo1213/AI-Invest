#!/usr/bin/env bash
# Stop the instance this VERIFY_ROOT started and delete its scratch state ($VERIFY_ROOT/run).
# Kills only PIDs recorded in state.env whose command line still matches what launch.sh started.
# Server logs and fake deliveries are copied to $VERIFY_ROOT/evidence/_run-<RUN_ID>/ first. Evidence is never deleted.
set -uo pipefail
. "$(dirname "$0")/env.sh"

if [ ! -d "$RUN_DIR" ]; then
  echo "[cleanup] nothing to clean: $RUN_DIR absent"
  exit 0
fi

stop() {  # pid, expected command-line substring
  local pid="$1" marker="$2"
  [ -n "$pid" ] || return 0
  if ps -p "$pid" -o command= 2>/dev/null | grep -q -- "$marker"; then
    for child in $(pgrep -P "$pid" 2>/dev/null); do kill "$child" 2>/dev/null; done
    kill "$pid" 2>/dev/null
    for _ in $(seq 1 20); do ps -p "$pid" >/dev/null 2>&1 || break; sleep 0.25; done
    ps -p "$pid" >/dev/null 2>&1 && kill -9 "$pid" 2>/dev/null
    echo "[cleanup] stopped pid $pid ($marker)"
  else
    echo "[cleanup] pid $pid is gone or not ours; left alone"
  fi
}
stop "${BACKEND_PID:-}" "serve_backend.py"
stop "${FRONTEND_PID:-}" "--port ${FRONTEND_PORT:-none}"

keep="$EVIDENCE_ROOT/_run-${RUN_ID:-unknown}"
mkdir -p "$keep"
for name in backend.log frontend.log fake_deliveries.jsonl seed.json; do
  [ -f "$RUN_DIR/$name" ] && cp "$RUN_DIR/$name" "$keep/"
done

case "$RUN_DIR" in
  "$VERIFY_ROOT"/run) rm -rf -- "$RUN_DIR" ;;
  *) echo "[cleanup] refusing to delete unexpected path $RUN_DIR" >&2; exit 1 ;;
esac
echo "[cleanup] removed $RUN_DIR; run logs kept in $keep; evidence kept in $EVIDENCE_ROOT"

#!/usr/bin/env bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
#
# BCH FAUCET WATCHDOG — restarts bch-faucet.service if it dies or stops
# answering its health endpoint.
#
# Ported from business-health-monitor/self_heal_wrappers/faucet_watchdog.sh,
# which pointed at /home/livings/Projects/finance/bch-faucet on the old host.
# Paths here are for the current account and the repo's real location.
#
# Usage: bch-faucet-watchdog.sh [--once]
#
set -euo pipefail

SERVICE="bch-faucet.service"
PORT="${FAUCET_PORT:-3401}"
HEALTH_URL="http://127.0.0.1:${PORT}/api/health"
PROJECT_DIR="${FAUCET_DIR:-$HOME/Projects/bch-faucet}"
ENV_FILE="${PROJECT_DIR}/.env"
LOG_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/watchdog"
LOG_FILE="${LOG_DIR}/bch-faucet-watchdog.log"

CHECK_INTERVAL="${WATCHDOG_INTERVAL:-30}"
ONCE=false

for arg in "$@"; do
  case "$arg" in
    --once) ONCE=true ;;
  esac
done

mkdir -p "$LOG_DIR" 2>/dev/null || true
touch "$LOG_FILE" 2>/dev/null || true

log() {
  local level="$1"; shift
  local ts
  ts=$(date '+%Y-%m-%d %H:%M:%S')
  echo "[${ts}] [${level}] $*" | tee -a "$LOG_FILE"
  logger -t "watchdog-bch-faucet" -p "daemon.${level}" "$*" 2>/dev/null || true
}

health_check() {
  curl -sf --max-time 10 "$HEALTH_URL" >/dev/null 2>&1
}

check_env() {
  if [[ ! -f "$ENV_FILE" ]]; then
    log "ERROR" ".env missing at ${ENV_FILE} — the service cannot authenticate to the node"
    return 1
  fi
  if [[ ! -s "$ENV_FILE" ]]; then
    log "ERROR" ".env exists but is empty"
    return 1
  fi
  # Never log secret values — only report presence.
  if ! grep -qE '^[[:space:]]*BCH_RPC_PASSWORD[[:space:]]*=[[:space:]]*[^[:space:]]' "$ENV_FILE"; then
    log "ERROR" "BCH_RPC_PASSWORD is unset or empty in ${ENV_FILE}"
    return 1
  fi
  log "INFO" ".env verified present with a non-empty RPC password"
  return 0
}

heal() {
  log "WARN" "Health check FAILED for ${SERVICE} — attempting restart"
  if ! check_env; then
    log "ERROR" "Cannot auto-heal: configuration is incomplete. Manual intervention required."
    return 1
  fi
  log "INFO" "Restarting ${SERVICE}"
  if systemctl --user restart "$SERVICE" 2>&1 | tee -a "$LOG_FILE"; then
    local waited=0
    while (( waited < 30 )); do
      sleep 2
      waited=$(( waited + 2 ))
      if health_check; then
        log "INFO" "${SERVICE} healthy after ${waited}s — heal OK"
        return 0
      fi
    done
    log "ERROR" "${SERVICE} did not become healthy within 30s of restart"
    return 1
  fi
  log "ERROR" "Failed to issue restart for ${SERVICE}"
  return 1
}

run_once() {
  log "INFO" "=== SINGLE-RUN MODE ==="
  local state
  state=$(systemctl --user is-active "$SERVICE" 2>/dev/null || echo inactive)
  log "INFO" "Service state: ${state}"
  if [[ "$state" == "active" ]] && health_check; then
    log "INFO" "Health check PASSED"
  else
    heal || true
  fi
  log "INFO" "=== SINGLE-RUN COMPLETE ==="
}

run_loop() {
  log "INFO" "Watchdog started for ${SERVICE} (interval=${CHECK_INTERVAL}s)"
  trap 'log "INFO" "SIGTERM received — exiting"; exit 0' TERM INT
  while true; do
    local state
    state=$(systemctl --user is-active "$SERVICE" 2>/dev/null || echo inactive)
    if [[ "$state" != "active" ]]; then
      log "WARN" "Service state: ${state} — healing"
      heal || true
    elif ! health_check; then
      log "WARN" "Service active but health check failed — healing"
      heal || true
    else
      log "DEBUG" "OK — service active and healthy"
    fi
    sleep "$CHECK_INTERVAL"
  done
}

if $ONCE; then
  run_once
else
  run_loop
fi

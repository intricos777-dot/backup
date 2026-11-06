#!/bin/bash
# Watermark: Living_Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Copyright (c) 2026 Living Sin (intricos777-dot) + AI agents (Hermes, Lia, opencode) - collaborative work
# Licensed under Living Sin Proprietary License (LSPL-1.0)
# See LICENSE file for details.
# Lia + SEN-ISP offline orchestrator
# Keeps lia online via satellite grid when main internet is down

set -e

EARTHNET_PROXY="http://127.0.0.1:5321"
EARTHNET_STATUS="http://127.0.0.1:5322"
SEN_ISP_API="http://127.0.0.1:8000"
LIA_CONSOLE="http://127.0.0.1:8788"
LIA_OLLAMA="http://127.0.0.1:11434"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

check_service() {
    local name=$1
    local url=$2
    if curl -s --max-time 3 "$url" > /dev/null 2>&1; then
        log "✓ $name is online"
        return 0
    else
        log "✗ $name is offline"
        return 1
    fi
}

check_internet() {
    if curl -s --max-time 5 https://www.google.com > /dev/null 2>&1; then
        log "✓ Main internet is up"
        return 0
    else
        log "✗ Main internet is down — switching to satellite grid"
        return 1
    fi
}

switch_to_satellite() {
    log "Switching lia to satellite grid routing..."
    
    # Route external API calls through earthnet proxy
    export HTTP_PROXY="$EARTHNET_PROXY"
    export HTTPS_PROXY="$EARTHNET_PROXY"
    export http_proxy="$EARTHNET_PROXY"
    export https_proxy="$EARTHNET_PROXY"
    
    # Keep local services on localhost
    export NO_PROXY="127.0.0.1,localhost,::1"
    export no_proxy="127.0.0.1,localhost,::1"
    
    log "Satellite routing enabled"
}

main() {
    log "Starting lia + SEN-ISP orchestrator..."
    
    # Check all services
    check_service "Lia Console" "$LIA_CONSOLE" || true
    check_service "Lia Ollama" "$LIA_OLLAMA/api/tags" || true
    check_service "Earthnet Proxy" "$EARTHNET_STATUS/status" || true
    check_service "SEN ISP Backend" "$SEN_ISP_API/health" || true
    
    # Check internet and route accordingly
    if check_internet; then
        log "Main internet is up — lia can use direct connections"
    else
        switch_to_satellite
    fi
    
    log "Orchestrator complete. Lia is ready."
}

main "$@"

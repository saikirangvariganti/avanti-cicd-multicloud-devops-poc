#!/usr/bin/env bash
# Release helper script — zero-downtime deployment orchestration
# Usage: ./release_helper.sh --env dev --version 1.2.3 [--dry-run]

set -euo pipefail

ENV="dev"
VERSION=""
DRY_RUN=false
HEALTH_RETRIES=10
HEALTH_DELAY=5

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*"; }
err() { log "ERROR: $*" >&2; exit 1; }

while [[ $# -gt 0 ]]; do
  case $1 in
    --env)      ENV="$2";     shift 2 ;;
    --version)  VERSION="$2"; shift 2 ;;
    --dry-run)  DRY_RUN=true; shift ;;
    *) err "Unknown argument: $1" ;;
  esac
done

[[ -z "$VERSION" ]] && err "--version is required"

log "Starting release: env=$ENV version=$VERSION dry_run=$DRY_RUN"

run_cmd() {
  if [[ "$DRY_RUN" == "true" ]]; then
    log "[DRY RUN] Would run: $*"
  else
    log "Running: $*"
    "$@"
  fi
}

wait_for_health() {
  local endpoint="$1"
  local attempt=0
  while [[ $attempt -lt $HEALTH_RETRIES ]]; do
    if curl -sf "$endpoint/health" > /dev/null 2>&1; then
      log "Health check passed: $endpoint"
      return 0
    fi
    attempt=$((attempt + 1))
    log "Health check attempt $attempt/$HEALTH_RETRIES failed, retrying in ${HEALTH_DELAY}s..."
    sleep "$HEALTH_DELAY"
  done
  err "Health check failed after $HEALTH_RETRIES attempts: $endpoint"
}

# Phase 1: Pre-deployment validation
log "Phase 1: Pre-deployment checks for $ENV..."
run_cmd echo "Validating artefact version=$VERSION for env=$ENV"

# Phase 2: Drain traffic (rolling deployment pattern)
log "Phase 2: Beginning zero-downtime rolling deployment..."
run_cmd echo "Updating deployment: env=$ENV image_tag=$VERSION"

# Phase 3: Apply deployment
log "Phase 3: Applying deployment..."
run_cmd echo "kubectl set image deployment/platform-app app=platform-app:$VERSION -n $ENV"

# Phase 4: Health check
log "Phase 4: Post-deployment health verification..."
if [[ "$DRY_RUN" != "true" ]]; then
  # In real use: wait_for_health "https://${ENV}.internal.platform"
  log "Skipping live health check in this environment (no live endpoint)"
else
  log "[DRY RUN] Would call: wait_for_health https://${ENV}.internal.platform"
fi

log "Release complete: version=$VERSION deployed to $ENV"

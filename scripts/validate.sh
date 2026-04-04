#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ ! -f "$ROOT_DIR/.env" ]; then
  echo ".env missing. Run scripts/bootstrap.sh" 1>&2
  exit 1
fi

required_files=(
  "$ROOT_DIR/config/hermes/overseer/config.yaml"
  "$ROOT_DIR/config/hermes/worker/config.yaml"
  "$ROOT_DIR/config/openclaw/openclaw.json"
  "$ROOT_DIR/config/deer-flow/config.yaml"
  "$ROOT_DIR/config/deer-flow/extensions_config.json"
)

for f in "${required_files[@]}"; do
  if [ ! -f "$f" ]; then
    echo "Missing required file: $f" 1>&2
    exit 1
  fi
done

if ! docker compose -f "$ROOT_DIR/docker-compose.yml" config >/dev/null; then
  echo "docker compose config failed" 1>&2
  exit 1
fi

echo "Validation OK." 1>&2

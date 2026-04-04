#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT_DIR/.env"

if [ ! -f "$ENV_FILE" ]; then
  cp "$ROOT_DIR/.env.example" "$ENV_FILE"
fi

OPENCLAW_TOKEN=$(openssl rand -hex 24)
BETTER_AUTH_SECRET=$(openssl rand -hex 32)

update_env() {
  local key="$1"
  local value="$2"
  if grep -q "^${key}=" "$ENV_FILE"; then
    sed -i "s|^${key}=.*|${key}=${value}|" "$ENV_FILE"
  else
    echo "${key}=${value}" >> "$ENV_FILE"
  fi
}

update_env "OPENCLAW_GATEWAY_TOKEN" "$OPENCLAW_TOKEN"
update_env "BETTER_AUTH_SECRET" "$BETTER_AUTH_SECRET"

chmod 600 "$ENV_FILE"

echo "Wrote OPENCLAW_GATEWAY_TOKEN and BETTER_AUTH_SECRET to .env" 1>&2

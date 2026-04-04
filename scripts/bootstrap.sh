#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

mkdir -p "$ROOT_DIR/data" "$ROOT_DIR/data/hermes" "$ROOT_DIR/data/openclaw" "$ROOT_DIR/data/workspace" \
  "$ROOT_DIR/data/deer-flow" "$ROOT_DIR/data/eliza-postgres" "$ROOT_DIR/data/caddy" "$ROOT_DIR/data/caddy-config"

if [ ! -f "$ROOT_DIR/.env" ]; then
  cp "$ROOT_DIR/.env.example" "$ROOT_DIR/.env"
  echo "Created .env from .env.example. Fill in secrets before running." 1>&2
fi

if [ ! -f "$ROOT_DIR/config/deer-flow/config.yaml" ]; then
  cp "$ROOT_DIR/vendor/deer-flow/config.example.yaml" "$ROOT_DIR/config/deer-flow/config.yaml"
fi

if [ ! -f "$ROOT_DIR/config/deer-flow/extensions_config.json" ]; then
  cp "$ROOT_DIR/vendor/deer-flow/extensions_config.example.json" "$ROOT_DIR/config/deer-flow/extensions_config.json"
fi

if command -v docker >/dev/null 2>&1; then
  if ! docker info >/dev/null 2>&1; then
    echo "Docker is installed but not running. Start Docker and rerun." 1>&2
  fi
else
  echo "Docker is not installed. Install Docker Engine and Compose plugin." 1>&2
fi

# Build OpenClaw adapter (optional but recommended)
if command -v npm >/dev/null 2>&1; then
  pushd "$ROOT_DIR/vendor/openclaw-adapter" >/dev/null
  npm install
  npm run build
  popd >/dev/null
else
  echo "npm not found. Skipping openclaw-adapter build. Install Node.js to build it." 1>&2
fi

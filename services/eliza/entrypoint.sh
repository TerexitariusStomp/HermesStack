#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${ELIZA_PROJECT_HOME:-/app/project}"
PROJECT_NAME="${ELIZA_PROJECT_NAME:-eliza-project}"
PROJECT_DIR="${PROJECT_ROOT}/${PROJECT_NAME}"

mkdir -p "${PROJECT_ROOT}"

if [ ! -f "${PROJECT_DIR}/package.json" ]; then
  echo "[eliza] No project found at ${PROJECT_DIR}. Creating a default TypeScript project..."
  cd "${PROJECT_ROOT}"
  elizaos create "${PROJECT_NAME}" --yes
fi

cd "${PROJECT_DIR}"

if [ ! -d node_modules ]; then
  echo "[eliza] Installing dependencies..."
  bun install
fi

if [ -n "${DATABASE_URL:-}" ]; then
  echo "[eliza] DATABASE_URL is set. Using external database."
fi

exec elizaos start

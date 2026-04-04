#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="${ELIZA_PROJECT_HOME:-/app/project}"
PROJECT_NAME="${ELIZA_PROJECT_NAME:-eliza-project}"
PROJECT_DIR="${PROJECT_ROOT}/${PROJECT_NAME}"

mkdir -p "${PROJECT_ROOT}"

if [ ! -f "${PROJECT_DIR}/package.json" ]; then
  echo "[eliza] No project found at ${PROJECT_DIR}. Creating a default TypeScript project..."
  info_json="$(elizaos info --json || true)"
  if [ -n "${info_json}" ]; then
    example_name=$(node -e 'let data="";process.stdin.on("data",d=>data+=d);process.stdin.on("end",()=>{try{const j=JSON.parse(data);const ex=(j.examples||[]).find(e=>(e.languages||[]).some(l=>l.language==="typescript"))||j.examples?.[0];console.log(ex?.name||"chat");}catch{console.log("chat");}});' <<< "${info_json}")
  else
    example_name="chat"
  fi
  echo "[eliza] Using example: ${example_name}"
  elizaos create "${PROJECT_DIR}" --language typescript --example "${example_name}" --yes
fi

cd "${PROJECT_DIR}"

if [ ! -d node_modules ]; then
  echo "[eliza] Installing dependencies..."
  npm install
fi

if [ -n "${DATABASE_URL:-}" ]; then
  echo "[eliza] DATABASE_URL is set. Using external database."
fi

exec elizaos start

#!/usr/bin/env bash
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: restore.sh <backup.tar.gz>" 1>&2
  exit 1
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCHIVE="$1"

tar -xzf "$ARCHIVE" -C "$ROOT_DIR"

echo "Restore complete." 1>&2

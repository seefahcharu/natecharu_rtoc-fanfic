#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$ROOT/.venv/bin/python"

if [[ ! -x "$PY" ]]; then
  cat >&2 <<'EOF'
No .venv found. Create it first:
  python3.14 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
EOF
  exit 1
fi

exec "$PY" -m mythos "$@"

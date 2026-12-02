#!/usr/bin/env bash
set -euo pipefail
echo "Python: $(python3 --version)"
echo "Git: $(git --version)"
if command -v docker >/dev/null 2>&1; then
  docker --version
  docker compose version
else
  echo "Docker not found (optional for Phase 0)."
fi

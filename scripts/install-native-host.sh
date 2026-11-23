#!/usr/bin/env bash
# Thin wrapper so the host can be installed from Git Bash.
# Set PYTHON to use a specific interpreter, e.g. PYTHON=py ./scripts/install-native-host.sh
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec "${PYTHON:-python}" "$repo_root/native-host/install.py" "$@"

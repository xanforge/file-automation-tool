#!/usr/bin/env bash
# Run File Automation Tool from a clone (Linux/macOS). No install needed.
# Usage: ./run.sh demo | ./run.sh organize ./my_files [--execute] | ...
set -euo pipefail
cd "$(dirname "$0")"
exec python3 ./file-automation-tool "$@"

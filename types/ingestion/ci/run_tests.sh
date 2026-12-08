#!/usr/bin/env bash
# Run the flow repo's unit tests, if it ships any. Owned centrally, same for every flow.
set -euo pipefail

FLOW_DIR="${1:-.}"

if [ -d "${FLOW_DIR}/tests" ]; then
  python -m unittest discover -s "${FLOW_DIR}/tests"
else
  echo "no tests/ directory — nothing to run"
fi

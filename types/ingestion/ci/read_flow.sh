#!/usr/bin/env bash
# Read a flow (its config + SQL) into step outputs, so the pipeline can send it to the
# dag-builders repo for validation. Writes to $GITHUB_OUTPUT: config, transform_sql, check_sql.
set -euo pipefail

FLOW_DIR="${1:-.}"

{
  echo "config<<__EOF__";        cat "${FLOW_DIR}/flow.json";                                       echo "__EOF__"
  echo "transform_sql<<__EOF__"; if [ -f "${FLOW_DIR}/transform.sql" ]; then cat "${FLOW_DIR}/transform.sql"; fi; echo "__EOF__"
  echo "check_sql<<__EOF__";     if [ -f "${FLOW_DIR}/check.sql" ];     then cat "${FLOW_DIR}/check.sql";     fi; echo "__EOF__"
} >> "${GITHUB_OUTPUT:?this script runs in GitHub Actions (GITHUB_OUTPUT not set)}"

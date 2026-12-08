#!/usr/bin/env bash
# Deploy an ingestion flow to a Cloud Composer environment.
#
# Owned centrally and identical for every *-ingestion repo: the leaf repo contributes
# only its flow (flow.json + transform.sql [+ check.sql]); where it lands and how it's
# promoted is the platform's concern. The developer writes no Python — this step
# **generates** the DAG file from the platform's generic ingestion template.
#
# Safe by default: it only performs a real deploy when COMPOSER_DEPLOY=1 is explicitly
# set (the CI sets it). Otherwise — and on any local run — it's a dry-run.
set -euo pipefail

PATTERN="ingestion"
ENVIRONMENT="${1:?usage: deploy_to_composer.sh <env> [flow_dir]}"
FLOW_DIR="${2:-.}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Flow name straight from flow.json with jq (available on CI runners) — no Python needed.
FLOW_NAME="$(jq -r '.name' "${FLOW_DIR}/flow.json")"
BUCKET="gs://composer-${ENVIRONMENT}-bucket/dags/${FLOW_NAME}/"

# Generate the DAG: copy the platform's generic ingestion template into the flow folder,
# named <dag name>_<pattern>.py (it reads flow.json + transform.sql at parse time).
DAG_FILE="${FLOW_DIR}/${FLOW_NAME}_${PATTERN}.py"
cp "${SCRIPT_DIR}/dag_template.py" "${DAG_FILE}"
echo "Generated ${DAG_FILE} from the ${PATTERN} template"

echo "Deploying flow '${FLOW_NAME}' to '${ENVIRONMENT}' -> ${BUCKET}"

if [ "${COMPOSER_DEPLOY:-}" = "1" ] \
   && command -v gcloud >/dev/null 2>&1 \
   && gcloud auth list --filter=status:ACTIVE --format='value(account)' 2>/dev/null | grep -q .; then
  gcloud storage rsync -r "${FLOW_DIR}" "${BUCKET}" --exclude='^\..*'
  echo "Synced ${FLOW_NAME} to ${ENVIRONMENT}."
else
  echo "[dry-run] set COMPOSER_DEPLOY=1 (with authenticated gcloud) to actually deploy. Would run:"
  echo "  gcloud storage rsync -r '${FLOW_DIR}' '${BUCKET}' --exclude='^\\..*'"
fi

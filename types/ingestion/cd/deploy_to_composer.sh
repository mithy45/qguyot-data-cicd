#!/usr/bin/env bash
# Deploy an ingestion flow to a Cloud Composer environment.
#
# Owned centrally and identical for every *-ingestion repo: the leaf repo contributes
# only its flow folder; where it lands and how it's promoted is the platform's concern.
# The flow folder is synced to the environment's Composer bucket under dags/<flow>/.
# (The shared builder library is synced to plugins/ separately — see qguyot-airflow-dag-builders.)
#
# Safe by default: it only performs a real deploy when COMPOSER_DEPLOY=1 is explicitly
# set (the CI sets it). Otherwise — and on any local run — it's a dry-run, so it never
# touches a bucket by accident just because some gcloud account happens to be active.
set -euo pipefail

ENVIRONMENT="${1:?usage: deploy_to_composer.sh <env> [flow_dir]}"
FLOW_DIR="${2:-.}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

FLOW_NAME="$(python3 -c "import json;print(json.load(open('${FLOW_DIR}/flow.json'))['name'])")"
BUCKET="gs://composer-${ENVIRONMENT}-bucket/dags/${FLOW_NAME}/"

# Provide the DAG: the developer writes no Python — we drop the platform's generic
# ingestion DAG template into the flow folder as dag.py. It reads flow.json + transform.sql
# at parse time, so the same template serves every ingestion flow.
cp "${SCRIPT_DIR}/../dag_template.py" "${FLOW_DIR}/dag.py"
echo "Rendered ${FLOW_DIR}/dag.py from the platform ingestion template"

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

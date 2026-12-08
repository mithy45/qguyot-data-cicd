"""Generic ingestion DAG — provided by the platform, identical for every ingestion flow.

The developer never writes this file. The central CD drops it into each flow folder at
deploy time (as `dag.py`), next to the flow's `flow.json` and `transform.sql`. At parse
time it reads those two files from its own folder and builds the same shape every time:

    load_raw  ->  transform

- `load_raw` loads the globbed source files into a **date-sharded** raw table.
- `transform` runs the flow's `transform.sql` (INSERT INTO the target, with transforms).

This is an "# Airflow DAG" (the comment also satisfies Airflow's safe_mode).
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from airflow import DAG
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator

_flow_dir = Path(__file__).resolve().parent
_cfg = json.loads((_flow_dir / "flow.json").read_text())
_ing = _cfg["ingestion"]
_transform_sql = (_flow_dir / "transform.sql").read_text()

with DAG(
    dag_id=_cfg["name"],
    schedule=_cfg.get("schedule", "@daily"),
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["ingestion"],
) as dag:
    load_raw = GCSToBigQueryOperator(
        task_id="load_raw",
        bucket=_ing["source_bucket"],
        source_objects=[_ing["source_glob"]],                    # a glob — GCS matches it natively
        source_format=_ing["file_format"],
        destination_project_dataset_table=_ing["raw_table"] + "_{{ ds_nodash }}",  # date-sharded
        write_disposition="WRITE_TRUNCATE",
    )

    transform = BigQueryInsertJobOperator(
        task_id="transform",
        configuration={
            "query": {
                "query": _transform_sql,                         # the flow's own INSERT INTO target
                "useLegacySql": False,
                "queryParameters": [
                    {
                        "name": "run_date",
                        "parameterType": {"type": "STRING"},
                        "parameterValue": {"value": "{{ ds_nodash }}"},  # binds @run_date
                    }
                ],
            }
        },
    )

    load_raw >> transform

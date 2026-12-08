"""Generic ingestion DAG — provided by the platform, identical for every ingestion flow.

The developer never writes this file. The central CD drops it into each flow folder as
`dag.py`, next to the flow's `flow.json`. It delegates entirely to the shared `dagbuilders`
library (synced to Composer's `plugins/` — see qguyot-airflow-dag-builders): read the
config, build the DAG. One template, every flow.
"""
import json
from pathlib import Path

from dagbuilders import IngestionBuilder, IngestionConfig

_flow_dir = Path(__file__).resolve().parent  # this flow's folder: flow.json (and its files)
_raw = json.loads((_flow_dir / "flow.json").read_text())

# Airflow discovers this module-level `dag`.
dag = IngestionBuilder(IngestionConfig.from_dict(_raw, base_dir=_flow_dir)).build()

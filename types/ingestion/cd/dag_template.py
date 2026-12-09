"""Generic ingestion DAG — provided by the platform, identical for every ingestion flow.

The developer never writes this file. The central CD drops it into each flow folder as
`dag.py`, next to the flow's `flow.json`. It delegates entirely to the shared `dagbuilders`
library (synced to Composer's `plugins/` — see qguyot-airflow-dag-builders): read the
config, build the DAG. One template, every flow.
"""
from pathlib import Path

from dagbuilders import IngestionBuilder, IngestionConfig

_flow_dir = Path(__file__).resolve().parent  # this flow's folder: flow.json (and its files)
# from_json renders flow.json as a Jinja template first, so it can reference {{ env }}
# (no real per-environment wiring yet — env always resolves to "dev").
_config = IngestionConfig.from_json((_flow_dir / "flow.json").read_text(), base_dir=_flow_dir)

# Airflow discovers this module-level `dag`.
dag = IngestionBuilder(_config).build()

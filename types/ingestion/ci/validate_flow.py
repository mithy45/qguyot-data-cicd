#!/usr/bin/env python3
"""Validate an ingestion flow repo before it ships.

Pure standard library — runs in CI with no dependencies. It checks that `flow.json`
is well-formed, that the ingestion contract is complete, and that the files it points
to exist. Catching this here means a broken flow never reaches Cloud Composer (where a
DAG that fails to parse ships *nothing*, silently).

    python3 validate_flow.py <flow_dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_FORMATS = {"CSV", "NEWLINE_DELIMITED_JSON", "AVRO", "PARQUET", "ORC"}
REQUIRED_INGESTION_KEYS = ["project", "source_bucket", "source_glob", "file_format", "raw_table", "target_table"]


def validate(flow_dir: Path) -> list[str]:
    errors: list[str] = []

    flow_file = flow_dir / "flow.json"
    if not flow_file.is_file():
        return [f"missing flow.json in {flow_dir}"]

    try:
        data = json.loads(flow_file.read_text())
    except json.JSONDecodeError as exc:
        return [f"flow.json is not valid JSON: {exc}"]

    if not data.get("name"):
        errors.append("flow.json: 'name' is required")

    ingestion = data.get("ingestion") or {}
    for key in REQUIRED_INGESTION_KEYS:
        if not ingestion.get(key):
            errors.append(f"flow.json: ingestion.{key} is required")

    fmt = ingestion.get("file_format")
    if fmt and fmt not in ALLOWED_FORMATS:
        errors.append(
            f"flow.json: unsupported file_format {fmt!r} "
            f"(allowed: {', '.join(sorted(ALLOWED_FORMATS))})"
        )

    if not (flow_dir / "transform.sql").is_file():
        errors.append("missing transform.sql (the INSERT INTO target query the flow runs)")

    return errors


def main(argv: list[str]) -> int:
    flow_dir = Path(argv[1] if len(argv) > 1 else ".")
    errors = validate(flow_dir)
    if errors:
        print(f"Flow validation FAILED for {flow_dir}:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"Flow validation OK for {flow_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

#!/usr/bin/env python3
"""Validate an ingestion flow before it ships.

No validation rules live here: it builds the flow's config through the shared library's
``IngestionConfig.validate`` — the single source of truth — and reports whatever errors
come back. (The library must be importable; the CI puts it on the PYTHONPATH.)

    python3 validate_flow.py <flow_dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from dagbuilders import IngestionConfig


def main(argv: list[str]) -> int:
    flow_dir = Path(argv[1] if len(argv) > 1 else ".")

    flow_file = flow_dir / "flow.json"
    if not flow_file.is_file():
        print(f"Flow validation FAILED: missing flow.json in {flow_dir}")
        return 1

    try:
        data = json.loads(flow_file.read_text())
    except json.JSONDecodeError as exc:
        print(f"Flow validation FAILED: flow.json is not valid JSON: {exc}")
        return 1

    errors = IngestionConfig.validate(data, base_dir=flow_dir)
    if errors:
        print(f"Flow validation FAILED for {flow_dir}:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"Flow validation OK for {flow_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

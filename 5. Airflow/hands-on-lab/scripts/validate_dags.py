#!/usr/bin/env python3
"""Validate all lab DAGs load without import errors (run inside Airflow container)."""

from __future__ import annotations

import sys
from pathlib import Path

DAG_FOLDER = Path("/opt/airflow/dags")
if not DAG_FOLDER.is_dir():
    DAG_FOLDER = Path(__file__).resolve().parent.parent / "dags"


def main() -> int:
    from airflow.models import DagBag

    print("Scanning:", DAG_FOLDER)
    bag = DagBag(dag_folder=str(DAG_FOLDER), include_examples=False, read_dags_from_db=False)
    errors = bag.import_errors
    if errors:
        print("IMPORT ERRORS:")
        for path, msg in errors.items():
            print(" -", path)
            print(msg)
    dags = sorted(bag.dags.keys())
    print(f"Loaded {len(dags)} DAG(s):")
    for dag_id in dags:
        if dag_id.startswith("lab_"):
            print(" ", dag_id)
    lab_count = sum(1 for d in dags if d.startswith("lab_"))
    if lab_count < 14:
        print(f"WARNING: expected 14 lab_* dag_ids, found {lab_count}")
    if errors:
        return 1
    print("OK — no import errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
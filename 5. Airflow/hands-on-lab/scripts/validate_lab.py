#!/usr/bin/env python3
"""Full hands-on lab validation: DagBag imports + optional dag test runs."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

DAG_FOLDER = Path("/opt/airflow/dags")
if not DAG_FOLDER.is_dir():
    DAG_FOLDER = Path(__file__).resolve().parent.parent / "dags"

LAB_DAG_IDS = [
    "lab_00_hello_operators",
    "lab_01_taskflow_api",
    "lab_02_scheduling_and_catchup",
    "lab_03_xcom_and_taskflow",
    "lab_04_branching",
    "lab_05_file_sensor",
    "lab_06a_dataset_producer",
    "lab_06b_dataset_consumer",
    "lab_07_params_and_templating",
    "lab_08_task_groups",
    "lab_09_dynamic_task_mapping",
    "lab_10_etl_idempotent_pattern",
    "lab_11_callbacks_and_slack_pattern",
    "lab_12_fan_in_trigger_rules",
]

INBOX_FLAG = Path("/opt/airflow/data/inbox/ready.flag")
if not INBOX_FLAG.parent.is_dir():
    INBOX_FLAG = Path(__file__).resolve().parent.parent / "data" / "inbox" / "ready.flag"


def ensure_fs_default_connection() -> None:
    """FileSensor (lab_05) needs fs_default — idempotent add."""
    subprocess.run(
        [
            "airflow",
            "connections",
            "add",
            "fs_default",
            "--conn-type",
            "fs",
            "--conn-extra",
            '{"path": "/"}',
        ],
        check=False,
        capture_output=True,
        text=True,
    )


def validate_imports() -> int:
    from airflow.models import DagBag

    print("=== DagBag import check ===")
    bag = DagBag(dag_folder=str(DAG_FOLDER), include_examples=False, read_dags_from_db=False)
    if bag.import_errors:
        for path, msg in bag.import_errors.items():
            print("IMPORT ERROR:", path)
            print(msg)
        return 1
    loaded = sorted(d for d in bag.dags if d.startswith("lab_"))
    missing = [d for d in LAB_DAG_IDS if d not in loaded]
    extra = [d for d in loaded if d not in LAB_DAG_IDS]
    print(f"Loaded {len(loaded)} lab DAG(s)")
    if missing:
        print("MISSING:", ", ".join(missing))
        return 1
    if extra:
        print("EXTRA:", ", ".join(extra))
    print("OK imports")
    return 0


def validate_dag_tests(execution_date: str) -> int:
    print("\n=== airflow dags test (integration) ===")
    ensure_fs_default_connection()
    INBOX_FLAG.parent.mkdir(parents=True, exist_ok=True)
    INBOX_FLAG.write_text("validate-lab\n", encoding="utf-8")

    failed: list[str] = []
    for dag_id in LAB_DAG_IDS:
        print(f"Testing {dag_id} ...", flush=True)
        proc = subprocess.run(
            ["airflow", "dags", "test", dag_id, execution_date],
            capture_output=True,
            text=True,
        )
        combined = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0 or "DagRun failed" in combined or "state=failed" in combined:
            failed.append(dag_id)
            print("  FAIL")
            print(combined[-1500:])
        else:
            print("  OK")
    if failed:
        print("\nFailed DAG tests:", ", ".join(failed))
        return 1
    print(f"\nOK — all {len(LAB_DAG_IDS)} dag tests passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--imports-only",
        action="store_true",
        help="Only run DagBag parse (fast)",
    )
    parser.add_argument(
        "--execution-date",
        default="2024-01-01",
        help="Logical date for airflow dags test",
    )
    args = parser.parse_args()
    code = validate_imports()
    if code != 0:
        return code
    if args.imports_only:
        return 0
    return validate_dag_tests(args.execution_date)


if __name__ == "__main__":
    raise SystemExit(main())
#!/usr/bin/env python3
"""Execute validation for hands-on-notebooks (run inside Docker or locally with Java)."""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = sorted((ROOT / "notebooks").glob("[0-9][0-9] — *.ipynb"))
DATA_DIR = ROOT / "data"
REQUIRED_DATA = [
    "employees.csv",
    "departments.csv",
    "orders.csv",
    "products.csv",
    "events.jsonl",
]


def check_data_files() -> list[str]:
    errors = []
    for name in REQUIRED_DATA:
        p = DATA_DIR / name
        if not p.is_file():
            errors.append(f"Missing data file: {p}")
        elif p.stat().st_size == 0:
            errors.append(f"Empty data file: {p}")
    return errors


def check_spark_common() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(ROOT / "notebooks"))
    try:
        from spark_common import data_path, get_spark, repo_root, stop_spark  # noqa: PLC0415

        if not Path(data_path("employees.csv")).is_file():
            errors.append(f"data_path broken: {data_path('employees.csv')}")
        if not (repo_root() / "data" / "employees.csv").is_file():
            errors.append(f"repo_root missing data/: {repo_root()}")
        spark = get_spark("validate-smoke")
        try:
            version = spark.version
            ui = spark.sparkContext.uiWebUrl
            if not version:
                errors.append("Empty spark.version")
            if not ui or not ui.startswith("http"):
                errors.append(f"Bad Spark UI URL: {ui}")
            n = spark.range(10).count()
            if n != 10:
                errors.append(f"spark.range(10).count() = {n}")
        finally:
            stop_spark(spark)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"spark_common smoke failed: {exc}")
    return errors


def spark_ui_reachable(spark) -> tuple[bool, str]:
    url = spark.sparkContext.uiWebUrl
    if not url:
        return False, "no uiWebUrl"
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:  # noqa: S310
            if resp.status == 200:
                return True, url
            return False, f"{url} status {resp.status}"
    except urllib.error.URLError as exc:
        return False, f"{url} unreachable: {exc}"


def execute_notebook(path: Path, timeout_sec: int) -> tuple[bool, str]:
    out_dir = ROOT / ".validate-output"
    out_dir.mkdir(exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "jupyter",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        path.name,
        f"--ExecutePreprocessor.timeout={timeout_sec}",
        "--output-dir",
        str(out_dir),
        "--output",
        path.name.replace(" ", "_"),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT / "notebooks")
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout)[-2000:]
        return False, tail
    return True, "ok"


def main() -> int:
    print("=== Data files ===")
    data_errs = check_data_files()
    for e in data_errs:
        print("FAIL", e)
    if not data_errs:
        print("OK", len(REQUIRED_DATA), "files")

    print("\n=== spark_common + SparkSession ===")
    common_errs = check_spark_common()
    for e in common_errs:
        print("FAIL", e)
    if not common_errs:
        print("OK spark session and count")

    print("\n=== Spark UI (during active session) ===")
    sys.path.insert(0, str(ROOT / "notebooks"))
    from spark_common import get_spark, stop_spark  # noqa: PLC0415

    spark = get_spark("validate-ui")
    ok_ui, ui_msg = spark_ui_reachable(spark)
    print("OK" if ok_ui else "FAIL", ui_msg)
    stop_spark(spark)

    print("\n=== Execute notebooks ===")
    nb_fails: list[str] = []
    for nb in NOTEBOOKS:
        if ".ipynb_checkpoints" in str(nb):
            continue
        timeout = 180 if nb.name.startswith("12 ") else 90
        print(f"Running {nb.name} (timeout {timeout}s) ...", flush=True)
        ok, msg = execute_notebook(nb, timeout)
        if ok:
            print("  OK")
        else:
            print("  FAIL")
            print(msg)
            nb_fails.append(nb.name)

    print("\n=== Summary ===")
    total_fail = len(data_errs) + len(common_errs) + (0 if ok_ui else 1) + len(nb_fails)
    print(f"Notebooks: {len(NOTEBOOKS) - len(nb_fails)}/{len(NOTEBOOKS)} passed")
    if nb_fails:
        print("Failed:", ", ".join(nb_fails))
    return 1 if total_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
"""Lab 01 — TaskFlow API (@dag / @task)."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="lab_01_taskflow_api",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-01"],
    doc_md=__doc__,
)
def lab_01_taskflow_api():
    @task
    def extract() -> list[dict]:
        return [{"id": 1, "value": "a"}, {"id": 2, "value": "b"}]

    @task
    def transform(rows: list[dict]) -> list[dict]:
        return [{**r, "value": r["value"].upper()} for r in rows]

    @task
    def load(rows: list[dict]) -> int:
        print("load rows:", rows)
        return len(rows)

    load(transform(extract()))


lab_01_taskflow_api()
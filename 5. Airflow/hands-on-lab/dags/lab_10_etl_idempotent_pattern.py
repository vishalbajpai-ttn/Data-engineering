"""Lab 10 — Bronze → silver style orchestration (mock extract/load per ds)."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="lab_10_etl_idempotent_pattern",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["hands-on-lab", "lab-10"],
    doc_md=__doc__,
)
def lab_10_etl_idempotent_pattern():
    @task
    def extract(**context) -> str:
        ds = context["ds"]
        return f"bronze/orders/dt={ds}/part-0001.csv"

    @task
    def transform(path: str) -> str:
        return path.replace("bronze", "silver") + ".parquet"

    @task
    def load(silver_path: str, **context) -> None:
        # Idempotent pattern: partition overwrite for logical date
        print(f"overwrite load for ds={context['ds']} -> {silver_path}")

    load(transform(extract()))


lab_10_etl_idempotent_pattern()
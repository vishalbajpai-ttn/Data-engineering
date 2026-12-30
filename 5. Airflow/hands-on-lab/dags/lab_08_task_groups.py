"""Lab 08 — TaskGroup for structured ETL subgraph."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task
from airflow.utils.task_group import TaskGroup


@dag(
    dag_id="lab_08_task_groups",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-08"],
    doc_md=__doc__,
)
def lab_08_task_groups():
    with TaskGroup(group_id="etl_group") as etl_group:
        @task
        def extract() -> str:
            return "raw-batch"

        @task
        def load(batch: str) -> None:
            print("loaded", batch)

        load(extract())

    etl_group


lab_08_task_groups()
"""Lab 09 — Dynamic task mapping (expand)."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="lab_09_dynamic_task_mapping",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-09"],
    doc_md=__doc__,
)
def lab_09_dynamic_task_mapping():
    @task
    def get_partition_ids() -> list[str]:
        return ["2024-01-01", "2024-01-02", "2024-01-03"]

    @task
    def process_partition(partition_id: str) -> str:
        print("process", partition_id)
        return partition_id

    @task
    def summarize(done: list[str]) -> int:
        print("partitions done:", done)
        return len(done)

    partitions = process_partition.expand(partition_id=get_partition_ids())
    summarize(partitions)


lab_09_dynamic_task_mapping()
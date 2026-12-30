"""Lab 12 — Parallel tasks + trigger_rule none_failed_min_one_success."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task
from airflow.operators.empty import EmptyOperator


@dag(
    dag_id="lab_12_fan_in_trigger_rules",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-12"],
    doc_md=__doc__,
)
def lab_12_fan_in_trigger_rules():
    @task
    def branch_a() -> int:
        return 1

    @task
    def branch_b() -> int:
        return 2

    @task
    def combine(a: int, b: int) -> int:
        return a + b

    done = EmptyOperator(
        task_id="done",
        trigger_rule="none_failed_min_one_success",
    )

    combine(branch_a(), branch_b()) >> done


lab_12_fan_in_trigger_rules()
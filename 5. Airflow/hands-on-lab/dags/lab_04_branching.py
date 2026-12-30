"""Lab 04 — BranchPythonOperator pattern with TaskFlow branch."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task
from airflow.operators.empty import EmptyOperator


@dag(
    dag_id="lab_04_branching",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-04"],
    doc_md=__doc__,
)
def lab_04_branching():
    pick = EmptyOperator(task_id="pick_path")

    @task.branch
    def choose_path() -> str:
        # Toggle by editing this return in the UI Params later (lab 07)
        return "path_a"

    path_a = EmptyOperator(task_id="path_a")
    path_b = EmptyOperator(task_id="path_b")
    done = EmptyOperator(task_id="done", trigger_rule="none_failed_min_one_success")

    branch = choose_path()
    pick >> branch >> [path_a, path_b] >> done


lab_04_branching()
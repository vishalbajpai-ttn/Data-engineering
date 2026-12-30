"""Lab 07 — DAG params and Jinja templating in BashOperator."""

from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.models.param import Param
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="lab_07_params_and_templating",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-07"],
    params={
        "environment": Param("dev", type="string", description="dev or prod"),
        "load_date": Param("2024-01-01", type="string"),
    },
    doc_md=__doc__,
) as dag:
    BashOperator(
        task_id="print_context",
        bash_command=(
            'echo "env={{ params.environment }} load_date={{ params.load_date }} ds={{ ds }}"'
        ),
    )
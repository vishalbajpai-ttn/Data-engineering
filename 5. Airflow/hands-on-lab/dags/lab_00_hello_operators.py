"""Lab 00 — Classic BashOperator + PythonOperator (manual trigger)."""

from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


def _say_hello() -> str:
    print("Hello from PythonOperator")
    return "ok"


with DAG(
    dag_id="lab_00_hello_operators",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-00"],
    doc_md=__doc__,
) as dag:
    bash_hello = BashOperator(
        task_id="bash_hello",
        bash_command='echo "Hello from BashOperator"',
    )
    python_hello = PythonOperator(
        task_id="python_hello",
        python_callable=_say_hello,
    )
    bash_hello >> python_hello
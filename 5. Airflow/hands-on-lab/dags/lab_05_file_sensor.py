"""Lab 05 — FileSensor on /opt/airflow/data/inbox (poke mode)."""

from __future__ import annotations

from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.sensors.filesystem import FileSensor

INBOX_FILE = "/opt/airflow/data/inbox/ready.flag"

with DAG(
    dag_id="lab_05_file_sensor",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-05"],
    doc_md=__doc__,
) as dag:
    start = EmptyOperator(task_id="start")
    wait_for_file = FileSensor(
        task_id="wait_for_file",
        filepath=INBOX_FILE,
        poke_interval=10,
        timeout=60 * 30,
        mode="poke",
    )
    consume = BashOperator(
        task_id="consume_file",
        bash_command=f'echo "Processing $(cat {INBOX_FILE})"',
    )
    start >> wait_for_file >> consume
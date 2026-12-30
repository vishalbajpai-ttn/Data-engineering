"""Lab 03 — XCom via TaskFlow return values."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(
    dag_id="lab_03_xcom_and_taskflow",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-03"],
    doc_md=__doc__,
)
def lab_03_xcom_and_taskflow():
    @task
    def producer() -> dict:
        return {"rows": 42, "status": "ok"}

    @task
    def consumer(meta: dict) -> None:
        print("received via XCom:", meta)
        assert meta["rows"] == 42

    consumer(producer())


lab_03_xcom_and_taskflow()
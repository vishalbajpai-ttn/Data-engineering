"""Lab 02 — schedule, catchup=False, default_args retries."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow.decorators import dag, task


@dag(
    dag_id="lab_02_scheduling_and_catchup",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["hands-on-lab", "lab-02"],
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=1),
    },
    doc_md=__doc__,
)
def lab_02_scheduling_and_catchup():
    @task
    def report_logical_date(**context):
        dr = context["dag_run"]
        print("logical / data interval context:")
        print("  ds:", context.get("ds"))
        print("  data_interval_start:", dr.data_interval_start if dr else None)
        print("  data_interval_end:", dr.data_interval_end if dr else None)

    report_logical_date()


lab_02_scheduling_and_catchup()
"""Lab 11 — on_success_callback / on_failure_callback (log only, no real Slack)."""

from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


def _notify(context, status: str) -> None:
    ti = context.get("task_instance")
    print(f"[callback] {status} dag={ti.dag_id} task={ti.task_id} run={ti.run_id}")


def on_success(context):
    _notify(context, "success")


def on_failure(context):
    _notify(context, "failure")


@dag(
    dag_id="lab_11_callbacks_and_slack_pattern",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    tags=["hands-on-lab", "lab-11"],
    doc_md=__doc__,
)
def lab_11_callbacks_and_slack_pattern():
    @task(on_success_callback=on_success, on_failure_callback=on_failure)
    def monitored_task() -> str:
        print("task running — check logs for callback on success")
        return "done"

    monitored_task()


lab_11_callbacks_and_slack_pattern()
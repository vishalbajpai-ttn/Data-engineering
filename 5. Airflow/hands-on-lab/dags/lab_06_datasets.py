"""Lab 06 — Datasets: producer updates outlet; consumer scheduled by dataset."""

from __future__ import annotations

from datetime import datetime

from airflow.datasets import Dataset
from airflow.decorators import dag, task

GOLD_DATASET = Dataset("file:///opt/airflow/data/gold/sales_ready")


@dag(
    dag_id="lab_06a_dataset_producer",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["hands-on-lab", "lab-06"],
    doc_md="Writes gold marker file and publishes dataset outlet.",
)
def lab_06a_dataset_producer():
    @task(outlets=[GOLD_DATASET])
    def publish_gold(**context):
        path = "/opt/airflow/data/gold/sales_ready"
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"ready for ds={context.get('ds')}\n")
        print("wrote", path)

    publish_gold()


@dag(
    dag_id="lab_06b_dataset_consumer",
    start_date=datetime(2024, 1, 1),
    schedule=[GOLD_DATASET],
    catchup=False,
    tags=["hands-on-lab", "lab-06"],
    doc_md="Runs when lab_06a_dataset_producer updates the dataset.",
)
def lab_06b_dataset_consumer():
    @task
    def downstream():
        print("Dataset event received — run downstream reporting mock.")

    downstream()


lab_06a_dataset_producer()
lab_06b_dataset_consumer()
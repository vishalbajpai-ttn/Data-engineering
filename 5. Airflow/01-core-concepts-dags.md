## Table of Contents

- [What Airflow is](#what-airflow-is)
- [DAG and tasks](#dag-and-tasks)
- [DAG run and task instance](#dag-run-and-task-instance)
- [Executor types](#executor-types)
- [Idempotency](#idempotency)
- [Interview Q&A](#interview-qa)

# Airflow core concepts

---

## What Airflow is

**Workflow orchestrator** for **scheduling** and **monitoring** pipelines—not a data processing engine. Runs **Python-defined DAGs** that trigger external work (SQL, Spark, dbt, APIs).

---

## DAG and tasks

```mermaid
flowchart LR
  A[extract] --> B[transform]
  B --> C[load]
```

- **DAG:** directed acyclic graph of **tasks** with dependencies
- **`dag_id`:** unique; **`schedule`** or timetables (cron / `@daily`)
- **`start_date`:** logical scheduling anchor (not “when created”)

---

## DAG run and task instance

| Object | Meaning |
|--------|---------|
| **DAG run** | One execution for interval `2024-01-01` |
| **Task instance** | One task in one DAG run |
| **States** | queued → running → success / failed / skipped / upstream_failed |

**Catchup:** if `catchup=True`, creates runs for all past intervals since `start_date`.

---

## Executor types

| Executor | Where tasks run |
|----------|-----------------|
| **Sequential** | Dev only, single thread |
| **Local** | Parallel processes on one machine |
| **Celery / Kubernetes** | Distributed workers |

**Scheduler** parses DAGs and enqueues task instances; **workers** execute `execute()`.

---

## Idempotency

Orchestration **re-runs** failed tasks; downstream jobs must tolerate **same logical date** reprocessed.

**Pattern:** partition overwrite for `{{ ds }}`, `MERGE` keys, deterministic outputs.

---

## Interview Q&A

**1. Airflow vs cron?**  
**Answer:** Dependencies, UI, retries, backfill, observability, cross-system orchestration.

**2. What is `execution_date` / logical date?**  
**Answer:** **Data interval** label (often period start), not wall-clock start—templates like `{{ ds }}`.

**3. `depends_on_past`?**  
**Answer:** Task instance won’t run until **previous** interval’s same task succeeded.

### Trick questions

**1. “Airflow transforms data internally.”**  
**Answer:** It **triggers** transforms elsewhere unless using PythonOperator with inline code (anti-pattern at scale).
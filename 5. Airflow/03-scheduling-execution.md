## Table of Contents

- [Schedules and timetables](#schedules-and-timetables)
- [Templates and macros](#templates-and-macros)
- [Backfill and clear](#backfill-and-clear)
- [Pools and priorities](#pools-and-priorities)
- [Datasets (data-aware scheduling)](#datasets-data-aware-scheduling)
- [Interview Q&A](#interview-qa)

# Scheduling and execution

---

## Schedules and timetables

- **Cron:** `0 6 * * *` daily 6 UTC
- **Presets:** `@daily`, `@hourly`
- **`max_active_runs`:** limit concurrent DAG runs
- **`dagrun_timeout`:** fail run if too long

Airflow 2.4+ **timetables** customize intervals (data intervals).

---

## Templates and macros

Jinja in fields: `{{ ds }}`, `{{ ds_nodash }}`, `{{ macros.ds_add(ds, -7) }}`

Pass to SQL: `WHERE dt = '{{ ds }}'`

---

## Backfill and clear

- **Backfill:** create DAG runs for historical range
- **Clear task:** reset state to rerun (respects dependencies)

---

## Pools and priorities

**Pools** limit concurrent slots (`spark_pool` = 2)—prevent cluster overload.

**Priority weight** influences scheduling order.

---

## Datasets (data-aware scheduling)

DAG scheduled when **upstream dataset** updates (Airflow 2.4+):

```python
with DAG(schedule=[Dataset("s3://lake/sales")], ...):
```

Event-driven orchestration beyond time-only cron.

---

## Interview Q&A

**1. Why `catchup=False` common?**  
**Answer:** Avoid surprise flood of historical runs on new DAG.

**2. Dataset scheduling vs ExternalTaskSensor?**  
**Answer:** Datasets model **data assets** natively; sensors poll another DAG/task.

### Trick questions

**1. “Schedule at 6am means task finishes by 6am.”**  
**Answer:** **6am** is logical interval trigger; duration depends on workload.
## Table of Contents

- [Operators](#operators)
- [TaskFlow API](#taskflow-api)
- [Sensors](#sensors)
- [Hooks and connections](#hooks-and-connections)
- [XCom](#xcom)
- [Interview Q&A](#interview-qa)

# Operators, sensors, hooks

---

## Operators

| Operator | Use |
|----------|-----|
| **PythonOperator** | Callable |
| **BashOperator** | Shell (careful in prod) |
| **EmptyOperator** | DAG structure / joins |
| **TriggerDagRunOperator** | Cross-DAG |
| **SqlOperator / provider ops** | Snowflake, Postgres, Spark submit |

**Providers:** `apache-airflow-providers-snowflake`, `amazon`, `google`, etc.

---

## TaskFlow API

```python
@dag(schedule="@daily", start_date=...)
def etl():
    @task
    def extract(): ...
    @task
    def load(data): ...
    load(extract())
```

Decorators pass **XCom** implicitly between tasks (small payloads).

---

## Sensors

Wait for external condition (`FileSensor`, `ExternalTaskSensor`, `SqlSensor`).

**Modes:** `poke` vs `reschedule` — **reschedule** frees worker slot between pokes.

**Deferrable operators** (Airflow 2.2+): async wait without holding worker.

---

## Hooks and connections

**Connection** stores URI/credentials (`snowflake_default`).

**Hook** implements API client (`SnowflakeHook.get_conn()`).

Secrets in **env / secrets backend** (Vault, AWS SM)—not plain text in git.

---

## XCom

Cross-communication between tasks via **metadata DB**.

- Store **small** metadata (paths, row counts)—not huge DataFrames
- Custom backends for object storage in large cases

---

## Interview Q&A

**1. Sensor vs operator?**  
**Answer:** **Sensor** blocks until condition; **operator** performs work.

**2. XCom misuse?**  
**Answer:** Passing GB of data—use **staging paths** in object storage instead.

### Trick questions

**1. “PythonOperator runs on scheduler.”**  
**Answer:** Runs on **worker** where task is queued.
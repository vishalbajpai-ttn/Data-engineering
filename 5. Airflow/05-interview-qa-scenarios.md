## Table of Contents

- [Rapid-fire](#rapid-fire)
- [Scenarios](#scenarios)
- [Comparisons](#comparisons)
- [Trick questions](#trick-questions)

# Airflow — interview Q&A

---

## Rapid-fire

**Executor vs worker?** Executor architecture; workers run tasks.

**SubDAG?** Deprecated pattern—use **TaskGroups**.

**TaskGroup?** UI grouping without separate DAG.

**Dynamic task mapping?** Map over list at runtime (`.expand()`).

**Variables vs connections?** Key-value config vs credentials.

**What's a plugin?** Extend UI/operators.

**KubernetesPodOperator?** Run task in K8s pod.

**EMR/ Dataproc operators?** Spin or submit to cloud clusters.

---

## Scenarios

**1. Upstream late—downstream already ran.**  
**Answer:** `ExternalTaskSensor` with logical date alignment; or **datasets**; re-run downstream with clear.

**2. Snowflake task failed mid-merge.**  
**Answer:** Idempotent `MERGE`; transaction; Airflow retry from failed task only if safe.

---

## Comparisons

| | Airflow | Prefect/Dagster |
|--|---------|-----------------|
| **Model** | DAG/time-centric | Event/assets (Dagster) |
| **Adoption** | Very common in DE |

**Luigi:** older, task graph, less UI ecosystem.

**cron + scripts:** no dependency UI, harder backfill.

---

## Trick questions

**1. “Airflow guarantees exactly-once task execution.”**  
**Answer:** **At-least-once** unless tasks designed idempotent; worker can retry after success if crash before state update (rare edge cases).
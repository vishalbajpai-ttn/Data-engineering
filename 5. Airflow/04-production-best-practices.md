## Table of Contents

- [DAG design](#dag-design)
- [HA and metadata DB](#ha-and-metadata-db)
- [Monitoring and SLAs](#monitoring-and-slas)
- [Testing](#testing)
- [Airflow 2 vs 3](#airflow-2-vs-3)
- [Interview Q&A](#interview-qa)

# Production best practices

---

## DAG design

- **One concern per DAG** or clear tagging
- **Idempotent** tasks keyed on `{{ ds }}`
- Avoid top-level heavy imports / DB calls at parse time
- Use **`@task` externalization** or `airflow.sdk` patterns (Airflow 3)

---

## HA and metadata DB

- **Multiple schedulers** (Airflow 2+) with HA DB (**Postgres**)
- **Executor** scales workers separately
- DB backups—metadata is **source of truth** for state

---

## Monitoring and SLAs

- **Callbacks** `on_failure`, PagerDuty/Slack
- **SLA misses** on tasks for reporting breaches
- **Metrics:** scheduler heartbeat, queue depth, task duration trends

---

## Testing

- **Unit test** task callables
- **`pytest` + DagBag** — import errors, cycles
- Staging environment with **connections** mocked

---

## Airflow 2 vs 3

**Airflow 3** (orchestration evolution): emphasizes **Task SDK**, edge execution, UI/API updates—interviews may ask “what breaks on upgrade”: provider versions, import paths, executor config.

Check [apache airflow releases](https://airflow.apache.org/) for your interview target version.

---

## Interview Q&A

**1. How prevent duplicate loads?**  
**Answer:** Partition overwrite keyed on interval; transactional merge; file markers with checks.

**2. DAG slow to parse?**  
**Answer:** Heavy work at module level—move inside tasks; reduce file size split DAGs.

### Trick questions

**1. “Retry forever fixes data bugs.”**  
**Answer:** Retries help **transient** failures; logic errors need **fix + backfill**.
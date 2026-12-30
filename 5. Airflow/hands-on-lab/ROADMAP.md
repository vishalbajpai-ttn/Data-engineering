# Apache Airflow hands-on — learning roadmap

Phased path through **theory** (`5. Airflow/*.md`) and **lab DAGs** (`dags/lab_*.py`). Complete [README.md](README.md) setup before Phase 1.

---

## Roadmap at a glance

```mermaid
flowchart LR
  subgraph P1 [Phase 1 Core]
    T01[01-core-concepts]
    L00[lab 00-02]
  end
  subgraph P2 [Phase 2 Operators]
    T02[02-operators]
    L03[lab 03-04]
  end
  subgraph P3 [Phase 3 Scheduling]
    T03[03-scheduling]
    L05[lab 02-06-07]
  end
  subgraph P4 [Phase 4 Production patterns]
    T04[04-production]
    L10[lab 08-12]
  end
  subgraph P5 [Phase 5 Interview]
    T05[05-scenarios]
    T06[06-cheatsheet]
  end
  P1 --> P2 --> P3 --> P4 --> P5
```

---

## Phase 1 — Core concepts (≈ 2–4 hours)

**Goal:** Understand DAG vs task vs DAG run; run your first pipeline in the UI.

| Step | Theory | Lab DAG | Practice |
|------|--------|---------|----------|
| 1 | [01-core-concepts-dags.md](../01-core-concepts-dags.md) | `lab_00_hello_operators` | Trigger DAG; read task logs |
| 2 | Same (TaskFlow section preview) | `lab_01_taskflow_api` | Compare operator vs TaskFlow style |
| 3 | [01-core-concepts-dags.md](../01-core-concepts-dags.md) (executors) | Read `docker-compose.yml` | LocalExecutor on your laptop |

**Milestone:** Explain **orchestrator vs engine** (Airflow vs Spark/SQL).

---

## Phase 2 — Operators, XCom, branching (≈ 3–5 hours)

| Step | Theory | Lab DAG | Practice |
|------|--------|---------|----------|
| 1 | [02-operators-sensors-hooks.md](../02-operators-sensors-hooks.md) (XCom) | `lab_03_xcom_and_taskflow` | Find XCom in task instance UI |
| 2 | Same (branching) | `lab_04_branching` | Change branch to `path_b`, re-run |
| 3 | [02-operators-sensors-hooks.md](../02-operators-sensors-hooks.md) (sensors) | `lab_05_file_sensor` | `echo ok > data/inbox/ready.flag` |

**Milestone:** Describe **poke vs reschedule** for sensors (theory).

---

## Phase 3 — Scheduling & data-aware DAGs (≈ 3–5 hours)

| Step | Theory | Lab DAG | Practice |
|------|--------|---------|----------|
| 1 | [03-scheduling-execution.md](../03-scheduling-execution.md) | `lab_02_scheduling_and_catchup` | Unpause; inspect logical date in logs |
| 2 | Same (datasets) | `lab_06a_*` / `lab_06b_*` | Producer → consumer via **Datasets** tab |
| 3 | [03-scheduling-execution.md](../03-scheduling-execution.md) (templating) | `lab_07_params_and_templating` | Trigger with different **Params** |

**Milestone:** Use `{{ ds }}` correctly in a template string.

---

## Phase 4 — Production-style patterns (≈ 4–6 hours)

| Step | Theory | Lab DAG | Practice |
|------|--------|---------|----------|
| 1 | [04-production-best-practices.md](../04-production-best-practices.md) | `lab_08_task_groups` | Collapse/expand group in Graph view |
| 2 | [03-scheduling-execution.md](../03-scheduling-execution.md) (mapped tasks) | `lab_09_dynamic_task_mapping` | See mapped tasks in UI |
| 3 | [01-core-concepts-dags.md](../01-core-concepts-dags.md) (idempotency) | `lab_10_etl_idempotent_pattern` | Tie to partition `dt={{ ds }}` |
| 4 | [04-production-best-practices.md](../04-production-best-practices.md) (alerting) | `lab_11_callbacks_*` | Read callback lines in logs |
| 5 | [03-scheduling-execution.md](../03-scheduling-execution.md) (trigger rules) | `lab_12_fan_in_trigger_rules` | Graph view fan-in |

**Milestone:** Sketch a 3-task ETL DAG on paper before coding.

---

## Phase 5 — Interview readiness (ongoing)

| Resource | Use |
|----------|-----|
| [05-interview-qa-scenarios.md](../05-interview-qa-scenarios.md) | Scenario Q&A out loud |
| [06-interview-cheatsheet.md](../06-interview-cheatsheet.md) | Cram before interviews |
| [Spark hands-on ETL](../../4.%20Apache%20Spark/hands-on-notebooks/ROADMAP.md) | “Airflow triggers Spark” story |

**Rotation (1 hour):**

1. Pick 5 questions from doc `05` → map each to a lab DAG (e.g. sensors → lab_05).
2. Whiteboard **scheduler / webserver / metadata DB / executor**.
3. Compare **Airflow vs cron** with three concrete reasons.

---

## Example weekly schedule

| Week | Labs | Theory |
|------|------|--------|
| 1 | 00–03 | 01, 02 |
| 2 | 04–07 | 02, 03 |
| 3 | 08–12 | 04 |
| 4 | Re-run all + `validate_dags.py` | 05, 06 |

---

## Topics not in this Docker lab (read only)

| Topic | Where |
|-------|--------|
| Celery / Kubernetes executors | [04-production-best-practices.md](../04-production-best-practices.md), [05-interview-qa-scenarios.md](../05-interview-qa-scenarios.md) |
| Airflow 3 / SDK changes | [04-production-best-practices.md](../04-production-best-practices.md) |
| Provider operators (Snowflake, AWS) | [02-operators-sensors-hooks.md](../02-operators-sensors-hooks.md) |
| DAG unit tests (`pytest`) | [04-production-best-practices.md](../04-production-best-practices.md) |

---

## Completion checklist

- [ ] `.env` created; stack starts cleanly  
- [ ] `validate_lab.py` → **14** lab DAGs, imports + `dags test` OK  
- [ ] Every **lab_00**–**lab_12** DAG triggered successfully at least once  
- [ ] **lab_05** and **lab_06** completed with extra steps in README  
- [ ] Phases 1–4 theory docs skimmed; Phase 5 Q&A started  

**Next in repo:** orchestrate [Spark hands-on](../../4.%20Apache%20Spark/hands-on-notebooks/ROADMAP.md) jobs with `SparkSubmitOperator` (provider) when you add cloud connections.
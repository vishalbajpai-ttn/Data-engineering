## Table of Contents

- [Compute types](#compute-types)
- [Clusters](#clusters)
- [Notebooks and repos](#notebooks-and-repos)
- [Jobs and workflows](#jobs-and-workflows)
- [Interview Q&A](#interview-qa)

# Clusters, notebooks, jobs

---

## Compute types

| Type | Use |
|------|-----|
| **All-purpose** | Interactive notebooks—higher cost |
| **Job cluster** | Ephemeral per job run—**cost efficient** |
| **SQL warehouse** | BI / SQL only (serverless or classic) |

**Serverless compute** (where available): no cluster sizing for some workloads.

---

## Clusters

- **Driver + workers**, autoscaling optional
- **Instance pools** for faster spin-up
- **Photon:** vectorized engine (see [04](04-databricks-sql-photon.md))
- **Spot** workers with fallback for cost

---

## Notebooks and repos

- **Repos** Git-sync notebooks/Jobs as code
- **Databricks Asset Bundles** (DAB) for CI/CD infrastructure as code

**Production pattern:** notebooks for explore; **jobs** run packaged wheel/notebook with parameters.

---

## Jobs and workflows

- **Multi-task jobs** DAG with dependencies
- **Parameters** and **job triggers** (cron, file arrival)
- **DLT** (Delta Live Tables) declarative pipelines with expectations

---

## Interview Q&A

**1. Job cluster vs all-purpose?**  
**Answer:** Job clusters **terminate** after run—better for scheduled ETL.

**2. How pass date parameter?**  
**Answer:** `dbutils.widgets` or job **parameters** `{{job.start_time}}` patterns in orchestration.

### Trick questions

**1. “Leave all-purpose cluster on 24/7 in prod.”**  
**Answer:** Expensive—use **job** or serverless SQL.
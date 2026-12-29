## Table of Contents

- [Databricks SQL](#databricks-sql)
- [Photon](#photon)
- [OPTIMIZE and file layout](#optimize-and-file-layout)
- [Interview Q&A](#interview-qa)

# Databricks SQL and Photon

---

## Databricks SQL

- **SQL warehouse** endpoints for analysts
- **Dashboards** and **alerts** in workspace
- Queries **Unity Catalog** tables

Separation: ETL on Spark jobs; **consumption** on SQL WH for concurrency.

---

## Photon

**Native vectorized** execution engine on Spark/SQL—faster scans, joins without code changes when enabled.

**When asked:** “runtime optimization under the hood,” not separate API.

---

## OPTIMIZE and file layout

| Problem | Mitigation |
|---------|------------|
| Small files | `OPTIMIZE` compact |
| Bad pruning | `ZORDER` / clustering keys aligned to filters |
| Shallow time travel | Tune `VACUUM` retention policy |

**Auto Optimize** (table property) optional compaction.

---

## Interview Q&A

**1. SQL warehouse vs all-purpose Spark?**  
**Answer:** SQL WH optimized for **concurrent short queries**; Spark for **complex** ETL/ML.

**2. When run OPTIMIZE?**  
**Answer:** After heavy small-file ingest or before SLA-critical read windows.

### Trick questions

**1. “Photon replaces Spark.”**  
**Answer:** **Engine layer** within Spark/SQL runtimes.
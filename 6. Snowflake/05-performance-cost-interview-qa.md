## Table of Contents

- [Clustering and pruning](#clustering-and-pruning)
- [Warehouse tuning](#warehouse-tuning)
- [Query profile](#query-profile)
- [Scenarios](#scenarios)
- [Rapid-fire and tricks](#rapid-fire-and-tricks)

# Performance, cost, interview Q&A

---

## Clustering and pruning

**Clustering key** (manual or automatic) co-locates related micro-partitions for **range** filters (`date`, `region`).

**Check:** `SYSTEM$CLUSTERING_INFORMATION`, query profile **partitions scanned / total**.

---

## Warehouse tuning

- Right-size WH for ETL window
- **Auto-suspend** 60–300s
- **Separate** BI and ETL warehouses
- **Query acceleration** (optional service) for heavy BI

---

## Query profile

Warehouse UI: operator tree, **bytes scanned**, spill, partitions pruned—debug slow SQL.

---

## Scenarios

**1. Query scans full 10 TB table daily.**  
**Answer:** Add **clustering** or filter on **partition column**; materialized aggregate table; check `SELECT *`.

**2. Credit burn spike.**  
**Answer:** New WH always on, multi-cluster max high, redundant full refreshes—resource monitors.

**3. Semi-structured JSON.**  
**Answer:** `VARIANT` column + **flatten** in views; clustering on extracted keys if filtered.

---

## Rapid-fire and tricks

**Iceberg/Delta external tables?** Snowflake **supports external tables** and table formats evolution—know project reads **files on stage**.

**Transactional?** Single-table ACID; **multi-table** transactions limited—use **tasks** patterns.

**Transient tables?** No fail-safe/time travel—temp ETL scratch.

**Undrop?** Restore dropped table within retention.

**Trick:** “Micro-partitions = Hive partitions.” — **Automatic**, not manual paths.

**Trick:** “Result cache shared across users.” — Same query **same role** typically; resets on change.
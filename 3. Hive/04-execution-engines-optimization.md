## Table of Contents

- [Execution engines](#execution-engines)
- [Joins in Hive](#joins-in-hive)
- [CBO and statistics](#cbo-and-statistics)
- [Hive ACID](#hive-acid)
- [Tuning checklist](#tuning-checklist)
- [Interview Q&A](#interview-qa)

# Execution engines and optimization

---

## Execution engines

| Engine | Character |
|--------|-----------|
| **MapReduce** | Legacy; many slow jobs |
| **Tez** | DAG on YARN; pipelined; default on many distros |
| **Spark** | In-memory; Hive on Spark for faster ETL |

`SET hive.execution.engine=tez;` (cluster policy may enforce)

---

## Joins in Hive

| Join | When |
|------|------|
| **Map join (broadcast)** | Small table `< hive.mapjoin.smalltable.filesize` |
| **Bucket map join** | Both bucketed on key |
| **Sort-merge join** | Large-large, sorted inputs |
| **Skew join** | `hive.optimize.skewjoin` for hot keys |

**Avoid:** Cartesian product without `ON`; missing **partition filter** on huge tables.

---

## CBO and statistics

**Cost-Based Optimizer** uses table/column **stats** (NDV, min/max) for join order and join type.

```sql
ANALYZE TABLE sales PARTITION(dt) COMPUTE STATISTICS;
ANALYZE TABLE sales PARTITION(dt) COMPUTE STATISTICS FOR COLUMNS;
```

Without stats, plans can be **pessimistic** or wrong broadcast choices.

---

## Hive ACID

**Transactional** tables (ORC): `INSERT`, `UPDATE`, `DELETE`, `MERGE` with **delta files** + compactor.

- **Compact** small deltas (Minor/Major compactor)
- Needed for **slowly changing** dimensions in Hive-native pipelines

---

## Tuning checklist

- Partition prune in `WHERE`
- Prefer **columnar** + **compression**
- Enable **vectorization** (`hive.vectorized.execution.enabled`)
- Right-size **reduce** parallelism (`hive.exec.reducers.bytes.per.reducer`)
- Fix **skew** and **small files** (merge files, target file size)

---

## Interview Q&A

**1. Tez vs MapReduce for Hive?**  
**Answer:** Tez runs **DAG** with less job startup overhead and better pipelining.

**2. How does map join work?**  
**Answer:** Small table loaded to **distributed cache** / broadcast; scanned large table probes in memory.

**3. What are compactors?**  
**Answer:** Background jobs merging **ACID delta** files into base ORC for read performance.

### Trick questions

**1. “More reducers always faster.”**  
**Answer:** Shuffle overhead dominates; target reasonable bytes per reducer.
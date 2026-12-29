## Table of Contents

- [DDL patterns](#ddl-patterns)
- [Partitions](#partitions)
- [Bucketing](#bucketing)
- [Partition vs bucket](#partition-vs-bucket)
- [Skew and dynamic partition](#skew-and-dynamic-partition)
- [Interview Q&A](#interview-qa)

# Partitions, bucketing, tables

---

## DDL patterns

```sql
CREATE EXTERNAL TABLE events (
  user_id BIGINT,
  event_type STRING
)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION 's3://lake/events/';
```

`MSCK REPAIR TABLE` — sync metastore with partition dirs on disk.

---

## Partitions

- **Logical** subfolders (`dt=2024-01-01/`)
- **Partition pruning:** `WHERE dt = '2024-01-01'` skips other paths
- **Risk:** too many partitions → metastore bloat, small files

**Static vs dynamic partition insert:** dynamic fills partition cols from SELECT (watch **max dynamic partitions**).

---

## Bucketing

`CLUSTERED BY (user_id) INTO 32 BUCKETS` — hash into fixed files inside partition.

**Uses:**

- **Sampling**
- **Bucket map join** (small table fits in memory, both bucketed on join key)
- More even file sizes than random small files

---

## Partition vs bucket

| | **Partition** | **Bucket** |
|--|---------------|------------|
| **Purpose** | Coarse prune (date, region) | Even distribution / joins |
| **On disk** | Directory per value | Fixed N files per dir |
| **Cardinality** | Low–medium | High keys OK |

---

## Skew and dynamic partition

**Skew:** one key dominates → one huge partition or reducer. Mitigate: **salt** key, two-stage agg, separate hot-key handling.

**Dynamic partition explosion:** `INSERT` creates thousands of partitions → metastore pressure; pre-aggregate or limit partitions per job.

---

## Interview Q&A

**1. Why partition by date?**  
**Answer:** Daily loads and **prune** queries to recent data only.

**2. Bucket map join requirements?**  
**Answer:** Both tables **bucketed** on join columns, same bucket count, large table scan joins small **broadcast** or bucket-aligned files.

**3. What happens if you drop external table?**  
**Answer:** Metadata removed; **files remain** at LOCATION.

### Trick questions

**1. “Partition by user_id for billion users.”**  
**Answer:** Creates billion dirs—use **bucket** on user_id + partition by **date**.
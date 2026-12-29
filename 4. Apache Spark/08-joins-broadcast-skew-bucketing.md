## Table of Contents

- [Join types in Spark SQL](#join-types-in-spark-sql)
- [Physical join strategies](#physical-join-strategies)
- [Broadcast hash join](#broadcast-hash-join)
- [Sort-merge join](#sort-merge-join)
- [Shuffle hash join](#shuffle-hash-join)
- [Skew handling](#skew-handling)
- [Salting pattern](#salting-pattern)
- [Bucket join](#bucket-join)
- [Interview Q&A](#interview-qa)

# Joins, broadcast, skew, bucketing

---

## Join types in Spark SQL

```sql
SELECT /*+ BROADCAST(dim) */ *
FROM fact f JOIN dim d ON f.id = d.id;
```

| SQL join | Notes |
|----------|-------|
| **Inner** | Default |
| **Left / right / full** | Null padding on missing side |
| **Semi / anti** | Exists / not exists patterns without duplicate amplification |

---

## Physical join strategies

Spark SQL (Catalyst) picks at compile time; **AQE** may **change at runtime** (Spark 3+).

```mermaid
flowchart TD
  Q[Join query] --> S{Table size stats?}
  S -->|Small fits threshold| B[Broadcast Hash Join]
  S -->|Both large| M[Sort Merge Join]
  S -->|AQE skew detected| SK[Skew Join split]
```

---

## Broadcast hash join

- Small table sent to **all executors** (via driver broadcast or torrent broadcast)
- Large table scanned **partition-wise**, probe in-memory hash table
- **No shuffle** on join keys for the large side (optimal for star-schema **dim** joins)

**Requirements:**

- Small table under threshold (or hint)
- **Equi-join** on hashable keys

**Risks:** table not actually small → **driver OOM** or executor OOM

**Disable:** `spark.sql.autoBroadcastJoinThreshold=-1`

---

## Sort-merge join

- **Shuffle** both sides on join key
- **Sort** each partition
- **Merge** like merge-sort join in databases

Default for **large-large** joins when broadcast unsuitable.

**Optimize:** pre-sort data via **bucketed tables** on join key → **shuffle removed** if bucket counts match.

---

## Shuffle hash join

Build hash table on **build side** after shuffle (older default for some sizes). Less common when sort-merge preferred; AQE may influence choice.

---

## Skew handling

**Data skew:** one key has **orders of magnitude** more rows → one task runs forever.

**Detect:** Spark UI — one task duration >> median; **AQE** logs skew partitions.

**AQE skew join** (`spark.sql.adaptive.skewJoin.enabled`):

- Splits hot partition into **sub-partitions**
- Replicates matching side as needed

**Manual:**

- **Salt** keys (below)
- **Two-phase aggregation** for counts on skewed key
- **Isolate** hot keys to separate pipeline

---

## Salting pattern

**Problem:** join on `user_id` but `user_id=0` is 40% of rows.

**Approach:**

1. Add `salt = rand(0, N)` to large table key `concat(user_id, '_', salt)`
2. **Replicate** small table rows N times with salts `0..N-1`
3. Join on composite key → spreads hot key across N partitions
4. **Drop salt** in final select or aggregate again

**Cost:** more rows on small table; only for **known** skew keys.

---

## Bucket join

```sql
CREATE TABLE facts USING parquet
CLUSTERED BY (customer_id) INTO 64 BUCKETS;
```

If both tables **bucketed** on join key with **same bucket count** and **sort order**, Spark can do **bucket-to-bucket** join avoiding full shuffle.

**Hive metastore** bucket compatibility for legacy stacks.

---

## Interview Q&A

**1. When broadcast join?**  
**Answer:** One side **small** (dimension, lookup); fact table large scan with local hash probe.

**2. Sort-merge vs broadcast?**  
**Answer:** Broadcast avoids shuffle when one side fits memory threshold; sort-merge for **both large**.

**3. What is cartesian join?**  
**Answer:** No join condition or cross join—**every row × every row**; explosion; use only with extreme care.

**4. How fix skew without knowing key?**  
**Answer:** Enable **AQE**; analyze top keys; consider **salting** top N from profiling.

**5. Map-side vs reduce-side join (Hadoop terms) in Spark?**  
**Answer:** **Broadcast** ≈ map-side; **sort-merge shuffle** ≈ reduce-side.

### Trick questions

**1. “Hint BROADCAST always makes join faster.”**  
**Answer:** Wrong if table is huge—OOM and slower than sort-merge.

**2. “Join order doesn't matter.”**  
**Answer:** Catalyst **reorders** with stats; bad stats → wrong plan—run `ANALYZE`/compute stats.
## Table of Contents

- [DAGScheduler](#dagscheduler)
- [TaskScheduler and stages](#taskscheduler-and-stages)
- [Shuffle file metadata](#shuffle-file-metadata)
- [Speculative execution](#speculative-execution)
- [Dynamic allocation](#dynamic-allocation)
- [Reading Spark UI](#reading-spark-ui)
- [Interview Q&A](#interview-qa)

# Schedulers, stages, Spark UI

---

## DAGScheduler

- Converts **logical plan** (actions on RDD/DataFrame) into **DAG of stages**
- Cuts at **wide dependencies** (shuffle boundaries)
- Submits **missing** shuffle map stages before reduce stages
- **Caches** shuffle location metadata (map output file lists)

**ShuffleDependency:** parent RDD partitions → child partitions via **hash/range partitioner**.

---

## TaskScheduler and stages

- **TaskSet:** tasks for one stage, sent to executors
- **Slots:** `executor cores` = max concurrent tasks per executor
- **Delay scheduling:** wait briefly for **locality** (data on same node)

**Locality levels:** PROCESS_LOCAL → NODE_LOCAL → RACK_LOCAL → ANY

---

## Shuffle file metadata

Map tasks write:

- `shuffle_X_Y_Z.data` / `.index` per reducer partition
- Index file tells byte ranges for each partition fetch

Reduce tasks **pull** blocks via **Netty** shuffle service (external shuffle service on YARN for reliability).

**External shuffle service:** keeps shuffle files even if executor JVM restarts (until app ends).

---

## Speculative execution

If task straggles (median × `spark.speculation.multiplier`), launch **duplicate** on another node.

**Risk:** wasted cluster CPU if straggler is inherent skew—not a substitute for skew fix.

---

## Dynamic allocation

`spark.dynamicAllocation.enabled=true`

- Scale **executors** up when pending tasks pile up
- Scale down idle executors
- Requires **shuffle service** on YARN for safe scale-down with shuffle

---

## Reading Spark UI

| Tab | Use |
|-----|-----|
| **Jobs** | Stages per job, duration |
| **Stages** | Task skew, spill, shuffle read/write bytes |
| **Storage** | Cached RDDs size |
| **Executors** | GC time, storage memory |
| **SQL** | Plan graph, AQE changes |

**Explain:**

```sql
EXPLAIN COST
SELECT ... 
-- or in PySpark: df.explain("formatted")
```

Look for `Exchange` (shuffle), `BroadcastHashJoin`, `SortMergeJoin`, `Filter` pushdown.

---

## Interview Q&A

**1. What triggers a new stage?**  
**Answer:** **Shuffle boundary** / wide dependency (or sometimes when fetching failures require rerun).

**2. What is Exchange in physical plan?**  
**Answer:** **Shuffle** operator—repartition by hash/range of expressions.

**3. Why external shuffle service?**  
**Answer:** Shuffle data on node **survives** executor release—enables **dynamic allocation** without losing shuffle blocks.

### Trick questions

**1. “One job = one stage.”**  
**Answer:** Job often has **multiple stages** (e.g. read-filter → shuffle → aggregate).
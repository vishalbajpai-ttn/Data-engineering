## Table of Contents

- [Cluster and resources](#cluster-and-resources)
- [SQL and shuffle](#sql-and-shuffle)
- [AQE](#aqe)
- [Serialization and Python](#serialization-and-python)
- [Streaming](#streaming)
- [Interview Q&A](#interview-qa)

# Spark config reference (interview)

---

## Cluster and resources

| Config | Default (typical) | Interview note |
|--------|-------------------|----------------|
| `spark.executor.memory` | — | JVM heap per executor |
| `spark.executor.memoryOverhead` | max(384MB, 0.1×heap) | Container overhead off-heap |
| `spark.executor.cores` | — | Parallel tasks per executor |
| `spark.driver.memory` | — | Planning + broadcasts |
| `spark.driver.maxResultSize` | 1g | Limit `collect` |
| `spark.dynamicAllocation.enabled` | false (varies) | Auto scale executors |
| `spark.speculation` | false | Straggler mitigation |

---

## SQL and shuffle

| Config | Default | Interview note |
|--------|---------|----------------|
| `spark.sql.shuffle.partitions` | **200** | Often **too high** for small data, **too low** for TB shuffle |
| `spark.sql.autoBroadcastJoinThreshold` | 10MB | Force sort-merge with `-1` |
| `spark.sql.join.preferSortMergeJoin` | true | vs shuffle hash |
| `spark.sql.files.maxPartitionBytes` | 128MB | Split size on read |
| `spark.sql.files.openCostInBytes` | 4MB | Penalize many small files in planning |
| `spark.default.parallelism` | cores total | RDD `parallelize` default |

---

## AQE

| Config | Purpose |
|--------|---------|
| `spark.sql.adaptive.enabled` | Master switch (true default Spark 3.2+) |
| `spark.sql.adaptive.coalescePartitions.enabled` | Merge tiny shuffle partitions |
| `spark.sql.adaptive.skewJoin.enabled` | Split skewed partitions |
| `spark.sql.adaptive.advisoryPartitionSizeInBytes` | Target partition size |

---

## Serialization and Python

| Config | Purpose |
|--------|---------|
| `spark.serializer` | `KryoSerializer` for RDD |
| `spark.kryo.registrator` | Register classes |
| `spark.sql.execution.arrow.pyspark.enabled` | Arrow for pandas |
| `spark.python.worker.memory` | Cap Python worker |

---

## Streaming

| Config | Purpose |
|--------|---------|
| `spark.sql.streaming.checkpointLocation` | Required for state |
| `spark.sql.streaming.stateStore.maintenanceInterval` | State cleanup |

---

## Interview Q&A

**1. First three configs you tune for slow SQL?**  
**Answer:** `shuffle.partitions`, broadcast threshold / join hints, `executor.memory` + executor count; enable **AQE** if off.

**2. Why 200 shuffle partitions problematic on 1 GB data?**  
**Answer:** 200 tiny tasks—scheduler overhead dominates.

### Trick questions

**1. “Set shuffle partitions to 10000 for speed.”**  
**Answer:** More tasks ≠ faster past a point—tiny partitions hurt.
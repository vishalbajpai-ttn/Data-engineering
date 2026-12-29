## Table of Contents

- [Diagnostic order](#diagnostic-order)
- [Symptom → cause → fix](#symptom--cause--fix)
- [Common exceptions](#common-exceptions)
- [Interview scenarios](#interview-scenarios)

# Troubleshooting playbook

---

## Diagnostic order

1. **Spark UI** → longest **stage** → longest **task** (skew?)
2. **SQL tab** → physical plan, `Exchange`, join type
3. **Executor logs** → OOM, GC, fetch failures
4. **Metrics:** shuffle read/write GB, spill, records
5. **Data:** file count, partition columns used?

---

## Symptom → cause → fix

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| One task 99% time | **Skew** | AQE skew join, salt, broadcast if dim |
| All tasks slow equally | Too little **parallelism** or huge scan | More executors, partition prune, column prune |
| Driver OOM | `collect`, huge broadcast, plan too wide | Fix API usage; stats; disable bad broadcast |
| Executor OOM | big hash join, skew, cache | Memory; spill tuning; join strategy |
| Job idle after stage 1 | **Shuffle wait** or **straggler fetch** | Skew; network; retry fetch |
| Millions of tasks | Too many **partitions** / small files | coalesce; compaction |
| Works in dev, fails prod | **Data volume**, **skew keys**, **permissions** | Scale test; S3 paths; IAM |
| Slow after upgrade | **AQE**, **shuffle partitions** default | Compare `explain`; config diff |

---

## Common exceptions

| Exception | Meaning |
|-----------|---------|
| `FetchFailedException` | Shuffle block lost—retry stage; check executor loss |
| `OutOfMemoryError: Java heap space` | Tune memory or fix skew/cartesian |
| `Task not serializable` | Non-serializable object in closure (RDD) |
| `AnalysisException` | Column/table not found—schema drift |
| `FileNotFoundException` on S3 | Wrong path, eventual listing, deleted partition |
| `ConcurrentModificationException` | Streaming state issues—checkpoint corruption? |

---

## Interview scenarios

**“ETL was 20 min, now 3 hours after data doubled.”**  
Walk: bytes scanned, shuffle GB doubled?, partition pruning still on?, file count explosion?, need repartition on read?

**“Streaming lag growing.”**  
Checkpoint dir healthy? state store size? watermark too wide? sink backpressure? trigger interval vs processing time.

**“Duplicate rows in output.”**  
At-least-once retry without idempotent sink; wrong window; merge keys not unique.
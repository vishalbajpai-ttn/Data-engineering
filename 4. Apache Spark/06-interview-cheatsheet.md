# Spark — extended cheat sheet

### Architecture
Driver = plan + schedule · Executor = tasks + shuffle + cache · CM = YARN/K8s

**Job** → **stages** (shuffle cuts) → **tasks** (1 partition)

Narrow = pipeline · **Wide = shuffle (Exchange)**

### APIs
**DataFrame/SQL** + Catalyst >> RDD · transforms lazy · **actions** run

### Shuffle (hot topic)
`spark.sql.shuffle.partitions` (default 200) · **AQE** coalesce + skew join

`repartition` = shuffle · `coalesce` = shrink narrow

### Joins
**Broadcast** small dim · **Sort-merge** large-large · skew → salt / AQE

Hint: `/*+ BROADCAST(dim) */` · disable: `autoBroadcastJoinThreshold=-1`

### Memory
Unified storage + execution · spill to disk · **cache** only if reuse

Broadcast / collect = driver/executor OOM risks

### PySpark
**Avoid Python row UDF** · use SQL builtins · **pandas UDF** if needed

### Streaming
**checkpoint** + **watermark** · micro-batch default · EOS = offsets + idempotent sink

### I/O
**Parquet** + partition `dt` · compact small files · pushdown filters early

### UI / debug
Longest stage → longest task (skew?) · **explain formatted** · shuffle read/write GB

### vs others
Spark batch/lake ETL · Flink sub-second CE · MR = legacy 2-stage

### Config trio
`executor.memory` · `shuffle.partitions` · `adaptive.enabled`

### Don't say
“All in memory” · “show() is lazy” · “cache everything” · `repartition(1)` at scale

**Full Q&A:** [13-interview-qa-mega-bank.md](13-interview-qa-mega-bank.md) (170 prompts)

**Code + whiteboard:** [16-code-snippets-pyspark-sql.md](16-code-snippets-pyspark-sql.md) · [17-whiteboard-dag-exercises.md](17-whiteboard-dag-exercises.md)
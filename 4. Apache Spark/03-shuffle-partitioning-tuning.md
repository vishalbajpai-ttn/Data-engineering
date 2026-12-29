## Table of Contents

- [Shuffle mechanics](#shuffle-mechanics)
- [Partitioning APIs](#partitioning-apis)
- [Choosing partition count](#choosing-partition-count)
- [Skew and salting](#skew-and-salting)
- [Memory and spill](#memory-and-spill)
- [AQE in depth](#aqe-in-depth)
- [AQE skew and coalesce](#aqe-skew-and-coalesce)
- [Key configs](#key-configs)
- [Interview Q&A](#interview-qa)

# Shuffle, partitioning, tuning

---

## Shuffle mechanics

**Exchange** operator causes **shuffle**:

1. **Shuffle write** tasks serialize rows by **partition id** (hash mod N or range)
2. Blocks written to local disk (`spark.shuffle.compress` often true)
3. **Shuffle read** tasks fetch remote blocks (shuffle service)
4. **Sort** or **hash** for join/aggregate

**Metrics to know:** shuffle **write** GB, shuffle **read** GB, **records** per task.

**Cannot avoid shuffle when:** keys must be globally grouped or joined across nodes.

---

## Partitioning APIs

| API | Shuffle? | Use |
|-----|----------|-----|
| `repartition(n)` | **Yes** (full) | Increase/decrease evenly |
| `repartition(col)` | Yes | Hash by column |
| `coalesce(n)` | Narrow if **decreasing** | Post-filter reduce files |
| `partitionBy` on write | No (layout) | Hive-style dirs |

**anti-pattern:** `repartition(10000)` on 100 MB data.

---

## Choosing partition count

Heuristics:

- Target **~128–256 MB** per partition after shuffle (rule of thumb)
- `shuffle_partitions ≈ total_shuffle_bytes / target_size`
- **AQE coalesce** shrinks small partitions post-shuffle automatically

**Map side:** `spark.sql.files.maxPartitionBytes` controls read splits.

---

## Skew and salting

See [08-joins-broadcast-skew-bucketing.md](08-joins-broadcast-skew-bucketing.md) for salting detail.

**Aggregate skew:** two-phase — `salt_key` partial agg → remove salt → final agg.

---

## Memory and spill

Shuffle **sort** and **hash join** use execution memory; overflow → **spill to disk** (see [07](07-memory-internals-storage.md)).

`spark.shuffle.spill.compress` — compress spill files.

---

## AQE in depth

**Requires:** `spark.sql.adaptive.enabled=true` and **non-empty** shuffle statistics from map stage.

**Features:**

| Feature | What it does |
|---------|----------------|
| **Coalesce partitions** | Merge small reduce partitions |
| **Switch join strategy** | e.g. broadcast if runtime stats show small side |
| **Optimize skewed join** | Split heavy keys |
| **Skewed aggregate** | Split partial aggregates |

**Re-optimize** between stages when runtime stats differ from estimates.

---

## AQE skew and coalesce

**Skew join:** detects partition size > `spark.sql.adaptive.skewJoin.skewedPartitionFactor` × median.

Splits hot partition, duplicates matching build side.

**Coalesce:** avoids 200 tiny reduces when data **much smaller** than expected.

---

## Key configs

| Config | Purpose |
|--------|---------|
| `spark.sql.shuffle.partitions` | Initial shuffle partition count |
| `spark.sql.adaptive.advisoryPartitionSizeInBytes` | Target size post-AQE |
| `spark.reducer.maxSizeInFlight` | Fetch buffer |
| `spark.shuffle.io.maxRetries` | Resilience |

Full list: [14-config-reference.md](14-config-reference.md)

---

## Interview Q&A

**1. How reduce shuffle cost?**  
**Answer:** Filter/project early, broadcast dims, bucket pre-sort, fewer columns in shuffle, compress map-side shuffle (`spark.shuffle.compress`).

**2. AQE vs static planning?**  
**Answer:** AQE fixes **wrong cardinality estimates** at runtime.

**3. `distinct` implementation?**  
**Answer:** **Hash aggregate** or **sort** + shuffle—expensive on high cardinality.

### Trick questions

**1. “coalesce increases parallelism.”**  
**Answer:** **Decreases** partition count—narrow optimization when reducing.

**2. “Shuffle and sort always together.”**  
**Answer:** Hash aggregates may not total-sort; joins often **sort-merge** after shuffle.
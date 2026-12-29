## Table of Contents

- [Unified memory model](#unified-memory-model)
- [On-heap vs off-heap](#on-heap-vs-off-heap)
- [Storage levels](#storage-levels)
- [Spill and OOM](#spill-and-oom)
- [Broadcast memory](#broadcast-memory)
- [Tuning table](#tuning-table)
- [Interview Q&A](#interview-qa)

# Memory, cache, and spill

---

## Unified memory model

Executor JVM memory (simplified):

```mermaid
flowchart TB
  subgraph executor [Executor memory]
    RS[Reserved - user overhead]
    UM[Unified Memory]
    OS[Remaining for user structs / Python]
  end
  subgraph UM [Unified Memory pool]
    ST[Storage - cache]
    EX[Execution - shuffle joins sorts]
  end
```

- **Storage** and **execution** **share** unified pool; either can evict the other (execution can spill storage blocks)
- **Reserved memory** (~300MB default) + `spark.memory.fraction` of (heap - reserved)

**Key configs:**

- `spark.memory.fraction` (default 0.6)
- `spark.memory.storageFraction` (fraction of unified allowed for cache before execution is starved)

---

## On-heap vs off-heap

| | **On-heap** | **Off-heap** (`spark.memory.offHeap.enabled`) |
|--|-------------|-----------------------------------------------|
| **Managed by** | JVM GC | Spark direct memory |
| **Tungsten** | Can use off-heap for serialization buffers |
| **Tradeoff** | GC pauses | Must size `spark.memory.offHeap.size` |

---

## Storage levels

| Level | Meaning |
|-------|---------|
| `MEMORY_ONLY` | Deserialize in heap |
| `MEMORY_AND_DISK` | Spill partitions to disk if no RAM |
| `MEMORY_ONLY_SER` | Serialized bytes in memory |
| `DISK_ONLY` | No RAM |

**`persist()` / `cache()`** default `MEMORY_AND_DISK`.

**When to cache:** dataframe reused **multiple times** in same job/app; **not** one-pass ETL.

**Unpersist** when done to free resources.

---

## Spill and OOM

**Execution spill:** shuffle sorts, hash maps grow → spill to `spark.local.dir` disks.

**Symptoms in UI:** **spill (memory)** and **spill (disk)** columns large on task.

**OOM causes:**

- Giant **collect** / **toPandas**
- **Broadcast** too large
- **Cartesian** join explosion
- **Skew** — one partition holds most keys
- Python **Arrow** transfer with huge batches

---

## Broadcast memory

Broadcast data stored on each executor (and driver tracks blocks).

`spark.sql.autoBroadcastJoinThreshold` — max size hint for broadcast join.

`spark.driver.maxResultSize` — limits collect to driver.

---

## Tuning table

| Symptom | Knob / action |
|---------|----------------|
| Executor OOM on join | Increase `spark.executor.memory`; skew join; broadcast small side |
| GC pauses | Reduce cached data; smaller objects; Kryo for RDD |
| Spill heavy | More memory; fewer keys per partition; filter earlier |
| Driver OOM | Stop `collect`; reduce broadcast; widen driver memory |

---

## Interview Q&A

**1. cache vs persist?**  
**Answer:** `cache()` = `persist(MEMORY_AND_DISK)`.

**2. Does cache survive executor failure?**  
**Answer:** **No**—recomputed from lineage/source; cache is not HDFS.

**3. What is storage level SERIALIZED?**  
**Answer:** Stores **bytes**—less RAM, more CPU to deserialize.

### Trick questions

**1. “Cache before every transformation.”**  
**Answer:** Wastes memory; only when **reuse** justifies cost.

**2. “Executor memory = -Xmx only.”**  
**Answer:** Need **overhead** for off-heap, Python, network buffers—YARN container > heap.
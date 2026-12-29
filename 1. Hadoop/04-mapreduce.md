## Table of Contents

- [What MapReduce is](#what-mapreduce-is)
- [Programming model](#programming-model)
- [End-to-end execution on YARN](#end-to-end-execution-on-yarn)
- [Map phase](#map-phase)
- [Shuffle and sort](#shuffle-and-sort)
- [Reduce phase](#reduce-phase)
- [Combiner and partitioner](#combiner-and-partitioner)
- [Input and output formats](#input-and-output-formats)
- [Fault tolerance and speculation](#fault-tolerance-and-speculation)
- [Performance tuning knobs](#performance-tuning-knobs)
- [Worked example: word count](#worked-example-word-count)
- [Joins in MapReduce](#joins-in-mapreduce)
- [Distributed cache and counters](#distributed-cache-and-counters)
- [Map output memory (shuffle buffer)](#map-output-memory-shuffle-buffer)
- [Limitations and modern alternatives](#limitations-and-modern-alternatives)
- [Interview Q&A](#interview-qa)

# MapReduce in detail

---

## What MapReduce is

**MapReduce** is a **programming model** and (historically) a **runtime** for parallel batch processing on large clusters:

1. **Map** — read a slice of input, emit **key-value** pairs
2. **Shuffle** — framework groups all values by **key** (sort, merge, transfer)
3. **Reduce** — aggregate/process each key’s values, emit output

Google’s paper (2004) paired with GFS; Apache Hadoop implements the model on **HDFS + YARN**.

---

## Programming model

| Phase | Developer writes | Framework does |
|-------|------------------|----------------|
| **Map** | `map(key, value) → emit (k2, v2)*` | Split input, spawn map tasks, record reads |
| **Shuffle** | (optional) **Partitioner**, **Comparator** | Sort, partition to reducers, merge |
| **Reduce** | `reduce(key, values) → emit (k3, v3)*` | Pull sorted groups, run reducers |

**Functional flavor:** map and reduce should be **pure** with respect to shared state; failures are retried by **re-executing** tasks on new nodes.

---

## End-to-end execution on YARN

```mermaid
sequenceDiagram
  participant C as Client
  participant RM as Resource Manager
  participant AM as MR Application Master
  participant NM as Node Manager
  participant H as HDFS
  C->>RM: submit job
  RM->>NM: start AM container
  AM->>H: compute input splits
  AM->>RM: request map/reduce containers
  RM->>NM: allocate containers
  AM->>NM: launch map tasks
  NM->>H: read input blocks
  AM->>NM: launch reduce tasks
  NM->>H: write output
```

1. **Input splits** — logical chunks (often ~block size) assigned to **map tasks**
2. **Map tasks** — prefer **node-local** splits (see HDFS locality)
3. **Map output** — written to **local disk** on map node (not HDFS), partitioned by reducer
4. **Reduce tasks** — **shuffle** (HTTP) pulls their partition, **merge sort**, run `reduce`
5. **Output** — typically written to HDFS under `part-r-00000`, etc.

---

## Map phase

- **InputFormat** (e.g. `TextInputFormat`) defines **splits** and **RecordReader** (key/value per record—often line offset + line text)
- Each map runs on **one split** (usually one block per split for large files)
- **Spill files:** map writes to in-memory buffer; when full, **sort** by partition/key, **spill** to disk
- Multiple spills **merged** on map side before reducers fetch

**Map-only jobs:** if `setNumReduceTasks(0)`, output comes straight from maps (after optional sort on map side)—useful for filtering/ETL with no aggregation.

---

## Shuffle and sort

The **shuffle** is often the **slowest** part (disk + network).

Steps (conceptual):

1. **Partition:** `hash(key) % numReducers` (default partitioner)
2. **Sort** map outputs by **partition**, then **key** (and optional secondary sort)
3. **Copy:** reducers fetch their partition from **all** map nodes
4. **Merge:** reducers **merge-sort** spilled segments
5. **Group:** values with same key presented as iterator to `reduce()` (grouping comparator can differ from sort comparator)

**Bandwidth:** one reducer pulls roughly **1/R** of total map output; **skewed keys** → one reducer straggles (**hot reducer** problem).

---

## Reduce phase

- Number of reducers set via `job.setNumReduceTasks(n)` or `mapreduce.job.reduces`
- Each reducer handles keys for its **partition** only
- Output via **OutputFormat** (e.g. `TextOutputFormat` → HDFS text files)
- **Compression** can be applied to map output and final output (codec choice affects CPU vs IO)

---

## Combiner and partitioner

### Combiner

- Runs on **map side** (or merge phase) as a **mini-reduce**
- Must be **commutative and associative** for correctness (e.g. **sum**, **max**—not average without count)
- Example: local `sum` before shipping counts to reducer
- Wrong combiner logic → **wrong answers**, not just slow jobs

### Partitioner

- Controls **which reducer** gets a key
- Custom partitioner for **skew** (e.g. send hot key to multiple reducers with sub-keys) or **total order** requires careful design

### Secondary sort

- Sort by **value** or composite key using **key** object that encodes two fields + custom comparator

---

## Input and output formats

| Format | Use case |
|--------|----------|
| `TextInputFormat` / `TextOutputFormat` | Lines of text |
| `SequenceFile` | Binary KV, splittable |
| `Avro` / `Parquet` (via MR APIs or engines) | Columnar / schema’d pipelines |
| `CombineFileInputFormat` | Many **small files** → one map reads multiple |
| `DBInputFormat` | JDBC import (watch split strategy) |

**Compression:** `gzip` is not splittable; `bzip2`, `SequenceFile` with block compression, or columnar formats support parallel maps.

---

## Fault tolerance and speculation

- **Task attempt** failure → AM retries (up to `mapreduce.map.maxattempts`)
- **Speculative execution:** if task is **slow**, duplicate attempt on another node; first to finish wins, other killed
- Helps **stragglers** but uses extra cluster capacity

**Commit protocol:** tasks write to **temporary** paths; **commit** on success so failed attempts do not corrupt output (MR “v2” committers; cloud stores need **magic committer** / careful protocols).

---

## Performance tuning knobs

| Knob | Effect |
|------|--------|
| `mapreduce.task.io.sort.mb` | Map shuffle buffer |
| `mapreduce.map.output.compress` | Less shuffle network, more CPU |
| Number of reducers | ~0.95–1.75 × (cluster map slots) is a classic heuristic; better: target **~500 MB–1 GB** per reducer shuffle |
| Split size | Larger splits → fewer maps, less overhead |
| Combiner | Cuts shuffle bytes when valid |
| Skew mitigation | Custom partitioner, two-phase aggregate, **salting** keys |

---

## Worked example: word count

**Map:** emit `(word, 1)` for each token  
**Combiner:** optional sum counts per map  
**Reduce:** sum values per word → `(word, total)`

```
Input split:  "data data eng"
Map out:      (data,1), (data,1), (eng,1)
Shuffle:      data → [1,1], eng → [1]
Reduce out:   (data,2), (eng,1)
```

---

## Joins in MapReduce

High-frequency interview topic—warehouses do joins in SQL; MR forces you to **spell out the shuffle**.

### Reduce-side join (replicated / standard)

- **Map** tags records with **table alias** (e.g. `(user_id, (orders, row))` and `(user_id, (users, row))`)
- **Shuffle** groups by **join key** `user_id`
- **Reduce** merges both sides in memory or **sorted merge** if pre-sorted

**Pros:** any join size if both fit shuffle. **Cons:** heavy **shuffle**; need enough reducer RAM for **all values per key**.

### Map-side join

**Broadcast / replicated join:** small table fits in memory → distributed via **DistributedCache**; map reads large table split and **probes** the small table locally.

**Requirements:** “small” side must fit in memory (per map) or use **bucketed map join** (Hive: both tables **bucketed** on join key, same buckets co-located).

| Join type | Shuffle? | When |
|-----------|----------|------|
| Reduce-side | Yes | Large × large |
| Map-side broadcast | Minimal | Large × **small** |
| Sort-merge map-side | Structured splits | Both inputs **partitioned/sorted** on key |

**Skew join:** one key has billions of rows → classic reducer OOM; **salt** hot keys in map, expand small side, aggregate in second MR job.

---

## Distributed cache and counters

**DistributedCache:** ships **small files** (dictionaries, lookup tables, jar local resources) to task JVMs before run. Used for map-side joins and **per-task config**.

**Counters:** framework counters (map/reduce records) + **custom counters** for data quality (e.g. `MALFORMED_ROWS`). Aggregated at job end—cheap sanity check in pipelines.

**Chaining jobs:** output of job A → input path of job B via **Driver** code or **Oozie/Airflow**; each MR job is a separate YARN app unless Tez/Spark DAG.

---

## Map output memory (shuffle buffer)

```mermaid
flowchart LR
  subgraph mapTask [Map task]
    BUF[sort buffer io.sort.mb]
    SPILL[spill to local disk]
    MERGE[merge spills]
  end
  BUF -->|threshold| SPILL
  SPILL --> MERGE
  MERGE -->|shuffle fetch| RED[Reducer]
```

- `mapreduce.task.io.sort.mb` — in-memory buffer before spill
- `mapreduce.map.sort.spill.percent` — when to spill (default ~80% of buffer)
- `mapreduce.task.io.sort.factor` — merge fan-in per pass
- Reducer: `mapreduce.reduce.shuffle.parallelcopies` — concurrent map outputs fetched

**Interview:** OOM on map often means **huge values** per key or buffer too small causing **too many spills**; OOM on reduce means **skew** or **too many values per group**.

---

## Limitations and modern alternatives

| Limitation | Why teams moved on |
|------------|-------------------|
| **High latency** — batch only | Streaming, interactive SQL |
| **Disk-heavy shuffle** | Spark **in-memory**, Tez **DAG** |
| **Rigid MR API** | DataFrames, SQL engines |
| **Many passes** on disk between jobs | Single DAG with pipelining |

MapReduce remains fair game in interviews as **foundational** distributed batch patterns—even when production uses **Spark** or **warehouse SQL**.

---

## Interview Q&A

**1. Explain MapReduce with an example.**  
**Answer:** Use **word count**: maps tokenize and emit counts; shuffle **groups by word**; reducers **sum**. Framework handles parallelism, shuffle, retries.

**2. What happens between map and reduce?**  
**Answer:** **Shuffle and sort**: partition map outputs, sort by key, copy to reducers, merge, then invoke `reduce` per key group.

**3. What is a combiner? When is it safe?**  
**Answer:** Local pre-aggregation on the map side. Safe when reduce function is **associative/commutative** (sum, max). Unsafe for **mean** without emitting `(sum, count)` pairs.

**4. How many maps and reducers?**  
**Answer:** Maps ≈ **input splits** (block-oriented unless combined). Reducers = job config; too few → memory pressure per reducer; too many → overhead. Tune from **data volume** and **key skew**.

**5. Where is map output stored?**  
**Answer:** On **local disk** of the map node (buffer + spill), **not** HDFS, until reducers read it over the network.

**6. What is a straggler and how is it handled?**  
**Answer:** Task much slower than peers (slow disk, skew). **Speculative** duplicate task on another node; also fix **skew** and hardware issues.

**7. Why is MapReduce slower than Spark for iterative ML?**  
**Answer:** Each MR job **writes HDFS** between stages; Spark keeps **lineage** and **caches** in memory across steps (when memory allows).

**8. What is the difference between partitioner and combiner?**  
**Answer:** **Partitioner** routes keys to **reducer id**. **Combiner** **aggregates values** before shuffle (same interface as reducer, different placement).

**9. Map-side vs reduce-side join?**  
**Answer:** **Map-side** loads a **small** table into cache and joins while scanning the large table—no shuffle on join key. **Reduce-side** shuffles both datasets by key—general but expensive; risky with **skew**.

**10. What is DistributedCache?**  
**Answer:** Mechanism to distribute **read-only files** (join tables, configs) to all worker nodes before tasks start—basis of **broadcast** patterns.

### Trick questions

**1. “Reducers always run on the same node as the map for that key.”**  
**Answer:** **No.** Maps run where **splits** are local; **all** reducers pull partitions from **many** map hosts—shuffle is **all-to-all** by partition.

**2. “Combiner is optional so we can skip it—output stays the same.”**  
**Answer:** Only if combiner is **semantically** same as reduce. If you skip a **valid** combiner, results are still correct but **shuffle** grows; an **invalid** combiner changes answers.

**3. “One map task always equals one HDFS block.”**  
**Answer:** **Usually** for large files, but **split size** is configurable; **CombineFileInputFormat** merges small files into one split; compressed **non-splittable** gzip → one map for whole file.
# Hadoop interview — one-page cheat sheet

Print or skim **30 minutes before** an interview. Deep dives: [01](01-file-systems-gfs-distributed-fs.md) → [06](06-hdfs-commands-and-config.md).

---

## Stack

| Layer | Master | Slave | Holds |
|-------|--------|-------|--------|
| **Storage** | NameNode | DataNode | **Metadata** vs **block replicas** |
| **Compute** | Resource Manager | Node Manager | **Schedules** vs **runs containers** |
| **App** | Application Master (per job) | Tasks in containers | MR maps/reduces, Spark executors |

**Hadoop 1:** JobTracker + TaskTracker (gone) → **YARN** in Hadoop 2+.

---

## HDFS facts

- Block default **128 MB**; replication default **3**
- **Write-once**, single writer; **append** OK; not random in-place edits
- Read: NN → **block locations** → nearest DN
- Write: **pipeline** client → DN → DN → acks
- **Secondary NN** ≠ standby; **HA** = active/standby + **JournalNodes** + ZK
- **Small files** hurt NameNode; use **Parquet** directories, not millions of tiny files
- **Rack awareness:** 2 racks in replica set when possible

---

## YARN flow (5 steps)

Submit → RM starts **AM** → AM requests **containers** → AM launches tasks on NMs → release on finish.

**Schedulers:** Capacity (queues), Fair, FIFO.

**Container memory > JVM `-Xmx`** (leave overhead).

---

## MapReduce flow

**Split** → **Map** (local disk spill) → **Shuffle** (partition, sort, copy) → **Reduce** → HDFS `part-*`.

| Concept | One line |
|---------|----------|
| **Combiner** | Local sum/max before shuffle; must match reduce math |
| **Partitioner** | `hash(key) % R` → reducer |
| **Straggler** | Speculative second attempt |
| **Map-side join** | Small table in **DistributedCache** |
| **Reduce-side join** | Shuffle both sides on key |

---

## GFS → HDFS “why”

Big chunks, relaxed POSIX, single master metadata, replicate for fault tolerance, **sequential** throughput.

---

## vs Spark / S3 / warehouse

| | Hadoop MR | Spark | S3 | Warehouse |
|--|-----------|-------|-----|-----------|
| Sweet spot | Legacy batch scan | DAG, memory, SQL | Cheap durable objects | Indexed SQL, concurrency |

---

## Failure cheat sheet

| Event | Effect |
|-------|--------|
| **NameNode down** (no HA) | HDFS down; recover image+edits |
| **DataNode down** | Re-replicate under-replicated blocks |
| **Slow reducer** | Skew or straggler—salt keys, more reducers |
| **NN heap high** | Too many blocks/files—compact, Federation |

---

## Whiteboard drill

1. Draw NN/DN and RM/NM on two racks.  
2. Word count: map → shuffle → reduce.  
3. Write pipeline with 3 replicas (rack-aware placement).

---

## Commands to name-drop

`hdfs dfsadmin -report` · `hdfs fsck -files -blocks` · `hdfs balancer` · `yarn application -list` · `distcp`

---

## “Is Hadoop dead?”

**Greenfield:** rare for new MR clusters. **Interviews:** still test **HDFS/YARN/shuffle** concepts that Spark and lakes inherit.
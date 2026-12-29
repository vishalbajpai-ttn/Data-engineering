## Table of Contents

- [Hadoop in one sentence](#hadoop-in-one-sentence)
- [Hadoop 1 vs 2 vs 3](#hadoop-1-vs-2-vs-3)
- [Ecosystem cheat sheet](#ecosystem-cheat-sheet)
- [Security and operations](#security-and-operations)
- [Comparisons interviewers love](#comparisons-interviewers-love)
- [Scenario-based questions](#scenario-based-questions)
- [Rapid-fire Q&A bank](#rapid-fire-qa-bank)
- [Trick and system-design questions](#trick-and-system-design-questions)
- [Behavioral and resume hooks](#behavioral-and-resume-hooks)
- [More rapid-fire](#more-rapid-fire)

# Hadoop ecosystem and interview Q&A

---

## Hadoop in one sentence

**Apache Hadoop** is an open-source **ecosystem** (core: **HDFS** + **YARN** + optional **MapReduce**) for **distributed storage and batch compute** on commodity clusters, designed for **write-once, read-many** data and **horizontal scale**.

---

## Hadoop 1 vs 2 vs 3

| Version | Storage | Compute RM | Notable changes |
|---------|---------|------------|-----------------|
| **1.x** | HDFS | **JobTracker** + TaskTracker | MR tightly coupled; single JT bottleneck |
| **2.x** | HDFS (+ HA, Federation) | **YARN** | Multiple frameworks; RM HA |
| **3.x** | **Erasure coding**, snapshots polish | YARN timeline / GPU labels (distro-dependent) | Default **128 MB** blocks; Java 8+ |

**Interview:** “We still say Hadoop 3 clusters” even if daily work is **Spark on YARN** or **Hive on Tez**—storage and scheduling remain relevant.

---

## Ecosystem cheat sheet

| Project | Purpose | Typical DE question |
|---------|---------|---------------------|
| **HDFS** | Distributed files | Blocks, replication, NameNode |
| **YARN** | Resource manager | Queues, containers, AM |
| **MapReduce** | Batch compute API | Shuffle, combiner |
| **Hive** | SQL → DAG (MR/Tez/Spark) | Metastore, partitions, ORC |
| **HBase** | Wide-column **NoSQL** on HDFS | Row keys, regions, not for ad-hoc full scan |
| **Pig** | Scripting (Pig Latin) | Less common now; lazy eval |
| **Sqoop** | RDBMS ↔ HDFS import/export | Parallel mappers, split column |
| **Flume / Kafka** | Ingest streaming/events | Agents vs distributed log |
| **Oozie** | Workflow scheduler on Hadoop | XML DAGs; often replaced by Airflow |
| **ZooKeeper** | Coordination, locks, leader election | NN HA, HBase, Kafka old ZK |
| **Ambari / Cloudera Manager** | Cluster ops UI | Provisioning, monitoring (vendor) |

---

## Security and operations

| Topic | Short answer |
|-------|----------------|
| **Kerberos** | Strong auth for Hadoop daemons and users; **SASL** on RPC |
| **Ranger / Sentry** | **Authorization** (who can read `/data/finance`) |
| **Encryption** | **HDFS transparent encryption** (key management separate); **TLS** on wire in hardened clusters |
| **Commission / decommission** | Gradual drain of DataNode before maintenance |
| **Balancer** | Moves replicas to equalize **disk %** used |
| **Metrics** | Namenode heap, block counts, under-replicated blocks, YARN pending containers |

---

## Comparisons interviewers love

### Hadoop vs Spark

| | Hadoop (MR) | Spark |
|--|-------------|-------|
| Model | Map + reduce stages, disk between jobs | **DAG**, memory-first |
| Latency | Batch minutes+ | Batch seconds–minutes; **Structured Streaming** |
| Ecosystem | HDFS native | Reads S3, HDFS, Kafka, etc. |
| When Hadoop still wins | Simple massive scan, extreme **disk** archive, legacy ops | Iterative algos, SQL/interactive, unified API |

**Good line:** “Spark is the **engine**; HDFS/S3 is the **store**—often both in one company.”

### HDFS vs data warehouse

| HDFS | Warehouse (Snowflake, Redshift, etc.) |
|------|-------------------------------------|
| Files + schema-on-read | Tables, indexes, **optimizer** |
| Cheap bulk storage | **SQL**, concurrency, governance |
| Co-located batch | **Separation** of storage/compute in cloud |

### HDFS vs object store (S3, ADLS)

- **S3:** 11 nines durability story, pay-per-use, **no NameNode heap** limit; higher **latency** per small op; **consistency** model evolved (strong read-after-write for new objects).
- **HDFS:** Best **locality** on same cluster; ops burden **you** own.

### Hive vs HBase

- **Hive:** Analytics SQL over files; **high latency** scan OK.
- **HBase:** **Low-latency** row lookups/updates; **not** replacement for warehouse SQL.

---

## Scenario-based questions

**1. Job is slow—where do you look?**  
**Answer:** YARN UI (pending containers?), **shuffle** bytes, **skew** (one reducer 99%), map **locality** (% node-local), small files, compression, heap OOM in logs, HDFS **slow DataNode**.

**2. NameNode heap keeps growing.**  
**Answer:** Too many **files/blocks**—compaction, bigger aggregated formats (Parquet), archive paths, **Federation**, retire tiny partition dirs.

**3. One reducer takes 10 hours.**  
**Answer:** **Key skew**—salting in map, custom partitioner, two-stage aggregation, or increase parallelism with composite keys.

**4. Cluster storage is 80% full.**  
**Answer:** **TTL** on raw, **EC** for cold tier, compress, delete orphaned temp (`/tmp`, failed job dirs), **Balancer** if skewed disks not full cluster.

**5. You need near-real-time dashboards on clickstream.**  
**Answer:** Hadoop batch is wrong tool—**Kafka + Flink/Spark Streaming + warehouse**; Hadoop for **historical** lake.

**6. Guarantee exactly-once from Kafka to HDFS.**  
**Answer:** Idempotent writes, transactional consumer offsets, or **stream processor** with end-to-end semantics—plain `put` append may be **at-least-once** without dedup.

---

## Rapid-fire Q&A bank

**What is a heartbeat?** DataNode (and NM) periodic signal to master; missing heartbeats trigger **re-replication** or container retry.

**What is a block report?** DataNode sends inventory of blocks; NameNode reconciles **expected vs actual** replicas.

**Default replication factor?** **3**.

**Can NameNode run on same machine as DataNode?** Technically possible in tiny dev clusters; **production separates** masters for stability and heap.

**What is speculative execution?** Duplicate slow task; keep first finished result.

**What is input split?** Logical chunk for **one map**; not always equal to one block.

**What is chain replication?** HDFS write **pipeline**: client → DN1 → DN2 → DN3 with acks.

**What is the JobTracker in Hadoop 1?** Scheduled maps/reduces **and** cluster resources—**removed** in YARN.

**What file systems can Hadoop read besides HDFS?** `s3a://`, `wasbs://`, `file://`, `hdfs://` via **FileSystem** API.

**What is distcp?** Distributed copy MapReduce job for **large** inter-cluster or HDFS→object copies.

**What is har (Hadoop Archive)?** Packs many small files into fewer HDFS files (less NN pressure); less common with object stores and Parquet.

**Why Java for Hadoop?** Historical; **C++/JNI** in compression/native libs; **libhdfs** for other languages.

**What is Snappy vs gzip for Hadoop?** **Snappy**—fast, splittable with right container format; **gzip**—smaller but often **one map** per file.

**CAP and HDFS?** During **partition**, HDFS favors **consistency** of metadata (single NN namespace) and **availability** of reads from replicas with **durability** via replication—not full POSIX **and** multi-writer.

**Is Hadoop dead in 2026?** **Net-new** on-prem MR clusters are rare; **concepts** (HDFS, YARN patterns, lake files) and **legacy** estates remain interview topics. Greenfield leans **cloud lake + Spark + warehouse**.

---

## Trick and system-design questions

**1. Design log ingestion for 1 TB/day into Hadoop.**  
**Answer:** **Flume/Kafka** landing zone → **hourly** Parquet partitions on HDFS/S3 → Hive/Glue metastore → batch Spark for aggregates; mention **idempotent** partitions (`dt=`, `hr=`), **schema registry**, and **SLA** vs real-time path.

**2. “We’ll use Hadoop for our OLTP database.”**  
**Answer:** Wrong tool—HDFS is **append/large scan**; OLTP needs **row-level** transactions and ms latency → RDBMS or OLTP NoSQL.

**3. “Replication 2 saves half the storage with same safety.”**  
**Answer:** Risk during **simultaneous** failures or rack loss; production often **3** or **EC** with policy; cost vs RTO/RPO trade.

**4. “MapReduce guarantees sorted global output.”**  
**Answer:** **Per reducer** output is sorted by key; **total order** across `part-r-*` files requires **one reducer** or **total order partitioner** + single file merge.

**5. Explain how you’d migrate off Hadoop to the cloud.**  
**Answer:** **Distcp/s3-dist-cp**, parity **IAM** vs Kerberos, replay pipelines on **Spark + S3**, Hive metastore → **Glue/Unity Catalog**, validate row counts, cut orchestration (**Airflow**), retire NN HA last after reads drain.

---

## Quick self-check (before the interview)

Can you draw **master/slave** for **HDFS** and **YARN** on a whiteboard?  
Can you walk **word count** through **map → shuffle → reduce**?  
Can you explain **why** GFS/HDFS use big blocks and **single writer**?  
Can you name **three** failures (NN, DN, straggler) and **what happens**?  
Can you contrast **HDFS, S3, and a warehouse** in one table?

If yes, you have covered what most **data engineering** Hadoop rounds expect—deeper dives go to **Hive**, **Spark**, and **scheduling** in sibling folders.

---

## Behavioral and resume hooks

**“Tell me about a Hadoop job you debugged.”** (STAR skeleton)

- **Situation:** batch SLA missed; reducer at 99% for hours.
- **Task:** find root cause without re-running full 10 TB job.
- **Action:** YARN timeline + map **counters**; one reducer ID; key was `NULL` or empty string → billions of rows; added **filter in map**, **salted** key for second pass; set `mapreduce.map.output.compress=true`.
- **Result:** SLA met; documented data quality counter in Airflow alert.

**“What would you improve on a legacy Hadoop pipeline?”**

- Move engine **Hive → Spark SQL** or warehouse external tables
- **Parquet** + partition columns instead of text + `.gz`
- **Orchestration** Oozie → Airflow
- Storage **HDFS → S3** if cloud migration; keep metastore in **Glue/Unity**
- **Governance:** Ranger, column lineage

---

## More rapid-fire

**What is a lease in HDFS?** Client lease on file while writing; recovery if client dies.

**What is block scanner?** DataNode background thread verifies checksums; reports corruption.

**What is `/tmp` in HDFS?** Shared scratch; often world-writable—**cleanup policies** required.

**SequenceFile vs text?** Binary KV, splittable, supports compression; better than million tiny text files.

**Avro vs Parquet for lake?** **Parquet** columnar for analytics; **Avro** row-wise for streaming ingest + schema evolution.

**What does Tez do?** DAG execution engine for **Hive** (replaces MR DAG); shares YARN; still relevant on some on-prem clusters.

**Impala vs Hive?** **Impala** MPP **in-memory** queries on HDFS (no MR); low latency BI; different ops model.

**What is LZO/Snappy/Bzip2 tradeoff?** Snappy/LZO fast; Bzip2 better ratio, slower; gzip not splittable alone.

**What is slot (Hadoop 1)?** Fixed map/reduce capacity per TaskTracker—replaced by **flexible containers**.

**What is federation vs HA?** **HA** = two NNs for **same** namespace; **Federation** = **multiple** namespaces, scale file count.

**What is erasure coding vs replication?** EC **6+3**-style parity: less disk than 3x, more CPU on rebuild.

**What is nested loop vs hash join in MR terms?** Map-side broadcast ≈ **hash join**; reduce-side ≈ **sort-merge** after shuffle.
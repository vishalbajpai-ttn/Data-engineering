## Table of Contents

- [What Spark is](#what-spark-is)
- [Driver and executors](#driver-and-executors)
- [Cluster managers](#cluster-managers)
- [Jobs stages tasks](#jobs-stages-tasks)
- [Narrow vs wide dependencies](#narrow-vs-wide-dependencies)
- [Lazy evaluation and lineage](#lazy-evaluation-and-lineage)
- [Fault tolerance](#fault-tolerance)
- [Deployment modes](#deployment-modes)
- [SparkSession and contexts](#sparksession-and-contexts)
- [Interview Q&A](#interview-qa)

# Spark architecture

---

## What Spark is

**Apache Spark** is a **unified analytics engine** for large-scale data:

| Workload | API |
|----------|-----|
| Batch ETL | DataFrame/SQL, RDD |
| Interactive SQL | Spark SQL + Catalyst |
| Streaming | Structured Streaming |
| ML | MLlib / ML pipelines |

**Design vs MapReduce:** multi-stage **DAG** in one application; **in-memory** caching between stages; **general** scheduler (not only map → reduce).

---

## Driver and executors

```mermaid
flowchart TB
  subgraph driver [Driver JVM]
    SS[SparkSession]
    DAG[DAGScheduler]
    TS[TaskScheduler]
  end
  subgraph cluster [Cluster]
    E1[Executor 1]
    E2[Executor 2]
    E3[Executor N]
  end
  CM[Cluster Manager]
  SS --> DAG --> TS
  TS --> CM
  CM --> E1
  CM --> E2
  CM --> E3
  TS -->|launch tasks| E1
```

| Component | Role |
|-----------|------|
| **Driver** | Parses code, builds **logical/physical plans** (SQL), creates **DAG of stages**, schedules **tasks**, handles **shuffle metadata**, returns results |
| **Executor** | JVM worker; runs **tasks** in **thread pools** (one task per partition typically); stores **block manager** cache; **shuffle read/write** |
| **Cluster Manager** | Allocates containers/pods (**YARN**, **Kubernetes**, **Standalone**, Mesos legacy) |

**Driver holds:** SparkContext metadata, accumulator values, broadcast registry, **not** the full dataset (unless `collect`).

**Executor holds:** task computation, cached RDD/DataFrame partitions, shuffle blocks on **local disk**.

---

## Cluster managers

| Manager | Typical use |
|---------|-------------|
| **YARN** | Hadoop estates; Hive/Spark on shared cluster |
| **Kubernetes** | Cloud-native; executor pods |
| **Standalone** | Simple Spark-only cluster |
| **Local[*]** | Laptop dev |

Spark **requests** executors from manager; manager **isolates** resources (CPU/mem) per container.

---

## Jobs stages tasks

| Term | Definition |
|------|------------|
| **Job** | Triggered by **action** (`count`, `write`, `collect`) |
| **Stage** | Set of tasks that can run in **parallel** until next **shuffle boundary** |
| **Task** | One unit of work on **one partition** |

**Stage types:**

- **Shuffle map stage** — writes shuffle files
- **Shuffle reduce stage** — reads shuffle, runs operators after exchange

**Pipeline within stage:** Spark may **fuse** operators (whole-stage codegen) when no shuffle between them.

---

## Narrow vs wide dependencies

| | **Narrow** | **Wide (shuffle)** |
|--|------------|-------------------|
| **Data movement** | Each parent partition feeds ≤1 child partition (`map`, `filter`) |
| **Examples** | `map`, `filter`, `union` (sometimes) | `groupByKey`, `join`, `repartition`, `distinct` |
| **Stages** | Same stage (pipelined) | **New stage** |

**Interview:** count stages in `read → filter → groupBy → count` = often **2 stages** (map-side until shuffle, then aggregate).

---

## Lazy evaluation and lineage

- **Transformations** lazy (`select`, `filter`, `join`)
- **Actions** execute (`count`, `show`, `write`)

**Lineage (RDD):** graph of dependencies → recompute lost partition without full reload.

**DataFrame:** logical plan in Catalyst; may not expose RDD lineage directly but similar fault model via recomputation from **stable sources** (HDFS/S3).

---

## Fault tolerance

| Failure | Behavior |
|---------|----------|
| **Task failure** | Retry task (up to `spark.task.maxFailures`) |
| **Executor loss** | Recompute **lost** shuffle/cached partitions from lineage + source |
| **Driver failure** | **Application dies** (unless cluster mode with replay from checkpoint in streaming) |
| **Speculative execution** | Duplicate slow tasks if `spark.speculation` enabled |

**Shuffle files:** if executor dies, shuffle blocks on that node **gone**—must rerun **upstream stage** that produced them.

---

## Deployment modes

| Mode | Driver location | If client disconnects |
|------|-----------------|------------------------|
| **local** | Same JVM | N/A |
| **yarn-client** | Submitter machine | App may die when client dies |
| **yarn-cluster** | AM container on YARN | App continues |
| **k8s cluster** | Driver pod | Similar to cluster |

**Spark on YARN:** driver runs as **Application Master** in cluster mode; negotiates executors with YARN.

---

## SparkSession and contexts

- **`SparkSession`** — unified entry (Spark 2+): `spark.read`, `spark.sql`
- **`SparkContext`** — underlying; one per JVM
- **Do not** create multiple contexts in one app (usually)

---

## Interview Q&A

**1. What runs on the driver vs executor?**  
**Answer:** Driver: planning, scheduling, small collects. Executor: partition **tasks**, shuffle IO, cache blocks.

**2. Why is shuffle expensive?**  
**Answer:** **Disk write** on map side, **network** transfer, **disk read** + sort merge on reduce side; can't pipeline across machines without repartitioning.

**3. What happens when executor OOM?**  
**Answer:** Task may **spill** first; then JVM OOM → task fails → retry; chronic OOM needs tuning or skew fix.

**4. Client vs cluster mode on YARN?**  
**Answer:** **Cluster:** driver on YARN (prod batch). **Client:** driver on edge node (notebooks, `spark-shell`).

**5. Can one executor run multiple tasks?**  
**Answer:** Yes—`spark.executor.cores` tasks in parallel per executor JVM.

### Trick questions

**1. “Spark keeps all data in memory.”**  
**Answer:** **Spills** and **shuffle** always use disk; memory is a performance layer.

**2. “More partitions always better parallelism.”**  
**Answer:** Too many tiny partitions → scheduler overhead, small I/O; aim for **right-sized** partitions (often 128MB–256MB per task heuristic).
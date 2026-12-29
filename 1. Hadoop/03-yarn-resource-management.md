## Table of Contents

- [Why YARN exists](#why-yarn-exists)
- [YARN components](#yarn-components)
- [Request flow](#request-flow)
- [Schedulers and queues](#schedulers-and-queues)
- [Containers vs JVM heap](#containers-vs-jvm-heap)
- [Relation to MapReduce and Spark](#relation-to-mapreduce-and-spark)
- [YARN client vs cluster mode](#yarn-client-vs-cluster-mode)
- [Resource Manager HA and Timeline](#resource-manager-ha-and-timeline)
- [Hadoop 1 daemon map (legacy)](#hadoop-1-daemon-map-legacy)
- [Interview Q&A](#interview-qa)

# YARN — resource management

---

## Why YARN exists

**Hadoop 1** bundled **resource management** and **MapReduce** in **JobTracker** — only MR (and closely coupled workloads) scaled well on the cluster.

**Hadoop 2+ YARN** (**Yet Another Resource Negotiator**) **separates**:

- **Cluster resource scheduling** (YARN)
- **Application logic** (MapReduce, Spark, Tez, Flink, custom)

So one cluster can run **multiple frameworks** with shared hardware.

---

## YARN components

```mermaid
flowchart TB
  Client[Client]
  RM[Resource Manager]
  NM1[Node Manager]
  NM2[Node Manager]
  AM[Application Master]
  C1[Container]
  C2[Container]
  Client --> RM
  RM --> NM1
  RM --> NM2
  AM --> RM
  AM --> NM1
  NM1 --> C1
  NM1 --> C2
```

| Component | Master or slave? | Role |
|-----------|------------------|------|
| **Resource Manager (RM)** | **Master** (cluster-wide) | Tracks live NMs, accepts work, runs **scheduler** and **applications manager** |
| **Node Manager (NM)** | **Slave** (per machine) | Monitors host, launches **containers**, reports resource usage to RM |
| **Application Master (AM)** | Per **application** (runs in a container) | Negotiates resources with RM, asks NMs to start **tasks** (maps/reduces, Spark executors, etc.) |
| **Container** | Slice of NM | Bounded **vcores + memory** (and optionally disks/GPUs) for one task or AM |

**Pair with HDFS:**

| Storage | Compute |
|---------|---------|
| NameNode / DataNode | Resource Manager / Node Manager |

They are **independent services**; both must be healthy for classic on-prem Hadoop analytics.

---

## Request flow

1. Client submits app to RM (jar, flags, queue).
2. RM allocates first **container** on some NM; **Application Master** starts there.
3. AM registers with RM, requests more containers (“I need 500 mappers with 4 GB each”).
4. **Scheduler** on RM grants **container tokens** based on queue capacity and fairness.
5. AM talks to NMs to **launch** tasks in those containers.
6. Tasks read **HDFS** (or other sources), write output, report progress.
7. On finish, AM unregisters; containers released.

**Failure:** if AM dies, RM can retry app (policy-dependent). If a **task** dies, AM may retry on another node (**speculative** execution is framework-specific).

---

## Schedulers and queues

Common schedulers (config on RM):

| Scheduler | Behavior (simplified) |
|-----------|------------------------|
| **CapacityScheduler** | **Queues** with guaranteed capacity + elastic overflow (common in enterprise) |
| **FairScheduler** | Shares cluster fairly across apps; **dominant resource fairness** |
| **FIFO** | Single queue, first-come |

**Interview topics:** queue ACLs, **preemption**, **node labels** (GPU nodes, SSD), **placement** constraints.

---

## Containers vs JVM heap

A **container** is YARN’s memory **budget** for the whole process tree (JVM **heap + native + overhead**).

**Classic mistake:** `-Xmx` equal to container size → **OOM kill** by NM. Leave ~10–20% for off-heap, shuffle buffers, and Netty.

**MapReduce:** `mapreduce.map.memory.mb` / `mapreduce.reduce.memory.mb` must align with container and physical NM capacity.

---

## Relation to MapReduce and Spark

| Framework | Who plays Application Master? |
|-----------|--------------------------------|
| **MapReduce on YARN** | **MRAppMaster** |
| **Spark on YARN** | **Spark driver** runs as AM (cluster mode) or on client (client mode) |

YARN does **not** parse your SQL or shuffle keys—that is the framework. YARN only **allocates** and **accounts** for resources.

---

## YARN client vs cluster mode

Applies mainly to **Spark**; concept appears in “where does the driver run?” questions.

| Mode | Driver runs | Best for |
|------|-------------|----------|
| **Cluster** | Inside YARN **AM container** on the cluster | Long jobs; driver gets same resources as any container |
| **Client** | On **machine that submitted** (laptop, edge node) | Interactive shells, notebooks—driver JVM not on cluster |

**MapReduce** is effectively **cluster-oriented** (AM on cluster). Mis-picking Spark client mode on a laptop that disconnects → job may die.

---

## Resource Manager HA and Timeline

**RM HA:** two Resource Managers (**active / standby**) with **ZooKeeper** or embedded failover; schedulers state recovered on failover (apps may need retry).

**Timeline Server / YARN history:** stores **finished** app metrics and logs for debugging (“why did queue X wait?”). Not the live scheduler—**history** and observability.

---

## Hadoop 1 daemon map (legacy)

Still asked to show you know **why** YARN exists.

| Hadoop 1 | Hadoop 2+ analogue |
|----------|-------------------|
| **JobTracker** (master) | **Resource Manager** + per-app **Application Master** |
| **TaskTracker** (slave) | **Node Manager** + task **containers** |
| **NameNode / DataNode** | Same roles (with HA options) |

**JobTracker** tracked **slots** (map reduce slots fixed per node) → poor utilization vs **dynamic containers**.

---

## Interview Q&A

**1. What is YARN?**  
**Answer:** Hadoop’s **cluster OS** for resources: RM schedules **containers** on NMs; each app has an **Application Master** that requests those containers for tasks.

**2. Resource Manager vs Node Manager vs Application Master?**  
**Answer:** **RM** = global scheduler. **NM** = per-host executor of containers. **AM** = per-job coordinator that asks RM for containers and tells NMs what to run.

**3. Why move away from JobTracker?**  
**Answer:** **Single point of scalability** and **MR-only** coupling. YARN generalizes scheduling and lets **Spark/Tez** share the cluster.

**4. Can YARN run without HDFS?**  
**Answer:** **Yes** — apps can read S3, HBase, etc. Many deployments still use HDFS for **spill** and shuffle temp, but it is not mandatory.

**5. What is a container?**  
**Answer:** A **contract**: up to N **vcores** and M **MB RAM** on a specific NM for a **task** or AM—not a Docker container by default (though YARN can integrate **Linux cgroups** / later **Docker** / **Kubernetes** glue in distributions).

**6. How does YARN help multi-tenancy?**  
**Answer:** **Queues**, limits, ACLs, and preemption isolate teams so one massive job does not starve others (when configured).

### Trick questions

**1. “Node Manager is the slave NameNode.”**  
**Answer:** **No.** NM is the **compute** slave agent. **DataNode** is the **storage** slave. Often co-located on same host, different daemons.

**2. “More containers always means faster jobs.”**  
**Answer:** Overcommit causes **GC**, **disk spill**, and **shuffle** storms. Optimal parallelism depends on **input splits**, **reduce count**, and **network**.
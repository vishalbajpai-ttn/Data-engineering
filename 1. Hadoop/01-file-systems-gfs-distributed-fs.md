## Table of Contents

- [Why file systems matter for data engineering](#why-file-systems-matter-for-data-engineering)
- [Local and POSIX file systems](#local-and-posix-file-systems)
- [Network file systems (NFS)](#network-file-systems-nfs)
- [Distributed file systems](#distributed-file-systems)
- [Google File System (GFS)](#google-file-system-gfs)
- [GFS vs HDFS (conceptual)](#gfs-vs-hdfs-conceptual)
- [CAP and ACID in context](#cap-and-acid-in-context)
- [Interview Q&A](#interview-qa)

# File systems, GFS, and distributed storage

---

## Why file systems matter for data engineering

Batch and lake workloads need storage that **scales out** on **commodity hardware**, survives **disk and node failures**, and lets compute run **close to data**. Traditional single-server disks and many NAS designs become bottlenecks for terabyte-to-petabyte **sequential** reads. Hadoop’s answer is **HDFS**; its design is heavily influenced by **GFS**.

---

## Local and POSIX file systems

A **POSIX** file system (ext4, APFS, NTFS) on one machine gives:

- **Strong consistency** for reads/writes on that machine
- **Low latency** random access
- **Byte-level** reads and arbitrary **overwrites** in place

**Limits at big-data scale:** capacity is bounded by one box; no built-in **cross-machine** replication; scaling up is expensive.

| Concern | Single POSIX disk | Distributed FS (e.g. HDFS) |
|--------|-------------------|----------------------------|
| Scale | Vertical (bigger disk) | Horizontal (more nodes) |
| Throughput | One spindle / SSD | Aggregate many disks |
| Fault tolerance | RAID on one host | Replicas across hosts |
| Random writes | Good | Optimized for **large sequential** access |
| Consistency model | POSIX on one node | Relaxed; single writer per file (HDFS) |

---

## Network file systems (NFS)

**NFS** exposes a remote directory so clients see a **shared** tree.

- **Pros:** familiar mount semantics; good for general file sharing
- **Cons for analytics:** metadata and small-file workloads can **centralize** on the server; not designed for **massive parallel** scans on **local** disks; **not** the same as “split file into blocks on many data nodes”

**Interview line:** NFS is often **remote disk**; HDFS is **block-structured, distributed, and co-located with compute**.

---

## Distributed file systems

A **distributed file system (DFS)** stores files as **pieces** on many servers and hides that layout from applications (mostly).

Common goals:

1. **Transparency** — logical path like `/data/events/2024/`; client does not choose which disk holds block 47
2. **Reliability** — replicate or encode data so node loss does not lose files
3. **Scalability** — add data nodes to add capacity and bandwidth
4. **Throughput** — many readers/writers in parallel on **large** files

Typical constraints (not universal, but common in Hadoop-era designs):

- **Append-heavy** or **write-once, read-many** (WORM) patterns
- **Large blocks** (reduce metadata ratio, align with map tasks)
- **Central metadata** service (simpler consistency for namespace) with **distributed data**

---

## Google File System (GFS)

**GFS** (Google, 2003) is the research/production system that inspired HDFS. Know this for “why does Hadoop look like this?” questions.

### Architecture (classic)

```mermaid
flowchart LR
  subgraph clients [Clients]
    C1[App]
    C2[App]
  end
  subgraph master [GFS Master]
    M[Metadata: names, chunk locations, leases]
  end
  subgraph chunkservers [Chunkservers]
    CS1[Chunks]
    CS2[Chunks]
    CS3[Chunks]
  end
  C1 --> M
  C2 --> M
  C1 --> CS1
  C2 --> CS2
  M --> CS1
  M --> CS2
  M --> CS3
```

- **Single master** holds **namespace** and **chunk locations** (in memory + operation log)
- **Chunkservers** store **fixed-size chunks** (historically **64 MB**)
- **Chunks replicated** (typically **3** copies)
- Clients ask master **where** chunks live, then talk to chunkservers for **data transfer**

### Design choices (what interviewers probe)

| Choice | Rationale |
|--------|-----------|
| **Large chunks** | Fewer metadata entries; sequential reads amortize seek cost |
| **Relax POSIX** | Simpler replication; higher throughput for their workloads |
| **Single writer per chunk / record append** | Avoid distributed locking on hot paths |
| **Leases on chunks** | One primary chunkserver orders mutations for a chunk |
| **Master in memory** | Fast metadata; snapshot + journal for recovery |
| **Assumption: many large files, append, sequential read** | Matches logs, crawls, indexes—not random OLTP |

### Consistency (GFS, simplified)

- **Namespace** metadata from master is **consistent**
- **Data** may be **stale** briefly if client reads from a replica that has not caught up (depending on mutation type)
- **Record append** gives **at-least-once** semantics with **aligned records**; apps dedupe or use IDs

---

## GFS vs HDFS (conceptual)

| Aspect | GFS (idea) | HDFS |
|--------|------------|------|
| Metadata server | Master | **NameNode** |
| Data server | Chunkserver | **DataNode** |
| Unit | Chunk (~64 MB) | **Block** (default **128 MB** in Hadoop 3.x; was 64 MB) |
| Replication | 3 | Default **3**, configurable |
| Write model | Record append, single writer | **Single writer**; **append** supported (not random mid-file writes) |
| Compute | Separate from GFS | **MapReduce / YARN** jobs co-located with DataNodes (**data locality**) |

HDFS is an **Apache open-source** implementation of the **same family** of ideas, integrated with the Hadoop ecosystem.

---

## CAP and ACID in context

**CAP:** HDFS is **CP-ish** for **metadata** (one active namespace view) while prioritizing **durability** via replicas. It is not an **available multi-master POSIX** file system across splits.

**ACID:** HDFS alone gives **no transactions** across files. **Hive ACID** / **HBase** add row/table semantics on top—interviewers may contrast **storage** vs **table format**.

**See also:** [CAP theorem](../0.%20Introduction%20of%20Data%20Engineering/CAP-theorem.md).

---

## Interview Q&A

**1. Why not store all big data on a SAN or NFS share?**  
**Answer:** Analytics wants **parallel** read bandwidth from **many** disks and **fault tolerance** without one expensive array. HDFS spreads **blocks** and **replicas** across nodes so a MapReduce/Spark job can use **aggregate** IO and survive node loss.

**2. What problem does relaxing POSIX solve for GFS/HDFS?**  
**Answer:** Full POSIX across replicas (every read sees latest write everywhere) is costly. **Write-once / append** and **single writer** simplify replication and boost **sequential** throughput—acceptable for logs and batch pipelines.

**3. Why are blocks so large (64–128 MB)?**  
**Answer:** Keeps the **metadata** ratio small (fewer block→node mappings per TB), aligns with **long scans**, and reduces seek overhead. Trade-off: **small files** waste space and stress the NameNode.

**4. Who stores the bytes of a file in HDFS—the NameNode?**  
**Answer:** **No.** NameNode stores **metadata** (tree, permissions, block list). **DataNodes** store **block replicas**.

**5. How is a distributed file system different from object storage (S3)?**  
**Answer:** DFS (HDFS) exposes a **hierarchical namespace**, block abstraction, and tight coupling to **cluster compute**. Object stores use **keys**, HTTP APIs, **eventual consistency** (historically), and **decouple** storage from any one cluster—better for cloud lakes; HDFS excels in **on-prem Hadoop** colocation.

**6. What workload is a poor fit for GFS/HDFS?**  
**Answer:** Lots of **small files**, **random read/write** in the middle of files, **low-latency transactional** updates, and many concurrent writers to the **same** file.

### Trick questions

**1. “HDFS is a database because it stores our tables.”**  
**Answer:** HDFS is **reliable distributed storage**. **Hive/Impala** sit above it and treat files as tables. No SQL engine in HDFS itself.

**2. “Three replicas means we never lose data.”**  
**Answer:** Replicas protect against **node/disk** failure, not **application deletes**, bad pipelines, or **rack/datacenter** loss if copies are not **rack-aware**. Backups, versioning, and **erasure coding** policies still matter.
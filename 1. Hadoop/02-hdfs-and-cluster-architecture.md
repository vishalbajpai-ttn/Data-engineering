## Table of Contents

- [Hadoop stack at a glance](#hadoop-stack-at-a-glance)
- [Master vs slave roles](#master-vs-slave-roles)
- [HDFS architecture](#hdfs-architecture)
- [NameNode deep dive](#namenode-deep-dive)
- [DataNode deep dive](#datanode-deep-dive)
- [Blocks, replication, rack awareness](#blocks-replication-rack-awareness)
- [Read and write paths](#read-and-write-paths)
- [Safemode, recovery, and edits](#safemode-recovery-and-edits)
- [HA and Federation](#ha-and-federation)
- [Checksums, snapshots, permissions](#checksums-snapshots-permissions)
- [Pipeline failure during write](#pipeline-failure-during-write)
- [Capacity rule of thumb](#capacity-rule-of-thumb)
- [Interview Q&A](#interview-qa)

# HDFS and Hadoop cluster architecture

---

## Hadoop stack at a glance

```mermaid
flowchart TB
  subgraph apps [Applications]
    MR[MapReduce / Hive / Spark on YARN]
  end
  subgraph yarn_layer [YARN - resource management]
    RM[Resource Manager]
    NM[Node Managers]
  end
  subgraph hdfs_layer [HDFS - storage]
    NN[NameNode]
    DN[DataNodes]
  end
  MR --> RM
  RM --> NM
  MR --> NN
  MR --> DN
  NN --> DN
```

| Layer | Responsibility |
|-------|----------------|
| **HDFS** | Durable, distributed **files** (blocks + replicas) |
| **YARN** | **CPU / memory** scheduling on the cluster |
| **MapReduce** (or Spark, Tez, etc.) | **Computation** model / engine using both |

**Hadoop 1.x:** JobTracker + NameNode on “master”; TaskTracker + DataNode on slaves.  
**Hadoop 2.x+:** **YARN** replaces JobTracker; HDFS NameNode/DataNode roles stay conceptually the same (with **HA** options).

---

## Master vs slave roles

Interviewers often ask you to map **logical** roles to **daemons**.

| Role | Daemon(s) | What it does |
|------|-----------|--------------|
| **Master (storage)** | **NameNode** | File **namespace**, block → replica **locations**, client metadata ops |
| **Slave (storage)** | **DataNode** | Stores **block replicas**, serves read/write **data streams**, reports health |
| **Master (compute)** | **Resource Manager (RM)** | Accepts jobs, schedules **containers** cluster-wide, tracks capacity |
| **Slave (compute)** | **Node Manager (NM)** | Per-machine agent: launches **containers**, monitors local resources, reports to RM |

One physical node often runs **DataNode + Node Manager** together so tasks run where data lives (**data locality**).

**Note:** “Master” is a **logical** label. In production, masters are **HA pairs** (two NameNodes, RM HA) and may not hold HDFS block data at all.

---

## HDFS architecture

```mermaid
flowchart LR
  Client[Client]
  NN[NameNode metadata]
  DN1[DataNode]
  DN2[DataNode]
  DN3[DataNode]
  Client -->|get block locations| NN
  Client -->|read/write data| DN1
  DN1 --- DN2
  DN2 --- DN3
```

- **One active NameNode** (per namespace) is the **source of truth** for metadata
- **Many DataNodes** hold replicas
- Files are **split into blocks**; each block has a **replica list**

---

## NameNode deep dive

**Stores (metadata, not file bytes):**

- Directory tree: paths, permissions, replication factor, modification times
- Mapping: `file → ordered list of block IDs`
- For each block: which **DataNodes** host replicas

**Does not store:**

- The actual contents of blocks (those are on DataNodes)

**Persistence:**

- **FsImage** — snapshot of namespace + block map
- **EditLog** — journal of changes since image
- On restart, NameNode replays edits (or uses checkpoint) to rebuild memory state

**Secondary NameNode (legacy name, confusing):**

- **Not** a hot standby for failover in old setups
- Periodically **merges** FsImage + EditLog to reduce restart time (checkpoint helper)

**Production HA:**

- **Active / Standby NameNodes** with **shared edits** (Quorum Journal Manager on JournalNodes, or NFS-based shared storage—less common now)
- **ZooKeeper** + failover controller elects active NN after failure

---

## DataNode deep dive

- Stores **block files** and metadata sidecars on **local disks**
- **Heartbeat** (default ~3s) + **block report** (default ~6h, also on registration) to NameNode
- On write, participates in **pipeline**: receives block, forwards to next replica, acks back
- Can **rebalance** replicas when cluster topology or capacity changes (**Balancer** tool)
- **Decommissioning:** admin marks nodes; NameNode schedules new replicas elsewhere before removal

---

## Blocks, replication, rack awareness

| Setting | Typical default (Hadoop 3) | Interview note |
|---------|---------------------------|----------------|
| `dfs.blocksize` | **128 MB** | Tunable; larger → fewer files’ metadata |
| `dfs.replication` | **3** | Per-file replication can be set at create time |

**Rack awareness:** placement policy tries to put:

1. First replica on **local** node (if writer is a DataNode) or same rack as client
2. Second on **different** node, **different rack** when possible
3. Third on **different** node, **same rack** as second (balance fault tolerance vs bandwidth)

**Goal:** survive **rack switch** failure without losing all replicas; still prefer **same-rack** traffic for replication speed when copying.

**Erasure coding (Hadoop 3):** optional **EC policies** (e.g. RS 6+3) on **warm/cold** data to save space vs 3x replication—trade CPU for storage.

---

## Read and write paths

### Read (simplified)

1. Client → NameNode: “open `/data/foo`” → get **block locations** (ordered)
2. Client picks a **nearest** DataNode (same node → same rack → remote)
3. Stream bytes; on failure, try next replica
4. Repeat per block

### Write (simplified)

1. Client → NameNode: create file, allocate new **block IDs** and replica pipeline
2. Client pushes data to **first DataNode** in pipeline
3. Pipeline **acks** propagate back; NameNode commits block length on close
4. **Single writer** per file; no concurrent writers appending to same open file handle in classic model

**Consistency:** HDFS provides **write-once, read-many** with **close** visibility—readers typically see a file after writer **closes** it (or see partial only if explicitly reading in-progress in special cases).

---

## Safemode, recovery, and edits

**Safemode:** NameNode startup state until **minimum** fraction of blocks are reported (**safely replicated**). Cluster **blocks writes** until safemode leaves (reads may work).

**Missing blocks:** if replicas drop below replication factor, NameNode schedules **re-replication**.

**Corrupt blocks:** checksum mismatch on read → DataNode reports; NameNode schedules new replica from good copy.

---

## HA and Federation

| Feature | Problem solved |
|---------|----------------|
| **NameNode HA** | Active NN failure without long manual recovery |
| **Federation** | One NN’s **heap** limit on **file count** → multiple **independent namespaces** (NameNode1 → `/data/a`, NameNode2 → `/data/b`) with shared DataNodes |

**ViewFS:** mount tables unify federated namespaces under one logical path for clients.

**NameNode HA pieces (know the names):**

| Piece | Role |
|-------|------|
| **Active / Standby NameNode** | Only active serves clients; standby replays edits |
| **JournalNodes (QJM)** | Quorum of nodes store **edit log** reliably (typical **3** JNs) |
| **ZKFC** (failover controller) | Watches NN health, triggers **fence** and promotion via **ZooKeeper** |
| **Fencing** | Ensure old active cannot still write metadata (STONITH / revoking data node tokens) |

---

## Checksums, snapshots, permissions

**Checksums:** each block stored with **metadata checksum** (default CRC32 per chunk). On read, client verifies; mismatch → try another replica and report **corrupt block** to NameNode.

**Snapshots:** point-in-time **read-only** view of a subtree (HDFS snapshots). Useful for **rollback** after bad ETL without full copy; costs extra metadata and copy-on-write blocks when files change.

**Permissions (POSIX-like):** owner / group / other + mode bits on files and dirs. **Superuser** is typically `hdfs`. **ACLs** extend POSIX for finer-grained sharing. **Interview:** HDFS authorization is **not** enough alone—use **Ranger** / gateway policies in enterprise.

---

## Pipeline failure during write

If a DataNode in the **write pipeline** fails mid-block:

1. Pipeline **closes** the bad link
2. Remaining nodes **ack** what was replicated
3. NameNode may allocate a **new replica** on another node and continue with a **new pipeline** for remaining data

If client dies before `close()`, file may remain **under construction**—cleanup by lease recovery.

---

## Capacity rule of thumb

Metadata RAM is often estimated by **~150 bytes per block** (order of magnitude; varies by version and file count). Example interview math:

- **100 million blocks** → tens of GB heap pressure on one NameNode → consider **Federation**, fewer files, or aggregation.

**Raw vs usable:** replication **3** → store at most ~**33%** of raw disk as user data (before EC). Plan **20–30%** free for re-replication and balancer.

---

## Interview Q&A

**1. Describe Hadoop architecture in one minute.**  
**Answer:** **HDFS** splits files into large **blocks** replicated on **DataNodes**; the **NameNode** tracks metadata. **YARN** **Resource Manager** schedules work; **Node Managers** run **containers**. **MapReduce** (or Spark on YARN) runs tasks preferentially on nodes that hold input **blocks** for locality.

**2. What is the difference between NameNode and Resource Manager?**  
**Answer:** NameNode manages **storage metadata** only. Resource Manager manages **compute resources** (memory/CPU slots) for **applications**. Different failure modes, scaling limits, and HA setup.

**3. What happens if the NameNode dies (no HA)?**  
**Answer:** Cluster loses ability to open new files or get block maps—**HDFS unavailable** even if DataNodes still hold bits. Recovery from **FsImage + EditLog**; downtime until restore. **HA** failover cuts this.

**4. What happens if a DataNode dies?**  
**Answer:** Remaining **replicas** serve reads; NameNode detects missed heartbeats, marks blocks **under-replicated**, schedules copies to other nodes.

**5. Why is the NameNode a bottleneck?**  
**Answer:** All metadata ops and block reports funnel through it; **heap** scales with **number of blocks** (and files). Mitigations: **Federation**, larger heap, **object store** offload (cloud), or fewer tiny files.

**6. Explain data locality.**  
**Answer:** Scheduler prefers map/container on a node that already has the **input block**, avoiding cross-rack copy of terabytes. Levels: **node-local → rack-local → off-rack**.

**7. Can two clients write to the same HDFS file at once?**  
**Answer:** Not for arbitrary concurrent writes. Model is **single writer**; use **merge** in a reducer, **partitioned** paths per writer, or object store with versioning if you need concurrent writers.

**8. What is the small-files problem?**  
**Answer:** Each file costs NameNode **metadata**; each small file may use a full **block** of disk. Fixes: **sequence files**, **Avro/Parquet** with row groups, **HAR** (legacy), compaction, or raising block size only when files are large enough.

### Trick questions

**1. “We run 100 DataNodes so NameNode capacity is 100×.”**  
**Answer:** DataNodes scale **capacity and bandwidth**; NameNode still holds **one metadata graph** per namespace—more nodes can mean **more blocks** and **more** reports, not more namespace capacity per NN.

**2. “Replication factor 3 means 3× compute.”**  
**Answer:** **3× storage** for those blocks, not 3× CPUs. Reads can use **any** replica; writes pay **network** to fill pipeline.
## Table of Contents

- [HDFS CLI essentials](#hdfs-cli-essentials)
- [Cluster and health commands](#cluster-and-health-commands)
- [Key configuration properties](#key-configuration-properties)
- [Common interview commands](#common-interview-commands)
- [Interview Q&A](#interview-qa)

# HDFS commands and configuration

Practice these on a **pseudo-distributed** or Docker Hadoop image if you can—interviews sometimes ask “how would you check X?” not only theory.

---

## HDFS CLI essentials

Modern syntax: `hdfs dfs …` (legacy: `hadoop fs …` for many paths).

| Command | Purpose |
|---------|---------|
| `hdfs dfs -ls /path` | List directory |
| `hdfs dfs -mkdir -p /user/data` | Create dirs |
| `hdfs dfs -put local.csv /user/data/` | Upload |
| `hdfs dfs -get /user/data/out ./` | Download |
| `hdfs dfs -cat /path/file` \| `head` | Read (small files only in prod) |
| `hdfs dfs -tail -f /path/log` | Follow growing file |
| `hdfs dfs -cp` / `-mv` / `-rm` / `-rmr` | Manage paths (`-rm -r -skipTrash` in prod with care) |
| `hdfs dfs -du -h /data` | Disk usage by path |
| `hdfs dfs -count /data` | Dirs, files, bytes |
| `hdfs dfs -stat %r %b %n file` | Replication, block size, name |
| `hdfs dfs -setrep -w 3 /path` | Change replication (waits for completion with `-w`) |
| `hdfs dfs -df -h` | Filesystem capacity |
| `hdfs dfs -checksum file` | Verify checksum |
| `hdfs dfs -test -e /path` | Exit code for exists (used in shell scripts) |

**Block inspection:** `hdfs fsck /path -files -blocks -locations` — shows block IDs and **which DataNodes** host them (great for locality debugging).

---

## Cluster and health commands

| Command | Purpose |
|---------|---------|
| `hdfs dfsadmin -report` | Live nodes, capacity, % used |
| `hdfs dfsadmin -safemode get` / `leave` | Safemode status (admin) |
| `hdfs haadmin -getServiceState nn1` | Which NameNode is **active** (HA) |
| `yarn node -list` | Node Manager hosts and state |
| `yarn application -list` | Running / accepted apps |
| `mapred job -list` / YARN RM UI | MR jobs (version-dependent) |

**Balancer:** `hdfs balancer -threshold 10` — moves replicas until utilization within **10%** band (run during maintenance windows).

**Decommission:** add host to `dfs.hosts.exclude`, run `hdfs dfsadmin -refreshNodes`, wait until under-replicated recovery completes.

---

## Key configuration properties

### HDFS (`hdfs-site.xml`)

| Property | Meaning |
|----------|---------|
| `dfs.replication` | Default replica count (often **3**) |
| `dfs.blocksize` | Block size (often **134217728** = 128 MB) |
| `dfs.namenode.name.dir` | Where FsImage / edits live (metadata disks) |
| `dfs.datanode.data.dir` | DataNode data volumes |
| `dfs.nameservices` / HA keys | Logical nameservice for HA URIs |
| `dfs.ha.namenodes.*` | Active/standby IDs |
| `dfs.client.use.datanode.hostname` | Client connects by hostname (common in K8s/cloud) |

### YARN (`yarn-site.xml`)

| Property | Meaning |
|----------|---------|
| `yarn.resourcemanager.hostname` | RM address (or HA IDs) |
| `yarn.nodemanager.resource.memory-mb` | RAM per node for containers |
| `yarn.nodemanager.resource.cpu-vcores` | vcores per node |
| `yarn.scheduler.capacity.root.queues` | Capacity scheduler queue tree |

### MapReduce (`mapred-site.xml`)

| Property | Meaning |
|----------|---------|
| `mapreduce.framework.name` | `yarn` (not `local` in cluster) |
| `mapreduce.map.memory.mb` / `mapreduce.reduce.memory.mb` | Container memory requests |
| `mapreduce.map.output.compress` | Compress map output for shuffle |

---

## Common interview commands

**“How do you find why a path is huge?”**  
`hdfs dfs -du -h /data/warehouse/db/table` then drill into partition dirs.

**“How do you confirm a file is well replicated?”**  
`hdfs fsck /path -files -blocks` — look for **MISSING** or **UNDER REPLICATED**.

**“How do you know if NameNode is healthy?”**  
Heap/GC logs, `dfsadmin -report`, metrics: **capacity**, **blocks total**, **missing blocks** (should be **0**), time in safemode.

**“Copy 50 TB between clusters?”**  
`hadoop distcp hdfs://src/path hdfs://dst/path` (bandwidth flags `-bandwidth`, `-m` mappers); for cloud **`s3a`**.

---

## Interview Q&A

**1. Difference between `hdfs dfs` and `hdfs dfsadmin`?**  
**Answer:** `dfs` is **user** file ops; `dfsadmin` is **cluster admin** (report, safemode, refresh nodes).

**2. What does `fsck` do?**  
**Answer:** **File system check** — walks block metadata vs DataNodes; reports corruption, missing replicas, over/under replication.

**3. Why `-setrep` after uploading with wrong replication?**  
**Answer:** Files inherit default at create time; `setrep` fixes **existing** files (e.g. cold tier to EC policy is a different API).

**4. Where do you set block size—per file or global?**  
**Answer:** **Default global** in `hdfs-site.xml`; can set per file at creation via API. **Existing** files keep block size at creation.

### Trick questions

**1. “`-cat` is how we run production reports.”**  
**Answer:** `cat` pulls whole file through client—use **Hive/Spark** or read **partial** with engine APIs for large data.

**2. “Increasing replication saves disk.”**  
**Answer:** **More** replicas = **more** disk; **EC** or lower replication saves disk at different fault-tradeoffs.
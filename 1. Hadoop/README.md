# Hadoop — interview prep

Notes for **data engineering interviews**: distributed file systems, HDFS, YARN, MapReduce, and common ecosystem follow-ups.

**See also:** [Big Data overview](../0.%20Introduction%20of%20Data%20Engineering/big-data.md), [Hive](../3.%20Hive/.gitkeep) (SQL on HDFS), [Spark](../4.%20Apache%20Spark/.gitkeep) (often replaces MapReduce for compute).

| File | Topics |
|------|--------|
| [01-file-systems-gfs-distributed-fs.md](01-file-systems-gfs-distributed-fs.md) | POSIX vs distributed FS, NFS, GFS, design trade-offs |
| [02-hdfs-and-cluster-architecture.md](02-hdfs-and-cluster-architecture.md) | HDFS, NameNode / DataNode, blocks, replication, HA |
| [03-yarn-resource-management.md](03-yarn-resource-management.md) | YARN, Resource Manager / Node Manager, containers |
| [04-mapreduce.md](04-mapreduce.md) | MapReduce phases, shuffle, tuning, YARN execution |
| [05-interview-qa-ecosystem.md](05-interview-qa-ecosystem.md) | Ecosystem, Hadoop 1/2/3, Spark comparison, scenarios, trick Qs |
| [06-hdfs-commands-and-config.md](06-hdfs-commands-and-config.md) | `hdfs dfs`, fsck, balancer, key XML properties |
| [07-interview-cheatsheet.md](07-interview-cheatsheet.md) | **One-page** cram sheet |

Read **01 → 06** for full coverage, **07** right before the interview, or jump to **05** for Q&A-only review.

### Study order (suggested)

1. **Concepts:** 01 (GFS/DFS) → 02 (HDFS + masters/slaves) → 03 (YARN) → 04 (MapReduce + joins).
2. **Hands-on vocabulary:** 06 (commands you can mention in debugging stories).
3. **Cram:** 07 + section “Rapid-fire” in 05.
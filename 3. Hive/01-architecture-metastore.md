## Table of Contents

- [What Hive is](#what-hive-is)
- [Hive vs relational database](#hive-vs-relational-database)
- [Architecture](#architecture)
- [Metastore](#metastore)
- [HiveServer2 and clients](#hiveserver2-and-clients)
- [Interview Q&A](#interview-qa)

# Hive architecture and metastore

---

## What Hive is

**Apache Hive** provides **SQL-like** access (**HiveQL / HQL**) to data on **HDFS** (or object stores). It compiles queries to **MapReduce**, **Tez**, or **Spark** DAGs—not a row-by-row OLTP engine.

**Sweet spot:** batch analytics, ETL SQL, large **scan-heavy** queries on file-based tables.

---

## Hive vs relational database

| | **Hive** | **RDBMS** |
|--|----------|-----------|
| **Storage** | Files (ORC/Parquet/text) | Own pages/rows |
| **Latency** | Seconds–hours | ms |
| **Updates** | Historically append/partition overwrite; **ACID** tables optional | Row-level CRUD |
| **Transactions** | Limited (ACID ORC) | Full ACID |
| **Schema** | **Schema-on-read** with metastore | Schema-on-write |
| **Indexes** | Partition pruning > indexes | B-tree indexes |

---

## Architecture

```mermaid
flowchart LR
  Client[Beeline / JDBC]
  HS2[HiveServer2]
  Driver[Driver compiler]
  MR[Tez / Spark / MR]
  MS[(Metastore DB)]
  HDFS[(HDFS / S3)]
  Client --> HS2 --> Driver
  Driver --> MS
  Driver --> MR --> HDFS
```

- **Driver:** parse, optimize, plan, submit to engine
- **Execution engine** runs tasks on YARN (typical on-prem)

---

## Metastore

**Metastore** stores **table metadata** (not the big data bytes):

- Database, table, column names/types
- **HDFS/S3 location**, input format, output format, SerDe
- **Partition** keys and locations

Usually backed by **MySQL / Postgres** (embedded Derby only for dev).

**Interview:** Lose metastore DB → lose table definitions (data files may still exist orphaned).

**HCatalog / Glue:** metastore as **catalog** for Pig, Spark, Presto with shared metadata.

---

## HiveServer2 and clients

**HiveServer2 (HS2):** JDBC/ODBC server, multi-user sessions, Kerberos integration.

**Beeline:** CLI JDBC client to HS2.

---

## Interview Q&A

**1. Does Hive store data?**  
**Answer:** Stores **metadata** in metastore; **data** in files under table location on HDFS/S3.

**2. Internal vs external table?**  
**Answer:** **Managed:** Hive owns data; `DROP` deletes files. **External:** Hive drops metadata only; data path preserved.

**3. Why is Hive slow for interactive BI?**  
**Answer:** Batch-oriented engines, high **latency** per query vs **MPP** (Impala, warehouse).

### Trick questions

**1. “Hive is a database like Postgres.”**  
**Answer:** It’s a **SQL translator + catalog** over files, with different consistency and latency.
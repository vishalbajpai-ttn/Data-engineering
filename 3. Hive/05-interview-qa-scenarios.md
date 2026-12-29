## Table of Contents

- [Rapid-fire](#rapid-fire)
- [Scenarios](#scenarios)
- [Hive vs others](#hive-vs-others)
- [Trick questions](#trick-questions)

# Hive — interview Q&A

---

## Rapid-fire

**HiveQL vs SQL?** Hive dialect; `LATERAL VIEW explode`, `collect_set`, different functions.

**UDF / UDAF / UDTF?** Custom scalar / aggregate / table functions in Java or scripting.

**View vs materialized view?** View is logical; materialized stores query result (Hive 3+ MV with rewrite).

**hadoop fs vs hive?** File ops vs metastore-aware SQL.

**HCatalog?** API to read/write metastore tables from Pig/MapReduce.

**LLAP?** Live Long and Process—persistent daemons for **sub-second** Hive (Hortonworks-style).

**Impala vs Hive?** Impala **MPP** in-memory bypasses MR/Tez; lower latency BI on HDFS.

**Presto/Trino?** Interactive SQL on files; **does not use Hive execution** but may use Hive metastore.

**Serde error debugging?** Check delimiter, null token, escaped chars, corrupt rows.

**Explode?** UDTF flatten array/map to rows.

---

## Scenarios

**1. Query full table 500 GB daily.**  
**Answer:** Add **partition** on date; enforce filter; convert to **Parquet**; collect stats; consider **incremental** gold table.

**2. Join 50 GB with 200 MB dimension.**  
**Answer:** Ensure **map join** / broadcast; verify small table size limits and stats.

**3. Millions of small JSON files.**  
**Answer:** **Compaction** job to Parquet; partition by date; avoid tiny files in HDFS.

---

## Hive vs others

| Tool | Role |
|------|------|
| **Hive** | Batch SQL ETL on lake |
| **Spark SQL** | Same data, faster iterative, unified with ML |
| **Snowflake external** | Query lake via external tables |

---

## Trick questions

**1. “Hive validates data on insert.”**  
**Answer:** Types from SerDe at read time; bad rows may become NULL or fail at query—not full RDBMS validation.

**2. “Metastore on HDFS.”**  
**Answer:** Metastore DB is **relational**; only **warehouse path** is on HDFS/S3.
## Table of Contents

- [Partitioning on read](#partitioning-on-read)
- [Parquet and column pruning](#parquet-and-column-pruning)
- [Predicate pushdown](#predicate-pushdown)
- [Small file problem](#small-file-problem)
- [Writing best practices](#writing-best-practices)
- [Interview Q&A](#interview-qa)

# I/O, formats, partitioning

---

## Partitioning on read

```
s3://lake/events/dt=2024-01-01/part-000.parquet
```

`spark.read.parquet("s3://lake/events/").filter("dt = '2024-01-01'")`

With **partition discovery**, Spark **prunes** directories unless dynamic partition overwrite issues.

**Hive-style** partitions in metastore vs **path-only** datasets.

---

## Parquet and column pruning

**Columnar:** read only `SELECT` columns.

**Row groups + statistics:** min/max per column per row group → skip whole row groups on `WHERE price > 100`.

---

## Predicate pushdown

Catalyst pushes filters to **FileScan** operator:

- **Partition** pruning (directories)
- **Parquet** row group skipping
- **NOT** arbitrary UDF filters

**Bucket pruning:** if data bucketed and query has equality on bucket col—may skip buckets.

---

## Small file problem

**Symptom:** millions of tiny Parquet files → driver **listing** slow, tasks overhead huge.

**Fixes:**

- `coalesce` / `repartition` before write (trade shuffle cost)
- `df.write.option("maxRecordsPerFile", n)` 
- **Compaction** job (Delta `OPTIMIZE`, or batch merge)
- **Avoid** over-partitioning high-cardinality columns

**Rule of thumb:** target **128 MB–1 GB** per file (workload-dependent).

---

## Writing best practices

```python
df.write.mode("overwrite").partitionBy("dt").parquet(path)
```

| Practice | Why |
|----------|-----|
| **PartitionBy** low-cardinality date | Prune scans |
| **Snappy** default Parquet codec | Balance CPU/ratio |
| **Avoid** `repartition` huge before write unless needed | Controls file count |
| **Idempotent** `INSERT OVERWRITE` partition | Safe Airflow retries |

**Dynamic partition overwrite** (Spark 3): overwrite only partitions present in dataframe.

---

## Interview Q&A

**1. Why Parquet over JSON for mart?**  
**Answer:** Columnar + compression + pushdown; JSON row parsing is expensive.

**2. repartition vs coalesce on write?**  
**Answer:** `repartition` **shuffles** to N; `coalesce` **reduces** without full shuffle when shrinking partition count.

**3. What is partition column vs data column?**  
**Answer:** Partition col derived from path (`dt`); not stored in every row file (Hive style)—still filterable.

### Trick questions

**1. “filter after read is same as partition filter.”**  
**Answer:** Filter after full scan reads **all** partitions—always filter partition cols early.

**2. “gzip Parquet is splittable.”**  
**Answer:** Parquet is splittable by **row groups**; gzip within column chunks—engine dependent; prefer **snappy/zstd** inside Parquet.
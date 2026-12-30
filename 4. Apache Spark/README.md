# Apache Spark — interview prep (extended)

**Highest-yield topic for many data engineering interviews.** This folder goes deep on architecture, SQL/Catalyst, shuffle, joins, memory, deployment, PySpark, streaming, troubleshooting, configs, and a large Q&A bank.

**See also:** [Hadoop](../1.%20Hadoop/README.md), [Hive](../3.%20Hive/README.md), [Databricks](../8.%20Databricks/README.md).

### Hands-on

- **[hands-on-notebooks/](hands-on-notebooks/README.md)** — Jupyter + PySpark labs (Docker or local), sample data, notebooks `00`–`18`, validate script.
- **[hands-on ROADMAP](hands-on-notebooks/ROADMAP.md)** — Phased path: theory docs + notebooks, weekly schedule, completion checklist.

| File | Topics |
|------|--------|
| [01-architecture-concepts.md](01-architecture-concepts.md) | Driver, executors, DAG, stages, fault tolerance |
| [02-rdd-dataframe-dataset.md](02-rdd-dataframe-dataset.md) | APIs, Catalyst, Tungsten, encoders |
| [03-shuffle-partitioning-tuning.md](03-shuffle-partitioning-tuning.md) | Shuffle, AQE, partitions, skew overview |
| [04-spark-sql-streaming.md](04-spark-sql-streaming.md) | Structured Streaming, EOS, state |
| [05-deployment-interview-qa.md](05-deployment-interview-qa.md) | Modes, dynamic allocation, scenarios |
| [06-interview-cheatsheet.md](06-interview-cheatsheet.md) | Short cram sheet |
| [07-memory-internals-storage.md](07-memory-internals-storage.md) | Unified memory, cache levels, spill |
| [08-joins-broadcast-skew-bucketing.md](08-joins-broadcast-skew-bucketing.md) | Join strategies, salting, bucket join |
| [09-schedulers-stages-lineage.md](09-schedulers-stages-lineage.md) | DAGScheduler, task retries, speculation |
| [10-pyspark-udfs-serialization.md](10-pyspark-udfs-serialization.md) | Python workers, UDF cost, pandas UDF |
| [11-io-formats-pushdown-partitioning.md](11-io-formats-pushdown-partitioning.md) | Parquet, partition discovery, small files |
| [12-troubleshooting-playbook.md](12-troubleshooting-playbook.md) | Spark UI, common failures, fixes |
| [13-interview-qa-mega-bank.md](13-interview-qa-mega-bank.md) | **100+ style Q&A**, tricks, system design |
| [14-config-reference.md](14-config-reference.md) | Config tables for interviews |
| [15-comparisons-spark-3-4.md](15-comparisons-spark-3-4.md) | vs MR/Flink, Spark 3/4 themes |
| [16-code-snippets-pyspark-sql.md](16-code-snippets-pyspark-sql.md) | **Copy-ready** PySpark + Spark SQL patterns |
| [17-whiteboard-dag-exercises.md](17-whiteboard-dag-exercises.md) | **DAG exercises** with solutions |

### Recommended study order

1. **Foundation:** 01 → 02 → 09  
2. **Interview hot zone:** 03 → 08 → 07 → 11  
3. **Streaming & ops:** 04 → 05 → 12 → 14  
4. **Live coding / whiteboard:** [16-code-snippets-pyspark-sql.md](16-code-snippets-pyspark-sql.md) + [17-whiteboard-dag-exercises.md](17-whiteboard-dag-exercises.md)  
5. **Last 48 hours:** 06 + [13-interview-qa-mega-bank.md](13-interview-qa-mega-bank.md)

### Whiteboard drills

- Draw driver → executors → shuffle write/read  
- Explain **narrow vs wide** dependency with `map` vs `groupBy`  
- Walk **broadcast hash join** vs **sort-merge join** decision tree  
- Structured Streaming: **checkpoint + watermark** for aggregations
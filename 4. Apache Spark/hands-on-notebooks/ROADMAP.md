# Apache Spark hands-on — learning roadmap

Step-by-step path through **theory notes** (parent folder) and **notebooks `00`–`18`** in `hands-on-notebooks/`. Adjust pace to your schedule; each phase lists a rough time budget for focused study.

**Setup:** Complete [README.md](README.md) (Docker or local) before Phase 1.

**Checkpoint:** After each phase, run `python3 scripts/validate_hands_on.py` inside Docker (see README) or re-run the notebooks you finished.

---

## Roadmap at a glance

```mermaid
flowchart LR
  subgraph P1 [Phase 1 Foundation]
    T01[01-architecture]
    T02[02-rdd-df]
    N00[nb 00-02]
  end
  subgraph P2 [Phase 2 SQL and transforms]
    T09[09-schedulers]
    N03[nb 03-07]
  end
  subgraph P3 [Phase 3 Performance]
    T03[03-shuffle]
    T07[07-memory]
    T08[08-joins]
    N08[nb 08-10]
  end
  subgraph P4 [Phase 4 IO and ETL]
    T11[11-io]
    N11[nb 11-13-15-18]
  end
  subgraph P5 [Phase 5 Streaming and ops]
    T04[04-streaming]
    T05[05-deploy]
    T12[12-troubleshooting]
    N12[nb 12-14-17]
  end
  subgraph P6 [Phase 6 Interview]
    T06[06-cheatsheet]
    T13[13-qa-bank]
    T16[16-snippets]
    T17[17-whiteboard]
  end
  P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

---

## Phase 1 — Foundation (≈ 3–5 hours)

**Goal:** Know driver vs executors, lazy RDD/DataFrame APIs, and how to run labs locally.

| Step | Theory | Hands-on | Outcome |
|------|--------|----------|---------|
| 1 | [01-architecture-concepts.md](../01-architecture-concepts.md) | `00 — Environment & SparkSession` | `SparkSession`, Spark UI on `localhost:4040` |
| 2 | [02-rdd-dataframe-dataset.md](../02-rdd-dataframe-dataset.md) | `01 — RDD basics` | `map` / `filter` / actions vs transforms |
| 3 | Same | `02 — DataFrame basics` | Schema, CSV, column expressions |

**Practice:** In notebook `00`, run a job and open **Jobs** and **Stages** in Spark UI.

**Milestone:** You can explain **lazy** vs **action** without notes.

---

## Phase 2 — Spark SQL & analytics (≈ 5–8 hours)

**Goal:** Read and write analytical queries—grouped aggregates and windows.

| Step | Theory | Hands-on | Outcome |
|------|--------|----------|---------|
| 1 | [09-schedulers-stages-lineage.md](../09-schedulers-stages-lineage.md) | `03 — Lazy evaluation & physical plans` | `explain()`, logical vs physical plan |
| 2 | [02-rdd-dataframe-dataset.md](../02-rdd-dataframe-dataset.md) (SQL section) | `04 — Aggregations & groupBy` | Wide transforms / shuffle intuition |
| 3 | [08-joins-broadcast-skew-bucketing.md](../08-joins-broadcast-skew-bucketing.md) (basics) | `05 — Joins` | Inner / left, `broadcast` |
| 4 | — | `06 — Spark SQL` | Temp views + `spark.sql` |
| 5 | Window section in SQL notes | `07 — Window functions` | `Window`, running totals |

**Practice:** Reimplement one `06` query using only the DataFrame API.

**Milestone:** You can sketch a **narrow** vs **wide** chain on paper (e.g. `filter` → `groupBy`).

---

## Phase 3 — Performance & internals (≈ 5–8 hours)

**Goal:** Partitions, cache, configs, and when PySpark is slow.

| Step | Theory | Hands-on | Outcome |
|------|--------|----------|---------|
| 1 | [03-shuffle-partitioning-tuning.md](../03-shuffle-partitioning-tuning.md) | `08 — Partitions & shuffle` | `repartition` / `coalesce` |
| 2 | [07-memory-internals-storage.md](../07-memory-internals-storage.md) | `09 — Cache & persistence` | `cache` / `unpersist` |
| 3 | [10-pyspark-udfs-serialization.md](../10-pyspark-udfs-serialization.md) | `10 — Column functions vs UDFs` | Prefer built-ins |
| 4 | [14-config-reference.md](../14-config-reference.md) | `14 — Configs, AQE & join plans` | `spark.conf`, join `explain` |
| 5 | [07-memory-internals-storage.md](../07-memory-internals-storage.md) (levels) | `17 — Persistence levels & memory` | `StorageLevel` |

**Practice:** Compare `explain()` for notebook `05` with and without `broadcast`.

**Milestone:** Name **three knobs**: shuffle partitions, AQE, broadcast threshold (conceptual).

---

## Phase 4 — Data engineering patterns (≈ 5–8 hours)

**Goal:** Production-style ingest, partitioning, quality, and a small pipeline.

| Step | Theory | Hands-on | Outcome |
|------|--------|----------|---------|
| 1 | [11-io-formats-pushdown-partitioning.md](../11-io-formats-pushdown-partitioning.md) | `11 — Read & write formats` | CSV / JSON / Parquet |
| 2 | [16-code-snippets-pyspark-sql.md](../16-code-snippets-pyspark-sql.md) | `13 — Data quality & cleaning` | Dedup, nulls, casts |
| 3 | [11-io-formats-pushdown-partitioning.md](../11-io-formats-pushdown-partitioning.md) | `15 — Partitioned writes & pruning` | `partitionBy`, prune on read |
| 4 | [08-joins-broadcast-skew-bucketing.md](../08-joins-broadcast-skew-bucketing.md) | `16 — Semi, anti & union patterns` | Existence joins, `unionByName` |
| 5 | [../../2. Data warehousing/03-etl-elt-medallion.md](../../2.%20Data%20warehousing/03-etl-elt-medallion.md) | `18 — Mini ETL pipeline` | Bronze → silver → gold |

**Practice:** Extend `18` with one extra gold metric (e.g. revenue per customer).

**Milestone:** End-to-end: read CSV → clean → join → aggregate → write Parquet under `output/`.

---

## Phase 5 — Streaming & operations (≈ 3–5 hours)

**Goal:** Structured Streaming basics and how you’d debug in prod.

| Step | Theory | Hands-on | Outcome |
|------|--------|----------|---------|
| 1 | [04-spark-sql-streaming.md](../04-spark-sql-streaming.md) | `12 — Structured Streaming intro` | `rate`, watermark, checkpoint |
| 2 | [05-deployment-interview-qa.md](../05-deployment-interview-qa.md) | Re-read after labs | client vs cluster mode (conceptual) |
| 3 | [12-troubleshooting-playbook.md](../12-troubleshooting-playbook.md) | Use Spark UI during `00`–`04` | Stages, skew symptoms, OOM patterns |

**Practice:** While `12` runs, note checkpoint dir under `checkpoints/`.

**Milestone:** Explain **checkpoint + watermark** in one paragraph.

---

## Phase 6 — Interview readiness (ongoing)

**Goal:** Tie hands-on muscle memory to interview questions and live coding.

| Activity | Resource |
|----------|----------|
| Cram sheet | [06-interview-cheatsheet.md](../06-interview-cheatsheet.md) |
| Deep Q&A | [13-interview-qa-mega-bank.md](../13-interview-qa-mega-bank.md) |
| Live coding | [16-code-snippets-pyspark-sql.md](../16-code-snippets-pyspark-sql.md) |
| Whiteboard DAGs | [17-whiteboard-dag-exercises.md](../17-whiteboard-dag-exercises.md) |
| Comparisons | [15-comparisons-spark-3-4.md](../15-comparisons-spark-3-4.md) |

**Suggested rotation (1–2 hours each):**

1. Pick 5 questions from doc `13` → answer out loud → check notebook that matches (e.g. joins → `05`, shuffle → `08`).
2. Implement one snippet from doc `16` in a blank Jupyter cell.
3. Draw one DAG from doc `17` without looking at the solution.

---

## One-page weekly schedule (example)

| Week | Focus | Notebooks | Theory |
|------|-------|-----------|--------|
| 1 | Setup + APIs | `00`–`04` | `01`, `02`, `09` |
| 2 | SQL + windows | `05`–`07` | `08` (joins intro) |
| 3 | Perf + config | `08`–`10`, `14`, `17` | `03`, `07`, `14` |
| 4 | ETL + streaming | `11`–`13`, `15`–`16`, `18`, `12` | `11`, `04`, `12` |
| 5 | Interview | Validate all + docs `06`, `13`, `16`, `17` | `05`, `15` |

---

## Topics outside these notebooks (read only)

| Topic | Where to study |
|-------|----------------|
| Join skew / salting / bucket join | [08-joins-broadcast-skew-bucketing.md](../08-joins-broadcast-skew-bucketing.md) |
| Cluster deploy (YARN, K8s, dynamic allocation) | [05-deployment-interview-qa.md](../05-deployment-interview-qa.md) |
| Delta Lake / MERGE | [16-code-snippets-pyspark-sql.md](../16-code-snippets-pyspark-sql.md), [Databricks folder](../../8.%20Databricks/README.md) |
| Pandas UDF / Arrow | [10-pyspark-udfs-serialization.md](../10-pyspark-udfs-serialization.md) |

---

## Completion criteria

You can treat the hands-on track as **done** when:

- [ ] All notebooks **`00`–`18`** run top-to-bottom without errors  
- [ ] `validate_hands_on.py` reports **19/19 passed**  
- [ ] You opened Spark UI during a job and identified **jobs**, **stages**, and **shuffle**  
- [ ] You completed **`18 — Mini ETL pipeline`** and can walk through bronze / silver / gold aloud  
- [ ] You finished **Phase 6** cram + at least **20** Q&A from doc `13`

Next step in the repo learning path: [Hive](../../3.%20Hive/README.md) (SQL on HDFS) or [Databricks](../../8.%20Databricks/README.md) (managed Spark + Delta).
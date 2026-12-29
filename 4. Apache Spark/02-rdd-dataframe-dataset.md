## Table of Contents

- [API evolution](#api-evolution)
- [Transformations and actions](#transformations-and-actions)
- [DataFrame and SQL](#dataframe-and-sql)
- [Catalyst optimizer deep dive](#catalyst-optimizer-deep-dive)
- [Tungsten and whole-stage codegen](#tungsten-and-whole-stage-codegen)
- [Dataset and encoders](#dataset-and-encoders)
- [RDD patterns to know](#rdd-patterns-to-know)
- [Interview Q&A](#interview-qa)

# RDD, DataFrame, Dataset

---

## API evolution

| API | Level | Notes |
|-----|-------|-------|
| **RDD** | Low-level partitions | `map`, `filter`; manual optimization |
| **DataFrame** | Named columns + types | SQL-like; Catalyst |
| **Dataset** | Typed (Scala/Java) | Encoders; **no native Python Dataset** |

**DE default:** **Spark SQL / DataFrame** for ETL; RDD for unstructured processing or legacy.

---

## Transformations and actions

| Type | Examples | Triggers execution? |
|------|----------|---------------------|
| **Transformation** | `select`, `filter`, `join`, `groupBy` | No (lazy) |
| **Action** | `count`, `collect`, `write`, `show` | **Yes** |

**Rule:** chain as many transforms as possible before one `write` action.

---

## DataFrame and SQL

```python
spark.read.parquet("/gold/sales").createOrReplaceTempView("sales")
spark.sql("""
  SELECT region, SUM(amount) AS revenue
  FROM sales
  WHERE dt = '2024-01-01'
  GROUP BY region
""")
```

- **Global temp view** / **temp view** — session scoped
- **Catalog** tables — persisted in metastore (Hive UC, Glue)

---

## Catalyst optimizer deep dive

```mermaid
flowchart LR
  SQL[SQL / DataFrame API] --> UN[Unresolved logical plan]
  UN --> AN[Analyzed plan - resolve columns]
  AN --> OP[Optimized logical plan]
  OP --> PHY[Spark plan - physical]
  PHY --> EXE[Execute on cluster]
```

**Logical optimizations (examples):**

- **Predicate pushdown** to scan
- **Column pruning** — only read needed columns
- **Constant folding**
- **Boolean simplification**
- **Join reordering** (with stats)
- **Dynamic partition pruning** (Spark 3) — subquery filters on partition cols prune at runtime

**Statistics:** `ANALYZE TABLE` (Hive) or Delta stats; **missing stats** → conservative plans.

---

## Tungsten and whole-stage codegen

**Tungsten:**

- **Binary** InternalRow format (off-heap possible)
- **Whole-stage codegen** — fuse operators into single JVM function (no virtual call per row)
- **Sort-merge and hash** optimized implementations

**Broken codegen:** **Python UDF** inserted in plan—fallback to row-by-row interpretation for that segment.

---

## Dataset and encoders

`Dataset[T]` in Scala/Java uses **Encoder** to convert case class → InternalRow **without** full deserialization.

**Python:** use DataFrame, not Dataset.

---

## RDD patterns to know

| Operation | Prefer |
|-----------|--------|
| `map` + `reduceByKey` | Over `groupByKey` |
| `aggregateByKey` | Custom combiners |
| `combineByKey` | General aggregation |

**Pair RDD** join → shuffle.

**When RDD still used:** `sparkContext.textFile`, custom **mapPartitions** for external libs, GraphX.

---

## Interview Q&A

**1. DataFrame vs RDD?**  
**Answer:** DataFrame has **schema** + **Catalyst**; RDD is opaque `T` with manual tuning.

**2. What is logical vs physical plan?**  
**Answer:** Logical = what to compute; physical = **how** (join algo, exchange, scan format).

**3. Dynamic partition pruning?**  
**Answer:** Runtime skips directories when filter on partition column comes from **dimension subquery**.

**4. `groupBy` vs `groupByKey`?**  
**Answer:** `groupByKey` shuffles all values; `reduceByKey` **combines locally** before shuffle.

**5. `cache` on DataFrame backed by file?**  
**Answer:** Caches **in-memory** representation after scan/transform—not the Parquet on disk.

### Trick questions

**1. “DataFrame is small so it's in driver.”**  
**Answer:** DataFrame is a **plan**; data stays distributed until action.

**2. “SQL and DataFrame are different engines.”**  
**Answer:** Same **Catalyst** pipeline—`spark.sql` and `df.select` converge.
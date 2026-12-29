## Table of Contents

- [Python execution model](#python-execution-model)
- [Py4J and socket workers](#py4j-and-socket-workers)
- [UDF types](#udf-types)
- [Pandas UDF / vectorized](#pandas-udf--vectorized)
- [Serialization](#serialization)
- [Interview Q&A](#interview-qa)

# PySpark, UDFs, serialization

---

## Python execution model

PySpark driver is Python; executors run **Python workers** alongside JVM.

**Data path:** JVM reads Parquet → may convert to **Arrow** batches → Python; results back to JVM.

**Cost:** crossing Python/JVM boundary per batch—not free.

---

## Py4J and socket workers

- **Driver** uses **Py4J** to call JVM SparkSession APIs
- **Executors:** Python `udf` runs in **separate Python process** per executor (pool)

**pandas API / Python-native:** still scheduled by JVM DAG.

---

## UDF types

| Type | Performance |
|------|-------------|
| **Built-in SQL functions** | Best—Catalyst + codegen |
| **Scala/Java UDF** | JVM—better than Python |
| **Python UDF** | **Row-by-row** Python callback—**disables** whole-stage codegen for that branch |
| **pandas UDF (vectorized)** | Arrow batches—**much better** than row UDF |

```python
# Avoid in hot paths
@udf("string")
def slow(x): return x.lower()
```

Prefer: `F.lower(col)` or `spark.sql` expression.

---

## Pandas UDF / vectorized

**Scalar iterator UDF**, **grouped map**, etc.—operate on `pd.Series` / `DataFrame` chunks.

Still slower than native expressions but acceptable for **complex row logic** that can't be expressed in SQL.

---

## Serialization

| API | Serializer |
|-----|------------|
| RDD | **Kryo** (if registered) or Java default |
| DataFrame | **Unsafe/Tungsten** binary internally |

`spark.kryo.registrator` for custom classes in RDD pipelines.

**Closure serialization (Python):** pickling user functions—keep UDFs **top-level** or use modules; avoid capturing large objects.

---

## Interview Q&A

**1. Why are Python UDFs slow?**  
**Answer:** Per-row Python interpreter call; can't fuse into **JIT codegen** pipeline.

**2. When UDF is OK?**  
**Answer:** Non-hot path, complex parsing once per day, or no SQL equivalent—use **pandas UDF** if bulk.

**3. spark.sql.execution.arrow.pyspark.enabled?**  
**Answer:** Arrow for **toPandas** / pandas UDF—faster bulk transfer.

### Trick questions

**1. “PySpark is slower than Scala always.”**  
**Answer:** SQL/DataFrame engine is same JVM; gap is **Python UDFs** and driver-side logic.

**2. “UDF runs on driver.”**  
**Answer:** Runs on **executors** in Python workers; driver only defines function.
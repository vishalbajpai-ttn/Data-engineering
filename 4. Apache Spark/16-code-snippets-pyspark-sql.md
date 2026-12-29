## Table of Contents

- [Session and read patterns](#session-and-read-patterns)
- [Transforms and aggregation](#transforms-and-aggregation)
- [Joins and skew](#joins-and-skew)
- [Window functions](#window-functions)
- [Write and idempotent loads](#write-and-idempotent-loads)
- [Spark SQL patterns](#spark-sql-patterns)
- [Structured Streaming](#structured-streaming)
- [Delta MERGE (lakehouse)](#delta-merge-lakehouse)
- [Configs in code](#configs-in-code)
- [Anti-patterns to recognize](#anti-patterns-to-recognize)
- [Interview “write this” prompts](#interview-write-this-prompts)

# PySpark and Spark SQL — code snippet bank

Copy-ready patterns for live coding and “how would you implement…?” rounds. Adjust column names to the whiteboard prompt.

---

## Session and read patterns

```python
from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder
    .appName("daily_sales_etl")
    .config("spark.sql.adaptive.enabled", "true")
    .getOrCreate()
)

# Partition-pruned Parquet (always filter partition cols)
sales = (
    spark.read.parquet("s3://lake/gold/sales/")
    .filter(F.col("dt") == F.lit("2024-01-15"))
)

# Explicit schema for messy JSON (avoid inferSchema in prod)
from pyspark.sql.types import StructType, StructField, StringType, LongType, TimestampType

event_schema = StructType([
    StructField("user_id", LongType()),
    StructField("event_type", StringType()),
    StructField("event_time", TimestampType()),
])
events = spark.read.schema(event_schema).json("s3://lake/bronze/events/dt=2024-01-15/")
```

```sql
-- SQL equivalent: register and query
CREATE OR REPLACE TEMP VIEW sales AS
SELECT * FROM parquet.`s3://lake/gold/sales/`
WHERE dt = '2024-01-15';
```

---

## Transforms and aggregation

```python
# Prefer column API + built-ins (not UDF)
clean = (
    events
    .filter(F.col("user_id").isNotNull())
    .withColumn("event_date", F.to_date("event_time"))
    .dropDuplicates(["user_id", "event_type", "event_time"])
)

daily = (
    clean
    .groupBy("event_date", "event_type")
    .agg(
        F.count("*").alias("event_cnt"),
        F.countDistinct("user_id").alias("distinct_users"),
    )
)
```

```sql
SELECT
  CAST(event_time AS DATE) AS event_date,
  event_type,
  COUNT(*) AS event_cnt,
  COUNT(DISTINCT user_id) AS distinct_users
FROM events
WHERE user_id IS NOT NULL
GROUP BY 1, 2;
```

```python
# explain before tuning interview
daily.explain("formatted")
```

---

## Joins and skew

```python
# Broadcast hint via API (small dimension)
from pyspark.sql.functions import broadcast

fact = spark.table("fact_orders").filter(F.col("dt") == "2024-01-15")
dim = spark.table("dim_customer").filter(F.col("is_current") == True)

joined = fact.join(broadcast(dim), on="customer_key", how="left")
```

```sql
-- SQL hint
SELECT /*+ BROADCAST(d) */
  f.order_id,
  f.amount,
  d.segment
FROM fact_orders f
LEFT JOIN dim_customer d ON f.customer_key = d.customer_key
WHERE f.dt = '2024-01-15' AND d.is_current = TRUE;
```

```python
# Salting skewed join on user_id (conceptual)
N = 8
fact_s = fact.withColumn("salt_key", F.concat_ws("_", F.col("user_id"), (F.rand() * N).cast("int")))
dim_s = dim.withColumn("salt", F.explode(F.array([F.lit(i) for i in range(N)])))
dim_s = dim_s.withColumn("salt_key", F.concat_ws("_", F.col("user_id"), F.col("salt")))
joined = fact_s.join(dim_s.drop("user_id"), on="salt_key").drop("salt", "salt_key")
```

```python
# Semi-join pattern: keep facts that have at least one matching dim row
active_customers = dim.select("customer_key").distinct()
fact_active = fact.join(active_customers, on="customer_key", how="left_semi")
```

---

## Window functions

```python
from pyspark.sql import Window

w = Window.partitionBy("customer_key").orderBy(F.col("order_ts").desc())

ranked = (
    fact
    .withColumn("rn", F.row_number().over(w))
    .filter(F.col("rn") == 1)  # latest order per customer
)
```

```sql
SELECT *
FROM (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY customer_key
      ORDER BY order_ts DESC
    ) AS rn
  FROM fact_orders
  WHERE dt = '2024-01-15'
) t
WHERE rn = 1;
```

```python
# Running total (watch shuffle on large partitions)
w2 = Window.partitionBy("customer_key").orderBy("order_ts").rowsBetween(Window.unboundedPreceding, 0)
with_running = fact.withColumn("running_spend", F.sum("amount").over(w2))
```

---

## Write and idempotent loads

```python
# Partition overwrite for one day (Airflow {{ ds }} retry-safe)
(
    daily
    .repartition(4)  # control file count; costs shuffle—OK if agg is small
    .write
    .mode("overwrite")
    .partitionBy("event_date")
    .parquet("s3://lake/gold/event_daily/")
)

# Spark 3: dynamic partition overwrite (only partitions present in DF)
spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")
```

```python
# Coalesce only when shrinking partitions (e.g. after heavy filter on small result)
small_result.write.mode("overwrite").parquet("s3://lake/gold/tmp_report/")
```

---

## Spark SQL patterns

```sql
-- Dedupe with merge logic (staging → target) if no Delta
MERGE INTO gold.customer AS t
USING staging.customer_updates AS s
ON t.customer_id = s.customer_id
WHEN MATCHED AND s.op = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED AND s.op != 'DELETE' THEN INSERT *;

-- Percentile (DE interviews)
SELECT
  region,
  percentile_approx(amount, 0.5) AS median_amount
FROM sales
WHERE dt BETWEEN '2024-01-01' AND '2024-01-31'
GROUP BY region;
```

```sql
-- Explode nested JSON array
SELECT
  user_id,
  ev.event_name
FROM bronze.events
LATERAL VIEW explode(events) e AS ev;
```

---

## Structured Streaming

```python
from pyspark.sql.functions import window, col

raw = (
    spark.readStream
    .format("kafka")
    .option("kafka.bootstrap.servers", "broker:9092")
    .option("subscribe", "orders")
    .option("startingOffsets", "latest")
    .load()
)

parsed = raw.selectExpr("CAST(value AS STRING) as json_str")  # + from_json in prod

counts = (
    parsed
    .withWatermark("event_time", "10 minutes")
    .groupBy(window(col("event_time"), "5 minutes"), col("country"))
    .count()
)

query = (
    counts.writeStream
    .outputMode("update")
    .format("parquet")
    .option("path", "s3://lake/streaming/order_counts/")
    .option("checkpointLocation", "s3://lake/checkpoints/order_counts/")
    .trigger(processingTime="30 seconds")
    .start()
)
```

```python
# foreachBatch + idempotent Delta merge (pattern)
def merge_batch(micro_df, batch_id):
    micro_df.createOrReplaceTempView("micro_batch")
    micro_df.sparkSession.sql("""
        MERGE INTO gold.orders t
        USING micro_batch s
        ON t.order_id = s.order_id
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)

# readStream... writeStream.foreachBatch(merge_batch)...
```

---

## Delta MERGE (lakehouse)

```sql
MERGE INTO silver.events AS t
USING bronze.events_stream AS s
ON t.event_id = s.event_id AND t.dt = s.dt
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;
```

```python
# Optimize after streaming micro-batches (Databricks / Delta)
spark.sql("OPTIMIZE silver.events ZORDER BY (user_id)")
```

---

## Configs in code

```python
spark.conf.set("spark.sql.shuffle.partitions", "400")
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", 50 * 1024 * 1024)  # 50MB

# Disable broadcast for debugging bad plans
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", -1)
```

---

## Anti-patterns to recognize

```python
# BAD: driver OOM
all_rows = huge_df.collect()

# BAD: row Python UDF on billions of rows
@F.udf("string")
def slow_lower(s):
    return s.lower() if s else None
df = df.withColumn("x", slow_lower("name"))

# BETTER
df = df.withColumn("x", F.lower("name"))

# BAD: groupByKey-style on RDD
# rdd.groupByKey().mapValues(sum)  # use reduceByKey instead

# BAD: global repartition(1) on TB data
# df.repartition(1).write...  # single task
```

---

## Interview “write this” prompts

| Prompt | Sketch |
|--------|--------|
| Daily revenue by region | `read → filter dt → groupBy region → sum(amount) → overwrite partition` |
| Dedupe events | `dropDuplicates(keys)` or `row_number` window |
| Enrich orders with customers | `broadcast(dim)` join |
| Top 3 products per store | `row_number` over `partitionBy(store) orderBy sales desc` filter `rn <= 3` |
| Stream Kafka to lake | `readStream kafka → parse → writeStream parquet + checkpoint` |
| Upsert CDC | `foreachBatch` + `MERGE` |
| Fix skew on user_id | salt + replicate dim or enable AQE skew join |

Practice saying **which stage shuffles** for each snippet out loud.
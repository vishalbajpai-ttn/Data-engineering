#!/usr/bin/env python3
"""Generate hands-on Jupyter notebooks (run once after editing NOTEBOOKS)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "notebooks"

KERNEL = {
    "kernelspec": {
        "display_name": "Python 3 (PySpark)",
        "language": "python",
        "name": "python3",
    },
    "language_info": {"name": "python", "pygments_lexer": "ipython3"},
}

BOOTSTRAP = """
import sys
from pathlib import Path

# notebooks/ in Jupyter; repo root when validating from another cwd
sys.path.insert(0, str(Path.cwd()))
_nb = Path.cwd() / "notebooks"
if not (Path.cwd() / "spark_common.py").exists() and (_nb / "spark_common.py").exists():
    sys.path.insert(0, str(_nb))

import spark_common  # noqa: F401 — adds PySpark to sys.path (Jupyter Docker image)
""".strip()


def nb(title: str, md_intro: str, cells_code: list[str]) -> dict:
    cells = [
        {"cell_type": "markdown", "metadata": {}, "source": [f"# {title}\n\n{md_intro}"]},
    ]
    for index, code in enumerate(cells_code):
        body = code.strip()
        if index == 0:
            body = f"{BOOTSTRAP}\n\n{body}"
        cells.append(
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [line + "\n" for line in body.split("\n")],
            }
        )
    return {"cells": cells, "metadata": KERNEL, "nbformat": 4, "nbformat_minor": 5}


NOTEBOOKS: list[tuple[str, str, list[str]]] = [
    (
        "00 — Environment & SparkSession",
        "Run this notebook first. It creates a `SparkSession`, shows version info, and points to the Spark UI during jobs.\n\nRelated notes: `01-architecture-concepts.md`, `02-rdd-dataframe-dataset.md`.",
        [
            """
from spark_common import data_path, get_spark, ui_url_for_browser

spark = get_spark("00-environment")
print("Spark version:", spark.version)
print("Master:", spark.sparkContext.master)
print("App ID:", spark.sparkContext.applicationId)
print("Sample data:", data_path("employees.csv"))

# Open while this kernel is running (run the next cell too so a job is active)
print("Spark UI (open on your computer):", ui_url_for_browser(spark))
""",
            """
# Lazy vs action: `range` is lazy until an action runs
rdd = spark.sparkContext.parallelize(range(1, 1_000_001))
print("Partitions:", rdd.getNumPartitions())
print("Sum (action):", rdd.sum())
""",
        ],
    ),
    (
        "01 — RDD basics",
        "RDDs are the low-level distributed collection API. Prefer DataFrames for ETL, but interviews still ask about RDDs.\n\nConcepts: partitions, narrow transforms, actions.",
        [
            """
from spark_common import get_spark

spark = get_spark("01-rdd")
sc = spark.sparkContext

nums = sc.parallelize([1, 2, 3, 4, 5, 6, 7, 8], numSlices=4)
print("Partitions:", nums.getNumPartitions())
print("Doubled:", nums.map(lambda x: x * 2).collect())
print("Evens:", nums.filter(lambda x: x % 2 == 0).collect())
print("Sum:", nums.reduce(lambda a, b: a + b))
""",
            """
# Word count pattern (classic MapReduce in Spark)
lines = sc.parallelize([
    "spark rdd dataframe dataset",
    "spark sql catalyst tungsten",
    "data engineering spark",
])
words = lines.flatMap(lambda line: line.split(" "))
counts = words.map(lambda w: (w, 1)).reduceByKey(lambda a, b: a + b)
print(counts.collect())
""",
        ],
    ),
    (
        "02 — DataFrame basics",
        "Read CSV with schema, select/filter, and column expressions. This is the default API for data engineering.",
        [
            """
from pyspark.sql import functions as F
from pyspark.sql.types import (
    DateType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

from spark_common import data_path, get_spark

spark = get_spark("02-dataframe")

emp_schema = StructType(
    [
        StructField("emp_id", IntegerType()),
        StructField("dept_id", IntegerType()),
        StructField("name", StringType()),
        StructField("role", StringType()),
        StructField("salary", IntegerType()),
        StructField("hired_date", DateType()),
    ]
)

employees = (
    spark.read.option("header", True)
    .schema(emp_schema)
    .csv(data_path("employees.csv"))
)
employees.printSchema()
employees.show()
""",
            """
engineers = (
    employees.filter(F.col("role") == "Engineer")
    .select("name", "salary", "hired_date")
    .withColumn("salary_k", F.round(F.col("salary") / 1000, 1))
    .orderBy(F.col("salary").desc())
)
engineers.show()
""",
        ],
    ),
    (
        "03 — Lazy evaluation & physical plans",
        "Transformations build a logical plan; actions execute it. Use `explain()` to see how Catalyst optimizes your query.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("03-lazy")
orders = spark.read.option("header", True).csv(data_path("orders.csv"))

# Transformation only — no job yet
filtered = orders.filter(F.col("amount").cast("double") > 40)

print("--- Extended explain (before action) ---")
filtered.explain(True)
""",
            """
# Action triggers execution
count = filtered.count()
print("Matching orders:", count)
filtered.show(5)
""",
        ],
    ),
    (
        "04 — Aggregations & groupBy",
        "Group-by aggregations are wide transformations (shuffle). Compare `count`, `sum`, and `countDistinct`.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("04-aggregations")
orders = spark.read.option("header", True).csv(data_path("orders.csv"))
orders = orders.withColumn("amount", F.col("amount").cast("double"))

by_customer = (
    orders.groupBy("customer_id")
    .agg(
        F.count("*").alias("order_count"),
        F.sum("amount").alias("total_spent"),
        F.max("order_date").alias("last_order_date"),
    )
    .orderBy(F.col("total_spent").desc())
)
by_customer.show()
""",
        ],
    ),
    (
        "05 — Joins",
        "Inner join employees to departments. Spark picks a join strategy (broadcast vs sort-merge) based on size and hints.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("05-joins")

employees = spark.read.option("header", True).csv(data_path("employees.csv"))
departments = spark.read.option("header", True).csv(data_path("departments.csv"))

joined = employees.join(departments, on="dept_id", how="inner")
joined.select("name", "role", "dept_name", "location", "salary").show()
""",
            """
# Optional: encourage broadcast for tiny dimension table
from pyspark.sql.functions import broadcast

joined_b = employees.join(broadcast(departments), on="dept_id", how="left")
joined_b.filter(F.col("location") == "SF").show()
joined_b.explain()
""",
        ],
    ),
    (
        "06 — Spark SQL",
        "Register DataFrames as temp views and write SQL. Same Catalyst optimizer as the DataFrame API.",
        [
            """
from spark_common import data_path, get_spark

spark = get_spark("06-spark-sql")

spark.read.option("header", True).csv(data_path("employees.csv")).createOrReplaceTempView("employees")
spark.read.option("header", True).csv(data_path("departments.csv")).createOrReplaceTempView("departments")

spark.sql(\"\"\"
SELECT d.dept_name, d.location,
       COUNT(*) AS headcount,
       ROUND(AVG(e.salary), 2) AS avg_salary
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
GROUP BY d.dept_name, d.location
ORDER BY avg_salary DESC
\"\"\").show()
""",
        ],
    ),
    (
        "07 — Window functions",
        "Running totals and rankings per partition — common in analytics SQL.",
        [
            """
from pyspark.sql import Window
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("07-windows")
orders = (
    spark.read.option("header", True)
    .csv(data_path("orders.csv"))
    .withColumn("amount", F.col("amount").cast("double"))
)

w = Window.partitionBy("customer_id").orderBy(F.col("order_date"))
enriched = orders.withColumn("running_total", F.sum("amount").over(w))
enriched.withColumn("order_rank", F.row_number().over(w)).orderBy("customer_id", "order_date").show()
""",
        ],
    ),
    (
        "08 — Partitions & shuffle",
        "Control parallelism with `repartition` / `coalesce`. Inspect partition count and explain shuffle.",
        [
            """
from pyspark.sql import functions as F
from spark_common import get_spark

spark = get_spark("08-partitions")
df = spark.range(0, 1000)

print("default partitions:", df.rdd.getNumPartitions())
more = df.repartition(8)
print("after repartition(8):", more.rdd.getNumPartitions())
less = df.coalesce(2)
print("after coalesce(2):", less.rdd.getNumPartitions())
""",
            """
from spark_common import data_path

orders = spark.read.option("header", True).csv(data_path("orders.csv"))
(
    orders.repartition(2, "customer_id")
    .groupBy("customer_id")
    .agg(F.sum(F.col("amount").cast("double")).alias("total"))
    .explain()
)
""",
        ],
    ),
    (
        "09 — Cache & persistence",
        "Reuse an expensive DataFrame in multiple branches — `cache()` or `persist()` after you're done transforming.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("09-cache")
employees = spark.read.option("header", True).csv(data_path("employees.csv"))
expensive = employees.groupBy("dept_id").agg(F.avg("salary").alias("avg_salary"))

expensive.cache()
print("count:", expensive.count())
print("collect:", expensive.collect())
expensive.unpersist()
""",
        ],
    ),
    (
        "10 — Column functions vs UDFs",
        "Prefer built-in functions (Catalyst can optimize). UDFs are a black box to the optimizer.",
        [
            """
from pyspark.sql import functions as F
from pyspark.sql.types import StringType
from spark_common import data_path, get_spark

spark = get_spark("10-udf")
employees = spark.read.option("header", True).csv(data_path("employees.csv"))

# Good: built-in
with_initials = employees.withColumn(
    "initials",
    F.concat(
        F.substring(F.split("name", " ").getItem(0), 1, 1),
        F.lit("."),
        F.substring(F.split("name", " ").getItem(1), 1, 1),
        F.lit("."),
    ),
)
with_initials.select("name", "initials").show(5)
""",
            """
# UDF: use sparingly
from pyspark.sql.functions import udf

@udf(StringType())
def initials_udf(full_name: str) -> str:
    parts = full_name.split()
    if len(parts) < 2:
        return full_name[:1] + "."
    return parts[0][0] + "." + parts[1][0] + "."

employees.withColumn("initials_udf", initials_udf(F.col("name"))).select("name", "initials_udf").show(5)
""",
        ],
    ),
    (
        "11 — Read & write formats",
        "CSV for ad hoc, JSON for semi-structured, Parquet for analytics (columnar + predicate pushdown).",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark, repo_root

spark = get_spark("11-io")
out = repo_root() / "output" / "parquet_orders"
out.mkdir(parents=True, exist_ok=True)

orders = spark.read.option("header", True).csv(data_path("orders.csv"))
events = spark.read.json(data_path("events.jsonl"))

events.groupBy("event_type").count().show()
orders.write.mode("overwrite").parquet(str(out))
spark.read.parquet(str(out)).show(3)
print("Wrote:", out)
""",
        ],
    ),
    (
        "12 — Structured Streaming intro",
        "Uses the `rate` source (no Kafka needed). Aggregations use update output mode. Related: `04-spark-sql-streaming.md`.",
        [
            """
from pyspark.sql import functions as F
from spark_common import get_spark, repo_root

spark = get_spark("12-streaming")
checkpoint = repo_root() / "checkpoints" / "rate_agg"
checkpoint.mkdir(parents=True, exist_ok=True)

stream = (
    spark.readStream.format("rate")
    .option("rowsPerSecond", 5)
    .load()
    .withWatermark("timestamp", "10 seconds")
    .groupBy(F.window("timestamp", "5 seconds"))
    .count()
)

query = (
    stream.writeStream.outputMode("update")
    .format("console")
    .option("truncate", False)
    .option("checkpointLocation", str(checkpoint))
    .trigger(processingTime="2 seconds")
    .start()
)

query.awaitTermination(12)
query.stop()
print("Done — check console output above.")
""",
        ],
    ),
    (
        "13 — Data quality & cleaning",
        "Typical ETL steps: handle nulls, cast types, deduplicate. Related: `16-code-snippets-pyspark-sql.md` transforms section.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark

spark = get_spark("13-quality")
orders = spark.read.option("header", True).csv(data_path("orders.csv"))

# Simulate bad ingest: duplicate row + null amount
dirty = orders.union(orders.filter(F.col("order_id") == "1001"))
dirty = dirty.withColumn(
    "amount",
    F.when(F.col("order_id") == "1005", F.lit(None)).otherwise(F.col("amount")),
)

print("dirty rows:", dirty.count())
print("distinct order_id:", dirty.dropDuplicates(["order_id"]).count())
""",
            """
clean = (
    dirty.dropDuplicates(["order_id"])
    .withColumn("amount", F.col("amount").cast("double"))
    .filter(F.col("order_id").isNotNull())
    .filter(F.col("amount").isNotNull() & (F.col("amount") > 0))
    .withColumn(
        "high_value",
        F.when(F.col("amount") >= 50, F.lit(True)).otherwise(F.lit(False)),
    )
)
clean.orderBy("order_id").show()
""",
        ],
    ),
    (
        "14 — Configs, AQE & join plans",
        "Read and set Spark SQL configs; use `explain` to see broadcast vs shuffle joins. Related: `03-shuffle-partitioning-tuning.md`, `14-config-reference.md`.",
        [
            """
from spark_common import data_path, get_spark

spark = get_spark("14-configs")
print("AQE enabled:", spark.conf.get("spark.sql.adaptive.enabled"))
print("Shuffle partitions:", spark.conf.get("spark.sql.shuffle.partitions"))

spark.conf.set("spark.sql.shuffle.partitions", "8")
employees = spark.read.option("header", True).csv(data_path("employees.csv"))
departments = spark.read.option("header", True).csv(data_path("departments.csv"))

plan = employees.join(departments, "dept_id", "inner")
print(plan.explain())
""",
            """
from pyspark.sql.functions import broadcast

forced = employees.join(broadcast(departments), "dept_id", "inner")
print("--- With broadcast hint ---")
forced.explain()
""",
        ],
    ),
    (
        "15 — Partitioned writes & pruning",
        "Write Parquet with `partitionBy`; filter on partition columns to prune files. Related: `11-io-formats-pushdown-partitioning.md`.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark, repo_root

spark = get_spark("15-partition-io")
out = repo_root() / "output" / "orders_by_month"
out.mkdir(parents=True, exist_ok=True)

orders = (
    spark.read.option("header", True)
    .csv(data_path("orders.csv"))
    .withColumn("order_month", F.substring("order_date", 1, 7))
)

orders.write.mode("overwrite").partitionBy("order_month").parquet(str(out))
print("Wrote partitions under:", out)
""",
            """
subset = spark.read.parquet(str(out)).filter(F.col("order_month") == "2024-01")
print("--- Partition filter (pruning) ---")
subset.explain(True)
subset.show()
""",
        ],
    ),
    (
        "16 — Semi, anti & union patterns",
        "Semi/anti joins for existence checks; `unionByName` to stack datasets. Related: `08-joins-broadcast-skew-bucketing.md`, SQL joins notes.",
        [
            """
from spark_common import data_path, get_spark

spark = get_spark("16-join-variants")
products = spark.read.option("header", True).csv(data_path("products.csv"))
orders = spark.read.option("header", True).csv(data_path("orders.csv"))

products.join(orders, "product_id", "left_semi").select("product_id", "product_name").show()

products.join(orders, "product_id", "left_anti").select("product_id", "product_name").show()
""",
            """
from pyspark.sql import functions as F

early = orders.filter(F.col("order_date") < "2024-01-08")
late = orders.filter(F.col("order_date") >= "2024-01-08")
stacked = early.unionByName(late)
print("union rows:", stacked.count())
stacked.orderBy("order_id").show(8)
""",
        ],
    ),
    (
        "17 — Persistence levels & memory",
        "`persist` with storage levels vs `cache`. Related: `07-memory-internals-storage.md`.",
        [
            """
from spark_common import data_path, get_spark
from pyspark import StorageLevel
from pyspark.sql import functions as F

spark = get_spark("17-persist")
employees = spark.read.option("header", True).csv(data_path("employees.csv"))
summary = employees.groupBy("dept_id").agg(
    F.count("*").alias("n"),
    F.avg("salary").alias("avg_salary"),
)

summary.persist(StorageLevel.MEMORY_AND_DISK)
print("first action:", summary.count())
print("second action (often reused from storage):", summary.filter(F.col("n") > 1).count())
summary.unpersist()
""",
        ],
    ),
    (
        "18 — Mini ETL pipeline (medallion style)",
        "Bronze → silver → gold in one flow: read, clean, join, aggregate, write. Related: `03-etl-elt-medallion` in data warehousing notes.",
        [
            """
from pyspark.sql import functions as F
from spark_common import data_path, get_spark, repo_root

spark = get_spark("18-etl")
gold_path = repo_root() / "output" / "gold_revenue_by_category"
gold_path.mkdir(parents=True, exist_ok=True)

bronze_orders = spark.read.option("header", True).csv(data_path("orders.csv"))
bronze_products = spark.read.option("header", True).csv(data_path("products.csv"))
""",
            """
silver_orders = (
    bronze_orders.dropDuplicates(["order_id"])
    .withColumn("amount", F.col("amount").cast("double"))
    .filter(F.col("amount").isNotNull())
)
silver_products = bronze_products.dropDuplicates(["product_id"])

enriched = silver_orders.join(silver_products, "product_id", "inner")
""",
            """
gold = (
    enriched.groupBy("category")
    .agg(
        F.sum("amount").alias("revenue"),
        F.countDistinct("order_id").alias("orders"),
    )
    .orderBy(F.col("revenue").desc())
)
gold.show()

gold.write.mode("overwrite").parquet(str(gold_path))
print("Gold table:", gold_path)
spark.read.parquet(str(gold_path)).show()
""",
        ],
    ),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, intro_md, code_cells in NOTEBOOKS:
        path = OUT / f"{filename}.ipynb"
        path.write_text(json.dumps(nb(filename, intro_md, code_cells), indent=1), encoding="utf-8")
        print("Wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
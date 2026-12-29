## Table of Contents

- [How to use these exercises](#how-to-use-these-exercises)
- [Exercise 1: filter → groupBy → count](#exercise-1-filter--groupby--count)
- [Exercise 2: join fact and dimension](#exercise-2-join-fact-and-dimension)
- [Exercise 3: distinct vs groupBy](#exercise-3-distinct-vs-groupby)
- [Exercise 4: repartition and coalesce](#exercise-4-repartition-and-coalesce)
- [Exercise 5: cache in multi-pass job](#exercise-5-cache-in-multi-pass-job)
- [Exercise 6: union two datasets](#exercise-6-union-two-datasets)
- [Exercise 7: sortWithinPartitions vs orderBy](#exercise-7-sortwithinpartitions-vs-orderby)
- [Exercise 8: map-only vs wide after join](#exercise-8-map-only-vs-wide-after-join)
- [Exercise 9: Structured Streaming micro-batch](#exercise-9-structured-streaming-micro-batch)
- [Exercise 10: broadcast join decision tree](#exercise-10-broadcast-join-decision-tree)
- [Bonus: spot the straggler](#bonus-spot-the-straggler)

# Whiteboard DAG exercises (with solutions)

Draw **stages**, **shuffle boundaries**, and **where data moves**. Time yourself: **5–8 minutes** per exercise in interview prep.

---

## How to use these exercises

1. Read the **code pipeline** only—cover the solution.  
2. On paper: number of **jobs** (actions), **stages**, what **shuffles**.  
3. Note **broadcast** vs **Exchange** if SQL.  
4. Check **solution** and **interviewer follow-ups**.

---

## Exercise 1: filter → groupBy → count

```python
df = spark.read.parquet("/sales").filter("dt = '2024-01-01'")
out = df.groupBy("region").agg(F.sum("amount")).count()  # mistake variant below
```

**Variant A (correct aggregation):**

```python
out = df.groupBy("region").sum("amount")  # action: show() or write
```

**Your task:** How many stages for **variant A** when `show()` is called?

<details>
<summary>Solution A</summary>

- **1 job** (`show` is one action).
- **Stage 1:** Scan Parquet + filter `dt` (narrow) + partial hash aggregate **map-side combiners**.
- **Shuffle (Exchange)** on `region`.
- **Stage 2:** Final merge aggregate per region + `show` collects **small** result to driver.

**Follow-ups:** Where is most data volume? **Scan + shuffle bytes**. How to reduce shuffle? **Filter partition** `dt` already done; fewer columns before shuffle.

</details>

**Variant B (bug):**

```python
out = df.groupBy("region").agg(F.sum("amount")).count()
```

<details>
<summary>Solution B</summary>

Counts **number of groups** (regions), not sum of amounts. Still **2 stages** (shuffle for groupBy). Tests if candidate knows **`count()` on grouped DF** vs aggregate.

</details>

---

## Exercise 2: join fact and dimension

```sql
SELECT f.order_id, d.segment
FROM fact f
JOIN dim_customer d ON f.customer_key = d.customer_key
WHERE f.dt = '2024-01-01';
```

**Assume:** `fact` = 500 GB, `dim_customer` = 50 MB, all current rows.

**Your task:** Physical plan strategy? Stages?

<details>
<summary>Solution</summary>

- **Broadcast hash join** (dim fits threshold).
- **Stage 1:** Scan fact with partition filter; scan + **broadcast** dim (no shuffle on fact for join).
- Possibly single stage fused if broadcast + scan codegen together; some plans show **BroadcastExchange** on build side only.

**No shuffle** on join keys for fact table—main cost is **scanning 500 GB** with prune on `dt`.

**Follow-ups:** What if dim is **5 GB**? Sort-merge join → **shuffle both sides** (2 stages minimum). What if **skew** on one `customer_key`? AQE skew split or salt.

</details>

---

## Exercise 3: distinct vs groupBy

```python
df = spark.read.parquet("/events").filter("dt = today")
a = df.select("user_id").distinct()
a.write.parquet("/out")
```

**Your task:** Shuffle? Why?

<details>
<summary>Solution</summary>

- `distinct` = **hash aggregate** or **sort** over `user_id` → **shuffle** unless single partition.
- **2 stages:** map/filter; shuffle + dedupe; write.

**Alternative:** `dropDuplicates(["user_id"])` same class.

**Follow-up:** Billion users—high cardinality shuffle—still needed for global distinct unless approximate `approx_count_distinct` in agg-only query.

</details>

---

## Exercise 4: repartition and coalesce

```python
df = spark.read.parquet("/big").filter("active = true")  # 1% remain
small = df.coalesce(10)
small.write.parquet("/out")
```

vs

```python
small2 = df.repartition(10)
small2.write.parquet("/out2")
```

**Your task:** Difference in plans?

<details>
<summary>Solution</summary>

- **`coalesce(10)`** when reducing partitions: **narrow** pipeline—no full shuffle; may combine **adjacent** partitions on same executor.
- **`repartition(10)`**:** always **hash shuffle** to spread evenly—better if skew across input partitions but **costs** network on already-small 1% data.

**Interview line:** After big filter, **`coalesce`** to limit output files; use **`repartition`** when you need **even** distribution.

</details>

---

## Exercise 5: cache in multi-pass job

```python
base = spark.read.parquet("/big").filter("dt = '2024-01-01'")
base.cache()
c1 = base.filter("country = 'IN'").count()
c2 = base.filter("country = 'US'").count()
```

**Your task:** When is cache populated? How many scans of `/big`?

<details>
<summary>Solution</summary>

- First **action** (`count` IN) executes scan → **materializes cache** partitions.
- Second `count` US **reads from cache** (no re-read Parquet)—if cache fits **MEMORY_AND_DISK**.

**Stages:** Each count may still shuffle if count implementation scans partitions (count is cheap aggregation).

**Follow-up:** If cache **doesn't fit** → spilled to disk or recompute—watch **Storage** tab.

</details>

---

## Exercise 6: union two datasets

```python
a = spark.read.parquet("/a")
b = spark.read.parquet("/b")
u = a.unionByName(b, allowMissingColumns=True)
u.write.parquet("/u")
```

**Your task:** Shuffle?

<details>
<summary>Solution</summary>

- `union` is **narrow**—no shuffle by itself.
- Write may **repartition** based on `maxRecordsPerFile` / default parallelism.
- **No shuffle** unless `repartition` before write.

**Follow-up:** `union` does **not** dedupe—need `distinct` or merge keys.

</details>

---

## Exercise 7: sortWithinPartitions vs orderBy

```python
df.orderBy("timestamp").write.parquet("/out")          # A
df.sortWithinPartitions("timestamp").write.parquet("/out2")  # B
```

**Your task:** Which shuffles?

<details>
<summary>Solution</summary>

- **`orderBy`:** **global sort** → **shuffle** + sort (expensive).
- **`sortWithinPartitions`:** sort **per partition** only—**no** global order guarantee; **no shuffle** for sort.

**Use case B:** prep for bucketed write or rolling logic within partition.

</details>

---

## Exercise 8: map-only vs wide after join

```python
x = facts.join(broadcast(dim), "key").select("key", "amount")
y = x.withColumn("amt2", F.col("amount") * 2)
y.write.parquet("/out")
```

**Your task:** Where is wide dependency?

<details>
<summary>Solution</summary>

- Wide at **`join`** if broadcast—only **BroadcastExchange** on small table.
- `withColumn` multiply is **narrow**—fused in same stage as join output if no shuffle between.

**Single write action** → typically **one job**, stages = scan+broadcast join | write.

</details>

---

## Exercise 9: Structured Streaming micro-batch

```
Kafka → parse JSON → watermark 10m → groupBy(window 5m, country) → update sink
```

**Your task:** What persists on failure? What grows with cardinality?

<details>
<summary>Solution</summary>

**Checkpoint stores:**

- Kafka **offsets**
- **State** for windows + aggregations (keys = window + country)

**Watermark:** drops state older than `max_event_time - 10m`.

**Growing state:** number of **active windows × countries** until watermark closes them.

**Follow-up:** Output mode **update** vs **complete** for this query—**update** emits changed rows only.

</details>

---

## Exercise 10: broadcast join decision tree

Draw a flowchart:

1. Equi-join?  
2. Can one side fit in `autoBroadcastJoinThreshold` (and driver can broadcast)?  
3. Stats available?

<details>
<summary>Solution (text flowchart)</summary>

```
Equi-join? NO → nested loop / sort-merge depending on hints
YES → Build side small enough? YES → BroadcastHashJoin
NO → SortMergeJoin (shuffle both) OR AQE runtime broadcast if stats show small
Skew on key? → AQE skew join / salt
```

**Memorize:** **Broadcast** = no shuffle on probe side; **Sort-merge** = shuffle + sort both sides.

</details>

---

## Bonus: spot the straggler

Spark UI shows **Stage 3** with 200 tasks; 199 tasks **30s**, one task **45 min**. Shuffle read similar except one task **10×** read bytes.

**Your task:** Diagnosis and fix?

<details>
<summary>Solution</summary>

**Diagnosis:** **Key skew**—one partition holds dominant key(s).

**Fixes:**

1. Enable **AQE skew join**
2. **Salt** join/agg keys
3. Pre-filter **null** or sentinel hot keys
4. **Isolate** hot keys to separate pipeline + union

**Not primary fix:** only add more executors (skew remains on one task).

</details>

---

## Self-check scorecard

| Score | Ready? |
|-------|--------|
| 8/10 exercises without peeking | Strong on DAG + shuffle |
| Can narrate Exercise 2 + 10 in &lt; 3 min | Join interviews |
| Can draw Exercise 9 state/checkpoint | Streaming interviews |

Pair with [16-code-snippets-pyspark-sql.md](16-code-snippets-pyspark-sql.md) and [13-interview-qa-mega-bank.md](13-interview-qa-mega-bank.md).
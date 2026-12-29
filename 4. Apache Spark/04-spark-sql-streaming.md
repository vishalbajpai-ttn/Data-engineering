## Table of Contents

- [Structured Streaming model](#structured-streaming-model)
- [Triggers and output modes](#triggers-and-output-modes)
- [Sources and sinks](#sources-and-sinks)
- [Windowing and watermarks](#windowing-and-watermarks)
- [State store and checkpointing](#state-store-and-checkpointing)
- [Kafka integration](#kafka-integration)
- [Delivery semantics](#delivery-semantics)
- [foreachBatch pattern](#foreachbatch-pattern)
- [Interview Q&A](#interview-qa)

# Structured Streaming

---

## Structured Streaming model

Unbounded input treated as a table **appended** continuously; processed in micro-batches by default.

Same **Catalyst** optimizer; incremental execution plan.

```python
spark.readStream.format("kafka").load()
  ...
df.writeStream.format("delta").option("checkpointLocation", "/chk").start()
```

---

## Triggers and output modes

| Trigger | Behavior |
|---------|----------|
| `processingTime='10 seconds'` | Fixed micro-batch interval |
| `once` | Single batch then stop (batch-on-stream) |
| `continuous` | Low-latency experimental path (limited) |
| `availableNow` | Process all available then stop |

| Output mode | Meaning |
|-------------|---------|
| **append** | Only new rows (no aggregation) |
| **complete** | Full result table each trigger (aggregates) |
| **update** | Changed rows only |

---

## Sources and sinks

| Source | Notes |
|--------|-------|
| **Kafka** | `subscribe`, `startingOffsets`, maxOffsetsPerTrigger |
| **files** | `cloudFiles` / Auto Loader on Databricks |
| **socket** | Dev only |

| Sink | Notes |
|------|-------|
| **delta** / parquet | Lakehouse |
| **foreach** / **foreachBatch** | Custom JDBC merges |
| **kafka** | Sink with `topic` |

---

## Windowing and watermarks

```sql
SELECT window(event_time, '5 minutes') AS w, COUNT(*)
FROM stream
WHERE ...
GROUP BY window(event_time, '5 minutes')
```

```python
df.withWatermark("event_time", "10 minutes")
```

**Watermark** = `max(event_time) - delay` — drop state for older buckets; allows **bounded** state.

**Late data:** dropped after watermark; use `watermark + allowed lateness` patterns in docs for your version.

---

## State store and checkpointing

**Checkpoint dir** contains:

- Kafka **offsets**
- **State store** versions for aggregations / joins
- **Metadata** for query id

**State store providers:** HDFS/S3 (RocksDB state on executor + checkpoint deltas).

**Never** share checkpoint path between queries.

**Recovery:** restart with same `checkpointLocation` → continues offsets.

---

## Kafka integration

```python
.option("kafka.bootstrap.servers", "...")
.option("subscribe", "topic")
.option("startingOffsets", "latest")  # or earliest
```

**maxOffsetsPerTrigger** — rate limit per micro-batch.

**failOnDataLoss** — if retention deleted offsets.

---

## Delivery semantics

| Level | Spark + Kafka (typical EOS setup) |
|-------|-----------------------------------|
| **Source** | Replay from checkpointed offsets |
| **Processing** | WAL + idempotent state |
| **Sink** | **Idempotent** merge or transactional sink |

**Exactly-once (EOS):** `kafka` source + `foreachBatch` + **Delta MERGE** with deterministic keys is common pattern.

**At-least-once** if sink append-only without dedup.

---

## foreachBatch pattern

```python
def upsert_microbatch(batch_df, batch_id):
    batch_df.write.format("delta").mode("append")...
    # or MERGE in SQL per batch_id

df.writeStream.foreachBatch(upsert_microbatch).start()
```

**batch_id** monotonic—use for idempotency keys if needed.

---

## Interview Q&A

**1. Difference batch vs Structured Streaming API?**  
**Answer:** Same DataFrame; streaming adds **watermark**, **state**, **checkpoint**, incremental engine.

**2. Why complete mode for counts?**  
**Answer:** Aggregates rewrite **full** result table each trigger.

**3. Can you join stream to static batch table?**  
**Answer:** Yes **stream-static** join; **stream-stream** join needs **watermark** on both sides + state.

**4. What if checkpoint corrupted?**  
**Answer:** New checkpoint path = **replay** or offset reset—data dup or loss risk without careful recovery.

### Trick questions

**1. “Structured Streaming is real-time Flink.”**  
**Answer:** Default **micro-batch**—latency floor ~ trigger interval.

**2. “Watermark drops data from Kafka permanently.”**  
**Answer:** Drops only from **aggregation state** in query; raw replay depends on offset policy.
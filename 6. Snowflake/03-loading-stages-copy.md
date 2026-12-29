## Table of Contents

- [Stages and file formats](#stages-and-file-formats)
- [COPY INTO](#copy-into)
- [Snowpipe](#snowpipe)
- [Streams and tasks](#streams-and-tasks)
- [Interview Q&A](#interview-qa)

# Loading data

---

## Stages and file formats

```sql
CREATE OR REPLACE FILE FORMAT csv_fmt
  TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY = '"';
CREATE STAGE my_stage URL = 's3://bucket/path/' CREDENTIALS = (...);
```

**Internal stage** for ad hoc; **external** for lake integration.

---

## COPY INTO

```sql
COPY INTO raw.events
FROM @my_stage/events/
FILE_FORMAT = (TYPE = PARQUET)
MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE;
```

**Pattern:** load **raw**, transform with SQL (ELT).

**Options:** `ON_ERROR`, `PURGE`, `FORCE`, validation mode.

---

## Snowpipe

**Continuous ingest** from stage notifications (SQS/Event Grid)—serverless micro-batches.

---

## Streams and tasks

| Object | Role |
|--------|------|
| **Stream** | **CDC** offset on table (inserts/updates/deletes) |
| **Task** | Scheduled SQL on stream (`WHEN SYSTEM$STREAM_HAS_DATA`) |

**Pattern:** `MERGE` silver from stream on schedule—**incremental** warehouse pipelines.

---

## Interview Q&A

**1. COPY vs Snowpipe?**  
**Answer:** **COPY** batch/manual; **Snowpipe** event-driven near-real-time.

**2. What is a stream?**  
**Answer:** Change tracking **cursor**—not a message queue like Kafka.

### Trick questions

**1. “Load CSV without file format.”**  
**Answer:** Mis-parsed columns—always define **format** and validate.
## Table of Contents

- [Schemas and staging layout](#schemas-and-staging-layout)
- [CREATE TABLE](#create-table)
- [CREATE TABLE AS SELECT (CTAS)](#create-table-as-select-ctas)
- [ALTER TABLE](#alter-table)
- [Types that matter for DE](#types-that-matter-for-de)
- [Example: TIMESTAMPTZ and DATE](#example-timestamptz-and-date)
- [Temp and unlogged tables (load patterns)](#temp-and-unlogged-tables-load-patterns)
- [Permissions (light DE touch)](#permissions-light-de-touch)
- [Pitfalls](#pitfalls)
- [SQL type catalog (cheat sheet)](#sql-type-catalog-cheat-sheet)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# DDL — data definition

DDL shapes schemas, tables, and objects that pipelines land data into. Examples assume **PostgreSQL** unless noted; warehouses (Snowflake, BigQuery) use similar ideas with different syntax for clustering and partitioning.

**See also:** [constraints](09-constraints.md), [indexes](07-indexes.md), [views](10-views.md).

---

## Schemas and staging layout

```sql
CREATE SCHEMA IF NOT EXISTS raw;       -- landing zone (append-heavy)
CREATE SCHEMA IF NOT EXISTS staging;   -- cleaned / typed copies
CREATE SCHEMA IF NOT EXISTS analytics; -- curated tables for BI
```

Separating schemas by lifecycle stage keeps permissions and mental models clear: ingest wide, clean narrow, serve stable.

```sql
-- Drop only in dev; production drops need change control
DROP TABLE IF EXISTS staging.orders_tmp;
```

`IF EXISTS` avoids failed deploys when a temp object was already removed—still treat drops as breaking changes in prod.

---

## CREATE TABLE

```sql
CREATE TABLE staging.events (
  event_id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- surrogate key
  user_id         BIGINT NOT NULL,                                    -- subject / actor
  event_type      VARCHAR(64) NOT NULL,                               -- event name
  event_ts        TIMESTAMPTZ NOT NULL,                               -- when it happened (UTC)
  properties      JSONB,                                              -- semi-structured payload
  ingested_at     TIMESTAMPTZ DEFAULT NOW()                           -- load audit time
);
```

Identity PK plus JSONB for payloads is a common event-table shape: strong keys for dedupe, flexible attributes without wide ALTER churn.

---

## CREATE TABLE AS SELECT (CTAS)

**CTAS** = `CREATE TABLE … AS SELECT` — define a new table from a query result (common in ETL).

```sql
CREATE TABLE analytics.daily_orders AS
SELECT
  DATE_TRUNC('day', order_ts) AS order_date,
  customer_id,
  COUNT(*) AS order_count,
  SUM(amount) AS revenue
FROM staging.orders
GROUP BY 1, 2;
```

CTAS builds a mart table and pre-aggregates in one step—ideal for first-cut rollups before you add indexes and constraints separately.

**Snowflake:** `CREATE TABLE ... CLUSTER BY (order_date);` **BigQuery:** partition by `DATE(order_ts)` in table options.

---

## ALTER TABLE

```sql
ALTER TABLE staging.events ADD COLUMN source VARCHAR(32);
ALTER TABLE staging.events ALTER COLUMN event_type TYPE TEXT;  -- widen type
ALTER TABLE staging.events RENAME COLUMN properties TO payload;
```

Schema evolution often happens in place: add nullable columns first, backfill, then tighten—renames preserve history when API field names change.

```sql
-- Backfill new column in place (batch in prod)
UPDATE staging.events
SET source = 'mobile'
WHERE source IS NULL
  AND payload->>'platform' = 'ios';  -- ->> pulls JSON key "platform" as text; compare to 'ios'
```

`payload->>'platform'` reads the `platform` field from the `JSONB` column as **text** (not JSON), so you can compare it with `= 'ios'`. Only rows with null `source` and iOS in the payload get updated.

Backfills tied to JSON paths let you derive new structured columns from semi-structured data without reprocessing the whole lake.

---

## Types that matter for DE

| Use case                 | PostgreSQL            | Notes                                                                                                                                                                                                                                                                                 |
| ------------------------ | --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Exact money | `NUMERIC(18,2)` | Do **not** use `FLOAT`/`DOUBLE` for money—they store approximations, so `0.1 + 0.2` may not equal `0.3` exactly. Use `NUMERIC` (fixed decimal places): e.g. `(18,2)` for dollars/cents, `(12,4)` if you need four decimals (FX). Then `SUM` and invoice totals match finance and reconciliation. Snowflake/BigQuery `NUMBER`/`DECIMAL` work the same way. |
| Time (instant + day) | `TIMESTAMPTZ` + `DATE` | Store **when** something happened as `TIMESTAMPTZ` (real instant; load UTC, show IST/NY in reports). Derive a **`DATE`** in ETL for daily marts (`order_date`, `revenue_date`), partitions, and `GROUP BY` without hour/minute noise. Pick one **business timezone** (e.g. `Asia/Kolkata`) and use it when truncating. Prefer `TIMESTAMPTZ` over bare `TIMESTAMP WITHOUT TIME ZONE`—`SET TIME ZONE` does not fix day boundaries on bare timestamps. See [example below](#example-timestamptz-and-date). |
| IDs                      | `BIGINT` / `UUID`     | `BIGINT` + identity/surrogate for warehouse facts and joins. `UUID` when merging independent systems without a central id issuer. String ids from APIs often land as `TEXT`/`VARCHAR`—trim, cast rules, and uniqueness checks before FKs.                                             |
| Nested / semi-structured | `JSONB`               | Binary JSON; good for landing varying event attributes. Query with `->` / `->>`; index selective paths with GIN (`jsonb_path_ops` when you mostly use `@>`). Promote stable fields to typed columns in staging/analytics; keep JSON for rare or evolving keys.                        |
| Flags / status           | `BOOLEAN` / `TEXT`    | `BOOLEAN` for true two-state flags (`active`). Low-cardinality status often stays `TEXT`/`VARCHAR` in staging, then conformed in a dimension. Use `NOT NULL` + `DEFAULT` when unknown should not exist; NULL only when “unknown” is meaningful.                                       |
| Strings                  | `TEXT` / `VARCHAR(n)` | In PostgreSQL, `TEXT` and `VARCHAR` behave similarly for storage; `VARCHAR(n)` documents expected max length and can catch oversize source data. Use fixed `CHAR(n)` only when width is part of the standard (e.g. ISO currency codes). Wider engine-specific list: [SQL type catalog (cheat sheet)](#sql-type-catalog-cheat-sheet). |

### Example: TIMESTAMPTZ and DATE

```sql
-- staging.orders.order_ts is TIMESTAMPTZ in de_notes_test
SET TIME ZONE 'Asia/Kolkata';  -- business day = calendar day in IST

SELECT
  order_ts::date AS order_date,    -- DATE from TIMESTAMPTZ (IST day when TZ is Asia/Kolkata)
  customer_id,
  COUNT(*) AS order_count,
  SUM(amount) AS revenue
FROM staging.orders
GROUP BY 1, 2;
```

Keep `order_ts` on facts for auditing; persist `order_date` on analytics tables so everyone agrees which timezone defined “yesterday.”

---

## Temp and unlogged tables (load patterns)

```sql
CREATE TEMP TABLE tmp_deduped AS
SELECT DISTINCT ON (order_id) *
FROM raw.orders
ORDER BY order_id, ingested_at DESC;

-- Session-scoped; dropped when connection closes
```

Temp tables isolate intermediate dedupe logic per session—no collision between parallel ETL workers on shared staging names.

```sql
-- PostgreSQL only: faster local loads, not replicated
CREATE UNLOGGED TABLE staging.bulk_load_buffer (LIKE staging.events INCLUDING ALL);
```

Unlogged tables trade durability for throughput during bulk loads; reload from durable **raw** (or source files) if the database crashes.

A **normal** table logs row changes to the **WAL** (write-ahead log) for crash recovery and replication. **`UNLOGGED`** tables skip that logging, so bulk writes are faster but their data can be empty after crash recovery.

---

## Permissions (light DE touch)

```sql
GRANT USAGE ON SCHEMA analytics TO role_bi_read;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO role_bi_read;
ALTER DEFAULT PRIVILEGES IN SCHEMA analytics
  GRANT SELECT ON TABLES TO role_bi_read;
```

Default privileges ensure future mart tables inherit read access for BI roles without a manual GRANT every deploy.

```sql
REVOKE INSERT, UPDATE, DELETE ON analytics.fact_sales FROM PUBLIC;
```

Explicitly revoking write on facts prevents accidental ad hoc writes against tables pipelines own.

---

## Pitfalls

- **CTAS** locks metadata and may not copy indexes/constraints—add them after load if needed.
- **`ALTER` on large tables** can rewrite storage; plan maintenance windows or use expand-contract migrations.
- **Implicit commits:** in many engines, DDL commits open transactions.

---

## SQL type catalog (cheat sheet)

There is no single “all SQL types” list—names differ by engine. The [Types that matter for DE](#types-that-matter-for-de) table is the **default for pipelines**; this section is a wider **PostgreSQL** catalog and rough warehouse equivalents.

**PostgreSQL (this repo)**

| Category | Types | DE notes |
|----------|--------|----------|
| Integers | `SMALLINT`, `INTEGER`, `BIGINT` | Counts, surrogate keys; `GENERATED … AS IDENTITY` on integer PKs |
| Exact decimal | `NUMERIC(p,s)`, `DECIMAL` | Money, FX—prefer over float |
| Float | `REAL`, `DOUBLE PRECISION` | Metrics/science, not currency |
| Strings | `CHAR(n)`, `VARCHAR(n)`, `TEXT` | `TEXT` ≈ `VARCHAR` in Postgres |
| Boolean | `BOOLEAN` | Flags (`active`); not nullable + default when no “unknown” |
| Date/time | `DATE`, `TIME`, `TIMESTAMP`, `TIMESTAMPTZ`, `INTERVAL` | Events: `TIMESTAMPTZ`; daily marts: `DATE`; avoid bare `TIMESTAMP` unless one-zone wall clock |
| Binary | `BYTEA` | Hashes, small blobs—often better in object storage at scale |
| UUID | `UUID` | Cross-system keys |
| JSON | `JSON`, `JSONB` | Prefer `JSONB` for query/index; semi-structured landing |
| Network | `INET`, `CIDR`, `MACADDR` | Logs, device data |
| Arrays | e.g. `INTEGER[]`, `TEXT[]` | Postgres-specific; rare in portable marts |
| Enum | `CREATE TYPE … AS ENUM` | Fixed labels when stable |
| Ranges | `INT4RANGE`, `TSRANGE`, … | Postgres-specific advanced use |

**Warehouses (names differ, ideas overlap)**

| Idea | Snowflake (examples) | BigQuery (examples) |
|------|----------------------|---------------------|
| Integer | `NUMBER` (integer scale) | `INT64` |
| Decimal | `NUMBER(p,s)` | `NUMERIC` |
| Float | `FLOAT`, `DOUBLE` | `FLOAT64` |
| String | `VARCHAR` | `STRING` |
| Bool | `BOOLEAN` | `BOOL` |
| Timestamp | `TIMESTAMP_NTZ`, `TIMESTAMP_TZ`, `TIMESTAMP_LTZ` | `TIMESTAMP`, `DATETIME` |
| Semi-structured | `VARIANT`, `OBJECT`, `ARRAY` | `JSON` |

SQL standards define a minimum set; products add types. For portable models, stick to integers, exact decimals, strings, booleans, timestamps with clear zone rules, and JSON/variant only where needed.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. Why separate `raw`, `staging`, and `analytics` schemas instead of one schema with table name prefixes?**  
**Answer:** Schemas are first-class namespaces: permissions, search path, and object lists stay clear. Prefixes like `raw_orders` work but still share one default privilege bucket and clutter BI catalogs. Schemas match medallion boundaries teams already talk about.

**2. When would you use CTAS vs `CREATE TABLE` + `INSERT`?**  
**Answer:** CTAS when shape and first load come from one query (quick mart or backfill). Explicit `CREATE TABLE` when you need constraints, indexes, partitioning, or column types the query would infer wrong (e.g. `NUMERIC` vs double). CTAS often omits PKs and indexes until you add them after load.

**3. What is `UNLOGGED` in PostgreSQL and when is it acceptable in DE?**  
**Answer:** Writes skip WAL for the table; data is not crash-safe or replicated. Fine for scratch buffers (`bulk_load_buffer`) you can rebuild from durable raw. Never for facts you cannot re-derive.

**4. How do you evolve production schemas without long outages?**  
**Answer:** Expand–contract: add nullable columns, dual-write or backfill in batches, switch readers, then drop old columns. Heavy `ALTER` on huge tables may rewrite storage—plan online migrations or shadow tables per engine.

### Trick questions

**1. “CTAS copied my staging table perfectly, so the mart is production-ready.” What’s wrong?**  
**Answer:** CTAS typically copies neither indexes, FKs, nor sometimes desired nullability/defaults. You must add constraints and stats (`ANALYZE`) and document refresh ownership.

**2. “Schemas give us separate databases for free, so raw can’t slow analytics.”**  
**Answer:** No. `raw` and `analytics` in Postgres are **folders inside one database**, not separate databases. They share the same server, disk, and memory—a huge load or bad query on `raw` can still slow everything else. Schemas only **organize names and permissions**; they don’t isolate performance.

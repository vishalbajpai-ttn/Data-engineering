## Table of Contents

- [Schemas and staging layout](#schemas-and-staging-layout)
- [CREATE TABLE](#create-table)
- [ALTER TABLE](#alter-table)
- [Types that matter for DE](#types-that-matter-for-de)
- [Temp and unlogged tables (load patterns)](#temp-and-unlogged-tables-load-patterns)
- [Permissions (light DE touch)](#permissions-light-de-touch)
- [Pitfalls](#pitfalls)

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
  event_id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id         BIGINT NOT NULL,
  event_type      VARCHAR(64) NOT NULL,
  event_ts        TIMESTAMPTZ NOT NULL,
  properties      JSONB,                 -- semi-structured payload
  ingested_at     TIMESTAMPTZ DEFAULT NOW()
);
```

Identity PK plus JSONB for payloads is a common event-table shape: strong keys for dedupe, flexible attributes without wide ALTER churn.

```sql
-- CTAS: define shape from a query (common in ETL)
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
WHERE source IS NULL AND payload->>'platform' = 'ios';
```

Backfills tied to JSON paths let you derive new structured columns from semi-structured data without reprocessing the whole lake.

---

## Types that matter for DE

| Use case | PostgreSQL | Notes |
|----------|------------|--------|
| Exact money | `NUMERIC(18,2)` | Avoid `FLOAT` for currency |
| Timestamps | `TIMESTAMPTZ` | Store UTC; convert in BI |
| IDs | `BIGINT` / `UUID` | `UUID` for cross-system keys |
| Nested | `JSONB` | Index with GIN when filtering |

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

Unlogged tables trade durability for throughput during bulk loads; reload from durable raw if the session crashes.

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

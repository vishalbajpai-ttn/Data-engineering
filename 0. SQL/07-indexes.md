## Table of Contents

- [B-tree (default, PostgreSQL)](#b-tree-default-postgresql)
- [Unique index](#unique-index)
- [GIN for JSONB (PostgreSQL)](#gin-for-jsonb-postgresql)
- [Covering / INCLUDE (PostgreSQL 11+)](#covering-include-postgresql-11)
- [When to index (OLTP / serving DB)](#when-to-index-oltp-serving-db)
- [Warehouse clustering (not classic B-tree)](#warehouse-clustering-not-classic-b-tree)
- [Analyze after large loads](#analyze-after-large-loads)
- [Pitfalls](#pitfalls)

# Indexes

Indexes speed **selective reads** and enforce uniqueness; they add **write and storage** cost. In warehouses, prefer **partitioning and clustering**; in PostgreSQL serving layers, B-tree and specialty indexes matter.

**See also:** [DDL](01-ddl.md), [constraints](09-constraints.md), [performance](13-performance-tuning.md).

---

## B-tree (default, PostgreSQL)

```sql
CREATE INDEX idx_orders_customer_ts
ON staging.orders (customer_id, order_ts DESC);
```

Composite index on customer plus time supports “this customer’s recent orders” lookups and merge-friendly sorts.

```sql
-- Partial index: hot path only
CREATE INDEX idx_orders_open
ON staging.orders (order_ts)
WHERE status = 'open';
```

Partial indexes index only open orders—smaller and faster when most history is closed.

```sql
DROP INDEX CONCURRENTLY IF EXISTS idx_orders_customer_ts;  -- avoid long write locks in prod
```

`CONCURRENTLY` rebuilds without blocking writes as long as the index is not inside a transaction block.

---

## Unique index

```sql
CREATE UNIQUE INDEX idx_events_event_id
ON staging.events (event_id);
```

Unique index on `event_id` backs dedupe and gives PostgreSQL a target for `ON CONFLICT` upserts.

Equivalent to `UNIQUE` constraint for many workloads; required for some `ON CONFLICT` targets.

---

## GIN for JSONB (PostgreSQL)

```sql
CREATE INDEX idx_events_payload_gin
ON staging.events USING GIN (payload jsonb_path_ops);

SELECT * FROM staging.events
WHERE payload @> '{"event_type": "purchase"}';
```

GIN speeds containment queries on JSONB—pair with `@>` predicates that match the index operator class.

---

## Covering / INCLUDE (PostgreSQL 11+)

```sql
CREATE INDEX idx_orders_customer_covering
ON staging.orders (customer_id)
INCLUDE (amount, status);  -- index-only scans when possible
```

`INCLUDE` stores extra columns in the index leaf so some queries avoid heap lookups entirely.

---

## When to index (OLTP / serving DB)

| Pattern | Index idea |
|---------|------------|
| FK lookups | Index on child FK column |
| Time-range dashboards on PG | `(event_ts)` or `(customer_id, event_ts)` |
| Low-cardinality only filters | Often **not** worth it alone |
| ETL bulk load staging | **Drop or defer** indexes, load, then rebuild |

---

## Warehouse clustering (not classic B-tree)

```sql
-- Snowflake: micro-partition pruning via clustering key
ALTER TABLE analytics.fact_events CLUSTER BY (event_date, user_id);

-- BigQuery: PARTITION BY DATE(event_ts), CLUSTER BY user_id in CREATE TABLE
```

Clustering co-locates related rows so filters on those columns scan less data in columnar stores.

---

## Analyze after large loads

```sql
ANALYZE staging.orders;  -- refresh planner stats (PostgreSQL)
```

Fresh statistics keep the optimizer from choosing seq scans when selective indexes exist.

---

## Pitfalls

- **Indexing every column** slows inserts and vacuum/maintenance.
- **Functions on columns** in predicates (`WHERE DATE(ts) = ...`) may skip plain indexes—use expression indexes or filter on ranges.
- **Redundant indexes**—`(a)` and `(a,b)` may overlap; audit periodically.
